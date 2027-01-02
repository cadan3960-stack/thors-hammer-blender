using System.Collections.Generic;
using UnityEngine;
namespace DeadMansDraw
{
    public class LightSource { public Vector2 pos; public float radius; public Color color; public float flicker; public bool nightOnly, on = true; public Transform follow; public float phase; public string shape = "glow"; public float angle; }
    /// <summary>Time of day, ambient colour and the additive light buffer.</summary>
    public class LightManager : MonoBehaviour
    {
        public static LightManager I; QuadBatch batch; public readonly List<LightSource> lights = new List<LightSource>(); struct Fl { public Vector2 p; public float s, t; public Color c; } readonly List<Fl> flashes = new List<Fl>();
        public Color ambient = Color.white; public float lightning, overrideDark = -1; public float DayFactor { get; private set; }
        static readonly float[] hours = { 0, 4.8f, 6, 7.4f, 12, 16.6f, 18.4f, 19.6f, 21, 24 };
        static readonly Color[] cols = { new Color(.44f, .50f, .78f), new Color(.44f, .50f, .78f), new Color(.72f, .56f, .62f), new Color(1.0f, .9f, .82f), new Color(1.04f, 1.02f, .98f), new Color(1.04f, .94f, .82f), new Color(1.0f, .70f, .58f), new Color(.66f, .52f, .66f), new Color(.46f, .51f, .78f), new Color(.44f, .50f, .78f) };
        public void Init() { I = this; batch = new QuadBatch("Lights", Art.LightMat, CameraManager.LLight, 0, transform); }
        public void Clear() { lights.Clear(); flashes.Clear(); }
        public void Flash(Vector2 p, float s, Color c) { flashes.Add(new Fl { p = p, s = s, t = .12f, c = c }); }
        public static Color AmbientAt(float h) { for (int i = 1; i < hours.Length; i++) if (h <= hours[i]) return Color.Lerp(cols[i - 1], cols[i], (h - hours[i - 1]) / (hours[i] - hours[i - 1])); return cols[0]; }
        /// <summary>0 at full night, 1 at full day.</summary>
        public static float DayAt(float h) { if (h < 5.2f || h > 20.2f) return 0; if (h < 7) return (h - 5.2f) / 1.8f; if (h > 18.2f) return (20.2f - h) / 2; return 1; }
        public void Tick(float dt, GameState gs, LevelData lv, float weatherDim)
        {
            DayFactor = DayAt(gs.clock); Color a = lv != null && lv.interior ? Color.Lerp(new Color(.56f, .50f, .56f), new Color(.84f, .78f, .74f), DayFactor) : AmbientAt(gs.clock);
            if (lv != null && lv.darkness > 0) a = Color.Lerp(a, new Color(.36f, .35f, .46f), lv.darkness); a = Color.Lerp(a, new Color(.42f, .45f, .52f), weatherDim * DayFactor); if (overrideDark >= 0) a = Color.Lerp(a, new Color(.20f, .21f, .34f), overrideDark); lightning = Mathf.MoveTowards(lightning, 0, dt * 3.2f); if (lightning > 0) a = Color.Lerp(a, new Color(1.5f, 1.6f, 1.9f), lightning * (SettingsManager.S.reduceFlash ? .2f : .8f)); ambient = a; CameraManager.I.SetAmbient(a); Mood(gs.clock, lv, weatherDim);
            bool deep = lv != null && lv.darkness > .3f && !(lv.interior && lv.region == "Dusty Creek"); float boost = deep ? 1.55f : 1, reach = deep ? 1.7f : 1; batch.Begin(); float need = Mathf.Clamp01(1.15f - (a.r + a.g + a.b) / 3 * .9f); var cam = CameraManager.I;
            foreach (var l in lights)
            {
                if (!l.on) continue; var p = l.follow != null ? (Vector2)l.follow.position + l.pos : l.pos; if (!cam.Visible(p.x, l.radius * 2.2f)) continue; float k = need * (l.nightOnly ? 1 - DayFactor : 1); if (k < .02f) continue;
                l.phase += dt; float f = 1 - l.flicker * (.5f + .5f * Mathf.PerlinNoise(l.phase * 7, l.radius)); var c = l.color; c.a = Mathf.Min(1, c.a * k * f * .62f * boost); float s = l.radius * reach / 64f * (1 + (1 - f) * .1f); batch.Sprite(Art.Get(l.shape), p, l.angle, s, s, c);
            }
            // a faint pool of light stays with the player so they never vanish into the dark
            var pl = WorldManager.I != null ? WorldManager.I.player : null; float av = (a.r + a.g + a.b) / 3; if (pl != null && av < .74f) batch.Sprite(Art.Get("glow"), pl.body.pos + new Vector2(0, 34), 0, 2f, 1.8f, new Color(1, .84f, .66f, Mathf.Min(.6f, (.74f - av) * 1.5f)));
            for (int i = 0; i < flashes.Count; i++) { var q = flashes[i]; q.t -= dt; if (q.t <= 0) { flashes.RemoveAt(i--); continue; } flashes[i] = q; var c = q.c; c.a = q.t / .12f * .8f * Mathf.Max(.25f, need); batch.Sprite(Art.Get("glow"), q.p, 0, q.s, q.s, c); }
            batch.End();
        }
        static Vector4 V(float r, float g, float b, float a) { return new Vector4(r, g, b, a); }
        /// <summary>The colour of the shadows and of the light, through the day and from place to place.</summary>
        void Mood(float h, LevelData lv, float dim)
        {
            var cm = CameraManager.I; float gold = Mathf.Clamp01(1 - Mathf.Abs(h - 18.2f) / 2.4f) + Mathf.Clamp01(1 - Mathf.Abs(h - 6.3f) / 1.4f); Vector4 lo = Vector4.Lerp(V(.02f, .05f, .17f, .36f), V(.07f, .03f, .15f, .30f), DayFactor), hi = Vector4.Lerp(V(.93f, .99f, 1.12f, 1), V(1.01f, 1.0f, .98f, 1), DayFactor); lo = Vector4.Lerp(lo, V(.13f, .02f, .24f, .40f), gold); hi = Vector4.Lerp(hi, V(1.05f, .95f, .88f, 1), gold);
            if (lv != null) { if (lv.sky == "cold") { lo = Vector4.Lerp(lo, V(.03f, .07f, .17f, .32f), .6f); hi = Vector4.Lerp(hi, V(.98f, 1.01f, 1.06f, 1), .6f); } if (lv.sky == "ghost") { lo = V(.02f, .09f, .13f, .38f); hi = V(.94f, 1.05f, 1.02f, 1); } if (lv.interior) { lo = V(.10f, .03f, .13f, .26f); hi = V(1.05f, .98f, .88f, 1); } } hi = Vector4.Lerp(hi, V(.96f, 1, 1.03f, 1), dim * .6f);
            cm.low = lo; cm.high = hi; cm.bloom = lv != null && lv.interior ? .3f : .26f + (1 - DayFactor) * .4f; cm.rays = lv == null || lv.interior || lv.darkness > .3f || lv.sky == "ghost" ? 0 : (.10f + gold * .38f) * DayFactor * (1 - dim * .9f);
        }
        /// <summary>How well lit a point is, for stealth and the Widow's night phase. 0..1</summary>
        public float LightAt(Vector2 p) { float v = (ambient.r + ambient.g + ambient.b) / 3; if (v < .75f) v -= .14f; foreach (var l in lights) if (l.on) { var q = l.follow != null ? (Vector2)l.follow.position + l.pos : l.pos; float d = Vector2.Distance(p, q) / l.radius; if (d < 1) v += (1 - d) * .7f; } return Mathf.Clamp01(v); }
    }
}
