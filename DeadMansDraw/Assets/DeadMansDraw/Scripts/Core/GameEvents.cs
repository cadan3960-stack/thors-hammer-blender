using System;
namespace DeadMansDraw
{
    /// <summary>Decoupled notifications. Gameplay raises these; missions, UI, audio and reputation listen.</summary>
    public static class GameEvents
    {
        /// <summary>kind, target id, amount. Kinds: kill, collect, inspect, talk, reach, duel, boss, event, hunt, deliver, survive.</summary>
        public static event Action<string, string, int> Progress;
        public static event Action<string> FlagSet;
        public static event Action<string, string> Toast;
        public static event Action LevelLoaded;
        public static event Action<Actor, Hit> ActorHit;
        public static event Action<Actor, Hit> ActorKilled;
        public static event Action<UnityEngine.Vector2, float> Noise;

        public static void RaiseProgress(string kind, string id, int n = 1) { Progress?.Invoke(kind, id, n); }
        public static void RaiseFlag(string f) { FlagSet?.Invoke(f); }
        public static void RaiseToast(string title, string body = "") { Toast?.Invoke(title, body); }
        public static void RaiseLevelLoaded() { LevelLoaded?.Invoke(); }
        public static void RaiseHit(Actor a, Hit h) { ActorHit?.Invoke(a, h); }
        public static void RaiseKilled(Actor a, Hit h) { ActorKilled?.Invoke(a, h); }
        public static void RaiseNoise(UnityEngine.Vector2 p, float radius) { Noise?.Invoke(p, radius); }
        public static void Clear() { Progress = null; FlagSet = null; Toast = null; LevelLoaded = null; ActorHit = null; ActorKilled = null; Noise = null; }
    }
}
