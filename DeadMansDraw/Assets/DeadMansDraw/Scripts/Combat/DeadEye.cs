using System.Collections.Generic;
using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Dead Man's Sight: the world slows to a crawl, everybody who means harm is marked, and for a few breaths the Stranger cannot miss. Kills fill it, and kills keep it open.</summary>
    public class DeadEye
    {
        public bool Active; public float glow; float beat; GameState S { get { return GameManager.I.state; } } public const float MinStart = .25f;
        public float Meter { get { return S == null ? 0 : S.sight; } } public bool Ready { get { return S != null && S.sight >= MinStart; } }
        static float Length { get { return (Difficulty.Touch ? 7.5f : 5f) * (Challenges.Gold("sight") ? 1.3f : 1); } }
        /// <summary>How fast the world runs, and how much faster than the world the player moves.</summary>
        public float World { get { return Active ? .26f : 1; } } public float Player { get { return Active ? 2.6f : 1; } }
        public void Add(float n) { if (S == null) return; bool was = Ready; S.sight = Mathf.Clamp01(S.sight + n * (Difficulty.Touch ? 1.5f : 1) * (S.outfit == "coat_pale" ? 1.3f : 1)); if (!was && Ready) AudioManager.I.Play("steady", .5f); }
        public void Toggle() { if (Active) { Stop(); return; } if (!Ready) { AudioManager.I.Play("ui_error", .5f); UIManager.I.Feed("The Sight needs blood first", "ic_skull"); return; } Active = true; beat = 0; AudioManager.I.Play("sight_on", .9f); CameraManager.I.Flash(new Color(1, .62f, .25f), .5f); GameEvents.RaiseProgress("event", "sight"); var p = WorldManager.I.player; if (p != null && !WorldManager.I.level.safe) p.combat.DrawGun(); }
        public void Stop() { if (!Active) return; Active = false; AudioManager.I.Play("sight_off", .7f); }
        public void Reset() { Active = false; glow = 0; }
        public void Tick(float real)
        {
            glow = Mathf.MoveTowards(glow, Active ? 1 : 0, real * (Active ? 5 : 2.5f)); if (!Active) return; S.sight = Mathf.Max(0, S.sight - real / Length); beat -= real; if (beat <= 0) { beat = .82f; AudioManager.I.Play("heart", .55f); }
            if (S.sight <= 0 || WorldManager.I.player.dead) Stop();
        }
        /// <summary>Everybody the Sight would mark right now.</summary>
        public static IEnumerable<Actor> Marked() { var w = WorldManager.I; foreach (var a in w.actors) if (!a.dead && !a.untargetable && (a.team == Team.Outlaw || a.team == Team.Beast && !(a is TargetActor) || a.team == Team.Law && w.State.wanted > 0) && !(a is EnemyActor e && e.surrendered) && CameraManager.I.Visible(a.body.pos.x, 10)) yield return a; }
    }

    /// <summary>Kills close together make a chain. A chain pays money and experience and refills the Sight.</summary>
    public class KillChain
    {
        public int count; public float left, shown; public string label = ""; int pot; GameState S { get { return GameManager.I.state; } }
        static readonly string[] names = { "", "", "Two for one", "Three of a kind", "Dead man's hand", "Full house", "Straight to hell" };
        public static float Window { get { return (Difficulty.Touch ? 6.5f : 5f) + (Challenges.Gold("chain") ? 2 : 0); } }
        public void Kill(Actor a, bool head) { count++; left = Window; shown = 0; label = count < 2 ? "" : names[Mathf.Min(count, names.Length - 1)]; if (count > S.bestChain) S.bestChain = count; var at = a.Center + new Vector2(0, 26); if (head) UIManager.I.Float("Head shot", at + new Vector2(0, 14), UI.Gold); if (count < 2) return; int m = count * 2; pot += m; GameManager.I.sight.Add(.04f * Mathf.Min(count, 6)); ProgressionManager.AddXp(count * 4); UIManager.I.Float("x" + count, at, UI.Gold); AudioManager.I.Play("chain", .5f, Mathf.Min(1.9f, .84f + count * .12f)); if (count == 3) Challenges.Add("chain"); if (!GameManager.I.waves.Active) { foreach (var o in WorldManager.I.actors) if (o is EnemyActor e && !e.dead && !e.surrendered && e.Engaged) return; GameManager.I.SlowMo(.28f, .6f); } }
        public void Tick(float dt) { shown += dt; if (count == 0) return; left -= dt; if (left > 0) return; if (pot > 0) InventoryManager.AddMoney(pot); count = 0; pot = 0; label = ""; }
        public void Reset() { count = 0; pot = 0; left = 0; label = ""; }
    }
}
