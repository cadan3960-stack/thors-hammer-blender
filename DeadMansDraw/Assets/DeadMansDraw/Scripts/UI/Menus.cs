using System.Collections.Generic;
using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>The front page: sunset, the Stranger, and the signpost.</summary>
    public class TitleScreen : GameScreen
    {
        int newest; public override void OnOpen() { newest = SaveManager.Newest(); if (newest >= 0) UI.SetFocus(1); } public override bool OnBack() { return false; }
        public override void Draw(float dt)
        {
            if (t < 2.6f && !GameManager.I.titleSeen) { UI.Rect_(UI.L, 0, UI.FW, 360, Color.black); float a = Mathf.Clamp01(t * 1.6f) * Mathf.Clamp01((2.6f - t) * 3); UI.alpha = a; UI.SpriteC("splat0", 320, 180, null, 2.6f); UI.SpriteC("logo", 320, 180); UI.alpha = 1; if (GameInput.Down(Act.Accept) || UI.Click) { GameManager.I.titleSeen = true; GameInput.Consume(Act.Accept); UI.Click = false; } if (t > 2.5f) GameManager.I.titleSeen = true; return; }
            Backdrop(Time.time); float lx = UI.L + Mathf.Max(8, (UI.FW - 640) * .22f); UI.Sprite("logo", lx, 4, null, .74f); float cx = lx + 160, y = 172; for (int i = 0; i < 3; i++) UI.Sprite("k_post", cx - 10, y - 4 + i * 78); string[] s = { "New Game", "Continue", "Load Game", "Settings", "Credits", "Exit" };
            for (int i = 0; i < 6; i++) { bool en = i != 1 && i != 2 || newest >= 0; if (!UI.Plank(i, cx, y + i * 29.5f, 172, s[i], en)) continue; switch (i) { case 0: UIManager.I.Open(new SlotScreen(SlotMode.New)); break; case 1: GameManager.I.LoadSlot(newest); break; case 2: UIManager.I.Open(new SlotScreen(SlotMode.Load)); break; case 3: UIManager.I.Open(new SettingsScreen()); break; case 4: UIManager.I.Open(new CreditsScreen()); break; case 5: Application.Quit(); break; } return; }
            UI.Text("body", "v2.0", UI.R - 8, 339, new Color(.9f, .8f, .64f, .7f), Al.R);
        }
        public static void Backdrop(float time) { UI.Panel("k_vig", UI.L, 0, UI.FW, 360, new Color(.04f, .02f, .05f, .7f), 80); float b = Mathf.Sin(time * .8f) * 1.2f; UI.Sprite("hero", UI.R - 262 - Mathf.Max(0, UI.FW - 640) * .14f, 32 + b); }
    }
    public enum SlotMode { New, Load, Save }
    public class SlotScreen : GameScreen
    {
        readonly SlotMode m; SaveHeader[] h; int confirm = -1; bool deleting; public SlotScreen(SlotMode mode) { m = mode; } public override void OnOpen() { h = new SaveHeader[4]; for (int i = 0; i < 4; i++) h[i] = SaveManager.Header(i); if (m == SlotMode.New) UI.SetFocus(0); }
        public override void Draw(float dt)
        {
            Menu.Dim(.72f); UI.Board(112, 34, 416, 300, m == SlotMode.New ? "New Game" : m == SlotMode.Load ? "Load Game" : "Save Game"); float y = 72; for (int i = m == SlotMode.Load ? 0 : 1; i < 4; i++)
            {
                bool en = m != SlotMode.Load || h[i].exists && !h[i].corrupt; bool go = UI.Row(134, y, 314, 46, en, true); bool f = UI.LastFocused; UI.Text("head", i == 0 ? "Autosave" : "Slot " + i, 150, y + 7, f ? UI.White : en ? UI.Gold : UI.Dim); if (!h[i].exists) UI.Text("body", "Empty", 436, y + 13, UI.Dim, Al.R); else if (h[i].corrupt) UI.Text("body", "Damaged file", 436, y + 13, UI.Red, Al.R); else { UI.Text("body", h[i].place, 436, y + 4, f ? UI.White : UI.Cream, Al.R); UI.Text("body", "Day " + h[i].day + "   Level " + h[i].level + "   $" + h[i].money + "   " + (int)(h[i].playSeconds / 3600) + "h" + ((int)(h[i].playSeconds / 60) % 60).ToString("00") + "   " + h[i].when, 436, y + 22, new Color(.78f, .68f, .56f), Al.R); }
                if (h[i].exists && i > 0) { if (UI.Button(454, y + 11, 50, 24, confirm == i && deleting ? "Sure?" : "Delete")) { if (confirm == i && deleting) { SaveManager.Delete(i); OnOpen(); confirm = -1; } else { confirm = i; deleting = true; } return; } }
                if (go) { if (m == SlotMode.Load) { GameManager.I.LoadSlot(i); return; } if (h[i].exists && (confirm != i || deleting)) { confirm = i; deleting = false; AudioManager.I.Play("ui_error", .5f); } else if (m == SlotMode.New) { GameManager.I.NewGame(i); return; } else { GameManager.I.SaveTo(i); OnOpen(); confirm = -1; } } if (confirm == i && !deleting) UI.Text("body", "Again to overwrite", 150, y + 25, UI.Red); y += 52;
            }
            if (UI.Button(264, 294, 112, 24, "Back")) UIManager.I.Close(this);
        }
    }
    public static class Menu { public static void Dim(float a = .62f) { UI.Rect_(UI.L, 0, UI.FW, 360, new Color(.05f, .02f, .05f, a)); UI.Panel("k_vig", UI.L, 0, UI.FW, 360, new Color(0, 0, 0, .8f), 80); } }

    public class SettingsScreen : GameScreen
    {
        int tab; int waiting = -1; static readonly int[] res = { 1280, 720, 1366, 768, 1600, 900, 1920, 1080, 2560, 1440, 3840, 2160 }; static readonly Act[] bind = { Act.Left, Act.Right, Act.Up, Act.Down, Act.Jump, Act.Crouch, Act.Dodge, Act.Fire, Act.Aim, Act.Reload, Act.Interact, Act.NextWeapon, Act.PrevWeapon, Act.Throw, Act.Use, Act.Draw, Act.Sight, Act.Horse, Act.Run, Act.Inventory, Act.Map, Act.Journal, Act.Pause }; static readonly string[] names = { "Move left", "Move right", "Up / climb", "Down", "Jump", "Crouch", "Dodge roll", "Fire", "Hold facing", "Reload", "Interact", "Next weapon", "Previous weapon", "Throw", "Use remedy", "Draw / holster", "Dead Man's Sight", "Whistle for horse", "Walk", "Saddlebag", "Map", "Journal", "Pause" };
        public override bool OnBack() { if (waiting >= 0) return false; SettingsManager.Save(); return true; } static float V(float v, int d) { return Mathf.Clamp01(Mathf.Round((v + d * .1f) * 10) / 10); } static string B(bool b) { return b ? "On" : "Off"; }
        public override void Draw(float dt)
        {
            Menu.Dim(.75f); UI.Board(80, 18, 480, 330, "Settings"); int was = tab; UI.inputOn &= waiting < 0; tab = UI.Tabs(106, 52, 430, new[] { "Sound", "Picture", "Game", "Controls" }, tab); if (was != tab) waiting = -1; var s = SettingsManager.S; float x = 112, y = 90, w = 416; int d;
            if (tab == 0) { if ((d = UI.Stepper(x, y, w, "Master volume", "", s.master)) != 0) s.master = V(s.master, d); if ((d = UI.Stepper(x, y + 26, w, "Music", "", s.music)) != 0) s.music = V(s.music, d); if ((d = UI.Stepper(x, y + 52, w, "Effects and ambience", "", s.sfx)) != 0) { s.sfx = V(s.sfx, d); AudioManager.I.Play("shot_rev", .6f); } }
            else if (tab == 1) { int cur = 0; for (int i = 0; i < res.Length; i += 2) if (res[i] == s.width) cur = i; if ((d = UI.Stepper(x, y, w, "Resolution", s.width + " x " + s.height)) != 0) { cur = (cur + d * 2 + res.Length) % res.Length; s.width = res[cur]; s.height = res[cur + 1]; SettingsManager.ApplyVideo(); } if (UI.Stepper(x, y + 26, w, "Full screen", B(s.fullscreen)) != 0) { s.fullscreen = !s.fullscreen; SettingsManager.ApplyVideo(); } if (UI.Stepper(x, y + 52, w, "Frame rate", s.quality == 0 ? "30" : "60") != 0) { s.quality = s.quality == 0 ? 2 : 0; SettingsManager.ApplyVideo(); } if ((d = UI.Stepper(x, y + 78, w, "Brightness", "", (s.brightness - .7f) / .6f)) != 0) s.brightness = Mathf.Clamp(s.brightness + d * .06f, .7f, 1.3f); if ((d = UI.Stepper(x, y + 104, w, "Camera shake", "", s.shake)) != 0) s.shake = V(s.shake, d); if (UI.Stepper(x, y + 130, w, "Reduce flashes", B(s.reduceFlash)) != 0) s.reduceFlash = !s.reduceFlash; }
            else if (tab == 2) { if (UI.Stepper(x, y, w, "Slower duels", B(s.slowDuels)) != 0) s.slowDuels = !s.slowDuels; if (UI.Stepper(x, y + 26, w, "Large dialogue text", B(s.largeText)) != 0) s.largeText = !s.largeText; if (UI.Stepper(x, y + 52, w, "Show health number", B(s.highContrast)) != 0) s.highContrast = !s.highContrast; if (UI.Stepper(x, y + 78, w, "Controller", B(s.gamepad)) != 0) s.gamepad = !s.gamepad; UI.Inset(x, y + 116, w, 64); UI.Block("body", "Slower duels widens the reaction window by a third and slows the sight. It does not change rewards.", x + 18, y + 130, w - 36, UI.Cream); }
            else Controls(x, y); if (waiting < 0 && UI.Button(tab == 3 ? 190 : 264, 308, 112, 24, "Done")) { SettingsManager.Save(); UIManager.I.Close(this); }
        }
        void Controls(float x, float y)
        {
            if (waiting >= 0) { if (t > .15f) foreach (KeyCode k in System.Enum.GetValues(typeof(KeyCode))) { if (k == KeyCode.None || k >= KeyCode.JoystickButton0) continue; if (Input.GetKeyDown(k)) { if (k != KeyCode.Escape) GameInput.Rebind(bind[waiting], k); waiting = -1; for (int i = 0; i < GameInput.Count; i++) GameInput.Consume((Act)i); return; } } }
            for (int i = 0; i < bind.Length; i++) { float cx = x + i / 12 * 210, cy = y - 8 + i % 12 * 18.5f; if (waiting >= 0) { UI.Text("body", names[i], cx + 8, cy, waiting == i ? UI.Gold : UI.Dim); UI.Text("body", waiting == i ? "press a key" : GameInput.KeyName(GameInput.Key(bind[i])), cx + 196, cy, waiting == i ? UI.Gold : UI.Dim, Al.R); continue; } bool go = UI.Row(cx, cy, 206, 18); UI.Text("body", names[i], cx + 8, cy - .5f, UI.LastFocused ? UI.White : UI.Cream); UI.Text("body", GameInput.KeyName(GameInput.Key(bind[i])), cx + 196, cy - .5f, UI.Gold, Al.R); if (go) { waiting = i; t = 0; return; } } if (waiting < 0) { if (UI.Button(330, 308, 130, 24, "Reset controls")) GameInput.ResetBindings(); }
        }
    }
    public class CreditsScreen : GameScreen
    {
        public static readonly string[] Lines = { "DEAD MAN'S DRAW", "", "An original tale of the frontier", "", "Design, writing, code, art and sound", "created for this project", "", "Typefaces", "Rye (c) Sorkin Type Co", "Jersey 10 and Jersey 15 (c) The Soft Type Project Authors", "SIL Open Font License 1.1", "", "All other art, music and effects are generated", "from source code included with the game", "", "For everyone who ever waited for the bell" };
        public override void Draw(float dt) { Menu.Dim(.8f); UI.SpriteC("k_orn", 320, 16); float y = 340 - t * 22; if (y < -Lines.Length * 20 - 20) t = 0; for (int i = 0; i < Lines.Length; i++) { float yy = y + i * 20; if (yy < 24 || yy > 318) continue; UI.alpha = Mathf.Clamp01(Mathf.Min(yy - 24, 318 - yy) / 30); UI.Text(i == 0 ? "title" : "body", Lines[i], 320, yy, i == 0 ? UI.Gold : UI.Cream, Al.C); } UI.alpha = 1; if (UI.Button(264, 330, 112, 24, "Back")) UIManager.I.Close(this); }
    }
    public class PauseScreen : GameScreen
    {
        static readonly string[] s = { "Resume", "Saddlebag", "Journal", "Map", "Save Game", "Load Game", "Settings", "Main Menu" }, icons = { null, "ic_bag", "ic_ledger", "ic_map", "ic_doc", "ic_hour", "ic_key", "ic_skull" };
        public override void Draw(float dt)
        {
            Menu.Dim(.55f); UI.Board(96, 40, 448, 288, "Paused"); for (int i = 0; i < s.Length; i++) { bool en = i != 4 || GameManager.I.CanSave; if (!UI.Button(120, 78 + i * 28, 168, 25, s[i], en, "body", Al.L, icons[i])) continue; switch (i) { case 0: UIManager.I.Close(this); break; case 1: UIManager.I.Open(new BookScreen(0)); break; case 2: UIManager.I.Open(new BookScreen(3)); break; case 3: UIManager.I.Open(new MapScreen()); break; case 4: UIManager.I.Open(new SlotScreen(SlotMode.Save)); break; case 5: UIManager.I.Open(new SlotScreen(SlotMode.Load)); break; case 6: UIManager.I.Open(new SettingsScreen()); break; case 7: GameManager.I.AutoSave(); GameManager.I.ToTitle(); break; } return; }
            var g = GameManager.I.state; UI.Inset(304, 78, 216, 221); UI.Head(412, 88, WorldManager.I.level.displayName); string[] a = { "Day " + g.day, "Level " + g.xpLevel, "Money", "Feats", "Stories finished", "Holdings pay", "Best chain", "Time in the saddle" }, b = { ((int)g.clock).ToString("00") + ":" + ((int)(g.clock % 1 * 60)).ToString("00"), DuelManager.Rank(g.duelRating), "$" + g.money, Challenges.Done + " / " + Challenges.All.Length * 3, g.missions.FindAll(m => m.done && !Database.Missions[m.id].hidden).Count.ToString(), "$" + Holdings.Daily + " a day", g.bestChain > 1 ? "x" + g.bestChain : "-", (int)(g.playSeconds / 3600) + "h " + ((int)(g.playSeconds / 60) % 60).ToString("00") + "m" }; for (int i = 0; i < a.Length; i++) { UI.Text("body", a[i], 322, 112 + i * 20, UI.Dim); UI.Text("body", b[i], 502, 112 + i * 20, UI.Cream, Al.R); } if (!GameManager.I.CanSave) UI.Text("body", "You can't save in a fight.", 412, 276, UI.Red, Al.C);
        }
    }
    public class GameOverScreen : GameScreen
    {
        readonly string why; public GameOverScreen(string w) { why = w; } public override bool OnBack() { return false; }
        public override void Draw(float dt) { UI.Rect_(UI.L, 0, UI.FW, 360, new Color(.07f, .01f, .02f, Mathf.Min(.84f, t))); UI.Panel("k_vig", UI.L, 0, UI.FW, 360, new Color(.3f, 0, 0, Mathf.Min(1, t)), 80); UI.alpha = Mathf.Clamp01(t - .3f); float pop = 1 + Mathf.Max(0, .8f - t) * 1.2f; UI.Strip("k_brush", 320 - 210 * pop, 74, 420 * pop, 36, null, 70 * pop); UI.Text("huge", "YOU ARE DEAD", 320, 86, UI.Cream, Al.C); UI.Text("body", why, 320, 150, UI.Cream, Al.C); UI.SpriteC("k_orn", 320, 176); UI.alpha = 1; if (t < .9f) return; if (UI.Plank(0, 320, 192, 190, "Get up")) { GameManager.I.Retry(); return; } if (UI.Plank(1, 320, 224, 190, "Load Game", SaveManager.Newest() >= 0)) { UIManager.I.Open(new SlotScreen(SlotMode.Load)); return; } if (UI.Plank(2, 320, 256, 190, "Main Menu")) GameManager.I.ToTitle(); }
    }
    /// <summary>Closing pages. The epilogue reads the save: who was spared, what was paid, how you dealt.</summary>
    public class EndingScreen : GameScreen
    {
        readonly List<string> p = new List<string>(); int i; public override bool OnBack() { return false; }
        public override void OnOpen() { var s = GameManager.I.state; p.Add("The Ledger burned in the yard at Mercy. It took most of an hour. It was a thick book."); p.Add(s.Has("truth_told") ? "Evangeline Marsh kept the page with her husband's name on it. She rode north at first light and did not look back, and you did not ask her to." : s.Has("widow_spared") ? "Evangeline Marsh lived. Somewhere north of the ridge there is a woman who still believes the wrong thing about you." : "There is a second grave beside the first now, on the ridge. You dug that one yourself."); p.Add(s.honor >= 15 ? "Dusty Creek took the wanted boards down and used the lumber to mend the school. Odie says they still tell it wrong at the bar. They make you taller." : s.honor <= -12 ? "Dusty Creek got its land back. Nobody thanked you to your face. Mothers still call their children in when you pass." : "Dusty Creek got its land back. Folk nod when you pass, which is more than they used to."); if (s.horse.owned) p.Add("You had a horse called " + s.horse.name + " and " + s.money + " dollars, and no name on any list."); else p.Add("You had " + s.money + " dollars and good boots, and no name on any list."); p.Add("As for plot nineteen, somebody filled it in. They left the headstone.\n\nYou thought you might need it, some day. Not soon."); }
        public override void Draw(float dt) { UI.Rect_(UI.L, 0, UI.FW, 360, new Color(.03f, .02f, .03f, Mathf.Min(1, t))); if (i >= p.Count) { var s = GameManager.I.state; UI.SpriteC("logo", 320, 96, null, .7f); string[] a = { "Days", "Duels won", "Best draw", "Men who won't be back", "Taken alive", "Standing" }, b = { s.day.ToString(), s.duelsWon.ToString(), s.bestReactionMs < 9999 ? s.bestReactionMs + " ms" : "-", s.kills.ToString(), s.captures.ToString(), ReputationManager.HonorName(s.honor) }; UI.Inset(206, 174, 228, 122); for (int k = 0; k < 6; k++) { UI.Text("body", a[k], 230, 186 + k * 17, UI.Dim); UI.Text("body", b[k], 410, 186 + k * 17, UI.Cream, Al.R); } if (UI.Button(170, 304, 140, 24, "Keep riding")) { GameManager.I.AfterEnding(); return; } if (UI.Button(330, 304, 140, 24, "Main Menu")) GameManager.I.ToTitle(); return; } float k0 = Mathf.Clamp01((t - .6f) * 1.2f); UI.alpha = k0; UI.Block("mid", p[i], 120, 130, 400, UI.Cream, Al.C); UI.alpha = 1; if (t > 1.6f) { UI.Hint(320, 318, Act.Accept, "", Al.C); if (GameInput.Down(Act.Accept) || UI.Click) { i++; t = .5f; } } }
    }
}
