using System.Collections.Generic;
using UnityEngine;
namespace DeadMansDraw
{
    public enum Al { L, C, R }
    /// <summary>Immediate-mode pixel UI in a space 360 units tall with x = 320 in the middle of the screen: nine-slice panels, bitmap text, and one focus model for mouse, keyboard, pad and touch.</summary>
    public static class UI
    {
        public static readonly Color Cream = new Color(.95f, .87f, .70f), Gold = new Color(.97f, .74f, .33f), Red = new Color(.86f, .20f, .16f), Dim = new Color(.64f, .55f, .47f), Ink = new Color(.22f, .13f, .10f), Green = new Color(.56f, .78f, .42f), White = Color.white, Shade = new Color(.05f, .03f, .05f, 1);
        /// <summary>Left and right edge and full width of the screen. They are 0, 640, 640 at 16:9 and reach further out on a wider screen.</summary>
        public static float L { get { return 320 - CameraManager.W / 2f; } } public static float R { get { return 320 + CameraManager.W / 2f; } } public static float FW { get { return CameraManager.W; } }
        static float gk = 1, gx, gy; /// <summary>Draws what follows against a screen edge: side -1 left, 1 right, 0 middle, enlarged by k from that edge.</summary>
        public static void Dock(int side, float k = 1, float y = 0) { origin = new Vector2(side < 0 ? L : side > 0 ? R - 640 : 0, 0); gk = k; gx = side < 0 ? L : side > 0 ? R : 320; gy = y; } public static void Undock() { origin = Vector2.zero; gk = 1; }
        static float X(float x) { return gk == 1 ? x : gx + (x - gx) * gk; } static float Y(float y) { return gk == 1 ? y : gy + (y - gy) * gk; }
        static QuadBatch b; static Sprite white; struct F { public Rect r; public int id; public bool on; } static readonly List<F> now = new List<F>(), prev = new List<F>(); public static int focus; static int next; public static bool Click, RawClick, inputOn = true; public static Vector2 Mouse; static bool mouseMoved; static int wantFocus = -1; public static float alpha = 1; public static Vector2 origin; static readonly Dictionary<string, Sprite[]> nine = new Dictionary<string, Sprite[]>(); public static int FocusCount { get { return prev.Count; } }
        public static void Init(Transform t) { root = t; extra.Clear(); wrapCache.Clear(); b = new QuadBatch("UI", Art.UiMat, CameraManager.LUi, 1000, t); white = Art.Get("white"); }
        public static void BeginFrame()
        {
            b.Begin(); foreach (var e in extra.Values) e.Begin(); prev.Clear(); prev.AddRange(now); now.Clear(); next = 0; alpha = 1; Undock(); Mouse = CameraManager.I.ScreenToUi(GameInput.MouseScreen); mouseMoved = GameInput.MouseIdle == 0; RawClick = Click = Input.GetMouseButtonDown(0) && !GameInput.UsingInjectedAim; inputOn = true; if (wantFocus >= 0) { focus = wantFocus; wantFocus = -1; }
            if (prev.Count > 0) { if (focus >= prev.Count) focus = prev.Count - 1; if (focus < 0) focus = 0; Nav(); if (mouseMoved || Click) for (int i = 0; i < prev.Count; i++) if (prev[i].r.Contains(Mouse)) { if (focus != i && mouseMoved) AudioManager.I.Play("ui_move", .25f); focus = i; } }
        }
        static void Nav()
        {
            Vector2 d = Vector2.zero; if (GameInput.Repeat(Act.Up)) d.y = -1; else if (GameInput.Repeat(Act.Down)) d.y = 1; else if (GameInput.Repeat(Act.Left)) d.x = -1; else if (GameInput.Repeat(Act.Right)) d.x = 1; else return; var c = prev[focus].r; int best = -1; float bs = 1e9f; for (int i = 0; i < prev.Count; i++) { if (i == focus) continue; var r = prev[i].r; var v = r.center - c.center; float along = v.x * d.x + v.y * d.y; if (d.y != 0 ? (d.y > 0 ? r.yMin < c.yMax - 2 : r.yMax > c.yMin + 2) : (d.x > 0 ? r.xMin < c.xMax - 2 : r.xMax > c.xMin + 2)) continue; float across = Mathf.Abs(v.x * d.y) + Mathf.Abs(v.y * d.x); if (d.y != 0) { float ov = Mathf.Min(r.xMax, c.xMax) - Mathf.Max(r.xMin, c.xMin); if (ov > 4) across = 0; } else { float ov = Mathf.Min(r.yMax, c.yMax) - Mathf.Max(r.yMin, c.yMin); if (ov > 4) across = 0; } float s = along + across * 3; if (s < bs) { bs = s; best = i; } }
            if (best < 0 && d.y != 0) { float ext = d.y > 0 ? 1e9f : -1e9f; for (int i = 0; i < prev.Count; i++) { if (Mathf.Abs(prev[i].r.center.x - c.center.x) > c.width) continue; float y = prev[i].r.center.y; if (d.y > 0 ? y < ext : y > ext) { ext = y; best = i; } } } if (best >= 0 && best != focus) { focus = best; AudioManager.I.Play("ui_move", .4f); navT = 1; }
        }
        public static float navT; public static void SetFocus(int i) { wantFocus = i; focus = i; }
        public static void EndFrame() { b.End(); foreach (var e in extra.Values) e.End(); }
        static Color A(Color c) { c.a *= alpha; return c; }
        // ------------------------------------------------ primitives
        static void Q(float x, float y, float w, float h, Rect u, Color c, bool flip = false) { x = X(x + origin.x); y = Y(y + origin.y); w *= gk; h *= gk; float x0 = x - 320, y1 = 180 - y, x1 = x0 + w, y0 = y1 - h; if (flip) b.Quad(x0, y0, x1, y1, u.xMax, u.yMin, u.xMin, u.yMax, A(c)); else b.Quad(x0, y0, x1, y1, u.xMin, u.yMin, u.xMax, u.yMax, A(c)); }
        static float Snap(float v) { return Mathf.Round(v * 2) * .5f; }
        public static void Rect_(float x, float y, float w, float h, Color c) { var u = QuadBatch.UV(white); Q(x, y, w, h, new Rect(u.center, Vector2.zero), c); }
        public static void Sprite(string n, float x, float y, Color? c = null, float scale = 1, bool flip = false) { var s = Art.Get(n); var z = Art.Size(s) * scale; Q(Snap(x), Snap(y), z.x, z.y, QuadBatch.UV(s), c ?? White, flip); }
        public static void SpriteC(string n, float x, float y, Color? c = null, float scale = 1, bool flip = false) { var z = Art.Size(Art.Get(n)) * scale; Sprite(n, x - z.x / 2, y - z.y / 2, c, scale, flip); }
        /// <summary>Part of a sprite in units, from the top left, for strips that slide in.</summary>
        public static void Crop(string n, float x, float y, Rect part, Color? c = null, bool flip = false) { var s = Art.Get(n); Q(x, y, part.width, part.height, UVp(s.rect, s.texture, part.x * s.pixelsPerUnit, part.y * s.pixelsPerUnit, part.width * s.pixelsPerUnit, part.height * s.pixelsPerUnit), c ?? White, flip); }
        public static void Rot(string n, float x, float y, float deg, float sx, float sy, Color? c = null) { var s = Art.Get(n); b.Sprite(s, new Vector2(X(x + origin.x) - 320, 180 - Y(y + origin.y)), deg, sx * gk, sy * gk, A(c ?? White)); }
        public static void Line(float x0, float y0, float x1, float y1, float w, Color c) { b.Line(new Vector2(X(x0 + origin.x) - 320, 180 - Y(y0 + origin.y)), new Vector2(X(x1 + origin.x) - 320, 180 - Y(y1 + origin.y)), w * gk, white, A(c)); }
        public static void Panel(string n, float x, float y, float w, float h, Color? col = null, float corner = 24, float scale = 1)
        {
            var s = Art.Get(n); var r = s.rect; var t = s.texture; float pp = s.pixelsPerUnit, k = corner * pp; float d = Mathf.Min(corner * scale, Mathf.Min(w, h) / 2); var c = col ?? White; x = Mathf.Round(x); y = Mathf.Round(y); float[] xs = { x, x + d, x + w - d, x + w }, ys = { y, y + d, y + h - d, y + h }; float[] us = { 0, k, r.width - k, r.width }, vs = { 0, k, r.height - k, r.height };
            for (int j = 0; j < 3; j++) for (int i = 0; i < 3; i++) { float cw = xs[i + 1] - xs[i], ch = ys[j + 1] - ys[j]; if (cw <= 0 || ch <= 0) continue; float uw = us[i + 1] - us[i], vh = vs[j + 1] - vs[j]; if (i != 1 && j != 1) { Q(xs[i], ys[j], cw, ch, UVp(r, t, us[i], vs[j], uw, vh), c); continue; } float tw = i == 1 ? uw * scale / pp : cw, th = j == 1 ? vh * scale / pp : ch; for (float yy = 0; yy < ch - .01f; yy += th) for (float xx = 0; xx < cw - .01f; xx += tw) { float pw = Mathf.Min(tw, cw - xx), ph = Mathf.Min(th, ch - yy); Q(xs[i] + xx, ys[j] + yy, pw, ph, UVp(r, t, us[i], vs[j], uw * pw / tw, vh * ph / th), c); } }
        }
        /// <summary>A strip with two finished ends and a middle that repeats: signs, ribbons, planks, gauges, key caps.</summary>
        public static void Strip(string n, float x, float y, float w, float end, Color? col = null, float h = 0, float endR = 0)
        {
            var s = Art.Get(n); var r = s.rect; var t = s.texture; float pp = s.pixelsPerUnit, full = r.height / pp; if (h <= 0) h = full; float k = h / full; if (endR <= 0) endR = end; float eL = end * k, eR = endR * k; if (eL + eR > w) { float q = w / (eL + eR); eL *= q; eR *= q; } var c = col ?? White; x = Snap(x); y = Snap(y); w = Snap(w);
            Q(x, y, eL, h, UVp(r, t, 0, 0, end * pp, r.height), c); Q(x + w - eR, y, eR, h, UVp(r, t, r.width - endR * pp, 0, endR * pp, r.height), c); float mid = r.width - (end + endR) * pp, tw = mid / pp * k, span = w - eL - eR; for (float xx = 0; xx < span - .01f; xx += tw) { float pw = Mathf.Min(tw, span - xx); Q(x + eL + xx, y, pw, h, UVp(r, t, end * pp, 0, mid * pw / tw, r.height), c); }
        }
        /// <summary>Repeats a small texture over a rectangle.</summary>
        public static void Fill(string n, float x, float y, float w, float h, Color? col = null) { var s = Art.Get(n); var z = Art.Size(s); var c = col ?? White; for (float xx = 0; xx < w - .01f; xx += z.x) { float pw = Mathf.Min(z.x, w - xx); Q(x + xx, y, pw, h, UVp(s.rect, s.texture, 0, 0, pw * s.pixelsPerUnit, s.rect.height), c); } }
        // ------------------------------------------------ the carved kit
        /// <summary>A framed board of dark planks with iron corners, and a hanging sign for its title.</summary>
        public static void Board(float x, float y, float w, float h, string title = null) { Rect_(x + 4, y + 6, w, h, new Color(0, 0, 0, .35f)); Panel("k_board", x, y, w, h, null, 48, .75f); if (title != null) Sign(x + w / 2, y - 7, title); }
        /// <summary>A stitched leather field sunk into a board.</summary>
        public static void Inset(float x, float y, float w, float h, Color? c = null) { Panel("k_leather", x, y, w, h, c, 20, .6f); }
        public static void Paper(float x, float y, float w, float h, Color? c = null) { Panel("k_paper", x, y, w, h, c, 20, .8f); }
        /// <summary>A dark plate behind words that float over the world.</summary>
        public static void Plate(float x, float y, float w, float h, float a = 1) { Strip("k_shade", x, y, w, 12, new Color(1, 1, 1, a), h); }
        public static void Sign(float cx, float y, string text, string font = "title") { float w = Width(font, text) + 74; Strip("k_sign", cx - w / 2, y, w, 28, null, 32); Text(font, text, cx, y + 16 - Art.Fonts[font].height / 2f, Cream, Al.C); }
        public static void Head(float cx, float y, string text, Color? c = null) { Text("head", text, cx, y, c ?? Gold, Al.C); float w = Width("head", text) / 2 + 8; var l = new Color(.72f, .5f, .24f, .7f); Rect_(cx - w - 34, y + 9, 30, 1, l); Rect_(cx + w + 4, y + 9, 30, 1, l); }
        public static void Coin(float xr, float y, int money) { string m = "$" + money; float w = Width("mid", m) + 24; Strip("k_shade", xr - w, y, w, 12, null, 24); Text("mid", m, xr - 10, y + 12 - Art.Fonts["mid"].height / 2f, Gold, Al.R); }
        static Rect UVp(Rect r, Texture2D t, float u, float v, float w, float h) { return new Rect((r.x + u) / t.width, (r.y + r.height - v - h) / t.height, w / t.width, h / t.height); }
        // sprites from the character atlas cannot share the UI mesh; they get a small overlay batch per texture
        static readonly Dictionary<Texture2D, QuadBatch> extra = new Dictionary<Texture2D, QuadBatch>(); static Transform root;
        public static void WorldSprite(string n, float x, float y, float scale) { var s = Art.Get(n); if (!extra.TryGetValue(s.texture, out var e)) { e = new QuadBatch("UI " + s.texture.name, Art.NewMat("DMDSprite", s.texture), CameraManager.LUi, 1001, root); extra[s.texture] = e; e.Begin(); } e.Sprite(s, new Vector2(x - 320, 180 - y), 0, scale, scale, White); }
        // ------------------------------------------------ text
        public static float Width(string font, string s) { var f = Art.Fonts[font]; float w = 0; foreach (char c in s) if (f.glyphs.TryGetValue(c, out var g)) w += g.adv; else w += f.height * .3f; return w; }
        public static void Text(string font, string s, float x, float y, Color c, Al al = Al.L, bool shadow = true, float scale = 1)
        {
            if (string.IsNullOrEmpty(s)) return; var f = Art.Fonts[font]; if (al != Al.L) { float w = Width(font, s) * scale; x -= al == Al.C ? w / 2 : w; } x = Mathf.Round(x); y = Mathf.Round(y); if (shadow) Glyphs(f, s, x + 1, y + 1, new Color(.05f, .02f, .03f, c.a * .85f), scale); Glyphs(f, s, x, y, c, scale);
        }
        static void Glyphs(BitFont f, string s, float x, float y, Color c, float k) { foreach (char ch in s) { char q = ch; if (!f.glyphs.TryGetValue(q, out var g)) { q = ch == '\u2019' ? '\'' : ch == '\u2014' || ch == '\u2013' ? '-' : ch == '\u2022' ? '-' : '?'; if (!f.glyphs.TryGetValue(q, out g)) { x += 4; continue; } } if (g.w > 0) Q(x + g.ox * k, y + (f.height - g.oy - g.h) * k, g.w * k, g.h * k, g.uv, c); x += g.adv * k; } }
        static readonly Dictionary<string, List<string>> wrapCache = new Dictionary<string, List<string>>();
        public static List<string> Wrap(string font, string s, float w)
        {
            string key = font + (int)w + s; if (wrapCache.TryGetValue(key, out var o)) return o; if (wrapCache.Count > 400) wrapCache.Clear(); o = new List<string>(); foreach (var para in (s ?? "").Split('\n')) { string line = ""; foreach (var word in para.Split(' ')) { string t = line == "" ? word : line + " " + word; if (Width(font, t) > w && line != "") { o.Add(line); line = word; } else line = t; } o.Add(line); } wrapCache[key] = o; return o;
        }
        /// <summary>Wrapped paragraph. Returns its height. "show" limits visible characters for typed text.</summary>
        public static float Block(string font, string s, float x, float y, float w, Color c, Al al = Al.L, int show = int.MaxValue, bool shadow = true, float lead = 0) { var f = Art.Fonts[font]; float h = f.height - 4 + lead, y0 = y; foreach (var l in Wrap(font, s, w)) { if (show <= 0) break; string t = l.Length > show ? l.Substring(0, show) : l; show -= l.Length + 1; Text(font, t, al == Al.C ? x + w / 2 : x, y, c, al == Al.C ? Al.C : Al.L, shadow); y += h; } return Wrap(font, s, w).Count * h; }
        // ------------------------------------------------ widgets
        static bool Hot(Rect r, bool enabled, out bool focused) { int id = next++; r.position += origin; now.Add(new F { r = r, id = id, on = enabled }); focused = inputOn && id == focus; if (!inputOn) return false; bool act = focused && GameInput.Down(Act.Accept) || Click && r.Contains(Mouse); if (act) { focus = id; GameInput.Consume(Act.Accept); Click = false; if (!enabled) { AudioManager.I.Play("ui_error", .6f); return false; } AudioManager.I.Play("ui_ok", .5f); } return act; }
        public static bool LastFocused; public static int NextId { get { return next; } }
        static readonly Color off = new Color(.74f, .70f, .70f), press = new Color(1, .92f, .8f);
        public static bool Button(float x, float y, float w, float h, string label, bool enabled = true, string font = "body", Al al = Al.C, string icon = null)
        {
            bool a = Hot(new Rect(x, y, w, h), enabled, out bool f); LastFocused = f; if (f && enabled) Panel("k_glow", x - 5, y - 5, w + 10, h + 10, new Color(1, .8f, .45f, .55f + .2f * Mathf.Sin(Time.time * 5)), 12, .9f); Panel(!enabled ? "k_btnoff" : f ? "k_btnsel" : "k_btn", x, y, w, h, !enabled && f ? press : White, 8, 1); float fh = Art.Fonts[font].height; var c = !enabled ? Dim : f ? White : Cream; float tx = al == Al.C ? x + w / 2 : x + 12 + (icon != null ? 20 : 0); if (icon != null) Sprite(icon, x + 5, y + h / 2 - 12, enabled ? White : new Color(1, 1, 1, .5f)); Text(font, label, tx, y + (h - fh) / 2 + .5f, c, al); return a;
        }
        /// <summary>One board of the signpost on the front page. Lit boards lean out a little.</summary>
        public static bool Plank(int i, float cx, float y, float w, string label, bool enabled = true) { float dx = (i % 2 == 0 ? -1 : 1) * 5; bool a = Hot(new Rect(cx - w / 2 + dx, y, w, 27), enabled, out bool f); LastFocused = f; if (f) dx += i % 2 == 0 ? -5 : 5; Strip((f ? "k_plankon" : "k_plank") + i % 6, cx - w / 2 + dx, y, w, 34, enabled ? White : new Color(.62f, .58f, .58f), 28); Text("head", label, cx + dx, y + 6, !enabled ? Dim : f ? White : Cream, Al.C); return a; }
        /// <summary>A line in a list: a dark recess, or oxblood leather with brass when it is the one in hand.</summary>
        public static bool Row(float x, float y, float w, float h, bool enabled = true, bool selected = false) { bool a = Hot(new Rect(x, y, w, h), enabled, out bool f); LastFocused = f; if (f) Panel("k_slotsel", x, y, w, h, enabled ? White : off, 8, h < 24 ? .75f : 1); else Panel("k_slot", x, y, w, h, selected ? White : new Color(1, 1, 1, .62f), 8, h < 24 ? .75f : 1); return a; }
        public static bool Slot(float x, float y, float s, string icon, int count, bool selected, bool enabled = true) { bool a = Hot(new Rect(x, y, s, s), enabled, out bool f); LastFocused = f; Panel(f ? "k_slotsel" : "k_slot", x, y, s, s, null, 8, 1); if (selected) Panel("k_glow", x - 4, y - 4, s + 8, s + 8, new Color(1, .76f, .36f, .8f), 12, .8f); if (icon != null) SpriteC(icon, x + s / 2, y + s / 2 - 1, enabled ? White : new Color(1, 1, 1, .4f), s / 34f); if (count > 1) Text("body", count.ToString(), x + s - 4, y + s - 17, Cream, Al.R); return a; }
        public static bool Tab(float x, float y, float w, string label, bool on, string icon = null) { bool a = Hot(new Rect(x, y, w, 24), true, out bool f); Panel(on ? "k_tabsel" : "k_tab", x, y - (on ? 2 : 0), w, on ? 27 : 24, on || f ? White : off, 8, 1); if (f) Panel("k_glow", x - 4, y - 6, w + 8, 34, new Color(1, .8f, .45f, .5f), 12, .8f); float tw = Width("body", label) + (icon != null ? 19 : 0), tx = x + w / 2 - tw / 2; if (icon != null) { SpriteC(icon, tx + 8, y + 12 - (on ? 1 : 0), on || f ? White : new Color(.8f, .75f, .75f, .8f), .7f); tx += 19; } Text("body", label, tx, y + 4 - (on ? 1 : 0), on ? White : f ? Cream : new Color(.8f, .7f, .6f)); return a; }
        /// <summary>A row of tabs over a board, turned with the shoulder buttons too. Returns the tab that is open now.</summary>
        public static int Tabs(float x, float y, float w, string[] names, int on, string[] icons = null) { float each = w / names.Length; for (int i = 0; i < names.Length; i++) if (Tab(x + i * each, y, each - 3, names[i], on == i, icons != null ? icons[i] : null)) on = i; if (inputOn) { if (GameInput.Down(Act.TabL)) on = (on + names.Length - 1) % names.Length; if (GameInput.Down(Act.TabR)) on = (on + 1) % names.Length; } Rect_(x - 4, y + 24, w + 5, 2, new Color(.78f, .55f, .27f, .9f)); return on; }
        /// <summary>Left/right adjustable value. Returns -1, 0 or 1.</summary>
        public static int Stepper(float x, float y, float w, string label, string value, float bar = -1)
        {
            bool a = Hot(new Rect(x, y, w, 20), true, out bool f); Panel(f ? "k_slotsel" : "k_slot", x, y, w, 20, f ? White : new Color(1, 1, 1, .62f), 8, .75f); Text("body", label, x + 10, y + 1, f ? White : Cream); float vx = x + w * .5f, vw = w * .5f - 12; int d = 0; if (f) { if (GameInput.Repeat(Act.Left)) d = -1; if (GameInput.Repeat(Act.Right)) d = 1; }
            if (a) { if (Mouse.x < vx + vw * .5f && Mouse.x > vx - 6 && RawClick) d = -1; else d = 1; } if (bar >= 0) { Bar(vx + 12, y + 7, vw - 24, 6, bar, Gold); } else Text("body", value, vx + vw / 2, y + 1, f ? Gold : Cream, Al.C); { var k = f ? Gold : Dim; Text("body", "<", vx, y + 1, k); Text("body", ">", vx + vw, y + 1, k, Al.R); } if (d != 0) AudioManager.I.Play("ui_move", .5f); return d;
        }
        static string Filling(Color c) { return c.r > .8f && c.g > .6f ? "k_fill_gold" : c.r > .7f ? "k_fill_red" : c.b > c.g ? "k_fill_blue" : "k_fill_green"; }
        /// <summary>A small gauge. With a ghost value it also shows what the other choice would give: green for more, red for less.</summary>
        public static void Bar(float x, float y, float w, float h, float v, Color c, float ghost = -1) { Rect_(x - 2, y - 2, w + 4, h + 4, new Color(.50f, .35f, .20f)); Rect_(x - 1.5f, y - 1.5f, w + 3, h + 3, new Color(.05f, .03f, .04f)); Rect_(x, y, w, h, new Color(.17f, .11f, .11f)); v = Mathf.Clamp01(v); if (ghost >= 0) Fill(ghost > v ? "k_fill_red" : "k_fill_green", x, y, w * Mathf.Max(v, Mathf.Clamp01(ghost)), h); Fill(Filling(c), x, y, w * (ghost >= 0 ? Mathf.Min(v, ghost) : v), h); for (int i = 1; i < 5; i++) Rect_(x + w * i / 5, y, .5f, h, new Color(0, 0, 0, .35f)); }
        public static void Ribbon(float cx, float y, string text) { Sign(cx, y, text, "head"); }
        public static void Weapon(WeaponInstance w, float x, float y, float scale = 1, float a = 1)
        {
            Puppet.Layers(w, "big", out var g, out var m, out var e, out var d); var c = new Color(1, 1, 1, a); void L(Sprite s, Color t) { if (s != null) { t.a = a; var z = Art.Size(s) * scale; var pv = s.pivot / s.pixelsPerUnit * scale; Q(x + 55 * scale - pv.x, y + 43 * scale - z.y + pv.y, z.x, z.y, QuadBatch.UV(s), t); } } L(g, Puppet.Tint(w, PartSlot.Grip)); L(m, Puppet.Tint(w, PartSlot.Finish)); L(e, Puppet.Tint(w, PartSlot.Engraving)); L(d, Puppet.Tint(w, PartSlot.Stock));
        }
        /// <summary>A key cap with its letter. Returns its width.</summary>
        public static float Key(float x, float y, string k, float a = 1) { float kw = Mathf.Max(16, Width("body", k) + 10); Strip("k_key", x, y, kw, 8, new Color(1, 1, 1, a), 16); Text("body", k, x + kw / 2, y - 1.5f, new Color(.2f, .12f, .1f, a), Al.C, false); return kw; }
        public static void Hint(float x, float y, Act a, string what, Al al = Al.L) { string k = GameInput.Label(a); float kw = Mathf.Max(16, Width("body", k) + 10), tw = what == "" ? 0 : Width("body", what) + 5; if (al == Al.R) x -= kw + tw; if (al == Al.C) x -= (kw + tw) / 2; Key(x, y, k); if (what != "") Text("body", what, x + kw + 5, y - 1, Cream); }
    }
}
