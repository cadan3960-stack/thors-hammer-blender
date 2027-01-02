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
        void BossTitle(string t, float k) { float a = Mathf.Clamp01(k * 3); UI.alpha = a; UI.SpriteC("splat0", 320, 262, new Color(1, 1, 1, .8f), 1.3f); UI.Text("body", "BOSS", 320, 228, UI.Red, Al.C); UI.Text("huge", t, 320, 242, UI.Cream, Al.C); UI.alpha = 1; }
        void Barks()
        {
            if (DialogueManager.I.Active) return; // one conversation at a time
            var w = WorldManager.I; foreach (var a in w.actors) { var s = a.Bark; if (s == null || a.dead && a.deadT > 1) continue; var p = CameraManager.I.WorldToUi(a.body.pos + new Vector2(0, a.Hitbox.height > 0 && a.Hitbox.y > -999 ? 74 : 74)); if (a is NPCController && w.Nearest() != null) p.y -= 22; /* clear of the "Talk to" line */ if (p.x < UI.L - 40 || p.x > UI.R + 40) continue; var l = UI.Wrap("body", s, 170); float tw = 0; foreach (var q in l) tw = Mathf.Max(tw, UI.Width("body", q)); float h = l.Count * 15 + 6; float x = Mathf.Clamp(p.x - tw / 2 - 6, UI.L + 4, UI.R - tw - 16), y = Mathf.Max(40, p.y - h); UI.Rect_(x, y, tw + 12, h, new Color(.06f, .04f, .06f, .78f)); UI.Rect_(Mathf.Clamp(p.x - 2, x + 2, x + tw + 6), y + h, 4, 3, new Color(.06f, .04f, .06f, .78f)); for (int i = 0; i < l.Count; i++) UI.Text("body", l[i], x + 6, y + 1 + i * 15, UI.Cream, Al.L, false); }
            foreach (var f in floats) { var p = CameraManager.I.WorldToUi(f.p); var c = f.c; c.a = Mathf.Clamp01(2 - f.t * 2); UI.Text("mid", f.s, p.x, p.y - f.t * 26, c, Al.C); }
        }
        void Notices(float dt, bool hidden)
        {
            bool quiet = hidden || GameManager.I.duel.Active; for (int i = floats.Count - 1; i >= 0; i--) { floats[i].t += dt; if (floats[i].t > 1) floats.RemoveAt(i); } for (int i = feed.Count - 1; i >= 0; i--) { feed[i].t += dt; if (feed[i].t > 3.4f) feed.RemoveAt(i); } if (!quiet) { UI.Dock(-1); float y = GameInput.UsingTouch ? 168 : 246; for (int i = feed.Count - 1; i >= 0; i--) { var f = feed[i]; float k = Mathf.Clamp01(f.t * 7), a = Mathf.Clamp01(3.4f - f.t); UI.alpha = a; float w = UI.Width("body", f.s) + 34, x = 8 - (1 - k) * 60; UI.Rect_(x, y, w, 20, new Color(.06f, .04f, .06f, .75f)); UI.Sprite(f.icon, x + 1, y - 2, null, 1); UI.Text("body", f.s, x + 27, y + 1, UI.Cream); y -= 22; } UI.alpha = 1; UI.Undock(); }
            if (quiet) return; if (toasts.Count > 0) { var q = toasts[0]; q.t += dt; float life = 2.4f + q.b.Length * .035f; if (q.t > life) toasts.RemoveAt(0); else { float k = Mathf.Clamp01(q.t * 5), a = Mathf.Clamp01((life - q.t) * 4); UI.alpha = a * k; float w = Mathf.Min(420, Mathf.Max(UI.Width("head", q.a), UI.Width("body", q.b)) + 40), h = q.b == "" ? 28 : 26 + UI.Wrap("body", q.b, w - 24).Count * 16; float y = (DialogueManager.I.Active ? 40 : 62) - (1 - k) * 10; UI.Panel("p_dark", 320 - w / 2, y, w, h, null, 24, .5f); UI.Text("head", q.a, 320, y + 6, UI.Gold, Al.C); if (q.b != "") UI.Block("body", q.b, 320 - w / 2 + 12, y + 21, w - 24, UI.Cream, Al.C); UI.alpha = 1; } }
            if (place != null) { placeT += dt; float a = Mathf.Clamp01(placeT * 2) * Mathf.Clamp01((3.6f - placeT) * 1.5f); if (placeT > 3.6f) place = null; else if (!DialogueManager.I.Active && !GameManager.I.bosses.Intro) { UI.alpha = a * .62f; float pw = UI.Width("title", place) + 70; UI.Rect_(320 - pw / 2, 100, pw, 52, new Color(.05f, .03f, .05f)); UI.Rect_(320 - pw / 2 - 14, 104, 14, 44, new Color(.05f, .03f, .05f, .5f)); UI.Rect_(320 + pw / 2, 104, 14, 44, new Color(.05f, .03f, .05f, .5f)); UI.alpha = a; UI.Text("title", place, 320, 104, UI.Cream, Al.C); float w = UI.Width("title", place) * .5f + 20; UI.Rect_(320 - w, 132, w * 2, 1, UI.Gold); UI.Text("body", placeSub, 320, 134, UI.Cream, Al.C); UI.alpha = 1; } }
            if (card != null)
            {
                cardT += dt; float life = cardDone ? 6 : 5; if (cardT > life) { card = null; return; } float k = Mathf.Clamp01(cardT * 4) * Mathf.Clamp01((life - cardT) * 4), x = 640 - 214 * k; bool thumb = GameInput.UsingTouch; if (thumb && !cardDone) { UI.Dock(1); float cw = Mathf.Max(110, UI.Width("head", card.title) + 24), cx = 640 - (cw + 8) * k; UI.Panel("p_dark", cx, 112, cw, 38, null, 24, .75f); UI.Text("body", card.type == MissionType.Story ? "STORY MISSION" : "NEW " + card.type.ToString().ToUpper(), cx + cw / 2, 113, UI.Dim, Al.C); UI.Text("head", card.title, cx + cw / 2, 128, UI.Gold, Al.C); UI.Undock(); return; } float h = cardDone ? 104 : 54 + UI.Wrap("body", card.description, 176).Count * 16; UI.Dock(thumb ? -1 : 1); if (thumb) { x = 214 * k - 206; UI.origin += new Vector2(0, 54); } else UI.origin += new Vector2(0, 34); /* clear of the buttons under the right thumb */ UI.Panel("p_dark", x, 66, 206, h, null, 24, .75f); UI.Text("body", cardDone ? "MISSION COMPLETE" : card.type == MissionType.Story ? "STORY MISSION" : "NEW " + card.type.ToString().ToUpper(), x + 103, 71, cardDone ? UI.Green : UI.Dim, Al.C); UI.Text("head", card.title, x + 103, 86, UI.Gold, Al.C); if (!cardDone) { UI.Block("body", card.description, x + 15, 103, 176, UI.Cream); } else { UI.Text("body", "Rewards", x + 103, 104, UI.Dim, Al.C); UI.Text("mid", "$" + (card.money + cardBonus) + "    XP " + card.xp, x + 103, 118, UI.Cream, Al.C); if (!string.IsNullOrEmpty(card.rewardItem)) UI.Text("body", Database.NameOf(card.rewardItem), x + 103, 142, UI.Gold, Al.C); else UI.Text("body", card.completeText ?? "", x + 103, 142, UI.Dim, Al.C); } UI.Undock();
            }
        }
    }

    /// <summary>In-play display: health, ammunition, money, objective with direction, prompts, enemy and boss bars.</summary>
    public class Hud
    {
        float ghost = -1, lastHp, moneyT; int lastMoney = -1, lastLoaded; float shellT;
        static readonly Color Back = new Color(.06f, .04f, .06f, .78f);
        public void Draw(float dt)
        {
            var gm = GameManager.I; var w = WorldManager.I; var p = w.player; var s = gm.state; bool full = gm.PlayerHasControl || gm.Paused; if (ghost < 0) ghost = p.hp; ghost = Mathf.MoveTowards(ghost, p.hp, dt * (ghost > p.hp ? 30 : 200));
            float hk = GameInput.UsingTouch ? 1.25f : 1; UI.Dock(-1, hk);
            // portrait and health
            UI.Rect_(12, 12, 44, 44, new Color(.1f, .06f, .09f, .95f)); UI.Crop("face_rook", 12, 12, new Rect(10, 17, 44, 44)); UI.Sprite("hudframe", 6, 6); if (p.hp / p.maxHp < .3f && !p.dead) UI.Rect_(12, 12, 44, 44, new Color(.8f, .1f, .1f, .22f + .16f * Mathf.Sin(Time.time * 7)));
            float bw = 84 + (p.maxHp - 100) * .5f; UI.Rect_(62, 12, bw + 4, 12, new Color(.05f, .03f, .04f, .95f)); UI.Rect_(63, 13, bw + 2, 10, new Color(.55f, .40f, .28f)); UI.Rect_(64, 14, bw, 8, new Color(.2f, .09f, .1f)); UI.Rect_(64, 14, bw * ghost / p.maxHp, 8, new Color(.95f, .78f, .5f)); UI.Rect_(64, 14, bw * Mathf.Clamp01(p.hp / p.maxHp), 8, UI.Red); UI.Rect_(64, 14, bw * Mathf.Clamp01(p.hp / p.maxHp), 2, new Color(1, .5f, .42f, .8f)); if (SettingsManager.S.highContrast) UI.Text("body", Mathf.CeilToInt(p.hp) + "", 68 + bw, 7, UI.White);
            // ammunition: real chambers
            var g = s.Equipped; if (g != null) { var st = p.combat.Stats; var wd = Database.Weapons[g.id]; if (g.loaded < lastLoaded) shellT = .12f; lastLoaded = g.loaded; shellT -= dt; float x = 62; int n = st.capacity; Color lit = new Color(.96f, .70f, .28f), off = new Color(.22f, .15f, .14f, .9f); float cw = n > 9 ? 4 : 5; for (int i = 0; i < n; i++) { bool on = i < g.loaded; float cx = x + i * (cw + 1); UI.Rect_(cx, 28, cw, 11, new Color(.05f, .03f, .04f, .9f)); if (on) { UI.Rect_(cx + 1, 29, cw - 2, 3, new Color(.78f, .46f, .34f)); UI.Rect_(cx + 1, 32, cw - 2, 6, lit); } else UI.Rect_(cx + 1, 29, cw - 2, 9, off); } float tx = x + n * (cw + 1) + 5; UI.Text("body", g.loaded + "/" + p.combat.Reserve, tx, 24, g.loaded == 0 ? UI.Red : UI.Cream); UI.Rect_(60, 41, UI.Width("body", wd.displayName) + 6, 14, Back); UI.Text("body", wd.displayName, 62, 39, UI.Cream); if (p.combat.Reloading) UI.Text("body", "Reloading", tx + 42, 24, UI.Gold); else if (g.loaded == 0 && p.combat.Reserve > 0) UI.Hint(tx + 42, 24, Act.Reload, "Reload"); }
            // quick items
            float ix = 12, iy = 60; var q = InventoryManager.QuickItem; Item(ix, iy, q == null ? "ic_bandage" : "ic_" + Database.Items[q].icon, q == null ? 0 : s.Count(q), Act.Use); Item(ix + 34, iy, "ic_" + s.throwable, s.Count(s.throwable), Act.Throw); if (p.mounted && w.horse != null) { UI.Rect_(82, 60, 78, 26, Back); UI.Text("body", s.horse.name, 86, 59, UI.Cream); UI.Bar(86, 76, 70, 4, w.horse.Stamina / w.horse.MaxStamina, new Color(.5f, .76f, .5f)); } UI.Dock(1, hk);
            // money
            if (lastMoney < 0) lastMoney = s.money; if (s.money != lastMoney) { moneyT = .5f; lastMoney += (int)Mathf.Sign(s.money - lastMoney) * Mathf.Max(1, Mathf.Abs(s.money - lastMoney) / 8); } moneyT -= dt; string m = "$" + lastMoney; float mw = UI.Width("mid", m) + 16; UI.Rect_(632 - mw, 8, mw, 24, Back); UI.Text("mid", m, 624, 7, moneyT > 0 ? UI.Gold : UI.Cream, Al.R);
            string clock = ((int)s.clock).ToString("00") + ":" + ((int)(s.clock % 1 * 60)).ToString("00"); string day = "Day " + s.day + "  " + clock; float dw = UI.Width("body", day) + 12; UI.Rect_(629 - mw - dw, 8, dw, 24, Back); UI.Text("body", day, 623 - mw, 11, UI.Cream, Al.R); if (s.wanted > 0) for (int i = 0; i < s.wanted; i++) UI.Sprite("ic_star", 610 - i * 15, 30, new Color(1, .45f, .35f), .75f);
            Objective(s, w, p); UI.Undock(); Way(w, p); Bars(w, p); Activities(gm, w); if (full && !gm.Busy && !p.dead) { Prompt(w, p); Cross(p); }
            if (gm.tipT > 0 && gm.tip != null) { float a = Mathf.Clamp01(gm.tipT); UI.alpha *= a; var two = gm.tip.Split(new[] { " || " }, System.StringSplitOptions.None); var l = UI.Wrap("body", two[GameInput.UsingTouch ? two.Length - 1 : 0], GameInput.UsingTouch ? 300 : 380); float tw = 0; foreach (var z in l) tw = Mathf.Max(tw, UI.Width("body", z)); UI.Panel("p_dark", 320 - tw / 2 - 14, (GameInput.UsingTouch ? 268 : 318) - l.Count * 15, tw + 28, l.Count * 15 + 16, null, 24, .5f); for (int i = 0; i < l.Count; i++) UI.Text("body", l[i], 320, (GameInput.UsingTouch ? 274 : 324) - l.Count * 15 + i * 15, UI.Cream, Al.C); UI.alpha = 1; }
        }
        static void Item(float x, float y, string icon, int n, Act a) { UI.Rect_(x, y, 30, 26, Back); UI.Sprite(icon, x + 1, y + 1, n > 0 ? UI.White : new Color(1, 1, 1, .3f)); UI.Text("body", n.ToString(), x + 29, y + 11, n > 0 ? UI.Cream : UI.Dim, Al.R); float lw = UI.Width("body", GameInput.Label(a)) + 6; UI.Rect_(x, y + 27, lw, 14, Back); UI.Text("body", GameInput.Label(a), x + 3, y + 25, UI.Cream); }
        void Objective(GameState s, WorldManager w, PlayerController p)
        {
            var m = MissionManager.Current; if (m == null || GameManager.I.bosses.active != null) return; var d = Database.Missions[m.id]; if (m.stage >= d.objectives.Count) return; float pulse = UIManager.I.objPulse; string t = MissionManager.ProgressText(d, m, m.stage); var l = UI.Wrap("body", t, 190); float hw = UI.Width("body", d.title); foreach (var q in l) hw = Mathf.Max(hw, UI.Width("body", q)); int opt = 0; for (int i = 0; i < d.objectives.Count; i++) if (d.objectives[i].optional && m.counts[i] < d.objectives[i].count) opt++; float h = 20 + (l.Count + opt) * 14, x = 632 - hw - 26, y = s.wanted > 0 ? 54 : 37; UI.Rect_(x, y, hw + 26, h, pulse > 0 ? Color.Lerp(Back, new Color(.45f, .26f, .1f, .85f), Mathf.PingPong(pulse * 2, 1)) : Back); UI.Sprite("ic_quest", x - 1, y - 1, null, .8f); UI.Text("body", d.title, x + 20, y, UI.Gold); for (int i = 0; i < l.Count; i++) UI.Text("body", l[i], x + 20, y + 14 + i * 14, UI.Cream); int k = 0; for (int i = 0; i < d.objectives.Count; i++) if (d.objectives[i].optional && m.counts[i] < d.objectives[i].count) UI.Text("body", "Optional: " + MissionManager.ProgressText(d, m, i), x + 20, y + 14 + (l.Count + k++) * 14, UI.Dim); if (d.timeLimit > 0) UI.Text("mid", ((int)m.timer / 60) + ":" + ((int)m.timer % 60).ToString("00"), 628, y + h, m.timer < 30 ? UI.Red : UI.Cream, Al.R);
        }
        void Way(WorldManager w, PlayerController p)
        {
            if (MissionManager.Current == null || GameManager.I.bosses.active != null) return; var wp = MissionManager.Waypoint(); if (wp == null || w.InCombat) return; float dx = wp.Value - p.body.pos.x; var ui = CameraManager.I.WorldToUi(new Vector2(wp.Value, w.col.GroundY(wp.Value) + 92)); float bob = Mathf.Sin(Time.time * 4) * 2; if (ui.x > UI.L + 20 && ui.x < UI.R - 20) { if (Mathf.Abs(dx) > 34) { UI.Rot("ic_quest", ui.x - 9, Mathf.Max(60, ui.y) + bob + 20, 0, .75f, .75f, new Color(1, 1, 1, .9f)); } } else { bool r = ui.x >= UI.R - 20; float ax = r ? UI.R - 18 : UI.L + 18; string yd = Mathf.RoundToInt(Mathf.Abs(dx) / 16) + "yd"; float yw = UI.Width("body", yd) + 8; UI.Rect_(r ? UI.R - 2 - yw : UI.L + 2, 166, yw, 40, Back); UI.Text("mid", r ? ">" : "<", ax, 168 + bob, UI.Gold, Al.C); UI.Text("body", yd, r ? UI.R - 6 : UI.L + 6, 188, UI.Cream, r ? Al.R : Al.L); }
        }
        void Bars(WorldManager w, PlayerController p)
        {
            var boss = GameManager.I.bosses.active; if (boss != null && boss.introDone && !boss.dead) { UI.Text("head", boss.title, 320, 12, UI.Cream, Al.C); UI.Rect_(198, 30, 244, 12, new Color(.05f, .03f, .04f, .95f)); UI.Rect_(199, 31, 242, 10, new Color(.55f, .4f, .28f)); UI.Rect_(200, 32, 240, 8, new Color(.2f, .09f, .1f)); UI.Rect_(200, 32, 240 * boss.hp / boss.maxHp, 8, UI.Red); UI.Rect_(200, 32, 240 * boss.hp / boss.maxHp, 2, new Color(1, .5f, .42f, .8f)); UI.Rect_(280, 32, 1, 8, UI.Shade); UI.Rect_(360, 32, 1, 8, UI.Shade); }
            foreach (var a in w.actors) if (a is EnemyActor e && !e.dead && !e.isBoss && (e.hp < e.maxHp || e.bountyId != null) && !e.surrendered) { var u = CameraManager.I.WorldToUi(e.body.pos + new Vector2(0, e.Hitbox.height + 9)); if (u.x < UI.L - 20 || u.x > UI.R + 20) continue; if (e.bountyId != null) UI.Text("body", e.displayName, u.x, u.y - 18, UI.Gold, Al.C); UI.Rect_(u.x - 15, u.y, 30, 4, new Color(.05f, .03f, .04f, .9f)); UI.Rect_(u.x - 14, u.y + 1, 28 * e.hp / e.maxHp, 2, UI.Red); }
        }
        void Activities(GameManager gm, WorldManager w)
        {
            if (gm.waves.Active) { UI.Text("huge", Mathf.CeilToInt(gm.waves.left).ToString(), 320, 12, UI.Cream, Al.C); UI.Text("body", "Wave " + Mathf.Max(1, gm.waves.Wave), 320, 50, UI.Gold, Al.C); } var r = gm.range; if (r.Active) { UI.Text("huge", r.score.ToString(), 320, 8, UI.Cream, Al.C); UI.Text("body", Mathf.CeilToInt(r.left) + "s    streak x" + Mathf.Min(4, 1 + r.streak / 4), 320, 46, UI.Gold, Al.C); }
            var h = gm.race; if (h.Active) { if (!h.Running) UI.Text("huge", h.count > 3 ? "Ready" : Mathf.CeilToInt(h.count).ToString(), 320, 120, UI.Gold, Al.C); else { UI.Text("mid", new[] { "", "1st", "2nd", "3rd", "4th" }[Mathf.Clamp(h.place, 1, 4)], 320, 8, UI.Cream, Al.C); UI.Rect_(180, 36, 280, 2, UI.Dim); foreach (var q in h.Rivals) UI.Rect_(180 + 278 * h.Progress(q.body.pos.x), 32, 4, 9, UI.Red); UI.Rect_(180 + 278 * h.Progress(w.player.body.pos.x), 30, 5, 13, UI.Gold); } UI.Hint(320, 330, Act.Dodge, "Spur    Jump the fences", Al.C); }
        }
        void Prompt(WorldManager w, PlayerController p) { var n = w.Nearest(); if (n == null || w.InCombat && n.priority < 3 || p.mounted || n.Label == "") return; var u = CameraManager.I.WorldToUi(new Vector2(n.pos.x, n.pos.y + (n.priority >= 3 ? 80 : 74))); UI.Hint(Mathf.Clamp(u.x, UI.L + 80, UI.R - 80), Mathf.Clamp(u.y - 8, 70, 300), Act.Interact, n.Label, Al.C); }
        /// <summary>No sight to steer: corner marks show who the next shot goes to.</summary>
        void Cross(PlayerController p)
        {
            var c = p.combat; var a = c.Target; if (c.drawn && a != null) { var hb = a.Hitbox; var lo = CameraManager.I.WorldToUi(new Vector2(hb.xMin - 5, hb.yMin - 1)); var hi = CameraManager.I.WorldToUi(new Vector2(hb.xMax + 5, hb.yMax + 5)); var k = a is EnemyActor e && e.Engaged || a is TargetActor ? UI.Red : UI.Gold; k.a = .85f; for (int i = 0; i < 4; i++) { bool r = i % 2 == 1, t = i > 1; float x = r ? hi.x : lo.x, y = t ? hi.y : lo.y; UI.Rect_(r ? x - 6 : x, y - .75f, 6, 1.5f, k); UI.Rect_(x - .75f, t ? y : y - 6, 1.5f, 6, k); } } Mark(p, c);
        }
        void Mark(PlayerController p, PlayerCombat c) { if (c.hitMark <= 0) return; Vector2 u = CameraManager.I.WorldToUi(c.aimPoint); var k = c.hitKill ? UI.Red : UI.White; for (int i = 0; i < 4; i++) { float sx = i < 2 ? -1 : 1, sy = i % 2 == 0 ? -1 : 1; UI.Line(u.x + sx * 5, u.y + sy * 5, u.x + sx * 9, u.y + sy * 9, 1.4f, k); } }
    }

    /// <summary>Conversation panel, document reader, and spoken captions during boss introductions.</summary>
    public class DialogueHud
    {
        public void Caption() { var d = DialogueManager.I; UI.Rect_(UI.L, 296, UI.FW, 64, new Color(0, 0, 0, .88f)); if (d.face != "") UI.Sprite(d.face, 92, 294); UI.Text("body", d.speaker, 166, 298, UI.Gold); UI.Block("body", d.caption, 166, 313, 400, UI.Cream); }
        public void Draw(float dt)
        {
            var d = DialogueManager.I; if (d.document) { var l = UI.Wrap("body", d.text, 344); float h = Mathf.Max(64, l.Count * 16 + 42), y0 = 180 - h / 2; UI.Rect_(UI.L, 0, UI.FW, 360, new Color(0, 0, 0, .35f)); UI.Panel("p_parch", 320 - 196, y0, 392, h, null, 24, .75f); UI.Block("body", d.text, 320 - 172, y0 + 16, 344, UI.Ink, Al.L, (int)d.shown * 3, false); if (!d.Typing) UI.Hint(504, y0 + h - 2, Act.Accept, "Close", Al.R); if (d.Typing) d.shown += dt * 90; return; }
            float y = 262; int n = d.choices.Count; if (n > 0) y = 262 - Mathf.Max(0, n - 2) * 19; if (d.text != "" || n > 0) { float bh = 352 - y; UI.Panel("p_dark", 84, y, 472, bh, null, 24, .75f); if (d.face != "") { UI.Panel("p_slot", 92, y + 8, 76, 76, null, 24, .75f); bool talk = d.Typing && (int)(Time.time * 9) % 2 == 0; string f = talk && Art.Has(d.face + "_t") ? d.face + "_t" : d.face; UI.Sprite(f, 98, y + 14); } float tx = d.face != "" ? 180 : 104, tw = d.face != "" ? 362 : 436; if (d.speaker != "") UI.Text("head", d.speaker, tx, y + 7, UI.Gold); float ty = y + (d.speaker != "" ? 23 : 12); float used = UI.Block(SettingsManager.S.largeText && n == 0 ? "mid" : "body", d.text, tx, ty, tw, d.speaker == "" ? UI.Dim : UI.Cream, Al.L, (int)d.shown); if (n > 0 && (!d.Typing || d.text == "")) { float cy = Mathf.Max(ty + used + 2, 352 - n * 19 - 8); for (int i = 0; i < n; i++) { if (UI.Row(tx - 4, cy, tw, 18)) { d.Choose(i); break; } UI.Text("body", d.choices[i], tx + 6, cy, UI.LastFocused ? UI.White : UI.Cream); cy += 19; } } else if (!d.Typing && Mathf.Sin(Time.time * 6) > -.2f) UI.Text("body", GameInput.Label(Act.Interact), 540, 334, UI.Gold, Al.R); }
        }
    }

    /// <summary>The duel's own presentation: letterbox, split close-ups of eyes and holster, the word, and the rising sight.</summary>
    public class DuelHud
    {
        public void Draw(DuelManager d, float dt)
        {
            var c = CameraManager.I; float lb = c.letterbox * 30; UI.Rect_(UI.L, 0, UI.FW, lb, Color.black); UI.Rect_(UI.L, 360 - lb, UI.FW, lb, Color.black); float e = d.eyeOpen; if (e > 0)
            {
                float ex = (UI.FW - 640) / 2, h = 52 * Mathf.Clamp01(e * 1.2f), sl = (1 - e) * (340 + ex); float y0 = 42; string fe = "eyes_" + d.foe.sprite; if (Art.Has(fe)) { UI.Rect_(UI.L, y0 - 1, UI.FW / 2 - sl, h + 2, Color.black); UI.Rect_(320 + sl, y0 - 1, UI.FW / 2, h + 2, Color.black); UI.Crop("eyes_rook", -sl, y0, new Rect(0, 26 - h / 2, 318, h)); UI.Crop(fe, 322 + sl, y0, new Rect(0, 26 - h / 2, 318, h), null, true); }
                if (d.phase != DuelPhase.Approach) { int fr = d.phase == DuelPhase.Wait ? (Mathf.Sin(Time.time * 5) > .6f ? 1 : 0) : 0; UI.Rect_(8 - sl, 216, 112, 112, UI.Shade); UI.Sprite("holster_" + fr, 9 - sl, 217); UI.Panel("p_slot", 7 - sl, 215, 114, 114, new Color(1, 1, 1, .0f)); }
            }
            switch (d.phase)
            {
                case DuelPhase.Approach: { float a = Mathf.Clamp01(d.t * 2); UI.alpha = a; UI.Text("huge", d.foe.displayName, 320, 232, UI.Cream, Al.C); UI.Text("head", d.foe.title, 320, 274, UI.Gold, Al.C); UI.Text("body", "\"" + d.foe.intro + "\"", 320, 294, UI.Cream, Al.C); UI.Text("body", "Rating " + d.foe.rating + "   " + DuelManager.Rank(d.foe.rating) + (d.foe.rounds > 1 ? "   Best of " + d.foe.rounds : ""), 320, 309, UI.Dim, Al.C); UI.alpha = 1; break; }
                case DuelPhase.Stance: UI.Text("head", d.caption, 320, 286, UI.Cream, Al.C); UI.Text("body", Difficulty.AutoDuel ? "Tap when you see the word. One tap does it all." : "Draw when you see the word. Not before.", 320, 304, UI.Dim, Al.C); break;
                case DuelPhase.Wait: { float w = 200; UI.Rect_(320 - w / 2, 308, w, 3, UI.Shade); float k = .5f + .5f * Mathf.Sin(Time.time * (3 + d.tension * 7)); UI.Rect_(320 - w / 2 * d.tension, 308, w * d.tension, 3, new Color(.86f, .2f, .16f, .5f + .5f * k)); if (d.feintT > 0) UI.Text("body", d.feint, 320, 288, UI.Dim, Al.C); break; }
                case DuelPhase.Draw: Sight(d); break; case DuelPhase.Foul: UI.SpriteC("splat1", 320, 180, new Color(1, 1, 1, .7f), 1.4f); UI.Text("huge", "FOUL", 320, 156, UI.Red, Al.C); UI.Text("head", d.caption, 320, 200, UI.Cream, Al.C); break;
                case DuelPhase.Resolve: case DuelPhase.Round: UI.Text("title", d.caption, 320, 286, UI.Cream, Al.C); Score(d); break; case DuelPhase.End: End(d); break;
            }
        }
        void Score(DuelManager d) { if (d.foe.rounds < 2) return; UI.Text("mid", d.pWins + "  -  " + d.fWins, 320, 262, UI.Gold, Al.C); }
        void Sight(DuelManager d)
        {
            if (!d.playerDrawn) { float k = 1 + Mathf.Max(0, .18f - d.clock) * 4; UI.SpriteC("splat0", 320, 120, null, 1.7f); UI.Text("huge", "DRAW!", 320, 96 - (k - 1) * 20, UI.Cream, Al.C); UI.Hint(320, 150, Act.Fire, "Draw", Al.C); return; } if (d.caption != "") UI.Text("head", d.caption, 320, 62, UI.Cream, Al.C);
            // vertical gauge: hip to sky, with the zones drawn where the shot will land
            float x = 560, y0 = 306, h = 190; UI.Panel("p_dark", x - 30, y0 - h - 14, 60, h + 28, null, 24, .5f); void Z(float a, float b, Color c) { UI.Rect_(x - 8, y0 - b * h, 16, (b - a) * h, c); } UI.Rect_(x - 9, y0 - h - 1, 18, h + 2, UI.Shade); Z(0, 1, new Color(.25f, .17f, .16f)); Z(.28f, .415f, new Color(.55f, .48f, .3f)); Z(.415f, .585f, UI.Red); Z(.585f, .72f, new Color(.42f, .34f, .36f)); UI.Text("body", "hand", x - 12, y0 - .385f * h - 7, UI.Dim, Al.R); UI.Text("body", "heart", x - 12, y0 - .5f * h - 10, UI.Cream, Al.R); UI.Text("body", "hat", x - 12, y0 - .65f * h - 9, UI.Dim, Al.R); float s = d.Sight01, sy = y0 - s * h; UI.Rect_(x - 14, sy - 1, 28, 3, UI.White); UI.Rot("duelret", x + 20, sy + 20, 0, .01f, .01f);
            if (d.Opponent != null || true) { var b = CameraManager.I.WorldToUi(Target(d, s)); UI.SpriteC("duelret", b.x, b.y, d.Zone == "chest" ? UI.Red : d.Zone == "" ? new Color(1, 1, 1, .6f) : UI.Gold); } if (!d.playerFired) UI.Hint(x, 318, Act.Fire, "Fire", Al.C);
        }
        static Vector2 Target(DuelManager d, float s) { var p = d.FoePos; return new Vector2(p.x, p.y + Mathf.Lerp(4, 84, s)); }
        void End(DuelManager d)
        {
            var r = d.result; UI.Panel("p_dark", 196, 92, 248, 180, null, 24, .75f); UI.Text("title", r.won ? "VICTORY" : "BEATEN", 320, 98, r.won ? UI.Gold : UI.Red, Al.C); UI.Block("body", "\"" + d.caption + "\"", 214, 126, 212, UI.Cream, Al.C); float y = 164; void L(string a, string b) { UI.Text("body", a, 216, y, UI.Dim); UI.Text("body", b, 372, y, UI.Cream, Al.R); y += 16; } L("Reaction", r.reactionMs > 0 ? r.reactionMs + " ms" : "-"); L("Shot landed", r.totalMs > 0 ? r.totalMs + " ms" : "-"); L("Accuracy", Mathf.RoundToInt(r.accuracy * 100) + "%"); L("Duel rating", GameManager.I.state.duelRating + (r.ratingDelta >= 0 ? "  +" : "  ") + r.ratingDelta); UI.Panel("p_slot", 384, 166, 46, 50, null, 24, .5f); UI.Text("huge", r.won ? r.grade.ToString() : "-", 407, 168, r.grade == 'S' ? UI.Gold : UI.Cream, Al.C); UI.Text("body", DuelManager.Rank(GameManager.I.state.duelRating), 320, 232, UI.Gold, Al.C); if (d.t > 1.2f) UI.Hint(320, 250, Act.Accept, "Continue", Al.C);
        }
    }
}
