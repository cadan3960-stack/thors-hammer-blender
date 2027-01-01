using System.Collections.Generic;
using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>A rival in the flats race: rides to win, jumps fences, tires and recovers.</summary>
    public class Racer : Actor
    {
        SpriteRenderer r; string coat; public float pace, lane; float animT, stam = 1, surge; Puppet rider; public bool go, done; public float doneAt; public override Rect Hitbox { get { return new Rect(0, -9999, 1, 1); } }
        public static Racer Create(Transform root, Vector2 p, string coat, string rider, float pace, int order) { var g = new GameObject("Racer " + rider); g.transform.SetParent(root, false); var a = g.AddComponent<Racer>(); a.untargetable = true; a.team = Team.Civilian; a.coat = coat; a.pace = pace; a.body.height = 60; a.body.halfW = 12; a.r = g.AddComponent<SpriteRenderer>(); a.r.sharedMaterial = Art.SpriteMat; a.r.sortingOrder = order; a.rider = Puppet.Create(rider, g.transform, order + 2); a.rider.Play(Art.Clip(rider, "sit") != null ? "sit" : "idle", 4); a.displayName = Database.NameOf(rider); a.Place(p, 1); return a; }
        public override void Tick(float dt)
        {
            Common(dt); float want = 0; if (go && !done) { surge -= dt; if (surge < -4) surge = Rng.Range(1, 2.5f); want = pace * (surge > 0 ? 1.14f : .97f); foreach (var b in W.col.boxes) if (!b.cover && b.r.xMin > body.pos.x && b.r.xMin - body.pos.x < 46 && body.grounded) body.vel.y = 345; if (body.blocked && body.grounded) body.vel.y = 345; } body.vel.x = Mathf.MoveTowards(body.vel.x, want, 260 * dt); Physics(dt); float sp = body.vel.x; var c = Art.Clip("horse_" + coat, sp > 100 ? "gallop" : sp > 8 ? "walk" : "idle"); animT += dt * (sp > 100 ? 7 + sp / 32 : 3); r.sprite = c[body.grounded ? (int)animT % c.Length : 1]; rider.offset = new Vector2(-4, 30 + (sp > 100 ? Mathf.Sin(animT * .8f) * 2.5f : 0)); rider.facing = 1; rider.Tick(dt);
        }
        public override void TakeHit(Hit h) { }
    }
    /// <summary>Three rivals across Salt Flats. First past the post takes the purse.</summary>
    public class HorseRace
    {
        public bool Active, Running; public float count, time; public int place; readonly List<Racer> rivals = new List<Racer>(); public float finish, start; int fee = 20; bool loaner;
        public void Begin()
        {
            var w = WorldManager.I; if (!InventoryManager.Spend(fee)) { GameEvents.RaiseToast("Entry is $" + fee, "Come back with the stake."); return; } Active = true; Running = false; count = 3.6f; time = 0; place = 0; rivals.Clear(); start = 260; finish = w.level.right - 320; var s = GameManager.I.state; loaner = !s.horse.owned; if (loaner) { s.horse.coat = "bay"; s.horse.name = "the loaner"; s.horse.speed = 1; s.horse.stamina = 1; }
            if (w.horse != null) { if (w.horse.ridden) w.horse.Dismount(); w.actors.Remove(w.horse); var hg = w.horse.gameObject; w.interact.RemoveAll(i => i.go == hg); Object.Destroy(hg); w.horse = null; } w.player.Place(new Vector2(start, w.col.GroundY(start)), 1); w.horse = Horse.Create(w.Root, w.player.body.pos); w.AddActor(w.horse); w.horse.Mount(); string[] coats = { "black", "roan", "grey" }, who = { "townsman", "trapper", "townswoman2" }; for (int i = 0; i < 3; i++) { float x = start - 30 - i * 26; var r = Racer.Create(w.Root, new Vector2(x, w.col.GroundY(x)), coats[i], who[i], 214 + i * 13 + Rng.Range(-6, 6), 20 + i * 12); rivals.Add(r); w.AddActor(r); } CameraManager.I.Snap(w.player.body.pos);
        }
        public bool Hold { get { return Active && !Running; } }
        public void Tick(float dt)
        {
            if (!Active) return; var w = WorldManager.I; if (!Running) { int c0 = Mathf.CeilToInt(count); count -= dt; int c1 = Mathf.CeilToInt(count); if (c1 != c0 && c1 > 0) AudioManager.I.Play("tick"); w.horse.body.vel.x = 0; if (count <= 0) { Running = true; AudioManager.I.Play("shot_rev"); foreach (var r in rivals) r.go = true; } return; }
            time += dt; foreach (var r in rivals) if (!r.done && r.body.pos.x >= finish) { r.done = true; r.doneAt = time; } place = 1; foreach (var r in rivals) if (r.done || r.body.pos.x > w.player.body.pos.x) place++; if (w.player.body.pos.x >= finish) Finish(); else if (time > 120 || !w.player.mounted && time > 1 && (left += dt) > 12) { place = 4; Finish(); }
        }
        float left;
        void Finish() { Active = Running = false; left = 0; var s = GameManager.I.state; int pay = place == 1 ? 90 : place == 2 ? 35 : 0; GameEvents.RaiseToast(place == 1 ? "First across!" : place == 2 ? "Second place" : "Beaten", "Time " + time.ToString("0.0") + "s" + (pay > 0 ? ". $" + pay + "." : ". No purse.")); if (pay > 0) InventoryManager.AddMoney(pay); AudioManager.I.Play(place == 1 ? "quest_done" : "bell"); ProgressionManager.AddXp(place == 1 ? 90 : 30); if (place == 1) ScriptRunner.Run("flag race_won"); GameEvents.RaiseProgress("event", "race"); foreach (var r in rivals) r.go = false; s.horse.bond = Mathf.Min(100, s.horse.bond + 4); if (loaner) { WorldManager.I.horse.Dismount(); s.horse = new HorseState(); WorldManager.I.horse.expired = true; WorldManager.I.horse = null; } }
        public void Stop() { Active = Running = false; rivals.Clear(); }
        public float Progress(float x) { return Mathf.Clamp01((x - start) / Mathf.Max(1, finish - start)); } public List<Racer> Rivals { get { return rivals; } }
    }
}
