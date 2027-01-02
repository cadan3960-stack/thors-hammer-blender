using System; using System.Collections.Generic; using System.IO; using System.Linq; using System.Reflection; using System.Runtime.InteropServices; using System.Runtime.InteropServices.JavaScript; using UnityEngine; using DeadMansDraw;
/// <summary>Browser host: data is embedded in the assembly, pictures and sounds are fetched by page script, drawing goes to WebGL as one vertex stream and a list of draws per frame.</summary>
public partial class WebHost : IHost
{
    readonly Dictionary<string, string> sizes = new(); readonly string[] names; readonly Assembly asm = typeof(WebHost).Assembly;
    public WebHost() { names = asm.GetManifestResourceNames().Select(n => n.Replace('\\', '/')).ToArray(); foreach (var l in System.Text.Encoding.UTF8.GetString(Read("sizes.txt")).Split('\n')) { int i = l.IndexOf('|'); if (i > 0) sizes[l.Substring(0, i)] = l.Substring(i + 1); } Directory.CreateDirectory(DataPath); }
    public string DataPath => "/dmd"; public byte[] Read(string p) { using var s = asm.GetManifestResourceStream(p) ?? asm.GetManifestResourceStream(p.Replace('/', '\\')); if (s == null) return null; var b = new byte[s.Length]; s.ReadExactly(b); return b; }
    public IEnumerable<string> List(string d) => names.Where(n => n.StartsWith(d + "/") && n.EndsWith(".asset")); public void Log(string l, string m) { Js.Log(l, m); }
    public bool TextureSize(string p, out int w, out int h) { w = h = 0; if (!sizes.TryGetValue(p, out var v)) return false; var a = v.Split(','); w = int.Parse(a[0]); h = int.Parse(a[1]); return true; }
    public float ClipLength(string p) => sizes.TryGetValue(p, out var v) ? float.Parse(v) : 0; public void PlaySource(AudioSource s) => Js.Play(s.hid, s.clip.path, s.volume, s.pitch, s.panStereo, s.loop); public void StopSource(AudioSource s) => Js.Stop(s.hid); public void UpdateSource(AudioSource s) => Js.Volume(s.hid, s.volume); public void Quit() { }
}
static partial class Js
{
    [JSImport("log", "dmd")] internal static partial void Log(string level, string msg); [JSImport("play", "dmd")] internal static partial void Play(int id, string path, float vol, float pitch, float pan, bool loop); [JSImport("stop", "dmd")] internal static partial void Stop(int id); [JSImport("volume", "dmd")] internal static partial void Volume(int id, float v); [JSImport("store", "dmd")] internal static partial void Store(string name, string text);
    [JSImport("free", "dmd")] internal static partial void Free(int id); [JSImport("texture", "dmd")] internal static partial void Texture(int id, string path, int w, int h, bool repeat); [JSImport("draw", "dmd")] internal static partial void Draw([JSMarshalAs<JSType.MemoryView>] Span<byte> verts, [JSMarshalAs<JSType.MemoryView>] Span<int> cmds, [JSMarshalAs<JSType.MemoryView>] Span<double> grade);
}
static partial class Program
{
    static readonly Dictionary<string, DateTime> stamp = new(); static int frame;
    static void Main() { }
    [JSExport] internal static void Restore(string name, string text) { Directory.CreateDirectory(Path.GetDirectoryName("/dmd/" + name)); File.WriteAllText("/dmd/" + name, text); }
    [JSExport] internal static void Boot() { Host.I = new WebHost(); RenderTexture.Released = t => Js.Free(t.hid); Bootstrap.Boot(); /* Ctrl+W would close the browser tab */ if (GameInput.Key(DeadMansDraw.Act.Run) == KeyCode.LeftControl) GameInput.Rebind(DeadMansDraw.Act.Run, KeyCode.C); Sync(); }
    [JSExport] internal static void Key(int code, bool down) => Input.Set((KeyCode)code, down);
    [JSExport] internal static void Act(int act, bool down) => GameInput.Inject((Act)act, down);
    [JSExport] internal static void Touch(bool on) => GameInput.UsingTouch = on;
    [JSExport] internal static void Mouse(float x, float y) => Input.mousePositionRaw = new Vector2(x, y);
    /// <summary>The page tells the game how large its canvas is; the game answers with the width of the screen in its own units.</summary>
    [JSExport] internal static void Size(int w, int h) { Screen.width = w; Screen.height = h; }
    /// <summary>What the use button would do here, for the touch overlay.</summary>
    [JSExport] internal static string Near() { var g = GameManager.I; if (!g.PlayerHasControl || g.mode != GameMode.Playing) return ""; if (g.world.player.mounted) return "Dismount"; var n = g.world.Nearest(); return n == null || g.world.InCombat && n.priority < 3 ? "" : n.Label; }
    [JSExport] internal static void Wheel(float d) => Input.mouseScrollDelta = new Vector2(0, d);
    [JSExport] internal static void Axis(string n, float v) => Input.axes[n] = v;
    [JSExport] internal static void Blur() { Input.ReleaseAll(); GameInput.ClearInjected(); }
    [JSExport] internal static void Typed(string s) => Input.inputString += s;
    [JSExport] internal static void Tick(float dt) { Host.Frame(dt); WebRenderer.Render(); if (++frame % 90 == 0) Sync(); }
    /// <summary>Runs time forward without drawing, for automated looks.</summary>
    [JSExport] internal static void Skip(float dt) => Host.Frame(dt);
    /// <summary>1 when a menu, conversation or title is up, so the page can hide the touch stick.</summary>
    [JSExport] internal static bool Eye() { var g = GameManager.I; return g.mode == GameMode.Playing && (g.sight.Ready || g.sight.Active); }
    [JSExport] internal static int State() { var g = GameManager.I; return g.mode != GameMode.Playing || UIManager.I.AnyOpen ? 1 : DialogueManager.I.Active || g.bosses.Blocking ? 2 : g.duel.Active ? 3 : g.world.player.mounted ? 4 : 0; }
    [JSExport] internal static void Run(string cmd) { if (cmd == "new") GameManager.I.NewGame(1); else if (cmd == "god") GameManager.I.GodMode = !GameManager.I.GodMode; else if (cmd.StartsWith("clock ")) GameManager.I.state.clock = float.Parse(cmd.Substring(6)); else if (cmd.StartsWith("lv ")) { var a = cmd.Split(' '); var g = GameManager.I; UIManager.I.CloseAll(); g.state.flags.Add("e:tour"); g.world.Load(a[1], "start"); if (a.Length > 2) Run("at " + a[2]); }
        else if (cmd.StartsWith("see ")) { var a = cmd.Split(' '); UIManager.I.CloseAll(); var t = typeof(GameScreen).Assembly.GetType("DeadMansDraw." + a[1]); UIManager.I.Open((GameScreen)Activator.CreateInstance(t, a.Skip(2).Select(x => int.TryParse(x, out int i) ? i : (object)x).ToArray())); } else if (cmd == "close") UIManager.I.CloseAll(); else if (cmd.StartsWith("say ")) DialogueManager.I.Begin(cmd.Substring(4), null); else if (cmd.StartsWith("at ")) { var p = GameManager.I.world.player; float x = float.Parse(cmd.Substring(3)); p.Place(new Vector2(x, WorldManager.I.col.GroundY(x)), 1); CameraManager.I.Snap(p.body.pos); } else ScriptRunner.Run(cmd.Replace(";", "\n")); }
    static void Sync() { foreach (var f in Directory.GetFiles("/dmd", "*", SearchOption.AllDirectories)) { if (f.EndsWith(".tmp")) continue; var t = File.GetLastWriteTimeUtc(f); if (stamp.TryGetValue(f, out var o) && o == t) continue; stamp[f] = t; Js.Store(f.Substring(5), File.ReadAllText(f)); } }
}
static class WebRenderer
{
    [StructLayout(LayoutKind.Sequential)] struct V { public float x, y, u, v; public uint c; } static V[] vb = new V[65536]; static int n; static readonly List<int> cmd = new(); static readonly HashSet<int> known = new(); static readonly double[] grade = new double[25]; static void Vec(Material m, string n, int i) { var v = m.vec.TryGetValue(n, out var q) ? q : default; grade[i] = v.x; grade[i + 1] = v.y; grade[i + 2] = v.z; grade[i + 3] = v.w; } static readonly List<Renderer> list = new();
    static int ShaderId(Material m) => m.shader.name switch { "DMDAdd" => 1, "DMDFlash" => 2, "DMDComposite" => 3, _ => 0 };
    static int Tex(Texture t) { if (t is null) return 0; if (known.Add(t.hid)) { var t2 = t as Texture2D; Js.Texture(t.hid, t2?.path, t.width, t.height, t.wrapMode == TextureWrapMode.Repeat); } return t.hid; }
    static uint Pack(Color c) { static uint B(float f) => (uint)(Math.Clamp(f, 0, 1) * 255 + .5f); return B(c.r) | B(c.g) << 8 | B(c.b) << 16 | B(c.a) << 24; }
    static void Room(int k) { if (n + k > vb.Length) Array.Resize(ref vb, Math.Max(vb.Length * 2, n + k)); }
    public static void Render()
    {
        n = 0; cmd.Clear(); foreach (var cam in Host.cameras.Where(c => c.enabled).OrderBy(c => c.depth))
        {
            list.Clear(); foreach (var r in Host.renderers) if (r.enabled && (cam.cullingMask & (1 << r.gameObject.layer)) != 0 && r.gameObject.activeInHierarchy) list.Add(r); list.Sort((a, b) => a.sortingOrder != b.sortingOrder ? a.sortingOrder.CompareTo(b.sortingOrder) : a.Id.CompareTo(b.Id));
            var bg = Pack(cam.backgroundColor); cmd.Add(0); cmd.Add(cam.targetTexture is null ? 0 : Tex(cam.targetTexture)); cmd.Add((int)bg); cmd.Add(0); var cp = cam.transform.position; float hh = cam.orthographicSize, hw = hh * (cam.targetTexture is null ? CameraManager.W / (float)CameraManager.H : cam.targetTexture.width / (float)cam.targetTexture.height); int ls = -1, lt = -1, first = n;
            void Flush() { if (n > first) { cmd.Add(1); cmd.Add(ls); cmd.Add(lt); cmd.Add(n - first); } first = n; }
            foreach (var r in list)
            {
                if (r is SpriteRenderer s)
                {
                    if (s.sprite is null || s.color.a <= .002f) continue; var sp = s.sprite; var t = sp.texture; var m = s.transform.Matrix; float x0 = -sp.pivot.x / sp.pixelsPerUnit, y0 = -sp.pivot.y / sp.pixelsPerUnit, x1 = x0 + sp.rect.width / sp.pixelsPerUnit, y1 = y0 + sp.rect.height / sp.pixelsPerUnit; if (s.flipX) { x0 = -x0; x1 = -x1; } if (s.flipY) { y0 = -y0; y1 = -y1; }
                    var a = m.P(x0, y0); var b = m.P(x0, y1); var c = m.P(x1, y1); var d = m.P(x1, y0); float mnx = Math.Min(Math.Min(a.x, b.x), Math.Min(c.x, d.x)), mxx = Math.Max(Math.Max(a.x, b.x), Math.Max(c.x, d.x)), mny = Math.Min(Math.Min(a.y, b.y), Math.Min(c.y, d.y)), mxy = Math.Max(Math.Max(a.y, b.y), Math.Max(c.y, d.y)); if (mxx < cp.x - hw || mnx > cp.x + hw || mxy < cp.y - hh || mny > cp.y + hh) continue;
                    int sh = ShaderId(s.sharedMaterial), tx = Tex(t); if (sh != ls || tx != lt) { Flush(); ls = sh; lt = tx; } float u0 = sp.rect.x / t.width, v0 = sp.rect.y / t.height, u1 = sp.rect.xMax / t.width, v1 = sp.rect.yMax / t.height; uint col = Pack(s.color); Room(6);
                    void P(Vector2 p, float u, float v) { ref var q = ref vb[n++]; q.x = (p.x - cp.x) / hw; q.y = (p.y - cp.y) / hh; q.u = u; q.v = v; q.c = col; } P(a, u0, v0); P(b, u0, v1); P(c, u1, v1); P(a, u0, v0); P(c, u1, v1); P(d, u1, v0);
                }
                else if (r is MeshRenderer)
                {
                    var me = r.GetComponent<MeshFilter>()?.sharedMesh; if (me is null || me.t.Count == 0) continue; var mat = r.sharedMaterial; int sh = ShaderId(mat), tx = Tex(mat.mainTexture); if (sh != ls || tx != lt) { Flush(); ls = sh; lt = tx; } if (sh == 3) { Vec(mat, "_Grade", 0); grade[4] = Time.time; Vec(mat, "_View", 5); Vec(mat, "_Buf", 9); Vec(mat, "_Low", 13); Vec(mat, "_High", 17); Vec(mat, "_Fx", 21); cmd.Add(2); cmd.Add(Tex(mat.tex["_LightTex"])); cmd.Add(Tex(mat.tex["_GlowTex"])); cmd.Add(0); }
                    var m = r.transform.Matrix; Room(me.t.Count); bool hasC = me.c.Count == me.v.Count; foreach (int i in me.t) { var w = m.P(me.v[i].x, me.v[i].y); var uv = me.u[i]; ref var q = ref vb[n++]; q.x = (w.x - cp.x) / hw; q.y = (w.y - cp.y) / hh; q.u = uv.x; q.v = uv.y; if (hasC) { var c = me.c[i]; q.c = (uint)(c.r | c.g << 8 | c.b << 16 | c.a << 24); } else q.c = 0xffffffff; }
                }
            }
            Flush();
        }
        Js.Draw(MemoryMarshal.AsBytes(vb.AsSpan(0, n)), CollectionsMarshal.AsSpan(cmd), grade);
    }
}
