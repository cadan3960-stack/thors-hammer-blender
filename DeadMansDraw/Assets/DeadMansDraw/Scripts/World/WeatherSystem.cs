using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Weather states and their gameplay: storms cut visibility for both sides, sand pushes the player, rain hides footsteps.</summary>
    public class WeatherSystem
    {
        struct Drop { public Vector2 p; public float s, k; }
        readonly Drop[] d = new Drop[260]; public float rain, sand, dust, fog, wind, windT = 20, cloud; float gust, thunder = 6; string cur = "clear"; Sprite puff, glow; int tumble; float tumbleT = 3; readonly Vector2[] birds = new Vector2[5]; float birdT = 4; int birdN; float birdDir; Sprite[] crow, tum; Vector2 tp; bool tOn; float tv;
        public WeatherSystem() { for (int i = 0; i < d.Length; i++) d[i] = new Drop { p = new Vector2(Rng.Range(0, 700), Rng.Range(0, 400)), s = Rng.Range(.6f, 1.4f), k = Rng.Value }; }
        /// <summary>Multiplier on how far enemies can see.</summary>
        public float Visibility { get { return Mathf.Clamp(1 - sand * .5f - fog * .45f - rain * .18f, .35f, 1); } }
        public float Push { get { return sand * 46 * Mathf.Sign(wind); } }
        public float Hush { get { return 1 - rain * .5f - sand * .4f; } }
        public void Tick(float dt, GameState gs, LevelData lv)
        {
            gs.weatherLeft -= dt; bool ok = false; if (lv.weather != null) foreach (var w in lv.weather) ok |= w == gs.weather; if (gs.weatherLeft <= 0 || (!ok && !lv.interior)) { gs.weather = lv.weather == null || lv.weather.Length == 0 ? "clear" : Rng.Pick(lv.weather); gs.weatherLeft = gs.weather == "clear" ? Rng.Range(90, 200) : Rng.Range(60, 120); }
            cur = lv.interior || lv.darkness > .5f ? "clear" : gs.weather; float r = dt * .35f; rain = Mathf.MoveTowards(rain, cur == "rain" || cur == "storm" ? 1 : 0, r); sand = Mathf.MoveTowards(sand, cur == "sandstorm" ? 1 : 0, r); dust = Mathf.MoveTowards(dust, cur == "wind" || cur == "sandstorm" ? 1 : .12f, r); fog = Mathf.MoveTowards(fog, cur == "fog" ? 1 : 0, r); cloud = Mathf.MoveTowards(cloud, rain > 0 || fog > 0 ? 1 : sand > 0 ? .8f : .1f, r);
            gust += dt; windT = 22 + Mathf.PerlinNoise(gust * .2f, 3) * 40 + sand * 260 + dust * 60 + rain * 60; wind = Mathf.Lerp(wind, windT, dt); if (cur == "storm") { thunder -= dt; if (thunder <= 0) { thunder = Rng.Range(5, 14); LightManager.I.lightning = 1; AudioManager.I.Play("thunder", .8f); } }
            CameraManager.I.heat = lv.region == "Red Rock Desert" && !lv.interior ? LightManager.I.DayFactor * (1 - cloud) * 1.6f : 0; if (lv.interior) return; var cam = CameraManager.I;
            tumbleT -= dt * (.4f + wind / 60); if (!tOn && tumbleT <= 0 && lv.region != "Blackwater Ridge") { tOn = true; tp = new Vector2(cam.center.x - 380, 0); tv = 0; tumbleT = Rng.Range(8, 20); tp.y = WorldManager.I.col.GroundY(tp.x) + 30; } if (tOn) { tp.x += (40 + wind) * dt; tv -= 420 * dt; tp.y += tv * dt; float g = WorldManager.I.col.GroundY(tp.x) + 9; if (tp.y < g) { tp.y = g; tv = Rng.Range(40, 130); } if (tp.x > cam.center.x + 420 || tp.x > lv.right) tOn = false; }
            birdT -= dt; if (birdN == 0 && birdT <= 0 && LightManager.I.DayFactor > .4f) { birdN = Rng.Range(2, 6); birdDir = Rng.Sign; for (int i = 0; i < birdN; i++) birds[i] = new Vector2(birdDir > 0 ? -40 - i * 22 : 680 + i * 22, Rng.Range(40, 90) + i * 8); birdT = Rng.Range(14, 34); } for (int i = 0; i < birdN; i++) birds[i].x += birdDir * 46 * dt; if (birdN > 0 && (birds[birdN - 1].x > 780 || birds[birdN - 1].x < -140)) birdN = 0;
        }
        public void Draw(QuadBatch world, QuadBatch glowB, Sprite white)
        {
            if (puff == null) { puff = Art.Get("puff_3"); glow = Art.Get("glow"); crow = new[] { Art.Get("crow_0"), Art.Get("crow_1"), Art.Get("crow_2"), Art.Get("crow_3") }; tum = new[] { Art.Get("tumble_0"), Art.Get("tumble_1"), Art.Get("tumble_2"), Art.Get("tumble_3") }; }
            var lv = WorldManager.I.level; var cam = CameraManager.I; float L = cam.center.x - 340, B = cam.center.y - 150, dt = GameManager.I != null && GameManager.I.Paused ? 0 : Time.deltaTime; if (lv.interior) { for (int i = 0; i < 24; i++) { ref var q = ref d[i]; q.p += new Vector2(Mathf.Sin(Time.time * .3f + i) * 4, -3) * dt; if (q.p.y < 0) q.p.y += 380; world.Quad(L + q.p.x, B + q.p.y, L + q.p.x + 1, B + q.p.y + 1, QuadBatch.UV(white).center.x, QuadBatch.UV(white).center.y, QuadBatch.UV(white).center.x, QuadBatch.UV(white).center.y, new Color(1, .86f, .6f, .28f)); } return; }
            if (tOn) world.Sprite(tum[(int)(tp.x / 7) & 3], tp, 0, 1, 1, Color.white); for (int i = 0; i < birdN; i++) world.Sprite(crow[(int)(Time.time * 9 + i * 1.3f) & 3], new Vector2(L + birds[i].x, B + 300 - birds[i].y), 0, birdDir, 1, Color.white);
            int nr = (int)(rain * 190); for (int i = 0; i < nr; i++) { ref var q = ref d[i]; q.p += new Vector2(wind * .9f, -520) * q.s * dt; if (q.p.y < 0) { q.p.y += 390; q.p.x = Rng.Range(-60, 700); } if (q.p.x > 690) q.p.x -= 700; var a = new Vector2(L + q.p.x, B + q.p.y); world.Line(a, a + new Vector2(-wind * .016f, 9) * q.s, 1, white, new Color(.66f, .76f, .92f, .42f)); }
            int ns = (int)((dust * .25f + sand * .75f) * 200); for (int i = 0; i < ns; i++) { ref var q = ref d[259 - i]; q.p += new Vector2(wind * (1.1f + q.k), Mathf.Sin(Time.time * 3 + i) * 12 - 8) * q.s * dt; if (q.p.x > 700) { q.p.x -= 720; q.p.y = Rng.Range(0, 380); } if (q.p.y < 0) q.p.y += 380; var a = new Vector2(L + q.p.x, B + q.p.y); world.Line(a, a + new Vector2(3 + sand * 12 * q.s, 0), 1, white, new Color(.94f, .74f, .5f, .3f + sand * .35f)); }
            if (sand > 0) for (int i = 0; i < 16; i++) { float x = Mathf.Repeat(i * 97 + Time.time * (150 + i * 13), 980) - 160, y = (i * 61) % 330; world.Sprite(glow, new Vector2(L + x, B + y), 0, 3.4f, 1.7f, new Color(.8f, .54f, .34f, .30f * sand)); }
            if (fog > 0) for (int i = 0; i < 14; i++) { float x = Mathf.Repeat(i * 113 + Time.time * (9 + i * 2) - cam.center.x * .3f, 1000) - 180, y = 40 + (i * 37) % 130; world.Sprite(glow, new Vector2(L + x, B + y), 0, 4, 1.3f, new Color(.7f, .76f, .78f, .26f * fog)); }
        }
    }
}
