using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>
    /// Pixel-perfect pipeline: a 640x360 unit view rendered at two pixels per unit (1280x720). World, light and glow are rendered to low-resolution buffers and combined by DMDComposite on
    /// a full-screen quad; UI is drawn on top. Also owns follow, framing, room bounds, zoom, letterbox and shake.
    /// </summary>
    public class CameraManager : MonoBehaviour
    {
        public const int W = 640, H = 360, LWorld = 0, LUi = 5, LLight = 8, LGlow = 9, LScreen = 10;
        public static CameraManager I;
        Camera world, light_, glow, screen; RenderTexture rtWorld, rtLight, rtGlow; MeshRenderer quad; Transform rig;
        public Vector2 center; public float zoom = 1, targetZoom = 1, letterbox, targetLetterbox, flash; public Color flashColor = Color.white; Vector2 vel, look; float trauma; Rect bounds = new Rect(0, -84, 2000, 800);
        public bool cinematic; Vector2 cineTarget; float cineSpeed = 3; public float saturation = 1, vignette = .35f, heat; float satT = 1;
        public float ViewW { get { return W / zoom; } } public float ViewH { get { return H / zoom; } }

        Camera Cam(string n, int layer, RenderTexture rt, Color clear, float depth)
        {
            var g = new GameObject(n); g.transform.SetParent(rig, false); g.transform.localPosition = new Vector3(0, 0, -100); var c = g.AddComponent<Camera>();
            c.orthographic = true; c.orthographicSize = H / 2f; c.nearClipPlane = .1f; c.farClipPlane = 1000; c.cullingMask = 1 << layer; c.clearFlags = CameraClearFlags.SolidColor; c.backgroundColor = clear; c.targetTexture = rt; c.depth = depth; c.allowHDR = false; c.allowMSAA = false; return c;
        }
        static RenderTexture RT() { var r = new RenderTexture(W * (int)Art.PPU, H * (int)Art.PPU, 16, RenderTextureFormat.ARGB32); r.filterMode = FilterMode.Point; r.Create(); return r; }
        public void Init()
        {
            I = this; rig = transform; rtWorld = RT(); rtLight = RT(); rtGlow = RT();
            world = Cam("World Camera", LWorld, rtWorld, new Color(.05f, .03f, .05f, 1), -10); light_ = Cam("Light Camera", LLight, rtLight, Color.gray, -9); glow = Cam("Glow Camera", LGlow, rtGlow, Color.black, -8);
            var sg = new GameObject("Screen Camera"); sg.transform.position = new Vector3(0, 0, -100); screen = sg.AddComponent<Camera>(); screen.orthographic = true; screen.orthographicSize = H / 2f; screen.nearClipPlane = .1f; screen.farClipPlane = 1000; screen.cullingMask = (1 << LUi) | (1 << LScreen); screen.clearFlags = CameraClearFlags.SolidColor; screen.backgroundColor = Color.black; screen.depth = 10; screen.allowHDR = false; screen.allowMSAA = false;
            sg.AddComponent<AudioListener>();
            var q = new GameObject("Composite"); q.layer = LScreen; var m = new Mesh(); float w = W / 2f, h = H / 2f;
            m.vertices = new[] { new Vector3(-w, -h), new Vector3(-w, h), new Vector3(w, h), new Vector3(w, -h) }; m.uv = new[] { new Vector2(0, 0), new Vector2(0, 1), new Vector2(1, 1), new Vector2(1, 0) }; m.triangles = new[] { 0, 1, 2, 0, 2, 3 };
            q.AddComponent<MeshFilter>().sharedMesh = m; quad = q.AddComponent<MeshRenderer>(); quad.sharedMaterial = Art.CompositeMat; quad.sortingOrder = -1000;
            Art.CompositeMat.mainTexture = rtWorld; Art.CompositeMat.SetTexture("_LightTex", rtLight); Art.CompositeMat.SetTexture("_GlowTex", rtGlow);
        }
        public void SetAmbient(Color c) { light_.backgroundColor = new Color(c.r * .5f, c.g * .5f, c.b * .5f, 1); }
        public void SetBounds(float left, float right, float bottom = -84, float top = 2000) { bounds = Rect.MinMaxRect(left, bottom, right, top); }
        public Rect Bounds { get { return bounds; } }
        public void Snap(Vector2 p) { center = ClampView(p + new Vector2(0, 62)); vel = Vector2.zero; look = Vector2.zero; }
        public void AddShake(float t) { trauma = Mathf.Min(1, trauma + t * SettingsManager.S.shake); }
        public void Flash(Color c, float a) { flashColor = c; flash = SettingsManager.S.reduceFlash ? a * .25f : a; }
        public void Cinematic(Vector2 target, float z, float speed = 3) { cinematic = true; cineTarget = target; targetZoom = z; cineSpeed = speed; targetLetterbox = 1; }
        public void EndCinematic() { cinematic = false; targetZoom = 1; targetLetterbox = 0; satT = 1; }
        public void Desaturate(float s) { satT = s; }
        float talk; // while people speak the view drops, so the box sits over the ground and not over their boots
        Vector2 ClampView(Vector2 c)
        {
            float hw = ViewW / 2, hh = ViewH / 2; if (bounds.width <= hw * 2) c.x = bounds.center.x; else c.x = Mathf.Clamp(c.x, bounds.xMin + hw, bounds.xMax - hw);
            c.y = Mathf.Max(c.y, bounds.yMin + hh - talk); if (bounds.yMax < 1900) c.y = Mathf.Min(c.y, Mathf.Max(bounds.yMin + hh - talk, bounds.yMax - hh - talk)); return c;
        }
        public void Tick(float dt, Vector2 follow, int facing, float speed, Vector2 aimLook, bool grounded)
        {
            zoom = Mathf.MoveTowards(Mathf.Lerp(zoom, targetZoom, 1 - Mathf.Exp(-dt * 4)), targetZoom, dt * .02f); letterbox = Mathf.MoveTowards(letterbox, targetLetterbox, dt * 2.2f); saturation = Mathf.MoveTowards(saturation, satT, dt * 1.5f); flash = Mathf.MoveTowards(flash, 0, dt * 3.5f); trauma = Mathf.Max(0, trauma - dt * 1.9f);
            if (cinematic) center = Vector2.Lerp(center, ClampView(cineTarget), 1 - Mathf.Exp(-dt * cineSpeed));
            else
            {
                look = Vector2.Lerp(look, new Vector2(facing * 44 + speed * .18f, 0) + aimLook, 1 - Mathf.Exp(-dt * 2.2f)); talk = Mathf.MoveTowards(talk, DialogueManager.I != null && DialogueManager.I.Active ? 62 : 0, dt * 150); var t = ClampView(follow + new Vector2(0, 62 - talk) + look);
                center.x = Mathf.SmoothDamp(center.x, t.x, ref vel.x, .16f, 4000, dt); center.y = Mathf.SmoothDamp(center.y, t.y, ref vel.y, grounded ? .22f : .34f, 4000, dt); center = ClampView(center);
            }
            Apply();
        }
        public void Apply()
        {
            float s = trauma * trauma, t = Time.unscaledTime; var sh = new Vector2(Mathf.PerlinNoise(t * 31, 1) - .5f, Mathf.PerlinNoise(2, t * 33) - .5f) * s * 22;
            float q = zoom * Art.PPU; rig.position = new Vector3(Mathf.Round((center.x + sh.x) * q) / q, Mathf.Round((center.y + sh.y) * q) / q, 0); world.orthographicSize = light_.orthographicSize = glow.orthographicSize = ViewH / 2;
            Art.CompositeMat.SetVector("_Grade", new Vector4(vignette, saturation, SettingsManager.S.brightness, heat));
            float sw = Mathf.Max(1, Screen.width), shh = Mathf.Max(1, Screen.height), a = sw / shh, want = W / (float)H; screen.rect = a > want ? new Rect((1 - want / a) / 2, 0, want / a, 1) : new Rect(0, (1 - a / want) / 2, 1, a / want);
        }
        /// <summary>Screen pixels to UI space (top-left origin, 640x360).</summary>
        public Vector2 ScreenToUi(Vector2 p) { var r = screen.rect; return new Vector2((p.x / Mathf.Max(1, Screen.width) - r.x) / r.width * W, (1 - (p.y / Mathf.Max(1, Screen.height) - r.y) / r.height) * H); }
        public Vector2 UiToWorld(Vector2 u) { return new Vector2(center.x + (u.x - W / 2f) / zoom, center.y - (u.y - H / 2f) / zoom); }
        public Vector2 WorldToUi(Vector2 w) { return new Vector2((w.x - center.x) * zoom + W / 2f, H / 2f - (w.y - center.y) * zoom); }
        public bool Visible(float x, float pad) { return Mathf.Abs(x - center.x) < ViewW / 2 + pad; }
    }
}
