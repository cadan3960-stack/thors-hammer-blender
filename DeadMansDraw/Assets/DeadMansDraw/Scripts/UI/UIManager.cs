using System.Collections.Generic;
using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>A full-screen or modal page. Screens stack; the top one receives input.</summary>
    public abstract class GameScreen { public float t; public virtual bool HidesHud { get { return true; } } public abstract void Draw(float dt); public virtual void OnOpen() { } public virtual void OnClose() { } public virtual bool OnBack() { return true; } public int savedFocus; public virtual bool Overlay { get { return false; } } }

    /// <summary>Owns the screen stack, notifications and mission cards, and draws the HUD beneath them.</summary>
    public class UIManager : MonoBehaviour
    {
        public static UIManager I; readonly List<GameScreen> stack = new List<GameScreen>(); public readonly Hud hud = new Hud(); public readonly DuelHud duel = new DuelHud(); public readonly DialogueHud dialogue = new DialogueHud();
        class Toast { public string a, b; public float t; } class FeedItem { public string s, icon; public float t; } class Floater { public string s; public Vector2 p; public Color c; public float t; } readonly List<Toast> toasts = new List<Toast>(); readonly List<FeedItem> feed = new List<FeedItem>(); readonly List<Floater> floats = new List<Floater>(); MissionData card; bool cardDone; float cardT; int cardBonus; public float objPulse; string place; float placeT; string placeSub;
        public void Init() { I = this; UI.Init(transform); Hook(); }
        public void Hook() { GameEvents.Toast += (a, b) => { foreach (var x in toasts) if (x.a == a && x.b == b) { return; } toasts.Add(new Toast { a = a, b = b }); if (toasts.Count > 4) toasts.RemoveAt(0); }; }
        public GameScreen Top { get { return stack.Count > 0 ? stack[stack.Count - 1] : null; } } public bool AnyOpen { get { return stack.Count > 0; } }
        public void Open(GameScreen s) { if (Top != null) Top.savedFocus = UI.focus; stack.Add(s); UI.SetFocus(0); s.OnOpen(); AudioManager.I.Play("page", .5f); }
        public void Close(GameScreen s) { if (!stack.Remove(s)) return; s.OnClose(); AudioManager.I.Play("ui_back", .6f); UI.SetFocus(Top != null ? Top.savedFocus : 0); }
        public void CloseAll() { while (stack.Count > 0) { var s = stack[stack.Count - 1]; stack.RemoveAt(stack.Count - 1); s.OnClose(); } }
        public void Replace(GameScreen s) { CloseAll(); Open(s); }
        public void Feed(string s, string icon) { foreach (var f in feed) if (f.s == s) { f.t = 0; return; } feed.Add(new FeedItem { s = s, icon = icon }); if (feed.Count > 5) feed.RemoveAt(0); }
        public void Float(string s, Vector2 p, Color c) { floats.Add(new Floater { s = s, p = p, c = c }); }
        public void MissionCard(MissionData d, bool done, int bonus = 0) { card = d; cardDone = done; cardT = 0; cardBonus = bonus; } public void ObjectivePulse() { objPulse = 1.6f; }
        public void Place(string name, string sub) { place = name; placeSub = sub; placeT = 0; }
        public void ClearNotices() { toasts.Clear(); feed.Clear(); floats.Clear(); card = null; place = null; }
        public int ToastCount { get { return toasts.Count; } }
        public void Draw(float dt)
        {
            UI.BeginFrame(); UI.navT = Mathf.MoveTowards(UI.navT, 0, dt * 6); var gm = GameManager.I; objPulse = Mathf.Max(0, objPulse - dt); var top = Top; if (gm.mode != GameMode.Title && gm.state != null && WorldManager.I.level != null)
            {
                float lb = CameraManager.I.letterbox * 34; bool hide = top != null && top.HidesHud || gm.mode == GameMode.Ending; if (!hide) { Barks(); if (gm.duel.Active) duel.Draw(gm.duel, dt); else if (lb < 20 && !gm.Transitioning) { UI.alpha = 1 - lb / 20; hud.Draw(dt); UI.alpha = 1; } } if (lb > .5f && !gm.duel.Active) { UI.Rect_(UI.L, 0, UI.FW, lb, Color.black); UI.Rect_(UI.L, 360 - lb, UI.FW, lb, Color.black); } if (!hide) { if (gm.bosses.TitleCard != null) BossTitle(gm.bosses.TitleCard, gm.bosses.TitleT); if (DialogueManager.I.caption != null) dialogue.Caption(); if (DialogueManager.I.Active) dialogue.Draw(dt); }
                Notices(dt, top != null && top.HidesHud);
            }
            if (CameraManager.I.flash > .01f) { var c = CameraManager.I.flashColor; c.a = CameraManager.I.flash * .7f; UI.Rect_(UI.L, 0, UI.FW, 360, c); }
            if (top != null)
            {
                for (int i = 0; i < stack.Count; i++) { if (i < stack.Count - 1 && !stack[i + 1].Overlay) continue; UI.inputOn = i == stack.Count - 1 && !gm.Transitioning; stack[i].t += dt; stack[i].Draw(dt); if (i >= stack.Count) break; }
                UI.inputOn = true; if (top == Top && !gm.Transitioning && (GameInput.Down(Act.Back) || GameInput.Down(Act.Pause)) && top.t > .08f) { if (top.OnBack()) { GameInput.Consume(Act.Back); GameInput.Consume(Act.Pause); Close(top); } }
            }
            if (gm.Fade > 0) UI.Rect_(UI.L, 0, UI.FW, 360, new Color(0, 0, 0, gm.Fade)); if (!GameInput.UsingPad && top != null && !GameInput.UsingInjectedAim && GameInput.MouseIdle < 3) UI.Sprite("pointer", UI.Mouse.x - 1, UI.Mouse.y - 1); UI.EndFrame();
        }
        void BossTitle(string t, float k) { float a = Mathf.Clamp01(k * 3); UI.alpha = a; float w = UI.Width("huge", t) + 150, pop = 1 + (1 - Mathf.Clamp01(k * 5)) * .4f; UI.Strip("k_brush", 320 - w * pop / 2, 236, w * pop, 36, null, 58 * pop); UI.Text("head", "BOSS", 320, 220, UI.Gold, Al.C); UI.Text("huge", t, 320, 243, UI.Cream, Al.C); UI.alpha = 1; }
        void Barks()
        {
            if (DialogueManager.I.Active) return; // one conversation at a time
            var w = WorldManager.I; foreach (var a in w.actors) { var s = a.Bark; if (s == null || a.dead && a.deadT > 1) continue; var p = CameraManager.I.WorldToUi(a.body.pos + new Vector2(0, a.Hitbox.height > 0 && a.Hitbox.y > -999 ? 74 : 74)); if (a is NPCController && w.Nearest() != null) p.y -= 22; /* clear of the "Talk to" line */ if (p.x < UI.L - 40 || p.x > UI.R + 40) continue; var l = UI.Wrap("body", s, 170); float tw = 0; foreach (var q in l) tw = Mathf.Max(tw, UI.Width("body", q)); float h = l.Count * 15 + 6; float x = Mathf.Clamp(p.x - tw / 2 - 6, UI.L + 4, UI.R - tw - 16), y = Mathf.Max(40, p.y - h); UI.Panel("k_note", x - 5, y - 5, tw + 22, h + 9, new Color(1, 1, 1, .96f), 14, .62f); UI.Rect_(Mathf.Clamp(p.x - 2, x + 4, x + tw + 2), y + h + 2, 5, 3, new Color(.86f, .74f, .54f)); for (int i = 0; i < l.Count; i++) UI.Text("body", l[i], x + 6, y + i * 15, UI.Ink, Al.L, false); }
            foreach (var f in floats) { var p = CameraManager.I.WorldToUi(f.p); var c = f.c; c.a = Mathf.Clamp01(2 - f.t * 2); UI.Text("mid", f.s, p.x, p.y - f.t * 26, c, Al.C); }
        }
        void Notices(float dt, bool hidden)
        {
            bool quiet = hidden || GameManager.I.duel.Active; for (int i = floats.Count - 1; i >= 0; i--) { floats[i].t += dt; if (floats[i].t > 1) floats.RemoveAt(i); } for (int i = feed.Count - 1; i >= 0; i--) { feed[i].t += dt; if (feed[i].t > 3.4f) feed.RemoveAt(i); } if (!quiet) { UI.Dock(-1); float y = GameInput.UsingTouch ? 168 : 246; for (int i = feed.Count - 1; i >= 0; i--) { var f = feed[i]; float k = Mathf.Clamp01(f.t * 7), a = Mathf.Clamp01(3.4f - f.t); UI.alpha = a; float w = UI.Width("body", f.s) + 34, x = 8 - (1 - k) * 60; UI.Plate(x - 4, y - 1, w + 16, 22); UI.SpriteC(f.icon, x + 13, y + 10, null, .9f); UI.Text("body", f.s, x + 28, y, UI.Cream); y -= 23; } UI.alpha = 1; UI.Undock(); }
            if (quiet) return; if (toasts.Count > 0) { var q = toasts[0]; q.t += dt; float life = 2.4f + q.b.Length * .035f; if (q.t > life) toasts.RemoveAt(0); else { float k = Mathf.Clamp01(q.t * 5), a = Mathf.Clamp01((life - q.t) * 4); UI.alpha = a * k; float w = Mathf.Min(420, Mathf.Max(UI.Width("head", q.a), UI.Width("body", q.b)) + 40), h = q.b == "" ? 28 : 26 + UI.Wrap("body", q.b, w - 24).Count * 16; float y = (DialogueManager.I.Active ? 40 : 62) - (1 - k) * 10; UI.Inset(320 - w / 2 - 12, y - 4, w + 24, h + 12); UI.Head(320, y + 5, q.a); if (q.b != "") UI.Block("body", q.b, 320 - w / 2 + 12, y + 22, w - 24, UI.Cream, Al.C); UI.alpha = 1; } }
            if (place != null) { placeT += dt; float a = Mathf.Clamp01(placeT * 2) * Mathf.Clamp01((3.6f - placeT) * 1.5f); if (placeT > 3.6f) place = null; else if (!DialogueManager.I.Active && !GameManager.I.bosses.Intro) { UI.alpha = a; float pw = UI.Width("title", place) + 150; UI.Strip("k_brushd", 320 - pw / 2, 96, pw, 36, null, 40); UI.Text("title", place, 320, 102, UI.Cream, Al.C); UI.SpriteC("k_orn", 320, 142, null, .9f); UI.Text("body", placeSub, 320, 148, UI.Cream, Al.C); UI.alpha = 1; } }
            if (card == null) return; cardT += dt; float span = cardDone ? 6.5f : 5; if (cardT > span) { card = null; return; } float ck = Mathf.Clamp01(cardT * 4) * Mathf.Clamp01((span - cardT) * 4); bool thumb = GameInput.UsingTouch; string kind = card.type == MissionType.Story ? "STORY MISSION" : "NEW " + card.type.ToString().ToUpper(); if (!cardDone && !thumb)
            {
                float ch = 58 + UI.Wrap("body", card.description, 176).Count * 16, x = 640 - 222 * ck; UI.Dock(1); UI.Paper(x, 104, 214, ch); UI.Text("body", kind, x + 107, 113, new Color(.52f, .2f, .14f), Al.C, false); UI.Text("head", card.title, x + 107, 129, UI.Ink, Al.C, false); UI.Block("body", card.description, x + 19, 147, 176, UI.Ink, Al.L, int.MaxValue, false); UI.Undock(); return;
            }
            if (!cardDone) { UI.Dock(1); float cw = Mathf.Max(120, UI.Width("head", card.title) + 30), cx = 640 - (cw + 8) * ck; UI.Paper(cx, 112, cw, 46); UI.Text("body", kind, cx + cw / 2, 115, new Color(.52f, .2f, .14f), Al.C, false); UI.Text("head", card.title, cx + cw / 2, 131, UI.Ink, Al.C, false); UI.Undock(); return; }
            // a finished job is worth the middle of the screen: title on a brush stroke, pay counted out below
            UI.alpha = ck; float pop = 1 + (1 - Mathf.Clamp01(cardT * 5)) * .4f, tw_ = UI.Width("title", card.title) + 150, y_ = 62; UI.Strip("k_brushg", 320 - tw_ * pop / 2, y_, tw_ * pop, 36, null, 42 * pop); UI.Text("title", card.title, 320, y_ + 8, UI.Ink, Al.C, false); UI.Plate(190, y_ + 44, 260, 62); UI.SpriteC("k_orn", 320, y_ + 48, null, .9f); UI.Text("mid", "$" + (int)((card.money + cardBonus) * Mathf.Clamp01(cardT * .9f - .3f)) + "      XP " + (int)(card.xp * Mathf.Clamp01(cardT * .9f - .3f)), 320, y_ + 54, UI.Gold, Al.C); string extra = !string.IsNullOrEmpty(card.rewardItem) ? Database.NameOf(card.rewardItem) : card.completeText ?? ""; UI.Text("body", extra, 320, y_ + 79, UI.Cream, Al.C); if (cardT > .5f) { float st = 1 + Mathf.Max(0, .7f - cardT) * 5; UI.Rot("st_done", 470, y_ + 60, 12, st, st, new Color(1, 1, 1, .9f)); } UI.alpha = 1;
        }
    }
}
