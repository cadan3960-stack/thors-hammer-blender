using System.Collections.Generic;
using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>The front page: sunset, the Stranger, and the six choices.</summary>
    public class TitleScreen : GameScreen
    {
        int newest; public override void OnOpen() { newest = SaveManager.Newest(); } public override bool OnBack() { return false; }
        public override void Draw(float dt)
        {
            if (t < 2.6f && !GameManager.I.titleSeen) { UI.Rect_(0, 0, 640, 360, Color.black); float a = Mathf.Clamp01(t * 1.6f) * Mathf.Clamp01((2.6f - t) * 3); UI.alpha = a; UI.SpriteC("splat0", 320, 180, null, 2.6f); UI.SpriteC("logo", 320, 180); UI.alpha = 1; if (GameInput.Down(Act.Accept) || UI.Click) { GameManager.I.titleSeen = true; GameInput.Consume(Act.Accept); UI.Click = false; } if (t > 2.5f) GameManager.I.titleSeen = true; return; }
            Backdrop(Time.time); UI.Sprite("logo", 12, 8, null, .72f); float x = 236, y = 186; string[] s = { "New Game", "Continue", "Load Game", "Settings", "Credits", "Exit" }; UI.Panel("p_dark", x - 10, y - 10, 148, 162, null, 24, .75f);
            for (int i = 0; i < 6; i++) { bool en = i != 1 && i != 2 || newest >= 0; if (!UI.Button(x, y + i * 24, 128, 22, s[i], en)) continue; switch (i) { case 0: UIManager.I.Open(new SlotScreen(SlotMode.New)); break; case 1: GameManager.I.LoadSlot(newest); break; case 2: UIManager.I.Open(new SlotScreen(SlotMode.Load)); break; case 3: UIManager.I.Open(new SettingsScreen()); break; case 4: UIManager.I.Open(new CreditsScreen()); break; case 5: Application.Quit(); break; } return; }
            UI.Text("body", "v1.0", 6, 342, UI.Dim);
        }
        public static void Backdrop(float time) { UI.Rect_(0, 0, 640, 360, new Color(.05f, .03f, .06f, .12f)); float b = Mathf.Sin(time * .8f) * 1.2f; UI.Sprite("hero", 396, 34 + b); }
    }
    public enum SlotMode { New, Load, Save }
    public class SlotScreen : GameScreen
    {
        readonly SlotMode m; readonly SaveHeader[] h = new SaveHeader[SaveManager.Slots]; int confirm = -1; bool deleting; public SlotScreen(SlotMode mode) { m = mode; } public override void OnOpen() { for (int i = 0; i < h.Length; i++) h[i] = SaveManager.Header(i); }
        public override void Draw(float dt)
        {
            Menu.Dim(); UI.Panel("p_wood", 120, 40, 400, 280); UI.Text("title", m == SlotMode.New ? "New Game" : m == SlotMode.Load ? "Load Game" : "Save Game", 320, 54, UI.Cream, Al.C); int first = m == SlotMode.Load ? 0 : 1; float y = 88; for (int i = first; i < h.Length; i++)
            {
                bool en = m != SlotMode.Load || h[i].exists && !h[i].corrupt; bool go = UI.Row(140, y, 316, 42, en, true); bool f = UI.LastFocused; string nm = i == 0 ? "Autosave" : "Slot " + i; UI.Text("mid", nm, 152, y + 8, f ? UI.White : UI.Cream); if (!h[i].exists) UI.Text("body", "Empty", 444, y + 11, UI.Dim, Al.R); else if (h[i].corrupt) UI.Text("body", "Damaged file", 444, y + 11, UI.Red, Al.R); else { UI.Text("body", h[i].place, 444, y + 3, f ? UI.White : UI.Cream, Al.R); UI.Text("body", "Day " + h[i].day + "   Level " + h[i].level + "   $" + h[i].money + "   " + (int)(h[i].playSeconds / 3600) + "h" + ((int)(h[i].playSeconds / 60) % 60).ToString("00") + "   " + h[i].when, 444, y + 20, UI.Dim, Al.R); }
                if (h[i].exists && i > 0) { if (UI.Button(462, y + 10, 40, 22, confirm == i && deleting ? "Sure?" : "Del")) { if (confirm == i && deleting) { SaveManager.Delete(i); OnOpen(); confirm = -1; } else { confirm = i; deleting = true; } return; } }
                if (go) { if (m == SlotMode.Load) { GameManager.I.LoadSlot(i); return; } if (h[i].exists && (confirm != i || deleting)) { confirm = i; deleting = false; AudioManager.I.Play("ui_error", .5f); } else if (m == SlotMode.New) { GameManager.I.NewGame(i); return; } else { GameManager.I.SaveTo(i); OnOpen(); confirm = -1; } } if (confirm == i && !deleting) UI.Text("body", "Press again to overwrite", 152, y + 27, UI.Red); y += 48;
            }
            if (UI.Button(270, 288, 100, 22, "Back")) UIManager.I.Close(this);
        }
    }
    public static class Menu { public static void Dim(float a = .62f) { UI.Rect_(0, 0, 640, 360, new Color(.04f, .02f, .05f, a)); } }

    public class SettingsScreen : GameScreen
    {
        int tab; int waiting = -1; static readonly int[] res = { 1280, 720, 1366, 768, 1600, 900, 1920, 1080, 2560, 1440, 3840, 2160 }; static readonly Act[] bind = { Act.Left, Act.Right, Act.Up, Act.Down, Act.Jump, Act.Crouch, Act.Dodge, Act.Fire, Act.Aim, Act.Reload, Act.Interact, Act.NextWeapon, Act.PrevWeapon, Act.Throw, Act.Use, Act.Draw, Act.Horse, Act.Run, Act.Inventory, Act.Map, Act.Journal, Act.Pause }; static readonly string[] names = { "Move left", "Move right", "Up / climb", "Down", "Jump", "Crouch", "Dodge roll", "Fire", "Aim", "Reload", "Interact", "Next weapon", "Previous weapon", "Throw", "Use remedy", "Draw / holster", "Whistle for horse", "Walk", "Inventory", "Map", "Journal", "Pause" };
        public override bool OnBack() { if (waiting >= 0) return false; SettingsManager.Save(); return true; } static float V(float v, int d) { return Mathf.Clamp01(Mathf.Round((v + d * .1f) * 10) / 10); } static string B(bool b) { return b ? "On" : "Off"; }
        public override void Draw(float dt)
        {
            Menu.Dim(.75f); UI.Panel("p_wood", 90, 20, 460, 322); UI.Text("title", "Settings", 320, 30, UI.Cream, Al.C); string[] tabs = { "Audio", "Video", "Gameplay", "Controls" }; for (int i = 0; i < 4; i++) if (UI.Tab(112 + i * 106, 60, 98, tabs[i], tab == i)) { tab = i; waiting = -1; } if (waiting < 0) { if (GameInput.Down(Act.TabL)) tab = (tab + 3) % 4; if (GameInput.Down(Act.TabR)) tab = (tab + 1) % 4; } var s = SettingsManager.S; float x = 124, y = 90, w = 392; int d;
            if (tab == 0) { if ((d = UI.Stepper(x, y, w, "Master volume", "", s.master)) != 0) s.master = V(s.master, d); if ((d = UI.Stepper(x, y + 22, w, "Music", "", s.music)) != 0) s.music = V(s.music, d); if ((d = UI.Stepper(x, y + 44, w, "Effects and ambience", "", s.sfx)) != 0) { s.sfx = V(s.sfx, d); AudioManager.I.Play("shot_rev", .6f); } }
            else if (tab == 1) { int cur = 0; for (int i = 0; i < res.Length; i += 2) if (res[i] == s.width) cur = i; if ((d = UI.Stepper(x, y, w, "Resolution", s.width + " x " + s.height)) != 0) { cur = (cur + d * 2 + res.Length) % res.Length; s.width = res[cur]; s.height = res[cur + 1]; SettingsManager.ApplyVideo(); } if (UI.Stepper(x, y + 22, w, "Full screen", B(s.fullscreen)) != 0) { s.fullscreen = !s.fullscreen; SettingsManager.ApplyVideo(); } if (UI.Stepper(x, y + 44, w, "Frame rate", s.quality == 0 ? "30" : "60") != 0) { s.quality = s.quality == 0 ? 2 : 0; SettingsManager.ApplyVideo(); } if ((d = UI.Stepper(x, y + 66, w, "Brightness", "", (s.brightness - .7f) / .6f)) != 0) s.brightness = Mathf.Clamp(s.brightness + d * .06f, .7f, 1.3f); if ((d = UI.Stepper(x, y + 88, w, "Camera shake", "", s.shake)) != 0) s.shake = V(s.shake, d); if (UI.Stepper(x, y + 110, w, "Reduce flashes", B(s.reduceFlash)) != 0) s.reduceFlash = !s.reduceFlash; }
            else if (tab == 2) { if ((d = UI.Stepper(x, y, w, "Aim assist (controller)", "", s.aimAssist)) != 0) s.aimAssist = V(s.aimAssist, d); if (UI.Stepper(x, y + 22, w, "Slower duels", B(s.slowDuels)) != 0) s.slowDuels = !s.slowDuels; if (UI.Stepper(x, y + 44, w, "Large dialogue text", B(s.largeText)) != 0) s.largeText = !s.largeText; if (UI.Stepper(x, y + 66, w, "Show health number", B(s.highContrast)) != 0) s.highContrast = !s.highContrast; if (UI.Stepper(x, y + 88, w, "Controller", B(s.gamepad)) != 0) s.gamepad = !s.gamepad; UI.Block("body", "Slower duels widens the reaction window by a third and slows the sight. It does not change rewards.", x + 8, y + 118, w - 16, UI.Dim); }
            else Controls(x, y); if (waiting < 0 && UI.Button(270, 312, 100, 22, "Done")) { SettingsManager.Save(); UIManager.I.Close(this); }
        }
        void Controls(float x, float y)
        {
            if (waiting >= 0) { if (t > .15f) foreach (KeyCode k in System.Enum.GetValues(typeof(KeyCode))) { if (k == KeyCode.None || k >= KeyCode.JoystickButton0) continue; if (Input.GetKeyDown(k)) { if (k != KeyCode.Escape) GameInput.Rebind(bind[waiting], k); waiting = -1; for (int i = 0; i < 26; i++) GameInput.Consume((Act)i); return; } } }
            for (int i = 0; i < bind.Length; i++) { float cx = x + i / 11 * 200, cy = y + i % 11 * 17.5f; if (waiting >= 0) { UI.Text("body", names[i], cx + 6, cy, waiting == i ? UI.Gold : UI.Dim); UI.Text("body", waiting == i ? "press a key" : GameInput.KeyName(GameInput.Key(bind[i])), cx + 182, cy, waiting == i ? UI.Gold : UI.Dim, Al.R); continue; } bool go = UI.Row(cx, cy, 192, 17); UI.Text("body", names[i], cx + 6, cy, UI.LastFocused ? UI.White : UI.Cream); UI.Text("body", GameInput.KeyName(GameInput.Key(bind[i])), cx + 182, cy, UI.Gold, Al.R); if (go) { waiting = i; t = 0; return; } } if (waiting < 0) { if (UI.Button(390, 312, 120, 22, "Reset controls")) GameInput.ResetBindings(); }
        }
    }
    public class CreditsScreen : GameScreen
    {
        public static readonly string[] Lines = { "DEAD MAN'S DRAW", "", "An original tale of the frontier", "", "Design, writing, code, art and sound", "created for this project", "", "Typefaces", "Rye (c) Sorkin Type Co", "Jersey 10 and Jersey 15 (c) The Soft Type Project Authors", "SIL Open Font License 1.1", "", "All other art, music and effects are generated", "from source code included with the game", "", "For everyone who ever waited for the bell" };
        public override void Draw(float dt) { Menu.Dim(.8f); float y = 340 - t * 22; if (y < -Lines.Length * 20 - 20) t = 0; for (int i = 0; i < Lines.Length; i++) { float yy = y + i * 20; if (yy < 20 || yy > 320) continue; UI.alpha = Mathf.Clamp01(Mathf.Min(yy - 20, 320 - yy) / 30); UI.Text(i == 0 ? "title" : "body", Lines[i], 320, yy, i == 0 ? UI.Gold : UI.Cream, Al.C); } UI.alpha = 1; if (UI.Button(270, 332, 100, 22, "Back")) UIManager.I.Close(this); }
    }
    public class PauseScreen : GameScreen
    {
        public override void Draw(float dt)
        {
            Menu.Dim(.55f); UI.Panel("p_wood", 230, 54, 180, 252); UI.Text("title", "Paused", 320, 66, UI.Cream, Al.C); string[] s = { "Resume", "Inventory", "Journal", "Map", "Save Game", "Load Game", "Settings", "Main Menu" }; for (int i = 0; i < s.Length; i++) { bool en = i != 4 || GameManager.I.CanSave; if (!UI.Button(250, 98 + i * 24, 140, 22, s[i], en)) continue; switch (i) { case 0: UIManager.I.Close(this); break; case 1: UIManager.I.Open(new BookScreen(0)); break; case 2: UIManager.I.Open(new BookScreen(3)); break; case 3: UIManager.I.Open(new MapScreen()); break; case 4: UIManager.I.Open(new SlotScreen(SlotMode.Save)); break; case 5: UIManager.I.Open(new SlotScreen(SlotMode.Load)); break; case 6: UIManager.I.Open(new SettingsScreen()); break; case 7: GameManager.I.AutoSave(); GameManager.I.ToTitle(); break; } return; } if (!GameManager.I.CanSave) UI.Text("body", "You can't save in a fight.", 320, 308, UI.Dim, Al.C);
        }
    }
    public class GameOverScreen : GameScreen
    {
        readonly string why; public GameOverScreen(string w) { why = w; } public override bool OnBack() { return false; }
        public override void Draw(float dt) { UI.Rect_(0, 0, 640, 360, new Color(.07f, .01f, .02f, Mathf.Min(.84f, t))); UI.alpha = Mathf.Clamp01(t - .3f); UI.SpriteC("splat2", 320, 110, null, 2.2f); UI.Text("huge", "YOU ARE DEAD", 320, 88, UI.Cream, Al.C); UI.Text("body", why, 320, 134, UI.Dim, Al.C); UI.alpha = 1; if (t < .9f) return; if (UI.Button(250, 186, 140, 24, "Get up")) { GameManager.I.Retry(); return; } if (UI.Button(250, 214, 140, 24, "Load Game", SaveManager.Newest() >= 0)) { UIManager.I.Open(new SlotScreen(SlotMode.Load)); return; } if (UI.Button(250, 242, 140, 24, "Main Menu")) GameManager.I.ToTitle(); }
    }
    /// <summary>Closing pages. The epilogue reads the save: who was spared, what was paid, how you dealt.</summary>
    public class EndingScreen : GameScreen
    {
        readonly List<string> p = new List<string>(); int i; public override bool OnBack() { return false; }
        public override void OnOpen() { var s = GameManager.I.state; p.Add("The Ledger burned in the yard at Mercy. It took most of an hour. It was a thick book."); p.Add(s.Has("truth_told") ? "Evangeline Marsh kept the page with her husband's name on it. She rode north at first light and did not look back, and you did not ask her to." : s.Has("widow_spared") ? "Evangeline Marsh lived. Somewhere north of the ridge there is a woman who still believes the wrong thing about you." : "There is a second grave beside the first now, on the ridge. You dug that one yourself."); p.Add(s.honor >= 15 ? "Dusty Creek took the wanted boards down and used the lumber to mend the school. Odie says they still tell it wrong at the bar. They make you taller." : s.honor <= -12 ? "Dusty Creek got its land back. Nobody thanked you to your face. Mothers still call their children in when you pass." : "Dusty Creek got its land back. Folk nod when you pass, which is more than they used to."); if (s.horse.owned) p.Add("You had a horse called " + s.horse.name + " and " + s.money + " dollars, and no name on any list."); else p.Add("You had " + s.money + " dollars and good boots, and no name on any list."); p.Add("As for plot nineteen, somebody filled it in. They left the headstone.\n\nYou thought you might need it, some day. Not soon."); }
        public override void Draw(float dt) { UI.Rect_(0, 0, 640, 360, new Color(.03f, .02f, .03f, Mathf.Min(1, t))); if (i >= p.Count) { var s = GameManager.I.state; UI.SpriteC("logo", 320, 96, null, .7f); string[] a = { "Days", "Duels won", "Best draw", "Men who won't be back", "Taken alive", "Standing" }, b = { s.day.ToString(), s.duelsWon.ToString(), s.bestReactionMs < 9999 ? s.bestReactionMs + " ms" : "-", s.kills.ToString(), s.captures.ToString(), ReputationManager.HonorName(s.honor) }; for (int k = 0; k < 6; k++) { UI.Text("body", a[k], 230, 186 + k * 17, UI.Dim); UI.Text("body", b[k], 410, 186 + k * 17, UI.Cream, Al.R); } if (UI.Button(170, 304, 140, 24, "Keep riding")) { GameManager.I.AfterEnding(); return; } if (UI.Button(330, 304, 140, 24, "Main Menu")) GameManager.I.ToTitle(); return; } float k0 = Mathf.Clamp01((t - .6f) * 1.2f); UI.alpha = k0; UI.Block("mid", p[i], 120, 130, 400, UI.Cream, Al.C); UI.alpha = 1; if (t > 1.6f) { UI.Hint(320, 318, Act.Accept, "", Al.C); if (GameInput.Down(Act.Accept) || UI.Click) { i++; t = .5f; } } }
    }
}
