using System.Collections.Generic;
using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Plays DialogueData scripts: typed-out lines with portraits, conditional jumps, choices, and commands.</summary>
    public class DialogueManager
    {
        public static DialogueManager I; public bool Active { get; private set; } public string speaker = "", text = "", face = ""; public float shown; public readonly List<string> choices = new List<string>(); readonly List<string> targets = new List<string>(); string[] lines; int pc; NPCController npc; readonly Dictionary<string, int> labels = new Dictionary<string, int>(); string id; float lineT, voiceT; int voice; string lastLine = "", lastSpeaker = ""; public string caption; public bool document; System.Action onEnd; string inspectId;
        public static readonly List<string> Errors = new List<string>();
        static readonly Dictionary<string, string> speakers = new Dictionary<string, string>();
        public void Caption(string s) { if (string.IsNullOrEmpty(s)) { caption = null; speaker = ""; face = ""; return; } Parse(s, out speaker, out caption); FaceFor(speaker); AudioManager.I.Play("voice" + voice, .5f); }
        void Parse(string s, out string who, out string line) { int c = s.IndexOf(':'); if (c > 0 && c < 26) { who = s.Substring(0, c).Trim(); line = s.Substring(c + 1).Trim(); } else { who = ""; line = s; } }
        void FaceFor(string n)
        {
            face = ""; voice = 1; if (n == "Rook") { face = "face_rook"; voice = 0; return; } if (npc != null && (n == npc.displayName || n == npc.displayName.Split(' ')[0])) { face = "face_" + npc.who.sprite; voice = npc.who.voice; return; } foreach (var c in Database.Characters.Values) if (c.displayName == n || c.displayName.EndsWith(" " + n) || c.displayName.StartsWith(n + " ")) { face = "face_" + c.sprite; voice = c.voice; return; }
        }
        public void Begin(string id, NPCController n)
        {
            if (!Database.Dialogues.TryGetValue(id, out var d)) { Errors.Add("missing dialogue " + id); Debug.LogError("No dialogue " + id); return; } if (Active) End(); this.id = id; npc = n; lines = d.script.Replace("\r", "").Split('\n'); labels.Clear(); for (int i = 0; i < lines.Length; i++) { lines[i] = lines[i].Trim(); if (lines[i].StartsWith(":")) labels[lines[i].Substring(1).Trim()] = i; } pc = 0; lastLine = lastSpeaker = ""; Active = true; document = false; inspectId = null; if (n != null) n.SetTalking(true); WorldManager.I.player.Freeze(); WorldManager.I.player.combat.Holster(true); if (n != null) WorldManager.I.player.facing = n.body.pos.x > WorldManager.I.player.body.pos.x ? 1 : -1; Step();
        }
        /// <summary>A narrated observation or a document. Raises an inspect event once, when closed.</summary>
        public void Say(string t, string inspect) { if (Active) End(); npc = null; lines = (t ?? "").Split('~'); labels.Clear(); pc = 0; Active = true; document = true; inspectId = inspect; WorldManager.I.player.Freeze(); AudioManager.I.Play("page", .6f); Step(); }
        void Jump(string l) { if (l == "end") { pc = lines.Length; return; } if (!labels.TryGetValue(l, out pc)) { Errors.Add(id + ": missing label " + l); Debug.LogError(id + ": missing label " + l); pc = lines.Length; } }
        void Step()
        {
            choices.Clear(); targets.Clear(); for (int guard = 0; guard < 500; guard++)
            {
                if (pc >= lines.Length) { End(); return; } string l = lines[pc++]; if (l == "" || l[0] == ':' || l[0] == '#') continue;
                if (l[0] == '?') { int a = l.LastIndexOf("->"); if (a < 0) { Errors.Add(id + ": bad jump " + l); continue; } if (ScriptRunner.Check(l.Substring(1, a - 1).Trim())) Jump(l.Substring(a + 2).Trim()); continue; }
                if (l.StartsWith("->")) { Jump(l.Substring(2).Trim()); continue; } if (l[0] == '!') { ScriptRunner.Run(l.Substring(1)); continue; }
                if (l[0] == '*') { pc--; while (pc < lines.Length && lines[pc].StartsWith("*")) { var c = lines[pc++]; int a = c.LastIndexOf("->"); string tgt = a < 0 ? "end" : c.Substring(a + 2).Trim(), body = a < 0 ? c.Substring(1) : c.Substring(1, a - 1); int bar = body.IndexOf('|'); if (bar > 0) { if (!ScriptRunner.Check(body.Substring(bar + 1).Trim())) continue; body = body.Substring(0, bar); } choices.Add(body.Trim()); targets.Add(tgt); } if (choices.Count == 0) continue; text = lastLine; speaker = lastSpeaker; FaceFor(speaker); shown = text.Length + 1; return; }
                Parse(l, out speaker, out text); if (document) { text = l; speaker = ""; } FaceFor(speaker); if (speaker == "" && !document) { face = ""; } text = Expand(text); lastLine = text; lastSpeaker = speaker; shown = 0; lineT = 0;
                // a choice directly after a line is shown together with it
                if (pc < lines.Length && lines[pc].StartsWith("*")) { string sp = speaker, tx = text, fc = face; int vo = voice; Step(); speaker = sp; text = tx; face = fc; voice = vo; } return;
            }
        }
        static string Expand(string s) { if (s.IndexOf('{') < 0) return s; foreach (Act k in System.Enum.GetValues(typeof(Act))) s = s.Replace("{" + k + "}", GameInput.Label(k)); var g = GameManager.I.state; return s.Replace("{horse}", g.horse.name).Replace("{money}", g.money.ToString()).Replace("{fine}", g.bountyOnHead.ToString()).Replace("{days}", g.day.ToString()).Replace("{wins}", g.duelsWon.ToString()); }
        public bool Typing { get { return shown < text.Length; } }
        public void Tick(float dt)
        {
            if (!Active) return; lineT += dt; if (Typing) { shown += dt * 52; voiceT -= dt; if (voiceT <= 0 && !document && speaker != "") { voiceT = Rng.Range(.07f, .12f); AudioManager.I.Play("voice" + voice, .28f, Rng.Range(.9f, 1.12f)); } }
            bool go = GameInput.Down(Act.Accept) || GameInput.Down(Act.Interact) || (choices.Count == 0 && UI.Click); if (go && Typing && text != "") { shown = text.Length + 1; GameInput.Consume(Act.Accept); GameInput.Consume(Act.Interact); return; } if (choices.Count == 0 && go && lineT > .12f) { GameInput.Consume(Act.Accept); GameInput.Consume(Act.Interact); Step(); }
        }
        public void Choose(int i) { if (Typing && text != "") { shown = text.Length + 1; return; } if (i < 0 || i >= targets.Count) return; AudioManager.I.Play("ui_ok", .6f); string t = targets[i]; choices.Clear(); Jump(t); Step(); }
        void End()
        {
            Active = false; text = speaker = face = ""; choices.Clear(); var n = npc; npc = null; if (n != null) { n.SetTalking(false); } string ins = inspectId; inspectId = null; GameInput.Consume(Act.Interact); if (n != null) GameEvents.RaiseProgress("talk", n.id); if (!string.IsNullOrEmpty(ins)) { var s = GameManager.I.state; if (!s.Has("i:" + ins)) { s.flags.Add("i:" + ins); GameEvents.RaiseProgress("inspect", ins); GameEvents.RaiseFlag("i:" + ins); } } ScriptRunner.Flush();
        }
        public void Abort() { Active = false; npc = null; caption = null; text = speaker = face = ""; choices.Clear(); ScriptRunner.Clear(); }
    }
}
