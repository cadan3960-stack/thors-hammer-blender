using System; using System.Collections.Generic; using UnityEngine; using DeadMansDraw;
/// <summary>Works out where Rook can really get to, by running the game's own collision code for every walk, jump, drop and climb.</summary>
class Nav
{
    public enum K { Walk, Jump, JumpUp, Hop, Drop, Up, Down } public struct Edge { public int from; public K k; public int dir; } public readonly Dictionary<int, Edge> came = new(); public readonly Dictionary<int, Vector2> at = new(); readonly CollisionWorld w; public int start;
    static int Key(Vector2 p) => (Mathf.RoundToInt(p.x / 8) + 200) * 4096 + Mathf.RoundToInt(p.y / 4) + 1024; const float Dt = 1 / 60f;
    public Nav(CollisionWorld c, Vector2 from, Func<Vector2, bool> until = null) { w = c; var b = new Body { pos = from, halfW = 7, grounded = true }; Settle(b); start = Key(b.pos); var q = new Queue<int>(); Add(b.pos, -1, K.Walk, 0, q); while (q.Count > 0) { int n = q.Dequeue(); var p = at[n]; if (until != null && until(p)) return; Expand(n, p, q); } }
    void Settle(Body b) { for (int i = 0; i < 240 && !(b.grounded && i > 1); i++) Step(b, 0); }
    void Step(Body b, float vx) { b.vel.x = vx; b.vel.y -= (b.vel.y > 0 ? 840 : 1050) * Dt; w.Move(b, Dt); }
    void Add(Vector2 p, int from, K k, int dir, Queue<int> q) { if (p.y < -150) return; int key = Key(p); if (at.ContainsKey(key)) return; at[key] = p; came[key] = new Edge { from = from, k = k, dir = dir }; q.Enqueue(key); }
    void Expand(int n, Vector2 p, Queue<int> q)
    {
        foreach (int d in new[] { 1, -1 })
        {
            var b = new Body { pos = p, halfW = 7, grounded = true }; for (int i = 0; i < 5; i++) Step(b, d * 140); if (!b.grounded) Fly(b, d, 0); if (b.grounded && Mathf.Abs(b.pos.x - p.x) > 1) Add(b.pos, n, K.Walk, d, q);
            b = new Body { pos = p, halfW = 7, grounded = true }; b.vel.y = 334; Fly(b, d, 0); Add(b.pos, n, K.Jump, d, q); b = new Body { pos = p, halfW = 7, grounded = true }; b.vel.y = 334; Fly(b, d, 16); Add(b.pos, n, K.JumpUp, d, q);
        }
        if (w.OnLadder(p + new Vector2(0, 4), out var l) && p.y < l.yMax - 2) { var b = new Body { pos = new Vector2(l.center.x, l.yMax + 1), halfW = 7 }; Settle(b); Add(b.pos, n, K.Up, 0, q); }
        if (w.OnLadder(p + new Vector2(0, -4), out l) && p.y > l.yMin + 4) { var b = new Body { pos = new Vector2(l.center.x, l.yMin), halfW = 7 }; Settle(b); Add(b.pos, n, K.Down, 0, q); }
        { var b = new Body { pos = p - new Vector2(0, 2), halfW = 7, dropT = .22f }; bool can = false; foreach (var e in w.ledges) if (Mathf.Abs(e.y - p.y) < 2 && p.x > e.x0 - 4 && p.x < e.x1 + 4) can = true; if (can) { Settle(b); Add(b.pos, n, K.Drop, 0, q); } }
    }
    void Fly(Body b, int d, int wait) { b.grounded = false; float vx = wait == 0 ? d * 140 : 0; for (int i = 0; i < 300; i++) { if (i >= wait) vx = Mathf.MoveTowards(vx, d * 140, 680 * Dt); Step(b, vx); if (b.blocked) vx = 0; if (b.grounded && i > 2) return; if (b.pos.y < -230) return; } }
    public bool Near(Vector2 t, float dx, float dy, out int key) { key = -1; float best = 1e9f; foreach (var e in at) { float x = Mathf.Abs(e.Value.x - t.x), y = Mathf.Abs(e.Value.y - t.y); if (x <= dx && y <= dy && x + y < best) { best = x + y; key = e.Key; } } return key >= 0; }
    public List<(K k, int dir, Vector2 from, Vector2 to)> Path(int key) { var l = new List<(K, int, Vector2, Vector2)>(); while (came[key].from >= 0) { var e = came[key]; l.Add((e.k, e.dir, at[e.from], at[key])); key = e.from; } l.Reverse(); return l; }
}
