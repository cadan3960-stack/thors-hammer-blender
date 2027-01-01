using System.Collections.Generic;
using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Regional standing, honour, crimes, wanted level, and the law that comes looking for you.</summary>
    public static class ReputationManager
    {
        static GameState S { get { return GameManager.I.state; } } static float patrolT = 6, shotT; static int shots;
        public static void Change(string region, int n) { if (string.IsNullOrEmpty(region) || n == 0) return; foreach (var r in S.reputation) if (r.region == region) { r.value = Mathf.Clamp(r.value + n, -100, 100); return; } S.reputation.Add(new RegionRep { region = region, value = Mathf.Clamp(n, -100, 100) }); }
        public static string Standing(int r) { return r <= -50 ? "Despised" : r <= -20 ? "Distrusted" : r < 15 ? "A stranger" : r < 35 ? "Known" : r < 65 ? "Respected" : "A legend"; }
        public static string HonorName(int h) { return h <= -40 ? "Black-hearted" : h <= -12 ? "Hard man" : h < 15 ? "No man's judge" : h < 45 ? "Square dealer" : "Man of honour"; }
        public static void ShotFired(Vector2 p) { var w = WorldManager.I; if (w.InCombat || w.level.region != "Dusty Creek" || w.level.interior || w.level.id.StartsWith("range")) return; bool near = false; foreach (var a in w.actors) if (a is NPCController && Mathf.Abs(a.body.pos.x - p.x) < 300) near = true; if (!near) return; shots++; shotT = 12; if (shots == 2) GameEvents.RaiseToast("Careful", "Folk are watching. Keep firing and somebody fetches the law."); if (shots >= 5) { shots = 0; Crime("disturbing the peace", 1, p, true); } }
        public static void Crime(string what, int severity, Vector2 at, bool witnessed)
        {
            if (!witnessed) return; S.wanted = Mathf.Clamp(Mathf.Max(S.wanted, severity) + (S.wanted >= severity && severity > 1 ? 1 : 0), 0, 5); S.wantedHeat = 40 + severity * 30; int f = severity * 25; S.fines += f; S.bountyOnHead += f; Change(WorldManager.I.level.region, -severity * 5); S.honor -= severity; GameEvents.RaiseToast("WANTED", "For " + what + ". $" + S.bountyOnHead + " on your head."); patrolT = Mathf.Min(patrolT, 8); AudioManager.I.Play("quest_new", .6f);
        }
        public static void PayFine() { if (S.bountyOnHead <= 0) { GameEvents.RaiseToast("Clear", "There is no paper on you."); return; } if (!InventoryManager.Spend(S.bountyOnHead)) { GameEvents.RaiseToast("Not enough", "The fine stands at $" + S.bountyOnHead + "."); return; } Clear(); GameEvents.RaiseToast("Paid in full", "The posters come down."); }
        public static void Clear() { S.wanted = 0; S.wantedHeat = 0; S.bountyOnHead = 0; S.fines = 0; foreach (var a in WorldManager.I.actors) if (a is EnemyActor e && e.HasTag("posse") && !e.dead) { e.mind = Mind.Return; e.aware = 0; } }
        public static void Tick(float dt)
        {
            shotT -= dt; if (shotT <= 0) shots = 0; if (S.wanted <= 0) return; var w = WorldManager.I; bool seen = false; foreach (var a in w.actors) if (a is EnemyActor e && e.HasTag("posse") && e.Engaged) seen = true;
            if (!seen) S.wantedHeat -= dt; if (S.wantedHeat <= 0) { S.wanted--; S.wantedHeat = 45; if (S.wanted == 0) { GameEvents.RaiseToast("The trail goes cold", "They have stopped looking, but the fine still stands."); } }
            if (w.level.interior || w.arena != null || w.level.darkness > .5f || GameManager.I.waves.Active) return; patrolT -= dt; if (patrolT > 0) return; patrolT = 26 - S.wanted * 3; if (w.CountEnemies("posse") >= 1 + S.wanted / 2) return; int n = S.wanted >= 3 ? 2 : 1;
            for (int i = 0; i < n; i++) { float side = Rng.Sign, x = CameraManager.I.center.x + side * (380 + i * 40); if (x < w.level.left + 20 || x > w.level.right - 20) x = CameraManager.I.center.x - side * (380 + i * 40); if (x < w.level.left + 20 || x > w.level.right - 20) continue; var e = w.SpawnEnemy(S.wanted >= 4 ? "bounty_hunter" : "deputy_law", new Vector2(x, w.col.GroundY(x)), "posse", true); if (i == 0) e.Say(S.wanted >= 4 ? "Dead or alive. I'm not particular." : "You there! Hands where I can see 'em!"); }
        }
        public static void Reset() { patrolT = 8; shots = 0; }
    }

    /// <summary>Wanted posters: accept, track, take alive or dead, and get paid by the sheriff.</summary>
    public static class BountyManager
    {
        static GameState S { get { return GameManager.I.state; } }
        public static bool Available(BountyData b) { return ScriptRunner.Check(b.requires); }
        public static void Accept(string id) { var st = S.Bounty(id); if (st.status != 0 && st.status != 6) return; var b = Database.Bounties[id]; st.status = b.investigate && !S.Has("e:" + b.clue) ? 1 : 2; AudioManager.I.Play("page"); GameEvents.RaiseToast("Bounty accepted", b.targetName + ", last seen: " + b.lastSeen); if (WorldManager.I.level.id == b.level) Spawn(b); }
        public static void Abandon(string id) { var st = S.Bounty(id); if (st.status == 1 || st.status == 2) st.status = 0; }
        public static BountyData Active { get { foreach (var b in S.bounties) if (b.status == 1 || b.status == 2) return Database.Bounties[b.id]; return null; } }
        public static void OnLevelLoaded() { foreach (var b in S.bounties.ToArray()) if (b.status == 2 && Database.Bounties[b.id].level == WorldManager.I.level.id) Spawn(Database.Bounties[b.id]); else if (b.status == 6 && Rng.Chance(.4f)) b.status = 0; }
        static void Spawn(BountyData b)
        {
            var w = WorldManager.I; foreach (var a in w.actors) if (a is EnemyActor e && e.bountyId == b.id) return; if (b.nightOnly && !S.Night) { GameEvents.RaiseToast(b.targetName, "Only shows after dark. Find a bed or a fire and wait."); return; } var p = new Vector2(b.x, w.col.GroundY(b.x)); w.SpawnEnemy(b.enemy, p, "bounty:" + b.id, false); for (int i = 0; i < b.gang; i++) { float x = Mathf.Clamp(b.x + (i % 2 == 0 ? -1 : 1) * (70 + i * 35), w.level.left + 20, w.level.right - 20); w.SpawnEnemy(b.gangEnemy, new Vector2(x, w.col.GroundY(x)), "gang", false); }
        }
        public static void Tick() { foreach (var b in S.bounties) if (b.status == 1 && S.Has("e:" + Database.Bounties[b.id].clue)) { b.status = 2; var d = Database.Bounties[b.id]; GameEvents.RaiseToast("Trail found", d.targetName + ": " + Database.Levels[d.level].displayName); if (WorldManager.I.level.id == d.level) Spawn(d); } }
        public static void Escaped(string id) { var s = S.Bounty(id); if (s.status != 2) return; s.status = 6; GameEvents.RaiseToast("Escaped", Database.Bounties[id].targetName + " got clear. The poster goes back up in time."); }
        public static void Captured(string id) { S.Bounty(id).status = 4; GameEvents.RaiseToast("Taken alive", "See the sheriff for the full reward and a quarter more."); GameEvents.RaiseProgress("event", "captured"); GameManager.I.AutoSave(); }
        public static void Killed(string id) { var s = S.Bounty(id); if (s.status == 4) return; s.status = 3; GameEvents.RaiseToast("Bounty settled", "See the sheriff to be paid."); GameManager.I.AutoSave(); }
        public static int Worth(BountyData b, int status) { return status == 4 ? b.reward * 5 / 4 : b.reward; }
        public static int TurnIn() { int sum = 0; foreach (var b in S.bounties) if (b.status == 3 || b.status == 4) { var d = Database.Bounties[b.id]; sum += Worth(d, b.status); ProgressionManager.AddXp(120 + d.difficulty * 60); ReputationManager.Change("Dusty Creek", 5); b.status = 5; GameEvents.RaiseProgress("event", "bounty_paid"); GameEvents.RaiseProgress("event", "bounty_" + b.id); } if (sum > 0) { InventoryManager.AddMoney(sum); GameEvents.RaiseToast("Paid", "$" + sum + ", counted twice."); } else GameEvents.RaiseToast("Nothing to settle", "Bring somebody in first."); return sum; }
        public static string StatusName(int s) { return new[] { "Open", "Hunting: find the trail", "Located", "Dead: see the sheriff", "Captured: see the sheriff", "Paid", "Escaped" }[s]; }
    }
}
