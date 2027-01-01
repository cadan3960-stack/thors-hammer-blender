using System.Collections.Generic;
using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Immediate-mode quads rebuilt into one dynamic mesh per frame. Used for the UI, particles, tracers and weather.</summary>
    public class QuadBatch
    {
        readonly List<Vector3> v = new List<Vector3>(4096); readonly List<Vector2> uv = new List<Vector2>(4096); readonly List<Color32> col = new List<Color32>(4096); readonly List<int> tri = new List<int>(6144);
        readonly Mesh mesh; public readonly GameObject go; int lastQuads = -1;
        public QuadBatch(string name, Material mat, int layer, int order, Transform parent)
        {
            go = new GameObject(name); go.layer = layer; go.transform.SetParent(parent, false);
            mesh = new Mesh(); mesh.MarkDynamic(); mesh.bounds = new Bounds(Vector3.zero, Vector3.one * 1e6f);
            go.AddComponent<MeshFilter>().sharedMesh = mesh; var r = go.AddComponent<MeshRenderer>(); r.sharedMaterial = mat; r.sortingOrder = order;
        }
        public void Begin() { v.Clear(); uv.Clear(); col.Clear(); }
        public void Quad(float x0, float y0, float x1, float y1, float u0, float v0, float u1, float v1, Color32 c)
        {
            v.Add(new Vector3(x0, y0)); v.Add(new Vector3(x0, y1)); v.Add(new Vector3(x1, y1)); v.Add(new Vector3(x1, y0));
            uv.Add(new Vector2(u0, v0)); uv.Add(new Vector2(u0, v1)); uv.Add(new Vector2(u1, v1)); uv.Add(new Vector2(u1, v0)); col.Add(c); col.Add(c); col.Add(c); col.Add(c);
        }
        public void Free(Vector2 a, Vector2 b, Vector2 c, Vector2 d, Rect r, Color32 k)
        {
            v.Add(a); v.Add(b); v.Add(c); v.Add(d); uv.Add(new Vector2(r.xMin, r.yMin)); uv.Add(new Vector2(r.xMin, r.yMax)); uv.Add(new Vector2(r.xMax, r.yMax)); uv.Add(new Vector2(r.xMax, r.yMin)); col.Add(k); col.Add(k); col.Add(k); col.Add(k);
        }
        public static Rect UV(Sprite s) { var r = s.rect; var t = s.texture; return new Rect(r.x / t.width, r.y / t.height, r.width / t.width, r.height / t.height); }
        /// <summary>Sprite in world space (y up), rotated about its pivot.</summary>
        public void Sprite(Sprite s, Vector2 p, float rotDeg, float sx, float sy, Color32 c)
        {
            var r = s.rect; var pv = s.pivot; float k = 1f / s.pixelsPerUnit; sx *= k; sy *= k; float x0 = -pv.x * sx, y0 = -pv.y * sy, x1 = (r.width - pv.x) * sx, y1 = (r.height - pv.y) * sy; var u = UV(s);
            if (rotDeg == 0) { Free(new Vector2(p.x + x0, p.y + y0), new Vector2(p.x + x0, p.y + y1), new Vector2(p.x + x1, p.y + y1), new Vector2(p.x + x1, p.y + y0), u, c); return; }
            float a = rotDeg * Mathf.Deg2Rad, ca = Mathf.Cos(a), sa = Mathf.Sin(a);
            Vector2 R(float x, float y) { return new Vector2(p.x + x * ca - y * sa, p.y + x * sa + y * ca); }
            Free(R(x0, y0), R(x0, y1), R(x1, y1), R(x1, y0), u, c);
        }
        public void Line(Vector2 a, Vector2 b, float w, Sprite white, Color32 c)
        {
            var d = b - a; if (d.sqrMagnitude < .01f) return; var n = new Vector2(-d.y, d.x).normalized * (w * .5f); var u = UV(white); u = new Rect(u.center.x, u.center.y, 0, 0); Free(a - n, a + n, b + n, b - n, u, c);
        }
        public void End()
        {
            int q = v.Count / 4;
            if (q != lastQuads) { tri.Clear(); for (int i = 0; i < q; i++) { int k = i * 4; tri.Add(k); tri.Add(k + 1); tri.Add(k + 2); tri.Add(k); tri.Add(k + 2); tri.Add(k + 3); } }
            if (q != lastQuads) mesh.Clear();
            mesh.SetVertices(v); mesh.SetUVs(0, uv); mesh.SetColors(col); if (q != lastQuads) mesh.SetTriangles(tri, 0, false); mesh.bounds = new Bounds(Vector3.zero, Vector3.one * 1e6f); lastQuads = q;
        }
    }
}
