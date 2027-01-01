using System;
using System.IO;
using UnityEngine;
namespace DeadMansDraw
{
    [Serializable]
    public class GameSettings
    {
        public float master = .8f, music = .6f, sfx = .85f, shake = 1f, aimAssist = .6f, brightness = 1f;
        public bool fullscreen = true, subtitleNames = true, highContrast, largeText, slowDuels, gamepad = true, reduceFlash;
        public int width = 1280, height = 720, quality = 2;
        public int[] keys = new int[0];
    }
    public static class SettingsManager
    {
        public static GameSettings S = new GameSettings();
        static string File_ { get { return Path.Combine(Application.persistentDataPath, "settings.json"); } }
        public static void Load()
        {
            try { if (File.Exists(File_)) S = JsonUtility.FromJson<GameSettings>(File.ReadAllText(File_)) ?? new GameSettings(); } catch (Exception e) { Debug.LogWarning("Settings reset: " + e.Message); S = new GameSettings(); }
            GameInput.LoadBindings(S.keys);
        }
        public static void Save()
        {
            S.keys = GameInput.DumpBindings();
            try { File.WriteAllText(File_, JsonUtility.ToJson(S)); } catch (Exception e) { Debug.LogError("Settings not saved: " + e.Message); }
        }
        public static void ApplyVideo()
        {
            Screen.SetResolution(S.width, S.height, S.fullscreen);
            QualitySettings.vSyncCount = 1; Application.targetFrameRate = S.quality == 0 ? 30 : 60;
        }
    }
}
