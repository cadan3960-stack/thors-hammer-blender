using System; using System.Collections.Generic; using System.IO; using System.Linq; using UnityEngine;
/// <summary>Serves the project's own Resources folder to the game. No graphics, no sound.</summary>
class FileHost : IHost
{
    readonly string root; public bool Verbose; public string DataPath { get; }
    public FileHost(string r, string data) { root = r; DataPath = data; Directory.CreateDirectory(data); }
    public byte[] Read(string p) { var f = Path.Combine(root, p); return File.Exists(f) ? File.ReadAllBytes(f) : null; }
    public IEnumerable<string> List(string d) { var f = Path.Combine(root, d); return Directory.Exists(f) ? Directory.GetFiles(f, "*.asset").Select(x => d + "/" + Path.GetFileName(x)) : Enumerable.Empty<string>(); }
    readonly HashSet<string> said = new(); public void Log(string l, string m) { if (said.Add(m)) if (l == "error" || Verbose) Console.WriteLine("  [" + l + "] " + m); }
    public bool TextureSize(string p, out int w, out int h) { w = h = 0; var f = Path.Combine(root, p + ".png"); if (!File.Exists(f)) return false; using var s = File.OpenRead(f); var b = new byte[24]; s.ReadExactly(b, 0, 24); w = b[16] << 24 | b[17] << 16 | b[18] << 8 | b[19]; h = b[20] << 24 | b[21] << 16 | b[22] << 8 | b[23]; return true; }
    public float ClipLength(string p) { var f = Path.Combine(root, p + ".wav"); if (File.Exists(f)) return new FileInfo(f).Length / (float)Math.Max(1, BitConverter.ToInt32(File.ReadAllBytes(f), 28)); f = Path.Combine(root, p + ".ogg"); if (!File.Exists(f)) return 0; var b = File.ReadAllBytes(f); int rate = BitConverter.ToInt32(b, 40); for (int i = b.Length - 14; i > 0; i--) if (b[i] == 'O' && b[i + 1] == 'g' && b[i + 2] == 'g' && b[i + 3] == 'S') return BitConverter.ToInt64(b, i + 6) / (float)rate; return 1; }
    public void PlaySource(AudioSource s) { } public void StopSource(AudioSource s) { } public void UpdateSource(AudioSource s) { } public void Quit() { }
}
