using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Survival encounters: timed waves from given entry points until the clock runs out.
    /// Command: waves id seconds perWave gap enemy,enemy x,x</summary>
    public class WaveDirector
    {
        public bool Active; public float left; string id; int per, wave; float gap, t; string[] kinds; string[] xs; public int Wave { get { return wave; } }
        public void Begin(string[] a) { id = a[0]; left = float.Parse(a[1], System.Globalization.CultureInfo.InvariantCulture); per = int.Parse(a[2]); gap = float.Parse(a[3], System.Globalization.CultureInfo.InvariantCulture); kinds = a[4].Split(','); xs = a[5].Split(','); t = 2; wave = 0; Active = true; AudioManager.I.Play("bell"); GameEvents.RaiseToast("Hold on", "Survive " + (int)left + " seconds."); }
        public void Tick(float dt)
        {
            if (!Active) return; var w = WorldManager.I; left -= dt; t -= dt; w.combatT = Mathf.Max(w.combatT, 1); if (left <= 0) { Active = false; foreach (var a in w.actors.ToArray()) if (a is EnemyActor e && e.HasTag("wave") && !e.dead) e.Break(); GameEvents.RaiseProgress("survive", id); AudioManager.I.Play("quest_done", .6f); return; }
            if (t <= 0 && left > 6) { t = gap; wave++; int n = Mathf.Min(per + wave / 3, 4); for (int i = 0; i < n; i++) { if (w.CountEnemies("wave") >= 5) break; float x = float.Parse(xs[(wave + i) % xs.Length], System.Globalization.CultureInfo.InvariantCulture); w.SpawnEnemy(kinds[Rng.Range(0, Mathf.Min(kinds.Length, 1 + wave / 2))], new Vector2(x, w.col.GroundY(x)), "wave", true); } }
        }
        public void Stop() { Active = false; }
    }
}
