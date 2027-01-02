using System.Collections.Generic;
using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Sky cross-fade through the day, sun and moon, drifting clouds and parallax layers.</summary>
    public class Backdrop : MonoBehaviour
    {
        class Layer { public SpriteRenderer[] r, foot; public float px, py, w, baseY; }
        readonly List<Layer> layers = new List<Layer>(); SpriteRenderer skyDay, skyDusk, skyNight, sun, moon; readonly SpriteRenderer[] clouds = new SpriteRenderer[6]; readonly float[] cx = new float[6]; LevelData lv; Transform root; bool hasSky; readonly List<SpriteRenderer> haze = new List<SpriteRenderer>(), near = new List<SpriteRenderer>();
        SpriteRenderer R(string n, Sprite s, int order) { var g = new GameObject(n); g.transform.SetParent(root, false); var r = g.AddComponent<SpriteRenderer>(); r.sprite = s; r.sortingOrder = order; r.sharedMaterial = Art.SpriteMat; return r; }
        public void Build(LevelData level)
        {
            if (root != null) Destroy(root.gameObject); root = new GameObject("Backdrop").transform; root.SetParent(transform, false); layers.Clear(); haze.Clear(); near.Clear(); lv = level; hasSky = !level.interior && level.sky != "none" && level.sky != "";
            if (hasSky)
            {
                string c = level.sky == "cold" ? "_cold" : ""; bool ghost = level.sky == "ghost"; skyNight = R("Sky night", Art.Whole(ghost ? "sky_ghost" : "sky_night"), -1000); skyDusk = R("Sky dusk", Art.Whole(ghost ? "sky_ghost" : "sky_dusk" + c), -999); skyDay = R("Sky day", Art.Whole(ghost ? "sky_ghost" : "sky_day" + c), -998); sun = R("Sun", Art.Get("sun"), -997); moon = R("Moon", Art.Get("moon"), -996);
                for (int i = 0; i < 6; i++) { clouds[i] = R("Cloud", Art.Get("cloud" + i), -995 + i); cx[i] = i * 170 + 40; }
            }
            int k = 0; foreach (var l in level.layers)
            {
                var p = l.Split(':'); var t = Art.Tex(p[0]); var s = Art.Whole(p[0]); float tw = t.width / Art.PPU; var q = new Layer { w = tw, px = float.Parse(p[1], System.Globalization.CultureInfo.InvariantCulture), baseY = float.Parse(p[2], System.Globalization.CultureInfo.InvariantCulture), py = .9f - .5f * k / 3f, r = new SpriteRenderer[tw > 800 ? 2 : 3] }; if (p[0] == "bg_cave") { q.py = q.px; q.r = new SpriteRenderer[6]; }
                for (int i = 0; i < q.r.Length; i++) q.r[i] = R(p[0], s, -900 + k * 10); if (k == level.layers.Length - 1 && p[0] != "bg_cave") { /* a mirrored copy below the nearest hills, for looking down into a canyon */ q.foot = new SpriteRenderer[q.r.Length]; for (int i = 0; i < q.r.Length; i++) { q.foot[i] = R(p[0], s, -901 + k * 10); q.foot[i].flipY = true; } } layers.Add(q); if (hasSky) haze.Add(R("Haze", Art.Get("glow"), -895 + k * 10)); k++;
            }
            if (!level.interior) { string[] s = level.region == "Blackwater Ridge" ? new[] { "fern0", "bush", "fern1", "rock1", "fern0" } : level.darkness > .5f ? new[] { "rock1", "rock0", "rock2" } : new[] { "bush", "grass0", "rock1", "cactus2", "grass1", "skull" }; for (int i = 0; i < 7; i++) { var n = R("Near", Art.Get(s[i % s.Length]), 640); n.flipX = i % 2 == 1; n.transform.localScale = new Vector3(2.4f, 2.4f, 1); near.Add(n); } }
        }
        public void Tick(float dt, GameState gs, Vector2 cam, float cloudiness)
        {
            if (root == null) return; var cm = CameraManager.I; float half = Mathf.Max(320, CameraManager.BufW / 2f), left = cam.x - half; cam.y += 50; float bottom = cam.y - 180, vw = CameraManager.W / CameraManager.Base, vh = CameraManager.H / CameraManager.Base, vl = cam.x - vw / 2, vb = cam.y - 50 - vh / 2, wide = half / 320; Color amb = LightManager.I.ambient;
            if (hasSky)
            {
                float h = gs.clock, day = LightManager.DayAt(h), dusk = Mathf.Clamp01(1 - Mathf.Abs(h - 18.7f) / 1.9f) + Mathf.Clamp01(1 - Mathf.Abs(h - 6f) / 1.5f); foreach (var s in new[] { skyDay, skyDusk, skyNight }) { s.transform.position = new Vector3(left, Mathf.Min(bottom, vb - 26), 0); s.transform.localScale = new Vector3(wide, wide, 1); }
                // the composite multiplies by ambient, so the sky is pre-divided to keep its painted colours
                Color inv = new Color(1 / Mathf.Max(.34f, amb.r), 1 / Mathf.Max(.34f, amb.g), 1 / Mathf.Max(.34f, amb.b), 1); float g = lv.sky == "ghost" ? .55f : 1; var sc = new Color(Mathf.Min(1, inv.r * g), Mathf.Min(1, inv.g * g), Mathf.Min(1, inv.b * g), 1); skyNight.color = sc; sc.a = Mathf.Clamp01(dusk * 1.3f); skyDusk.color = sc; sc.a = Mathf.Clamp01((day - .1f) * 1.3f) * (1 - Mathf.Clamp01(dusk * 1.15f)); skyDay.color = sc;
                float sa = (h - 5.5f) / 14f; sun.enabled = sa > -.05f && sa < 1.05f && lv.sky != "ghost"; sun.transform.position = new Vector3(vl + 40 + sa * (vw - 80), vb + vh * (.42f + Mathf.Sin(Mathf.Clamp01(sa) * Mathf.PI) * .44f), 0); sun.color = new Color(1, 1, 1, 1 - cloudiness * .8f); sun.transform.localScale = new Vector3(.62f, .62f, 1); cm.sun = sun.transform.position; if (!sun.enabled) cm.rays = 0;
                float ma = ((h + 24 - 19.5f) % 24) / 10f; moon.enabled = ma < 1.05f; moon.transform.position = new Vector3(vl + 50 + ma * (vw - 100), vb + vh * (.52f + Mathf.Sin(Mathf.Clamp01(ma) * Mathf.PI) * .34f), 0); moon.color = new Color(1, 1, 1, 1 - cloudiness * .7f);
                for (int i = 0; i < 6; i++) { cx[i] += dt * (3 + i * 1.3f) * (1 + cloudiness); float x = Mathf.Repeat(cx[i] - cam.x * (.02f + .01f * i), 1000) - 180; clouds[i].transform.position = new Vector3(Mathf.Round(left + x), vb + vh * .6f + (i * 31) % 74, 0); var c = Color.Lerp(Color.white, new Color(1, .7f, .66f), Mathf.Clamp01(dusk)); float n = 1 - day; c = Color.Lerp(c, new Color(.5f, .56f, .78f), n * (1 - Mathf.Clamp01(dusk))); c.a = Mathf.Lerp(.85f, .28f, n); clouds[i].color = c; clouds[i].enabled = i < 3 + cloudiness * 3; }
            }
            if (haze.Count > 0) { float h = gs.clock, day = LightManager.DayAt(h), gold = Mathf.Clamp01(1 - Mathf.Abs(h - 18.4f) / 2.2f) + Mathf.Clamp01(1 - Mathf.Abs(h - 6.2f) / 1.5f); Color hz = Color.Lerp(new Color(.34f, .42f, .78f), lv.sky == "cold" ? new Color(.80f, .88f, .98f) : new Color(.84f, .76f, .86f), day); hz = Color.Lerp(hz, new Color(.86f, .46f, .56f), Mathf.Clamp01(gold) * .85f); if (lv.sky == "ghost") hz = new Color(.38f, .62f, .66f); for (int i = 0; i < haze.Count; i++) { var z = haze[i]; z.transform.position = new Vector3(cam.x, vb + vh * (.44f - i * .05f), 0); z.transform.localScale = new Vector3(16, 1.9f - i * .3f, 1); hz.a = Mathf.Max(.10f, .40f - i * .11f) * (.75f + cloudiness * .25f); z.color = hz; } }
            { float b = cm.center.y - cm.ViewH / 2, span = 1540; for (int i = 0; i < near.Count; i++) { var n = near[i]; float x = Mathf.Repeat(i * 220 + (i * 71) % 90 - cam.x * 1.5f, span) - span / 2, top = 15 + (i * 37) % 13; n.transform.position = new Vector3(Mathf.Round(cam.x + x), b + top - Art.Size(n.sprite).y * 2.4f, 0); n.color = new Color(.11f, .06f, .12f, 1); } }
            int k = 0; foreach (var l in layers)
            {
                float x = left - Mathf.Repeat(left * l.px, l.w), y = Mathf.Max(bottom - 4, bottom + l.baseY - (cam.y - 96) * (1 - l.py) * .55f); bool cave = l.r.Length == 6; if (cave) y = bottom - Mathf.Repeat(bottom * l.px, 360);
                for (int i = 0; i < l.r.Length; i++) { int c = cave ? i % 3 : i, row = cave ? i / 3 : 0; l.r[i].transform.position = new Vector3(Mathf.Round(x + c * l.w), Mathf.Round(y + row * 360), 0); float d = lv.sky == "ghost" ? .9f : 1; l.r[i].color = new Color(d, d, d, 1); if (l.foot != null) { l.foot[i].transform.position = l.r[i].transform.position; l.foot[i].color = new Color(d * .62f, d * .55f, d * .6f, 1); } } k++;
            }
        }
    }
}
