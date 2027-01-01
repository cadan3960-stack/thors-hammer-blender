using System.Collections.Generic;
using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Pooled sound effects with distance falloff and stereo placement, looping ambience, and cross-faded music with ducking.</summary>
    public class AudioManager : MonoBehaviour
    {
        public static AudioManager I; readonly AudioSource[] pool = new AudioSource[20]; AudioSource amb, ambB, musA, musB; string ambName = "", musName = ""; float ambVol = 1, musFade = 1, duck = 1, ambFade = 1; readonly Dictionary<string, AudioClip> clips = new Dictionary<string, AudioClip>(); readonly Dictionary<string, float> last = new Dictionary<string, float>(); public string MusicName { get { return musName; } } public int Missing { get; private set; } string stinger;
        AudioSource Src(bool loop) { var s = gameObject.AddComponent<AudioSource>(); s.playOnAwake = false; s.loop = loop; s.spatialBlend = 0; return s; }
        public void Init() { I = this; for (int i = 0; i < pool.Length; i++) pool[i] = Src(false); amb = Src(true); ambB = Src(true); musA = Src(true); musB = Src(true); }
        AudioClip Clip(string n) { if (clips.TryGetValue(n, out var c)) return c; c = Resources.Load<AudioClip>("Audio/" + n); if (c == null) { Missing++; Debug.LogError("Missing sound " + n); } clips[n] = c; return c; }
        public void Play(string n, float vol = 1, float pitch = 1) { Emit(n, vol, pitch, 0); }
        public void PlayAt(string n, Vector2 p, float vol = 1, float pitch = 1) { float dx = p.x - CameraManager.I.center.x, d = Mathf.Abs(dx); float v = Mathf.Clamp01(1.25f - d / 620); if (v <= .01f) return; Emit(n, vol * v, pitch, Mathf.Clamp(dx / 420, -.8f, .8f)); }
        void Emit(string n, float vol, float pitch, float pan)
        {
            float t = Time.unscaledTime; if (last.TryGetValue(n, out float lt) && t - lt < .03f && t >= lt) return; last[n] = t; var c = Clip("sfx_" + n); if (c == null) return; AudioSource s = null; foreach (var q in pool) if (!q.isPlaying) { s = q; break; } if (s == null) s = pool[Rng.Range(0, pool.Length)]; s.clip = c; s.volume = Mathf.Clamp01(vol) * SettingsManager.S.sfx * SettingsManager.S.master; s.pitch = pitch; s.panStereo = pan; s.Play();
        }
        public void SetAmbience(string n, float vol = 1) { ambVol = vol; n = n ?? ""; if (n == ambName) return; ambName = n; var o = amb; amb = ambB; ambB = o; ambFade = 0; if (n == "") { amb.Stop(); return; } amb.clip = Clip(n); amb.volume = 0; if (amb.clip != null) amb.Play(); }
        /// <summary>Cross-fades to a track; null fades to silence. Non-looping tracks return to the level's music by themselves.</summary>
        public void Music(string n, bool loop = true) { n = n ?? ""; if (n == musName) return; musName = n; var o = musA; musA = musB; musB = o; musFade = 0; if (n == "") { musA.Stop(); return; } musA.clip = Clip(n); musA.loop = loop; musA.volume = 0; stinger = loop ? null : n; if (musA.clip != null) musA.Play(); }
        public bool StingerDone { get { return stinger != null && musName == stinger && !musA.isPlaying; } }
        public void Duck(float to) { duck = to; }
        public void Tick(float dt)
        {
            var s = SettingsManager.S; musFade = Mathf.MoveTowards(musFade, 1, dt * .9f); ambFade = Mathf.MoveTowards(ambFade, 1, dt * .8f); float m = s.music * s.master * duck * .7f; musA.volume = m * musFade; musB.volume = Mathf.Min(musB.volume, m * (1 - musFade)); if (musFade >= 1 && musB.isPlaying) musB.Stop(); float a = s.sfx * s.master * ambVol * .55f; amb.volume = a * ambFade; ambB.volume = Mathf.Min(ambB.volume, a * (1 - ambFade)); if (ambFade >= 1 && ambB.isPlaying) ambB.Stop();
        }
    }
}
