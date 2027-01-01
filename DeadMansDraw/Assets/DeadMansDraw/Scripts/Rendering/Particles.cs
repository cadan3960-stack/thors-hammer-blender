using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Pooled particles, tracers, casings and floating text anchors. No per-frame allocations.</summary>
    public class Particles : MonoBehaviour
    {
        struct P { public Vector2 p, v; public float life, max, size, grow, grav, rot, spin, drag; public Color32 c; public Sprite[] anim; public Sprite s; public bool glow, ground; }
        struct Tr { public Vector2 a, b; public float life, max, w; public Color32 c; }
        public static Particles I; readonly P[] ps = new P[700]; int n; readonly Tr[] tr = new Tr[64]; int tn; QuadBatch world, glow; Sprite white; Sprite[] puff, boom;
        static Sprite[] Seq(string n, int c) { var a = new Sprite[c]; for (int i = 0; i < c; i++) a[i] = Art.Get(n + i); return a; }
        public void Init() { I = this; world = new QuadBatch("FX", Art.WorldMat, CameraManager.LWorld, 600, transform); glow = new QuadBatch("FX Glow", Art.LightMat, CameraManager.LGlow, 10, transform); white = Art.Get("wwhite"); puff = Seq("puff_", 5); boom = Seq("boom_", 7); }
        public void Clear() { n = 0; tn = 0; }
        void Add(P q) { if (n < ps.Length) ps[n++] = q; else ps[Rng.Range(0, ps.Length)] = q; }
        public void Dot(Vector2 p, Vector2 v, float life, float size, Color c, float grav = 500, bool glows = false, bool ground = true) { Add(new P { p = p, v = v, life = life, max = life, size = size, grav = grav, c = c, s = white, glow = glows, ground = ground, drag = .6f }); }
        public void Puff(Vector2 p, Vector2 v, float life, float scale, Color c, float grow = .4f) { Add(new P { p = p, v = v, life = life, max = life, size = scale, grow = grow, c = c, anim = puff, drag = 2.4f, grav = -14 }); }
        public void SpriteFx(string s, Vector2 p, Vector2 v, float life, float grav, float spin, float size = 1) { Add(new P { p = p, v = v, life = life, max = life, size = size, grav = grav, c = Color.white, s = Art.Get(s), spin = spin, ground = true, drag = .2f }); }
        public void Glow(Vector2 p, float size, float life, Color c, string s = "glow_s") { Add(new P { p = p, life = life, max = life, size = size, c = c, s = Art.Get(s), glow = true }); }
        public void Tracer(Vector2 a, Vector2 b, float w, Color c, float life = .09f) { if (tn < tr.Length) tr[tn++] = new Tr { a = a, b = b, w = w, c = c, life = life, max = life }; }
        public void Muzzle(Vector2 p, float angle, float scale)
        {
            Add(new P { p = p, life = .06f, max = .06f, size = scale, c = Color.white, s = Art.Get("muzzle_" + Rng.Range(0, 3)), rot = angle, glow = true }); Add(new P { p = p, life = .05f, max = .05f, size = scale, c = Color.white, s = Art.Get("muzzle_1"), rot = angle });
            Glow(p, 1.6f * scale, .09f, new Color(1, .7f, .3f, .55f), "glow"); var d = new Vector2(Mathf.Cos(angle * Mathf.Deg2Rad), Mathf.Sin(angle * Mathf.Deg2Rad)); for (int i = 0; i < 4; i++) Puff(p + d * (4 + i * 5), d * Rng.Range(20, 70) + new Vector2(0, 12), Rng.Range(.4f, .9f), Rng.Range(.35f, .6f) * scale, new Color(.9f, .88f, .84f, .5f)); LightFlash(p, 1.5f * scale);
        }
        public void LightFlash(Vector2 p, float s) { LightManager.I.Flash(p, s, new Color(1, .75f, .4f)); }
        public void Casing(Vector2 p, int facing) { SpriteFx("casing", p, new Vector2(-facing * Rng.Range(30, 80), Rng.Range(90, 160)), 1.6f, 600, Rng.Range(400, 900)); }
        public void Impact(Vector2 p, Vector2 dir, string mat)
        {
            int k = mat == "flesh" ? 9 : 8; for (int i = 0; i < k; i++)
            {
                var v = new Vector2(-dir.x * Rng.Range(10, 90) + Rng.Range(-50, 50), Rng.Range(30, 150)); Color c;
                switch (mat) { case "flesh": v = dir * Rng.Range(20, 130) + new Vector2(Rng.Range(-30, 30), Rng.Range(10, 110)); c = Rng.Chance(.5f) ? new Color(.6f, .06f, .08f) : new Color(.36f, .03f, .06f); break; case "wood": c = Rng.Chance(.5f) ? new Color(.72f, .5f, .3f) : new Color(.42f, .26f, .18f); break; case "metal": c = new Color(1, .85f, .4f); break; default: c = Rng.Chance(.5f) ? new Color(.78f, .56f, .36f) : new Color(.5f, .32f, .22f); break; }
                Dot(p, v, Rng.Range(.25f, .6f), Rng.Range(1f, mat == "wood" ? 3f : 2.2f), c, 560, mat == "metal");
            }
            if (mat == "dirt") Puff(p, new Vector2(0, 24), .5f, .6f, new Color(.8f, .62f, .45f, .7f)); if (mat == "metal") Glow(p, .6f, .08f, new Color(1, .9f, .6f, .9f));
        }
        public void Dust(Vector2 p, int count, float power) { for (int i = 0; i < count; i++) Puff(p + new Vector2(Rng.Range(-6, 6), 2), new Vector2(Rng.Range(-power, power), Rng.Range(4, power * .4f)), Rng.Range(.3f, .6f), Rng.Range(.25f, .5f), new Color(.82f, .66f, .5f, .6f)); }
        public void Explosion(Vector2 p)
        {
            Add(new P { p = p, life = .62f, max = .62f, size = 1.15f, c = Color.white, anim = boom }); Add(new P { p = p, life = .24f, max = .24f, size = 1.1f, c = new Color(1, .8f, .6f, .8f), anim = boom, glow = true }); Glow(p, 3.2f, .25f, new Color(1, .6f, .25f, .8f), "glow"); LightFlash(p, 4);
            for (int i = 0; i < 26; i++) { float a = Rng.Range(.2f, 2.9f), s = Rng.Range(80, 330); Dot(p, new Vector2(Mathf.Cos(a) * s, Mathf.Sin(a) * s), Rng.Range(.4f, 1.1f), Rng.Range(1, 3), i % 3 == 0 ? new Color(1, .7f, .3f) : new Color(.3f, .2f, .18f), 520, i % 3 == 0); } for (int i = 0; i < 10; i++) Puff(p + new Vector2(Rng.Range(-24, 24), Rng.Range(0, 30)), new Vector2(Rng.Range(-40, 40), Rng.Range(10, 50)), Rng.Range(.8f, 1.8f), Rng.Range(.8f, 1.5f), new Color(.4f, .34f, .34f, .7f));
        }
        public void Tick(float dt)
        {
            var w = WorldManager.I; world.Begin(); glow.Begin();
            for (int i = 0; i < n; i++)
            {
                ref var q = ref ps[i]; q.life -= dt; if (q.life <= 0) { ps[i] = ps[--n]; i--; continue; }
                q.v.y -= q.grav * dt; q.v *= Mathf.Max(0, 1 - q.drag * dt); q.p += q.v * dt; q.rot += q.spin * dt; q.size += q.grow * dt;
                if (q.ground && q.v.y < 0 && w != null) { float g = w.col.GroundY(q.p.x); if (q.p.y < g && q.p.y > g - 20) { q.p.y = g; q.v = new Vector2(q.v.x * .4f, -q.v.y * .32f); q.spin *= .4f; if (Mathf.Abs(q.v.y) < 14) { q.v = Vector2.zero; q.grav = 0; q.spin = 0; } } }
                float t = 1 - q.life / q.max; var c = q.c; float a = q.s != null && !q.glow ? Mathf.Min(1, q.life * 5) : 1 - t; if (q.anim != null) a = q.glow ? 1 : (q.anim == boom ? 1 : 1 - t * t); c.a = (byte)(c.a * Mathf.Clamp01(a)); var s = q.anim != null ? q.anim[Mathf.Min(q.anim.Length - 1, (int)(t * q.anim.Length))] : q.s; float z = q.s == white ? q.size * .25f : q.size; (q.glow ? glow : world).Sprite(s, q.p, q.rot, z, z, c);
            }
            for (int i = 0; i < tn; i++) { ref var q = ref tr[i]; q.life -= dt; if (q.life <= 0) { tr[i] = tr[--tn]; i--; continue; } var c = q.c; c.a = (byte)(c.a * q.life / q.max); world.Line(q.a, q.b, q.w, white, c); glow.Line(q.a, q.b, q.w, white, c); }
            ExtraDraw?.Invoke(world, glow, white); world.End(); glow.End();
        }
        /// <summary>Systems that draw into the shared FX layer (bullets, weather, telegraphs).</summary>
        public System.Action<QuadBatch, QuadBatch, Sprite> ExtraDraw;
    }
}
