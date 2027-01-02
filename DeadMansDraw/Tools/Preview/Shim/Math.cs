using System;
namespace UnityEngine
{
    public struct Vector2
    {
        public float x, y; public Vector2(float a, float b) { x = a; y = b; } public static Vector2 zero => default; public static Vector2 one => new Vector2(1, 1); public static Vector2 up => new Vector2(0, 1); public static Vector2 down => new Vector2(0, -1); public static Vector2 left => new Vector2(-1, 0); public static Vector2 right => new Vector2(1, 0);
        public float sqrMagnitude => x * x + y * y; public float magnitude => MathF.Sqrt(sqrMagnitude); public Vector2 normalized { get { float m = magnitude; return m > 1e-5f ? this / m : zero; } }
        public static Vector2 operator +(Vector2 a, Vector2 b) => new Vector2(a.x + b.x, a.y + b.y); public static Vector2 operator -(Vector2 a, Vector2 b) => new Vector2(a.x - b.x, a.y - b.y); public static Vector2 operator -(Vector2 a) => new Vector2(-a.x, -a.y); public static Vector2 operator *(Vector2 a, float k) => new Vector2(a.x * k, a.y * k); public static Vector2 operator *(float k, Vector2 a) => a * k; public static Vector2 operator /(Vector2 a, float k) => new Vector2(a.x / k, a.y / k);
        public static bool operator ==(Vector2 a, Vector2 b) => (a - b).sqrMagnitude < 9.99999944E-11f; public static bool operator !=(Vector2 a, Vector2 b) => !(a == b); public override bool Equals(object o) => o is Vector2 v && v.x == x && v.y == y; public override int GetHashCode() => x.GetHashCode() ^ y.GetHashCode() << 2;
        public static implicit operator Vector3(Vector2 v) => new Vector3(v.x, v.y, 0); public static implicit operator Vector2(Vector3 v) => new Vector2(v.x, v.y); public static float Distance(Vector2 a, Vector2 b) => (a - b).magnitude; public static float Dot(Vector2 a, Vector2 b) => a.x * b.x + a.y * b.y; public static Vector2 Lerp(Vector2 a, Vector2 b, float t) => a + (b - a) * Mathf.Clamp01(t); public static Vector2 ClampMagnitude(Vector2 v, float m) => v.sqrMagnitude > m * m ? v.normalized * m : v; public override string ToString() => $"({x:0.0}, {y:0.0})";
    }
    public struct Vector3
    {
        public float x, y, z; public Vector3(float a, float b, float c = 0) { x = a; y = b; z = c; } public static Vector3 zero => default; public static Vector3 one => new Vector3(1, 1, 1);
        public static Vector3 operator +(Vector3 a, Vector3 b) => new Vector3(a.x + b.x, a.y + b.y, a.z + b.z); public static Vector3 operator -(Vector3 a, Vector3 b) => new Vector3(a.x - b.x, a.y - b.y, a.z - b.z); public static Vector3 operator *(Vector3 a, float k) => new Vector3(a.x * k, a.y * k, a.z * k);
    }
    public struct Vector4 { public static Vector4 Lerp(Vector4 a, Vector4 b, float t) { t = Mathf.Clamp01(t); return new Vector4(a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t, a.z + (b.z - a.z) * t, a.w + (b.w - a.w) * t); } public float x, y, z, w; public Vector4(float a, float b, float c, float d) { x = a; y = b; z = c; w = d; } }
    public struct Color
    {
        public float r, g, b, a; public Color(float r, float g, float b, float a = 1) { this.r = r; this.g = g; this.b = b; this.a = a; } public static Color white => new Color(1, 1, 1); public static Color black => new Color(0, 0, 0); public static Color gray => new Color(.5f, .5f, .5f);
        public static Color Lerp(Color x, Color y, float t) { t = Mathf.Clamp01(t); return new Color(x.r + (y.r - x.r) * t, x.g + (y.g - x.g) * t, x.b + (y.b - x.b) * t, x.a + (y.a - x.a) * t); }
    }
    public struct Color32
    {
        public byte r, g, b, a; public Color32(byte r, byte g, byte b, byte a) { this.r = r; this.g = g; this.b = b; this.a = a; } static byte B(float v) => (byte)MathF.Round(Mathf.Clamp01(v) * 255);
        public static implicit operator Color32(Color c) => new Color32(B(c.r), B(c.g), B(c.b), B(c.a)); public static implicit operator Color(Color32 c) => new Color(c.r / 255f, c.g / 255f, c.b / 255f, c.a / 255f);
    }
    public struct Rect
    {
        public float x, y, width, height; public Rect(float x, float y, float w, float h) { this.x = x; this.y = y; width = w; height = h; } public Rect(Vector2 p, Vector2 s) : this(p.x, p.y, s.x, s.y) { } public static Rect MinMaxRect(float a, float b, float c, float d) => new Rect(a, b, c - a, d - b);
        public float xMin => x; public float yMin => y; public float xMax => x + width; public float yMax => y + height; public Vector2 center => new Vector2(x + width / 2, y + height / 2); public Vector2 position { get => new Vector2(x, y); set { x = value.x; y = value.y; } } public Vector2 size => new Vector2(width, height); public bool Contains(Vector2 p) => p.x >= x && p.x < xMax && p.y >= y && p.y < yMax;
    }
    public struct Bounds { public Vector3 center, size; public Bounds(Vector3 c, Vector3 s) { center = c; size = s; } }
    /// <summary>Only rotation about z is supported; that is all the game uses.</summary>
    public struct Quaternion { public float z; public static Quaternion identity => default; public static Quaternion Euler(float a, float b, float c) { if (a != 0 || b != 0) throw new NotSupportedException("x/y rotation"); return new Quaternion { z = c }; } }
    public static class Mathf
    {
        public const float PI = MathF.PI, Deg2Rad = PI / 180, Rad2Deg = 180 / PI; public static float Max(float a, float b) => a > b ? a : b; public static int Max(int a, int b) => a > b ? a : b; public static float Min(float a, float b) => a < b ? a : b; public static int Min(int a, int b) => a < b ? a : b; public static float Abs(float a) => MathF.Abs(a); public static int Abs(int a) => Math.Abs(a); public static float Clamp(float v, float a, float b) => v < a ? a : v > b ? b : v; public static int Clamp(int v, int a, int b) => v < a ? a : v > b ? b : v; public static float Clamp01(float v) => Clamp(v, 0, 1);
        public static float Sin(float a) => MathF.Sin(a); public static float Cos(float a) => MathF.Cos(a); public static float Tan(float a) => MathF.Tan(a); public static float Atan2(float a, float b) => MathF.Atan2(a, b); public static float Exp(float a) => MathF.Exp(a); public static float Pow(float a, float b) => MathF.Pow(a, b); public static float Sqrt(float a) => MathF.Sqrt(a); public static float Sign(float a) => a >= 0 ? 1 : -1; public static float Round(float a) => MathF.Round(a); public static int RoundToInt(float a) => (int)MathF.Round(a); public static int CeilToInt(float a) => (int)MathF.Ceiling(a); public static int FloorToInt(float a) => (int)MathF.Floor(a); public static float Lerp(float a, float b, float t) => a + (b - a) * Clamp01(t);
        public static float MoveTowards(float a, float b, float d) => MathF.Abs(b - a) <= d ? b : a + Sign(b - a) * d; public static float Repeat(float t, float l) => Clamp(t - MathF.Floor(t / l) * l, 0, l); public static float PingPong(float t, float l) { t = Repeat(t, l * 2); return l - MathF.Abs(t - l); } public static float DeltaAngle(float a, float b) { float d = Repeat(b - a, 360); return d > 180 ? d - 360 : d; } public static float MoveTowardsAngle(float a, float b, float d) { float q = DeltaAngle(a, b); return -d < q && q < d ? b : MoveTowards(a, a + q, d); }
        public static float SmoothDamp(float cur, float target, ref float vel, float smooth, float max, float dt) { if (dt <= 0) return cur; smooth = Max(.0001f, smooth); float o = 2 / smooth, x = o * dt, e = 1 / (1 + x + .48f * x * x + .235f * x * x * x), ch = cur - target, ot = target, mc = max * smooth; ch = Clamp(ch, -mc, mc); target = cur - ch; float tmp = (vel + o * ch) * dt; vel = (vel - o * tmp) * e; float r = target + (ch + tmp) * e; if (ot - cur > 0 == r > ot) { r = ot; vel = (r - ot) / dt; } return r; }
        static readonly int[] perm = MakePerm(); static int[] MakePerm() { var r = new System.Random(5); var p = new int[512]; var q = new int[256]; for (int i = 0; i < 256; i++) q[i] = i; for (int i = 255; i > 0; i--) { int j = r.Next(i + 1); (q[i], q[j]) = (q[j], q[i]); } for (int i = 0; i < 512; i++) p[i] = q[i & 255]; return p; }
        static float G(int h, float x, float y) => (h & 1) == 0 ? ((h & 2) == 0 ? x + y : x - y) : ((h & 2) == 0 ? -x + y : -x - y);
        public static float PerlinNoise(float x, float y) { int xi = (int)MathF.Floor(x) & 255, yi = (int)MathF.Floor(y) & 255; x -= MathF.Floor(x); y -= MathF.Floor(y); float u = x * x * x * (x * (x * 6 - 15) + 10), v = y * y * y * (y * (y * 6 - 15) + 10); int a = perm[xi] + yi, b = perm[xi + 1] + yi; return .5f + .5f * (Lerp(Lerp(G(perm[a], x, y), G(perm[b], x - 1, y), u), Lerp(G(perm[a + 1], x, y - 1), G(perm[b + 1], x - 1, y - 1), u), v)); }
    }
}
