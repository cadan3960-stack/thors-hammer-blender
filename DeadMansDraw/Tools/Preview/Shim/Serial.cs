using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.Reflection;
using System.Text;
namespace UnityEngine
{
    static class Conv
    {
        static readonly CultureInfo C = CultureInfo.InvariantCulture; public static readonly Dictionary<Type, FieldInfo[]> fields = new Dictionary<Type, FieldInfo[]>(); public static FieldInfo[] Fields(Type t) { if (!fields.TryGetValue(t, out var f)) fields[t] = f = t.GetFields(BindingFlags.Public | BindingFlags.Instance); return f; }
        public static object Scalar(Type t, string s) { if (t == typeof(string)) return s ?? ""; if (t == typeof(int)) return int.Parse(s, C); if (t == typeof(float)) return float.Parse(s, C); if (t == typeof(bool)) return s == "1" || s == "true"; if (t.IsEnum) return Enum.ToObject(t, int.Parse(s, C)); throw new Exception("type " + t); }
        public static bool IsScalar(Type t) => t == typeof(string) || t == typeof(int) || t == typeof(float) || t == typeof(bool) || t.IsEnum; public static Type Elem(Type t) => t.IsArray ? t.GetElementType() : t.IsGenericType && t.GetGenericTypeDefinition() == typeof(List<>) ? t.GetGenericArguments()[0] : null;
        public static object MakeList(Type t, Type e, List<object> items) { if (t.IsArray) { var a = Array.CreateInstance(e, items.Count); for (int i = 0; i < items.Count; i++) a.SetValue(items[i], i); return a; } var l = (IList)Activator.CreateInstance(t); foreach (var i in items) l.Add(i); return l; }
    }
    /// <summary>Reads the subset of Unity's YAML that the data generator writes. Unknown or mistyped fields are errors, so bad data is caught here.</summary>
    static class Yaml
    {
        class Line { public int ind; public string key, val; public bool item; } static string cur;
        static string Str(string v) { v = v.Trim(); if (v.Length > 1 && v[0] == '"') return JsonUtility.Unquote(v); return v; }
        public static void Fill(object o, string text, string file)
        {
            cur = file; var L = new List<Line>(); foreach (var raw in text.Split('\n')) { if (raw.Length == 0 || raw[0] == '%' || raw.StartsWith("---") || raw.StartsWith("MonoBehaviour:")) continue; int i = 0; while (i < raw.Length && raw[i] == ' ') i++; var s = raw.Substring(i); bool item = s.StartsWith("- "); if (item) { s = s.Substring(2); } int c = s.Length > 0 && s[0] != '"' && s[0] != '{' ? s.IndexOf(':') : -1; L.Add(new Line { ind = i, item = item, key = c > 0 ? s.Substring(0, c) : null, val = c > 0 ? s.Substring(c + 1).Trim() : s }); } int p = 0; Obj(o, L, ref p, 2, true);
        }
        static object Inline(Type t, string v) { var b = Activator.CreateInstance(t); foreach (var q in v.Trim('{', '}').Split(',')) { var k = q.Split(':'); var f = t.GetField(k[0].Trim()); if (f == null) throw new Exception(cur + ": no component " + q); f.SetValue(b, float.Parse(k[1], CultureInfo.InvariantCulture)); } return b; }
        static void Obj(object o, List<Line> L, ref int p, int ind, bool root) { bool first = true; while (p < L.Count && (L[p].ind == ind && !L[p].item || first && L[p].item && L[p].ind == ind - 2)) { first = false; var l = L[p++]; if (l.key.StartsWith("m_")) continue; var f = o.GetType().GetField(l.key); if (f == null) throw new Exception(cur + ": " + o.GetType().Name + " has no field '" + l.key + "'"); var t = f.FieldType; var e = Conv.Elem(t); try { if (e != null) { var items = new List<object>(); if (l.val != "[]") while (p < L.Count && L[p].item && L[p].ind == ind) { if (Conv.IsScalar(e)) items.Add(Conv.Scalar(e, Str(L[p++].val))); else if (L[p].key == null) items.Add(Inline(e, L[p++].val)); else { var x = Activator.CreateInstance(e); Obj(x, L, ref p, ind + 2, false); items.Add(x); } } f.SetValue(o, Conv.MakeList(t, e, items)); } else if (l.val.StartsWith("{")) f.SetValue(o, Inline(t, l.val)); else f.SetValue(o, Conv.Scalar(t, Str(l.val))); } catch (FormatException) { throw new Exception(cur + ": bad value for " + l.key + ": " + l.val); } } }
    }
    public static class JsonUtility
    {
        static readonly CultureInfo C = CultureInfo.InvariantCulture; static void Quote(StringBuilder b, string s) { b.Append('"'); foreach (char c in s ?? "") { if (c == '"' || c == '\\') b.Append('\\').Append(c); else if (c == '\n') b.Append("\\n"); else if (c < 32) b.Append("\\u").Append(((int)c).ToString("x4")); else b.Append(c); } b.Append('"'); }
        internal static string Unquote(string v) { int i = 0; return ReadStr(v, ref i); }
        static string ReadStr(string s, ref int i) { var b = new StringBuilder(); i++; while (s[i] != '"') { char c = s[i++]; if (c == '\\') { c = s[i++]; if (c == 'n') c = '\n'; else if (c == 't') c = '\t'; else if (c == 'r') c = '\r'; else if (c == 'u') { c = (char)int.Parse(s.Substring(i, 4), NumberStyles.HexNumber); i += 4; } } b.Append(c); } i++; return b.ToString(); }
        static void Write(StringBuilder b, Type t, object o) { if (t == typeof(string)) { Quote(b, (string)o); return; } if (t == typeof(int)) { b.Append(((int)o).ToString(C)); return; } if (t == typeof(float)) { b.Append(((float)o).ToString("R", C)); return; } if (t == typeof(bool)) { b.Append((bool)o ? "true" : "false"); return; } if (t.IsEnum) { b.Append(((int)o).ToString(C)); return; } var e = Conv.Elem(t); if (e != null) { b.Append('['); bool f0 = true; if (o != null) foreach (var x in (IEnumerable)o) { if (!f0) b.Append(','); f0 = false; Write(b, e, x); } b.Append(']'); return; } if (o == null) o = Activator.CreateInstance(t); b.Append('{'); bool first = true; foreach (var f in Conv.Fields(t)) { if (!first) b.Append(','); first = false; Quote(b, f.Name); b.Append(':'); Write(b, f.FieldType, f.GetValue(o)); } b.Append('}'); }
        public static string ToJson(object o) { var b = new StringBuilder(); Write(b, o.GetType(), o); return b.ToString(); }
        static void Ws(string s, ref int i) { while (i < s.Length && char.IsWhiteSpace(s[i])) i++; } static void Need(string s, ref int i, char c) { Ws(s, ref i); if (i >= s.Length || s[i] != c) throw new ArgumentException("JSON parse error at " + i); i++; }
        static object Read(string s, ref int i, Type t)
        {
            Ws(s, ref i); if (i >= s.Length) throw new ArgumentException("JSON parse error: end"); char c = s[i]; if (c == '"') { var v = ReadStr(s, ref i); return t == null || t == typeof(string) ? v : Conv.Scalar(t, v); } if (c == '{') { i++; object o = t != null ? Activator.CreateInstance(t) : null; Ws(s, ref i); if (s[i] == '}') { i++; return o; } while (true) { Ws(s, ref i); string k = ReadStr(s, ref i); Need(s, ref i, ':'); var f = t?.GetField(k); var v = Read(s, ref i, f?.FieldType); f?.SetValue(o, v); Ws(s, ref i); if (s[i] == ',') { i++; continue; } Need(s, ref i, '}'); return o; } }
            if (c == '[') { i++; var e = t != null ? Conv.Elem(t) : null; var l = new List<object>(); Ws(s, ref i); if (s[i] == ']') i++; else while (true) { l.Add(Read(s, ref i, e)); Ws(s, ref i); if (s[i] == ',') { i++; continue; } Need(s, ref i, ']'); break; } return t != null ? Conv.MakeList(t, e, l) : null; } int st = i; while (i < s.Length && ",]} \n\r\t".IndexOf(s[i]) < 0) i++; var w = s.Substring(st, i - st); return t == null || w == "null" ? null : Conv.Scalar(t, w);
        }
        public static T FromJson<T>(string s) { int i = 0; return (T)Read(s, ref i, typeof(T)); }
    }
}
