using System.Collections.Generic;
using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Survival encounters. Timed: waves from given entry points until the clock runs out (command: waves id seconds perWave gap enemy,enemy x,x).
    /// Endless: the stand on Boot Hill, one wave after another until you leave or fall, paid by the wave.</summary>
    public class WaveDirector
    {
        public bool Active, Endless; public float left, Rest; string id; int per, wave; float gap, t; string[] kinds; string[] xs; public int Wave { get { return wave; } } int pot, held; readonly Queue<string> queue = new Queue<string>(); static GameState S { get { return GameManager.I.state; } }
        public void Begin(string[] a) { Abort(); id = a[0]; left = float.Parse(a[1], System.Globalization.CultureInfo.InvariantCulture); per = int.Parse(a[2]); gap = float.Parse(a[3], System.Globalization.CultureInfo.InvariantCulture); kinds = a[4].Split(','); xs = a[5].Split(','); t = 2; wave = 0; Active = true; AudioManager.I.Play("bell"); GameEvents.RaiseToast("Hold on", "Survive " + (int)left + " seconds."); }
        public void BeginEndless() { if (Active) return; Abort(); Active = Endless = true; wave = held = pot = 0; Rest = 4; AudioManager.I.Play("bell"); GameEvents.RaiseToast("The Last Stand", S.arenaBest > 0 ? "The record is wave " + S.arenaBest + ". Walk out of either gate to take your pay." : "Each wave pays. Walk out of either gate to take the money."); }
        public void Tick(float dt)
        {
            if (!Active) return; if (Endless) { Stand(dt); return; } var w = WorldManager.I; left -= dt; t -= dt; w.combatT = Mathf.Max(w.combatT, 1); if (left <= 0) { Active = false; foreach (var a in w.actors.ToArray()) if (a is EnemyActor e && e.HasTag("wave") && !e.dead) e.Break(); GameEvents.RaiseProgress("survive", id); AudioManager.I.Play("quest_done", .6f); return; }
            if (t <= 0 && left > 6) { t = gap; wave++; int n = Mathf.Min(per + wave / 3, 4); for (int i = 0; i < n; i++) { if (w.CountEnemies("wave") >= 5) break; float x = float.Parse(xs[(wave + i) % xs.Length], System.Globalization.CultureInfo.InvariantCulture); w.SpawnEnemy(kinds[Rng.Range(0, Mathf.Min(kinds.Length, 1 + wave / 2))], new Vector2(x, w.col.GroundY(x)), "wave", true); } }
        }
        static readonly string[] order = { "outlaw", "cutthroat", "outlaw2", "rifleman", "gunslinger", "bomber", "brute" };
        void Stand(float dt)
        {
            var w = WorldManager.I; if (w.player.dead) return; if (Rest > 0)
            {
                float was = Rest; Rest -= dt; if (Rest < 3.05f && Mathf.CeilToInt(was) != Mathf.CeilToInt(Rest)) AudioManager.I.Play("tick", .8f); if (Rest > 0) return; wave++; AudioManager.I.Play("bell", .7f); bool dead = wave % 4 == 0; int n = Mathf.Min(2 + wave * 3 / 4, Difficulty.Touch ? 7 : 10); for (int i = 0; i < n; i++) queue.Enqueue(dead ? "hollow" : order[Rng.Range(0, Mathf.Min(order.Length, 1 + wave / 2))]); if (wave % 5 == 0) queue.Enqueue("captain"); t = 0; GameEvents.RaiseToast("Wave " + wave, wave % 5 == 0 ? "And somebody has sent for the captain." : dead ? "The ground is moving." : ""); return;
            }
            w.combatT = Mathf.Max(w.combatT, 1); t -= dt; int alive = w.CountEnemies("wave"); if (queue.Count > 0 && t <= 0 && alive < (Difficulty.Touch ? 4 : 5))
            {
                t = Rng.Range(.5f, 1.6f); string k = queue.Dequeue(); float x; if (k == "hollow") { x = Mathf.Clamp(w.player.body.pos.x + Rng.Sign * Rng.Range(120, 240f), w.level.left + 60, w.level.right - 60); Particles.I.Dust(new Vector2(x, w.col.GroundY(x)), 14, 70); AudioManager.I.PlayAt("hit_dirt", new Vector2(x, 0)); } else x = Rng.Chance(.5f) ? w.level.left + 50 : w.level.right - 50; if (Mathf.Abs(x - w.player.body.pos.x) < 110) x = x < w.level.right / 2 ? w.level.right - 50 : w.level.left + 50; w.SpawnEnemy(k, new Vector2(x, w.col.GroundY(x)), k == "captain" ? "wave chief" : "wave", true); return;
            }
            if (queue.Count > 0 || alive > 0) return; held = wave; int pay = 6 + wave * 4; pot += pay; if (wave > S.arenaBest) S.arenaBest = wave; Challenges.Best("stand", wave); ScriptRunner.Run("event stand" + wave); GameManager.I.SlowMo(.3f, .7f); AudioManager.I.Play("quest_done", .6f); GameManager.I.sight.Add(.3f); UIManager.I.Feed("Wave " + wave + " held: $" + pay, "ic_trophy"); var c = w.player.body.pos + new Vector2(0, 30); w.DropItem("ammo_rev", 10, c); w.DropItem(wave % 2 == 0 ? "ammo_rifle" : "ammo_shell", 6, c); w.DropItem(wave % 3 == 0 ? "tonic" : "bandage", 1, c); if (wave % 3 == 1) w.DropItem("dynamite", 1, c); Rest = Difficulty.Touch ? 8 : 6;
        }
        /// <summary>Ends whatever is running. A stand pays what it has earned.</summary>
        public void Stop() { if (Active && Endless && pot > 0) { int p = pot; pot = 0; InventoryManager.AddMoney(p); ProgressionManager.AddXp(held * 20); GameEvents.RaiseToast("You held " + held + (held == 1 ? " wave" : " waves"), "$" + p + ", and your name on the board."); } Abort(); }
        public void Abort() { Active = Endless = false; queue.Clear(); pot = 0; Rest = 0; }
    }
}
