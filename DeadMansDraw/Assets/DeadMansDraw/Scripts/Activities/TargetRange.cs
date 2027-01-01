using System.Collections.Generic;
using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>A pop-up or sliding wooden target. Head shots count as bull's-eyes.</summary>
    public class TargetActor : Actor
    {
        SpriteRenderer r; public float life; float t, drop = -1; float amp, sp; Vector2 home; public System.Action<TargetActor, bool> onHit; public override Rect Hitbox { get { return new Rect(body.pos.x - 9, body.pos.y, 18, 44); } }
        public static TargetActor Create(Transform root, Vector2 p, float amp, float sp, float life) { var g = new GameObject("Target"); g.transform.SetParent(root, false); var a = g.AddComponent<TargetActor>(); a.team = Team.Beast; a.home = p; a.amp = amp; a.sp = sp; a.life = life; a.r = g.AddComponent<SpriteRenderer>(); a.r.sprite = Art.Get("target"); a.r.sharedMaterial = Art.SpriteMat; a.r.sortingOrder = 42; a.body.height = 44; a.Place(p, 1); return a; }
        public override void Tick(float dt) { t += dt; body.pos = home + new Vector2(Mathf.Sin(t * sp) * amp, 0); float y = drop >= 0 ? (drop += dt) * 260 : Mathf.Max(0, 1 - t * 6) * 46 + Mathf.Max(0, t - life) * 200; transform.position = new Vector3(Mathf.Round(body.pos.x), Mathf.Round(body.pos.y - y), 0); r.color = new Color(1, 1, 1, Mathf.Clamp01(1 - (drop >= 0 ? drop * 3 : (t - life) * 4))); if (drop > .4f || t > life + .3f) expired = true; untargetable = drop >= 0 || t < .12f || t > life; }
        public override void TakeHit(Hit h) { if (drop >= 0) return; drop = 0; Particles.I.Impact(h.point, h.dir, "wood"); AudioManager.I.PlayAt("hit_wood", h.point); float d = Vector2.Distance(h.point, new Vector2(body.pos.x, body.pos.y + 30)); GameEvents.RaiseHit(this, h); onHit?.Invoke(this, d < 9); }
    }
    /// <summary>Forty seconds, as many targets as you can, streaks multiply.</summary>
    public class TargetRange
    {
        public bool Active; public float left; public int score, streak, hits, shots0, bulls; float next, x0, x1; int level; public int medal; public static readonly int[] Medals = { 400, 800, 1300 };
        public void Begin(string arg) { level = arg == "" ? 1 : int.Parse(arg); var w = WorldManager.I; Active = true; left = 40; score = streak = hits = bulls = 0; next = 1.2f; shots0 = GameManager.I.state.shotsFired; x0 = w.player.body.pos.x + 130; x1 = Mathf.Min(w.level.right - 60, x0 + 330); w.player.facing = 1; w.player.combat.DrawGun(); var s = GameManager.I.state; foreach (var g in s.weapons) g.loaded = WeaponStats.Of(g, s).capacity; InventoryManager.Give("ammo_rev", 40); GameEvents.RaiseToast("Shooting gallery", "Hit what you can in forty seconds. Streaks pay."); AudioManager.I.Play("bell", .6f); }
        public void Tick(float dt)
        {
            if (!Active) return; var w = WorldManager.I; left -= dt; next -= dt; if (w.player.combat.idleT > 6) w.player.combat.idleT = 0; if (left <= 0) { Finish(); return; }
            if (next <= 0 && left > 1.5f) { next = Mathf.Lerp(1.15f, .62f, 1 - left / 40) / (1 + level * .1f); float x = Rng.Range(x0, x1), y = w.col.FloorBelow(x, 900); if (!Rng.Chance(.6f)) y += Rng.Range(40, 90); bool mv = Rng.Chance(.2f + level * .12f); var t = TargetActor.Create(w.Root, new Vector2(x, y), mv ? Rng.Range(20, 46) : 0, Rng.Range(1.4f, 2.6f), Rng.Range(1.9f, 2.7f) - level * .15f); t.onHit = Hit; w.AddActor(t); }
        }
        void Hit(TargetActor t, bool bull) { if (!Active) return; hits++; streak++; if (bull) bulls++; int p = (bull ? 50 : 25) * Mathf.Min(4, 1 + streak / 4); score += p; AudioManager.I.Play(bull ? "coin" : "chip", .7f); UIManager.I.Float("+" + p, t.body.pos + new Vector2(0, 56), bull ? UI.Gold : UI.Cream); }
        public void OnMiss() { streak = 0; }
        void Finish() { Active = false; medal = score >= Medals[2] ? 3 : score >= Medals[1] ? 2 : score >= Medals[0] ? 1 : 0; int pay = new[] { 0, 15, 35, 70 }[medal]; int shots = Mathf.Max(1, GameManager.I.state.shotsFired - shots0); string m = new[] { "No medal", "Bronze", "Silver", "Gold" }[medal]; GameEvents.RaiseToast(m + ": " + score + " points", hits + " hits from " + shots + " shots" + (pay > 0 ? ". $" + pay + " prize." : ".")); if (pay > 0) InventoryManager.AddMoney(pay); ProgressionManager.AddXp(score / 12); if (medal == 3) ScriptRunner.Run("flag range_gold"); GameEvents.RaiseProgress("event", "range"); AudioManager.I.Play(medal > 0 ? "quest_done" : "bell"); foreach (var a in WorldManager.I.actors) if (a is TargetActor) a.expired = true; }
        public void Stop() { Active = false; }
    }
}
