using System.Collections.Generic;
using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Runs missions defined in MissionData. Objectives are sequential; optional ones are open from the start and pay a bonus.
    /// Every objective also checks what has already happened, so doing things early can never block the story.</summary>
    public static class MissionManager
    {
        static GameState S { get { return GameManager.I.state; } } static bool hooked;
        public static void Hook() { if (hooked) return; hooked = true; GameEvents.Progress += On; GameEvents.FlagSet += f => Refresh(); }
        public static void Unhook() { hooked = false; }
        public static bool Available(string id) { if (!Database.Missions.TryGetValue(id, out var d)) { Debug.LogError("No mission " + id); return false; } var p = S.Mission(id); return (p == null || p.failed) && ScriptRunner.Check(d.requires); }
        public static void Start_(string id)
        {
            if (!Database.Missions.TryGetValue(id, out var d)) { Debug.LogError("No mission " + id); return; } var p = S.Mission(id); if (p != null && !p.failed) return; if (p != null) S.missions.Remove(p); p = new MissionProgress { id = id, timer = d.timeLimit }; foreach (var _ in d.objectives) p.counts.Add(0); S.missions.Add(p); if (!d.hidden) { S.tracked = id; UIManager.I.MissionCard(d, false); } AudioManager.I.Play("quest_new"); ScriptRunner.Run(d.onStart); while (p.stage < d.objectives.Count && d.objectives[p.stage].optional) p.stage++; BeginStage(d, p); GameManager.I.AutoSave();
        }
        public static void Fail(string id, string why) { var p = S.Mission(id); if (p == null || p.done || p.failed) return; p.failed = true; if (S.tracked == id) S.tracked = ""; GameEvents.RaiseToast("Mission failed", Database.Missions[id].title + ". " + why); AudioManager.I.Play("ui_error"); PickTracked(); }
        static void PickTracked() { if (Current != null) return; foreach (var m in S.missions) if (!m.done && !m.failed && Database.Missions[m.id].type == MissionType.Story) { S.tracked = m.id; return; } foreach (var m in S.missions) if (!m.done && !m.failed && !Database.Missions[m.id].hidden) { S.tracked = m.id; return; } S.tracked = ""; }
        public static MissionProgress Current { get { var m = string.IsNullOrEmpty(S.tracked) ? null : S.Mission(S.tracked); return m != null && !m.done && !m.failed ? m : null; } }
        /// <summary>True when a chest holds something a mission is waiting for and nobody has it: older saves could lose it on the ground.</summary>
        public static bool Lost(string spec)
        {
            foreach (var e in spec.Split(',')) { string item = e.Trim().Split(':')[0]; if (item == "" || S.Count(item) > 0) continue; foreach (var m in S.missions) { if (m.done || m.failed || !Database.Missions.TryGetValue(m.id, out var d) || m.stage >= d.objectives.Count) continue; var o = d.objectives[m.stage]; if (o.kind != ObjectiveKind.Collect || Database.Weapons.ContainsKey(item)) continue; foreach (var t in o.target.Split(',')) if (Match(t, item) && Known(o) < o.count) return true; } } return false;
        }
        public static Objective CurrentObjective { get { var m = Current; if (m == null) return null; var d = Database.Missions[m.id]; return m.stage < d.objectives.Count ? d.objectives[m.stage] : null; } }
        static bool Match(string target, string id) { foreach (var t in target.Split(',')) if (t == id || (t.EndsWith("*") && id.StartsWith(t.Substring(0, t.Length - 1)))) return true; return false; }
        static void BeginStage(MissionData d, MissionProgress p) { if (p.stage >= d.objectives.Count) { Complete(d, p); return; } var o = d.objectives[p.stage]; ScriptRunner.Run(o.onBegin); Recount(d, p); }
        /// <summary>Objectives whose truth can be read from the save rather than waiting for an event.</summary>
        static int Known(Objective o)
        {
            int n = 0; switch (o.kind)
            {
                case ObjectiveKind.Collect: foreach (var t in o.target.Split(',')) { if (t.EndsWith("*")) { foreach (var i in S.items) if (Match(t, i.id)) n += i.count; } else if (Database.Weapons.ContainsKey(t)) n += S.weapons.Exists(w => w.id == t) ? 1 : 0; else n += S.Count(t); } return n;
                case ObjectiveKind.Inspect: foreach (var f in S.flags) if (f.StartsWith("i:") && Match(o.target, f.Substring(2))) n++; return n;
                case ObjectiveKind.Event: if (o.count > 1 && !o.target.EndsWith("*")) return -1; foreach (var f in S.flags) if (f.StartsWith("e:") && Match(o.target, f.Substring(2))) n++; return n;
                case ObjectiveKind.Boss: return S.Has("beat_" + o.target) ? 1 : 0; case ObjectiveKind.Duel: foreach (var t in o.target.Split(',')) if (S.Has("duel_" + t)) n++; return n;
                case ObjectiveKind.Reach: return WorldManager.I.level != null && Match(o.target, WorldManager.I.level.id) ? 1 : 0;
                case ObjectiveKind.Kill: foreach (var t in S.tally) if (t.id.StartsWith("q_") && Match(o.target, t.id)) n += t.count; return n;
            }
            return -1;
        }
        static void Recount(MissionData d, MissionProgress p)
        {
            for (int guard = 0; guard < 30 && !p.done && !p.failed; guard++)
            {
                for (int i = 0; i < d.objectives.Count; i++) if (d.objectives[i].optional && p.counts[i] < d.objectives[i].count) { int k = Known(d.objectives[i]); if (k > p.counts[i]) { p.counts[i] = Mathf.Min(k, d.objectives[i].count); if (p.counts[i] >= d.objectives[i].count) Bonus(d.objectives[i], p); } }
                if (p.stage >= d.objectives.Count) return; var o = d.objectives[p.stage]; int n = Known(o); if (n >= 0) p.counts[p.stage] = Mathf.Min(o.count, Mathf.Max(o.kind == ObjectiveKind.Collect ? 0 : p.counts[p.stage], n)); if (p.counts[p.stage] < o.count) return; Advance(d, p);
            }
        }
        static void Bonus(Objective o, MissionProgress p) { p.bonus += o.bonusMoney; GameEvents.RaiseToast("Optional", o.text + (o.bonusMoney > 0 ? "  +$" + o.bonusMoney : "")); AudioManager.I.Play("secret", .6f); }
        static void Advance(MissionData d, MissionProgress p) { p.stage++; while (p.stage < d.objectives.Count && d.objectives[p.stage].optional) p.stage++; if (p.stage < d.objectives.Count && !d.hidden && S.tracked == p.id) { UIManager.I.ObjectivePulse(); AudioManager.I.Play("page", .7f); } BeginStage(d, p); if (!p.done) GameManager.I.AutoSave(); }
        public static void Refresh() { foreach (var p in S.missions.ToArray()) if (!p.done && !p.failed) Recount(Database.Missions[p.id], p); }
        static void On(string kind, string id, int n)
        {
            if (S == null) return; if (kind == "event" && !S.Has("e:" + id)) S.flags.Add("e:" + id); if (kind == "kill" && id.StartsWith("q_")) { ItemStack t = null; foreach (var x in S.tally) if (x.id == id) t = x; if (t == null) S.tally.Add(t = new ItemStack { id = id }); t.count += n; }
            foreach (var d in Database.Missions.Values) if (d.hidden && d.giver == kind + ":" + id && Available(d.id)) Start_(d.id);
            foreach (var p in S.missions.ToArray())
            {
                if (p.done || p.failed) continue; var d = Database.Missions[p.id]; for (int i = 0; i < d.objectives.Count; i++) { var o = d.objectives[i]; if (i != p.stage && !(o.optional && p.counts[i] < o.count)) continue; if (o.kind.ToString().ToLowerInvariant() != kind || !Match(o.target, id)) continue; int k = Known(o); if (k >= 0) continue; p.counts[i] = Mathf.Min(o.count, p.counts[i] + n); if (o.optional && p.counts[i] >= o.count) Bonus(o, p); else if (i == p.stage && p.counts[i] >= o.count) { Advance(d, p); break; } } if (!p.done && !p.failed) Recount(d, p);
            }
        }
        static void Complete(MissionData d, MissionProgress p)
        {
            if (p.done) return; p.done = true; S.money += d.money + p.bonus; if (d.reputation != 0) ReputationManager.Change(string.IsNullOrEmpty(Database.Levels[d.giverLevel].region) ? WorldManager.I.level.region : Database.Levels[d.giverLevel].region, d.reputation); if (!d.hidden) UIManager.I.MissionCard(d, true, p.bonus); AudioManager.I.Play("quest_done"); if (!string.IsNullOrEmpty(d.rewardItem)) { if (Database.Weapons.ContainsKey(d.rewardItem)) InventoryManager.GiveWeapon(d.rewardItem); else InventoryManager.Give(d.rewardItem, Mathf.Max(1, d.rewardCount)); } ProgressionManager.AddXp(d.xp); ScriptRunner.Run("flag done_" + d.id); ScriptRunner.Run(d.onComplete); PickTracked(); GameManager.I.AutoSave();
        }
        public static void Tick(float dt) { foreach (var p in S.missions.ToArray()) if (!p.done && !p.failed && Database.Missions[p.id].timeLimit > 0) { p.timer -= dt; if (p.timer <= 0) Fail(p.id, "You ran out of time."); } }

        // ------------------------------------------------------------ guidance
        static readonly Dictionary<string, List<KeyValuePair<string, float>>> graph = new Dictionary<string, List<KeyValuePair<string, float>>>();
        static void BuildGraph() { foreach (var l in Database.Levels.Values) { var o = new List<KeyValuePair<string, float>>(); foreach (var p in l.objects) if ((p.type == "door" || p.type == "exit") && ScriptRunner.Check(p.cond)) o.Add(new KeyValuePair<string, float>(p.data.Split('|')[0], p.x)); else if (p.type == "use" && p.data != null && p.data.Contains("goto ") && ScriptRunner.Check(p.cond)) { int g = p.data.IndexOf("goto ") + 5, h = p.data.IndexOf(' ', g); if (h > g) o.Add(new KeyValuePair<string, float>(p.data.Substring(g, h - g), p.x)); } graph[l.id] = o; } }
        /// <summary>Where to walk in the current level to get closer to another level.</summary>
        public static float? NextHop(string from, string to) { if (from == to) return null; graph.Clear(); BuildGraph(); var prev = new Dictionary<string, KeyValuePair<string, float>>(); var q = new Queue<string>(); q.Enqueue(from); var seen = new HashSet<string> { from }; while (q.Count > 0) { var c = q.Dequeue(); if (c == to) { float x = 0; while (c != from) { x = prev[c].Value; c = prev[c].Key; } return x; } if (!graph.TryGetValue(c, out var l)) continue; foreach (var e in l) if (seen.Add(e.Key)) { prev[e.Key] = new KeyValuePair<string, float>(c, e.Value); q.Enqueue(e.Key); } } return null; }
        /// <summary>World x of the current objective in the loaded level, or of the way out towards it.</summary>
        public static float? Waypoint()
        {
            var o = CurrentObjective; var w = WorldManager.I; if (o == null || w.level == null || string.IsNullOrEmpty(o.level)) return null; if (o.level != w.level.id) { if (hopT > Time.time && hopFrom == w.level.id && hopTo == o.level) return hopX; hopFrom = w.level.id; hopTo = o.level; hopT = Time.time + 2; hopX = NextHop(w.level.id, o.level); return hopX; }
            if (o.kind == ObjectiveKind.Talk) { var n = w.FindNpc(o.target.Split(',')[0]); if (n != null) return n.body.pos.x; } if (o.kind == ObjectiveKind.Kill) { float best = 1e9f; float? x = null; foreach (var a in w.actors) if (a is EnemyActor e && !e.dead && !e.surrendered && e.HasTag(o.target)) { float dd = Mathf.Abs(e.body.pos.x - w.player.body.pos.x); if (dd < best) { best = dd; x = e.body.pos.x; } } if (x != null) return x; } return o.x != 0 ? o.x : (float?)null;
        }
        static string hopFrom, hopTo; static float hopT; static float? hopX;
        public static string ProgressText(MissionData d, MissionProgress p, int i) { var o = d.objectives[i]; return o.text + (o.count > 1 && o.kind != ObjectiveKind.Survive ? "  " + p.counts[i] + "/" + o.count : ""); }
    }
}
