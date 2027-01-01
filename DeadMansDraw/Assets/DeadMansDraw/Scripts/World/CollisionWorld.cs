using System.Collections.Generic;
using UnityEngine;
namespace DeadMansDraw
{
    public class Box { public Rect r; public string mat = "dirt"; public bool cover; public GameObject go; public float hp = -1; public string tag; }
    public class Ledge { public float x0, x1, y; }
    public class Body
    {
        public Vector2 pos, vel; public float halfW = 8, height = 62, dropT; public bool grounded, blocked, fell; public Ledge ledge; public float landSpeed;
        public Rect Box(float h) { return new Rect(pos.x - halfW, pos.y, halfW * 2, h); }
    }
    /// <summary>
    /// Deterministic 2D collision: a terrain height-line (cliffs are steep segments), one-way ledges, and solid boxes.
    /// Written for the game rather than using Physics2D so that movement is identical on every machine and in automated tests.
    /// </summary>
    public class CollisionWorld
    {
        public readonly List<Vector2> terrain = new List<Vector2>(); public readonly List<Box> boxes = new List<Box>(); public readonly List<Ledge> ledges = new List<Ledge>(); public readonly List<Rect> ladders = new List<Rect>(); public float left, right;
        public float GroundY(float x)
        {
            int n = terrain.Count; if (n == 0) return 0; if (x <= terrain[0].x) return terrain[0].y; if (x >= terrain[n - 1].x) return terrain[n - 1].y;
            int lo = 0, hi = n - 1; while (hi - lo > 1) { int m = (lo + hi) >> 1; if (terrain[m].x <= x) lo = m; else hi = m; }
            var a = terrain[lo]; var b = terrain[hi]; return b.x - a.x < .001f ? Mathf.Max(a.y, b.y) : a.y + (b.y - a.y) * (x - a.x) / (b.x - a.x);
        }
        public float Slope(float x) { return (GroundY(x + 4) - GroundY(x - 4)) / 8; }
        /// <summary>Highest surface at or below y (terrain, ledges, box tops).</summary>
        public float FloorBelow(float x, float y)
        {
            float g = GroundY(x); foreach (var l in ledges) if (x >= l.x0 && x <= l.x1 && l.y <= y + 2 && l.y > g) g = l.y; foreach (var b in boxes) if (x >= b.r.xMin && x <= b.r.xMax && b.r.yMax <= y + 2 && b.r.yMax > g) g = b.r.yMax; return g;
        }
        public void Move(Body b, float dt)
        {
            b.blocked = false; b.fell = false; bool was = b.grounded; float dx = b.vel.x * dt;
            if (dx != 0)
            {
                float nx = Mathf.Clamp(b.pos.x + dx, left + b.halfW, right - b.halfW); if (nx != b.pos.x + dx) b.blocked = true;
                float g = GroundY(nx), step = Mathf.Abs(dx) * 1.7f + 3.5f; if (g > b.pos.y + step) { nx = b.pos.x; b.blocked = true; b.vel.x = 0; }
                foreach (var q in boxes)
                {
                    if (q.cover) continue; if (b.pos.y + 4 >= q.r.yMax || b.pos.y + b.height <= q.r.yMin) continue; if (nx + b.halfW <= q.r.xMin || nx - b.halfW >= q.r.xMax) continue;
                    if (b.pos.x + b.halfW > q.r.xMin + 1 && b.pos.x - b.halfW < q.r.xMax - 1) continue; nx = dx > 0 ? q.r.xMin - b.halfW : q.r.xMax + b.halfW; b.blocked = true; b.vel.x = 0;
                }
                b.pos.x = nx;
            }
            float oy = b.pos.y, ny = oy + b.vel.y * dt; b.grounded = false; b.dropT = Mathf.Max(0, b.dropT - dt); float floor = GroundY(b.pos.x); Ledge on = null;
            if (b.vel.y <= 0)
            {
                if (b.dropT <= 0) foreach (var l in ledges) if (b.pos.x >= l.x0 - 4 && b.pos.x <= l.x1 + 4 && oy >= l.y - 1.5f && ny <= l.y + .01f && l.y > floor) { floor = l.y; on = l; }
                foreach (var q in boxes) if (b.pos.x + b.halfW - 3 > q.r.xMin && b.pos.x - b.halfW + 3 < q.r.xMax && oy >= q.r.yMax - 3 && ny <= q.r.yMax + .01f && q.r.yMax > floor && !(q.cover && b.dropT > 0)) { floor = q.r.yMax; on = null; }
                if (ny <= floor || (was && floor >= ny - 7 && b.vel.y <= 1)) { if (!was) { b.fell = true; b.landSpeed = -b.vel.y; } ny = floor; b.grounded = true; b.vel.y = 0; b.ledge = on; }
            }
            else foreach (var q in boxes) if (!q.cover && b.pos.x + b.halfW - 2 > q.r.xMin && b.pos.x - b.halfW + 2 < q.r.xMax && oy + b.height <= q.r.yMin + 1 && ny + b.height > q.r.yMin) { ny = q.r.yMin - b.height; b.vel.y = 0; }
            if (ny < GroundY(b.pos.x)) { ny = GroundY(b.pos.x); if (b.vel.y < 0) b.vel.y = 0; b.grounded = true; }
            b.pos.y = ny;
        }
        static bool RayBox(Vector2 a, Vector2 d, Rect r, out float t)
        {
            t = 0; float t0 = 0, t1 = 1;
            for (int i = 0; i < 2; i++) { float o = i == 0 ? a.x : a.y, v = i == 0 ? d.x : d.y, lo = i == 0 ? r.xMin : r.yMin, hi = i == 0 ? r.xMax : r.yMax; if (Mathf.Abs(v) < 1e-5f) { if (o < lo || o > hi) return false; } else { float q0 = (lo - o) / v, q1 = (hi - o) / v; if (q0 > q1) { float s = q0; q0 = q1; q1 = s; } t0 = Mathf.Max(t0, q0); t1 = Mathf.Min(t1, q1); if (t0 > t1) return false; } }
            t = t0; return true;
        }
        public static bool HitRect(Vector2 a, Vector2 b, Rect r, out float t) { return RayBox(a, b - a, r, out t); }
        /// <summary>First obstruction on a segment. Cover next to "ignoreNear" is skipped so a shooter can fire over it.</summary>
        public bool Ray(Vector2 a, Vector2 b, out float t, out Box box, float ignoreNear = float.NaN)
        {
            t = 2; box = null; var d = b - a; float len = d.magnitude; int n = Mathf.Max(1, (int)(len / 6)); for (int i = 1; i <= n; i++) { float k = i / (float)n; var p = a + d * k; if (p.y < GroundY(p.x)) { t = k; break; } }
            foreach (var q in boxes) { if (q.cover && !float.IsNaN(ignoreNear) && ignoreNear > q.r.xMin - 26 && ignoreNear < q.r.xMax + 26) continue; if (RayBox(a, d, q.r, out float u) && u < t) { t = u; box = q; } }
            return t <= 1;
        }
        public bool Clear(Vector2 a, Vector2 b) { foreach (var q in boxes) if (!q.cover && RayBox(a, b - a, q.r, out _)) return false; var d = b - a; for (int i = 1; i < 12; i++) { var p = a + d * (i / 12f); if (p.y < GroundY(p.x) - 2) return false; } return true; }
        public bool OnLadder(Vector2 p, out Rect r) { foreach (var l in ladders) if (p.x > l.xMin - 3 && p.x < l.xMax + 3 && p.y >= l.yMin - 4 && p.y <= l.yMax) { r = l; return true; } r = default; return false; }
        /// <summary>A cover box between two points that is close to "me".</summary>
        public Box CoverNear(Vector2 me, float threatX, float maxDist)
        {
            Box best = null; float bd = maxDist; foreach (var q in boxes) { if (!q.cover || q.r.height < 20) continue; float side = Mathf.Sign(threatX - me.x); float stand = side > 0 ? q.r.xMin - 12 : q.r.xMax + 12; if ((threatX - stand) * side < 60) continue; float d = Mathf.Abs(stand - me.x); if (Mathf.Abs(q.r.yMin - me.y) > 30) continue; if (d < bd) { bd = d; best = q; } } return best;
        }
    }
}
