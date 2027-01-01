using System;
using System.IO;
using UnityEngine;
namespace DeadMansDraw
{
    [Serializable] public class SaveHeader { public bool exists, corrupt; public string place = "", when = ""; public int day, money, level; public float playSeconds; }

    /// <summary>
    /// Three manual slots and one autosave slot (index 0). Files are written to a temp path, verified by reading them back,
    /// then swapped in, and the previous file is kept as .bak so an interrupted write never loses progress.
    /// </summary>
    public static class SaveManager
    {
        public const int Slots = 4;
        static string Dir { get { var d = Path.Combine(Application.persistentDataPath, "saves"); Directory.CreateDirectory(d); return d; } }
        static string PathFor(int slot) { return Path.Combine(Dir, "slot" + slot + ".json"); }

        static uint Checksum(string s) { uint h = 2166136261; foreach (char c in s) { h ^= c; h *= 16777619; } return h; }
        public static bool Save(int slot, GameState s)
        {
            try
            {
                string json = JsonUtility.ToJson(s), body = Checksum(json).ToString("x8") + "\n" + json;
                string p = PathFor(slot), tmp = p + ".tmp";
                File.WriteAllText(tmp, body);
                if (File.ReadAllText(tmp) != body) throw new IOException("verification failed");
                if (File.Exists(p)) File.Copy(p, p + ".bak", true);
                File.Copy(tmp, p, true);
                File.Delete(tmp);
                return true;
            }
            catch (Exception e) { Debug.LogError("Save failed: " + e.Message); return false; }
        }
        static GameState Read(string path)
        {
            if (!File.Exists(path)) return null;
            try
            {
                string t = File.ReadAllText(path); int nl = t.IndexOf('\n'); if (nl != 8) return null;
                string json = t.Substring(9);
                if (Checksum(json).ToString("x8") != t.Substring(0, 8)) return null;
                var s = JsonUtility.FromJson<GameState>(json);
                if (s == null || s.version > GameState.Version || !Database.Levels.ContainsKey(s.level)) return null;
                if (s.skills == null || s.skills.Length != 6) s.skills = new int[6];
                return s;
            }
            catch (Exception e) { Debug.LogWarning("Unreadable save " + path + ": " + e.Message); return null; }
        }
        public static GameState Load(int slot) { return Read(PathFor(slot)) ?? Read(PathFor(slot) + ".bak"); }
        public static void Delete(int slot) { foreach (var e in new[] { "", ".bak", ".tmp" }) if (File.Exists(PathFor(slot) + e)) File.Delete(PathFor(slot) + e); }
        public static SaveHeader Header(int slot)
        {
            var h = new SaveHeader(); if (!File.Exists(PathFor(slot))) return h;
            h.exists = true; var s = Load(slot); if (s == null) { h.corrupt = true; return h; }
            h.place = Database.Levels[s.level].displayName; h.day = s.day; h.money = s.money; h.level = s.xpLevel; h.playSeconds = s.playSeconds;
            h.when = File.GetLastWriteTime(PathFor(slot)).ToString("d MMM HH:mm"); return h;
        }
        public static int Newest()
        {
            int best = -1; DateTime t = DateTime.MinValue;
            for (int i = 0; i < Slots; i++) { var p = PathFor(i); if (File.Exists(p) && File.GetLastWriteTimeUtc(p) > t && Load(i) != null) { t = File.GetLastWriteTimeUtc(p); best = i; } }
            return best;
        }
    }
}
