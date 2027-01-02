using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>
    /// Pixel-perfect pipeline. World, light and glow are drawn at two pixels per unit, a little wider than what is shown, and DMDComposite cuts the visible part out of them, enlarges it with clean pixel edges,
    /// and adds bloom and colour. Zoom and smooth scrolling happen in that cut, so art is never resampled. The UI is 360 units tall and as wide as the screen allows, so a phone is filled from edge to edge.
    /// </summary>
    public class CameraManager : MonoBehaviour
    {
        /// <summary>Width of the screen in UI units: 640 on a 16:9 screen, up to 860 on a long phone.</summary>
        public static int W = 640; public const int H = 360, MaxW = 860, LWorld = 0, LUi = 5, LLight = 8, LGlow = 9, LScreen = 10;
        public static CameraManager I;
        Camera world, light_, glow, screen; RenderTexture rtWorld, rtLight, rtGlow; MeshRenderer quad; Transform rig;
        public Vector2 center; public const float Base = 1.5f, Wide = 1.25f; public float zoom = Base, targetZoom = Base, letterbox, targetLetterbox, flash; public Color flashColor = Color.white; Vector2 vel, look; float trauma; Rect bounds = new Rect(0, -84, 2000, 800);
        public bool cinematic; Vector2 cineTarget; float cineSpeed = 3; public float saturation = 1, vignette = .35f, heat; float satT = 1;
        public float ViewW { get { return W / zoom; } } public float ViewH { get { return H / zoom; } }

        Camera Cam(string n, int layer, RenderTexture rt, Color clear, float depth)
        {
            var g = new GameObject(n); g.transform.SetParent(rig, false); g.transform.localPosition = new Vector3(0, 0, -100); var c = g.AddComponent<Camera>();
            c.orthographic = true; c.orthographicSize = H / 2f; c.nearClipPlane = .1f; c.farClipPlane = 1000; c.cullingMask = 1 << layer; c.clearFlags = CameraClearFlags.SolidColor; c.backgroundColor = clear; c.targetTexture = rt; c.depth = depth; c.allowHDR = false; c.allowMSAA = false; return c;
        }
        /// <summary>World units covered by the buffers: the widest view plus a margin for scrolling between pixels.</summary>
        public static int BufW { get { return Mathf.CeilToInt(W / Wide / 2) * 2 + 4; } } public const int BufH = 292; Mesh mesh;
        static RenderTexture RT(bool mips) { var r = new RenderTexture(BufW * (int)Art.PPU, BufH * (int)Art.PPU, 16, RenderTextureFormat.ARGB32); r.useMipMap = mips; r.autoGenerateMips = mips; r.filterMode = mips ? FilterMode.Trilinear : FilterMode.Bilinear; r.wrapMode = TextureWrapMode.Clamp; r.Create(); return r; }
        void Resize(int w)
        {
            W = w; foreach (var r in new[] { rtWorld, rtLight, rtGlow }) if (r != null) { r.Release(); Destroy(r); } rtWorld = RT(true); rtLight = RT(false); rtGlow = RT(true); world.targetTexture = rtWorld; light_.targetTexture = rtLight; glow.targetTexture = rtGlow;
            float x = W / 2f, y = H / 2f; mesh.vertices = new[] { new Vector3(-x, -y), new Vector3(-x, y), new Vector3(x, y), new Vector3(x, -y) }; mesh.RecalculateBounds(); Art.CompositeMat.mainTexture = rtWorld; Art.CompositeMat.SetTexture("_LightTex", rtLight); Art.CompositeMat.SetTexture("_GlowTex", rtGlow);
        }
        public void Init()
        {
            I = this; rig = transform;
            world = Cam("World Camera", LWorld, null, new Color(.05f, .03f, .05f, 1), -10); light_ = Cam("Light Camera", LLight, null, Color.gray, -9); glow = Cam("Glow Camera", LGlow, null, Color.black, -8);
            var sg = new GameObject("Screen Camera"); sg.transform.position = new Vector3(0, 0, -100); screen = sg.AddComponent<Camera>(); screen.orthographic = true; screen.orthographicSize = H / 2f; screen.nearClipPlane = .1f; screen.farClipPlane = 1000; screen.cullingMask = (1 << LUi) | (1 << LScreen); screen.clearFlags = CameraClearFlags.SolidColor; screen.backgroundColor = Color.black; screen.depth = 10; screen.allowHDR = false; screen.allowMSAA = false;
            sg.AddComponent<AudioListener>();
            var q = new GameObject("Composite"); q.layer = LScreen; var m = mesh = new Mesh(); float w = W / 2f, h = H / 2f;
            m.vertices = new[] { new Vector3(-w, -h), new Vector3(-w, h), new Vector3(w, h), new Vector3(w, -h) }; m.uv = new[] { new Vector2(0, 0), new Vector2(0, 1), new Vector2(1, 1), new Vector2(1, 0) }; m.triangles = new[] { 0, 1, 2, 0, 2, 3 };
            q.AddComponent<MeshFilter>().sharedMesh = m; quad = q.AddComponent<MeshRenderer>(); quad.sharedMaterial = Art.CompositeMat; quad.sortingOrder = -1000; Resize(W);
        }
        public void SetAmbient(Color c) { light_.backgroundColor = new Color(c.r * .5f, c.g * .5f, c.b * .5f, 1); }
        public void SetBounds(float left, float right, float bottom = -84, float top = 2000) { bounds = Rect.MinMaxRect(left, bottom, right, top); }
        public Rect Bounds { get { return bounds; } }
        public void Snap(Vector2 p) { center = ClampView(p + new Vector2(0, Rise)); zoom = targetZoom = Base; vel = Vector2.zero; look = Vector2.zero; }
        public void AddShake(float t) { trauma = Mathf.Min(1, trauma + t * SettingsManager.S.shake); }
        public void Flash(Color c, float a) { flashColor = c; flash = SettingsManager.S.reduceFlash ? a * .25f : a; }
        public void Cinematic(Vector2 target, float z, float speed = 3) { cinematic = true; cineTarget = target; targetZoom = z; cineSpeed = speed; targetLetterbox = 1; }
        public void EndCinematic() { cinematic = false; targetZoom = Base; targetLetterbox = 0; satT = 1; }
        /// <summary>How close the ordinary view sits: near on foot, drawn back on horseback and in big fights.</summary>
        public float frame = Base; const float Rise = 62;
        public void Desaturate(float s) { satT = s; }
        float talk; // while people speak the view drops, so the box sits over the ground and not over their boots
        /// <summary>On a phone the picture sits higher, so the buttons cover the ground and not the man.</summary>
        static float Thumb { get { return Difficulty.Touch && !(GameManager.I != null && GameManager.I.duel.Active) ? 32 : 0; } }
        Vector2 ClampView(Vector2 c)
        {
            float talk = this.talk + Thumb;
            float hw = ViewW / 2, hh = ViewH / 2; if (bounds.width <= hw * 2) c.x = bounds.center.x; else c.x = Mathf.Clamp(c.x, bounds.xMin + hw, bounds.xMax - hw);
            c.y = Mathf.Max(c.y, bounds.yMin + hh - talk); if (bounds.yMax < 1900) c.y = Mathf.Min(c.y, Mathf.Max(bounds.yMin + hh - talk, bounds.yMax - hh - talk)); return c;
        }
        public void Tick(float dt, Vector2 follow, int facing, float speed, Vector2 aimLook, bool grounded)
        {
            if (!cinematic) targetZoom = frame; zoom = Mathf.Max(Wide, Mathf.MoveTowards(Mathf.Lerp(zoom, targetZoom, 1 - Mathf.Exp(-dt * (cinematic ? 4 : 1.8f))), targetZoom, dt * .02f)); letterbox = Mathf.MoveTowards(letterbox, targetLetterbox, dt * 2.2f); saturation = Mathf.MoveTowards(saturation, satT, dt * 1.5f); flash = Mathf.MoveTowards(flash, 0, dt * 3.5f); trauma = Mathf.Max(0, trauma - dt * 1.9f);
            if (cinematic) center = Vector2.Lerp(center, ClampView(cineTarget), 1 - Mathf.Exp(-dt * cineSpeed));
            else
            {
                look = Vector2.Lerp(look, new Vector2(facing * 50 + speed * .2f, 0) + aimLook, 1 - Mathf.Exp(-dt * 2.2f)); talk = Mathf.MoveTowards(talk, DialogueManager.I != null && DialogueManager.I.Active ? 34 : 0, dt * 150); var t = ClampView(follow + new Vector2(0, Rise - talk) + look);
                center.x = Mathf.SmoothDamp(center.x, t.x, ref vel.x, .16f, 4000, dt); center.y = Mathf.SmoothDamp(center.y, t.y, ref vel.y, grounded ? .22f : .34f, 4000, dt); center = ClampView(center);
            }
            Apply();
        }
        public void Apply()
        {
            float s = trauma * trauma, t = Time.unscaledTime; var sh = new Vector2(Mathf.PerlinNoise(t * 31, 1) - .5f, Mathf.PerlinNoise(2, t * 33) - .5f) * s * 22;
            float sw = Mathf.Max(1, Screen.width), shh = Mathf.Max(1, Screen.height), a = sw / shh; int want = Mathf.Clamp(Mathf.RoundToInt(H * a / 2) * 2, 640, MaxW); if (want != W) Resize(want); float u = W / (float)H; screen.rect = a > u ? new Rect((1 - u / a) / 2, 0, u / a, 1) : new Rect(0, (1 - a / u) / 2, 1, a / u);
            // the cameras sit on whole pixels; the part of a pixel that is left over moves the cut instead
            var c = center + sh; rig.position = new Vector3(Mathf.Round(c.x * Art.PPU) / Art.PPU, Mathf.Round(c.y * Art.PPU) / Art.PPU, 0); world.orthographicSize = light_.orthographicSize = glow.orthographicSize = BufH / 2f; float vw = ViewW / BufW, vh = ViewH / BufH; var m = Art.CompositeMat;
            m.SetVector("_View", new Vector4(vw, vh, .5f - vw / 2 + (c.x - rig.position.x) / BufW, .5f - vh / 2 + (c.y - rig.position.y) / BufH)); m.SetVector("_Buf", new Vector4(BufW * Art.PPU, BufH * Art.PPU, Mathf.Max(1, shh * screen.rect.height / (ViewH * Art.PPU)), bloom));
            m.SetVector("_Grade", new Vector4(vignette, saturation, SettingsManager.S.brightness, heat)); m.SetVector("_Low", low); var sp = (sun - c) * zoom; m.SetVector("_Fx", new Vector4(sp.x / W + .5f, sp.y / H + .5f, rays, GameManager.I != null ? GameManager.I.sight.glow : 0)); m.SetVector("_High", high);
        }
        /// <summary>Mood of the picture: colour pushed into the dark parts (a = how much), colour of the lit parts, and strength of the glow around bright things. LightManager sets these through the day.</summary>
        public float bloom = .5f, rays; public Vector2 sun; public Vector4 low = new Vector4(.1f, .03f, .16f, .3f), high = new Vector4(1.06f, .98f, .88f, 1);
        /// <summary>Screen pixels to UI space: y down from the top, x with 320 in the middle of the screen whatever its width.</summary>
        public Vector2 ScreenToUi(Vector2 p) { var r = screen.rect; return new Vector2(((p.x / Mathf.Max(1, Screen.width) - r.x) / r.width - .5f) * W + 320, (1 - (p.y / Mathf.Max(1, Screen.height) - r.y) / r.height) * H); }
        public Vector2 UiToWorld(Vector2 u) { return new Vector2(center.x + (u.x - 320) / zoom, center.y - (u.y - H / 2f) / zoom); }
        public Vector2 WorldToUi(Vector2 w) { return new Vector2((w.x - center.x) * zoom + 320, H / 2f - (w.y - center.y) * zoom); }
        public bool Visible(float x, float pad) { return Mathf.Abs(x - center.x) < ViewW / 2 + pad; }
    }
}
