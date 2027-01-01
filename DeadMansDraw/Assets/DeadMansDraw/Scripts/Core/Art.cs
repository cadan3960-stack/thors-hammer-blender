using System.Collections.Generic;
using System.Globalization;
using UnityEngine;
namespace DeadMansDraw
{
    public class Glyph { public Rect uv; public float w, h, ox, oy, adv; }
    public class BitFont { public string name; public int height; public readonly Dictionary<char, Glyph> glyphs = new Dictionary<char, Glyph>(); }
    public struct Joint { public Vector2 near, far; }

    /// <summary>Sprite atlas, animation clips, rig joints and bitmap fonts produced by Tools/art/sculpt/export.py. Art is baked at two pixels per world unit.</summary>
    public static class Art
    {
        static readonly Dictionary<string, Sprite> sprites = new Dictionary<string, Sprite>();
        static readonly Dictionary<string, Sprite[]> clips = new Dictionary<string, Sprite[]>();
        static readonly Dictionary<string, Joint[]> joints = new Dictionary<string, Joint[]>();
        static readonly Dictionary<string, Texture2D> textures = new Dictionary<string, Texture2D>();
        static readonly Dictionary<string, Sprite> whole = new Dictionary<string, Sprite>();
        public static readonly Dictionary<string, BitFont> Fonts = new Dictionary<string, BitFont>();
        public static Texture2D UiTex, WorldTex; public static Material SpriteMat, AddMat, FlashMat, CompositeMat, UiMat, WorldMat, LightMat; static bool loaded;

        /// <summary>Pixels per world unit of skies, interiors, ground and every baked sprite except the fonts.</summary>
        public const float PPU = 2;
        /// <summary>Size of a sprite in world or UI units.</summary>
        public static Vector2 Size(Sprite s) { return s.rect.size / s.pixelsPerUnit; }
        static float F(string s) { return float.Parse(s, CultureInfo.InvariantCulture); }
        static int I(string s) { return int.Parse(s, CultureInfo.InvariantCulture); }
        public static Texture2D Tex(string n)
        {
            if (textures.TryGetValue(n, out var t)) return t;
            t = Resources.Load<Texture2D>("Art/" + n); if (t == null) { Debug.LogError("Missing texture " + n); return null; }
            t.filterMode = FilterMode.Point; t.wrapMode = n.StartsWith("gr_") || n.StartsWith("ge_") || n.StartsWith("bg_") ? TextureWrapMode.Repeat : TextureWrapMode.Clamp; textures[n] = t; return t;
        }
        static Material Mat(string shader, Texture t = null) { var m = new Material(Resources.Load<Shader>("Shaders/" + shader)); if (t != null) m.mainTexture = t; return m; }
        public static Material NewMat(string shader, Texture t) { return Mat(shader, t); }
        public static void Load()
        {
            if (loaded) return; loaded = true;
            var clipTmp = new Dictionary<string, List<Sprite>>();
            foreach (var line in Resources.Load<TextAsset>("Art/atlas_index").text.Split('\n'))
            {
                var p = line.Split('|'); if (p.Length < 8) continue;
                float w = I(p[4]), h = I(p[5]);
                var s = Sprite.Create(Tex(p[1]), new Rect(I(p[2]), I(p[3]), w, h), new Vector2(F(p[6]) / w, F(p[7]) / h), p.Length > 8 ? F(p[8]) : 1f, 0, SpriteMeshType.FullRect);
                s.name = p[0]; sprites[p[0]] = s;
                int k = p[0].LastIndexOf('/'); if (k < 0) continue;
                string c = p[0].Substring(0, k); int i = I(p[0].Substring(k + 1)); if (!clipTmp.TryGetValue(c, out var l)) clipTmp[c] = l = new List<Sprite>(); while (l.Count <= i) l.Add(null); l[i] = s;
            }
            foreach (var kv in clipTmp) clips[kv.Key] = kv.Value.ToArray();
            var jt = new Dictionary<string, List<Joint>>();
            foreach (var line in Resources.Load<TextAsset>("Art/joints").text.Split('\n'))
            {
                var p = line.Split('|'); if (p.Length < 5) continue; string c = p[0].Substring(0, p[0].LastIndexOf('/')); if (!jt.TryGetValue(c, out var l)) jt[c] = l = new List<Joint>();
                l.Add(new Joint { near = new Vector2(F(p[1]), F(p[2])), far = new Vector2(F(p[3]), F(p[4])) });
            }
            foreach (var kv in jt) joints[kv.Key] = kv.Value.ToArray();
            UiTex = Tex("ui0"); var fr = sprites["fontsheet"].rect; WorldTex = Tex("world0"); BitFont f = null; float fp = 1;
            foreach (var line in Resources.Load<TextAsset>("Art/font_index").text.Split('\n'))
            {
                var p = line.Trim().Split('|'); if (p[0].StartsWith("#") && p.Length >= 2 && p.Length < 8) { fp = p.Length > 2 ? F(p[2]) : 1; f = new BitFont { name = p[0].Substring(1), height = I(p[1]) }; Fonts[f.name] = f; continue; }
                if (p.Length < 8 || f == null) continue;
                f.glyphs[(char)I(p[0])] = new Glyph { uv = new Rect((fr.x + I(p[1])) / UiTex.width, (fr.y + I(p[2])) / UiTex.height, I(p[3]) / (float)UiTex.width, I(p[4]) / (float)UiTex.height), w = I(p[3]) / fp, h = I(p[4]) / fp, ox = I(p[5]) / fp, oy = I(p[6]) / fp, adv = F(p[7]) / fp };
            }
            SpriteMat = Mat("DMDSprite"); AddMat = Mat("DMDAdd"); FlashMat = Mat("DMDFlash"); CompositeMat = Mat("DMDComposite"); UiMat = Mat("DMDSprite", UiTex); WorldMat = Mat("DMDSprite", WorldTex); LightMat = Mat("DMDAdd", WorldTex);
        }
        public static bool Has(string n) { return sprites.ContainsKey(n); }
        public static Sprite Get(string n) { if (n != null && sprites.TryGetValue(n, out var s)) return s; Debug.LogError("Missing sprite '" + n + "'"); return sprites["white"]; }
        /// <summary>A whole texture as a sprite (skies, interiors), pivot bottom-left.</summary>
        public static Sprite Whole(string n) { if (whole.TryGetValue(n, out var s)) return s; var t = Tex(n); s = Sprite.Create(t, new Rect(0, 0, t.width, t.height), Vector2.zero, PPU, 0, SpriteMeshType.FullRect); whole[n] = s; return s; }
        public static Sprite[] Clip(string character, string anim) { return clips.TryGetValue(character + "/" + anim, out var c) ? c : null; }
        public static Joint JointAt(string character, string anim, int frame) { if (joints.TryGetValue(character + "/" + anim, out var j)) return j[Mathf.Min(frame, j.Length - 1)]; return new Joint { near = new Vector2(0, 47), far = new Vector2(2, 46) }; }
        public static IEnumerable<string> SpriteNames { get { return sprites.Keys; } }
    }
}
