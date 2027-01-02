using System.Collections.Generic;
using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>In-play display: portrait, health, the Sight, ammunition, money, the quest card, prompts, chains, enemy and boss bars.</summary>
    public class Hud
    {
        float ghost = -1, moneyT; int lastMoney = -1, lastLoaded; float spin;
        static readonly Color Line = new Color(.72f, .5f, .24f, .75f);
        public void Draw(float dt)
        {
            var gm = GameManager.I; var w = WorldManager.I; var p = w.player; var s = gm.state; bool full = gm.PlayerHasControl || gm.Paused; if (ghost < 0) ghost = p.hp; ghost = Mathf.MoveTowards(ghost, p.hp, dt * (ghost > p.hp ? 30 : 200)); if (gm.sight.glow > 0) Sight(gm.sight);
            float hk = GameInput.UsingTouch ? 1.22f : 1; UI.Dock(-1, hk); Self(s, p, gm); Gun(s, p, dt); Quick(s, p, w); UI.Dock(1, hk); Purse(s); Objective(s, w, p); UI.Undock(); Way(w, p); Bars(w, p); Activities(gm, w); if (!gm.waves.Active && !gm.range.Active) Chain(gm.chain); if (full && !gm.Busy && !p.dead) { Prompt(w, p); Cross(p); } Tip(gm);
        }
        /// <summary>A pointed gauge: the trough is part of the frame, the fill narrows towards its tip.</summary>
        static void Gauge(float x, float y, float w, float h, float v, string fill, float ghost = -1)
        {
            UI.Strip("k_bar", x, y, w, 20, null, h, 28); float m = h * .24f, x0 = x + h * .35f, len = w - h * 1.02f, tip = h * .5f; void F(float k, string f, Color c) { k = Mathf.Clamp01(k); if (k <= 0) return; float e = len * k, body = Mathf.Min(e, len - tip); UI.Fill(f, x0, y + m, body, h - m * 2, c); for (float i = body; i < e - .01f; i += 1) { float q = (i - (len - tip)) / tip, ins = q * (h / 2 - m); UI.Fill(f, x0 + i, y + m + ins, Mathf.Min(1, e - i), h - (m + ins) * 2, c); } }
            if (ghost > v) F(ghost, "k_fill_ghost", UI.White); F(v, fill, UI.White); UI.Rect_(x0, y + m, Mathf.Min(len - tip, len * Mathf.Clamp01(v)), 1, new Color(1, 1, 1, .3f));
        }
        static void Self(GameState s, PlayerController p, GameManager gm)
        {
            float hp = Mathf.Clamp01(p.hp / p.maxHp), bw = Mathf.Min(178, 112 + (p.maxHp - 100) * .5f); Gauge(52, 9, bw, 19, hp, "k_fill_red", ghostOf(p)); if (SettingsManager.S.highContrast) UI.Text("body", Mathf.CeilToInt(p.hp) + "", 76, 8, UI.White);
            float m = gm.sight.Meter; bool open = gm.sight.Active, ready = gm.sight.Ready; Gauge(52, 27, 104, 13, m, open || ready ? "k_fill_eye" : "k_fill_blue"); if (ready || open) UI.Panel("k_glow", 48, 23, 112, 21, new Color(.55f, .9f, 1, (open ? .6f : .26f) + .16f * Mathf.Sin(Time.time * (open ? 9 : 3))), 12, .8f); UI.SpriteC("k_eye", 168, 33, ready || open ? UI.White : new Color(1, 1, 1, .45f), open ? 1 : .86f); if (ready && !open && !GameInput.UsingTouch) UI.Key(183, 25, GameInput.Label(Act.Sight));
            UI.Rect_(13, 13, 46, 46, new Color(.13f, .07f, .09f)); UI.Crop("face_" + GameManager.I.state.Look, 14, 13, new Rect(10, 17, 44, 45)); if (hp < .3f && !p.dead) UI.Rect_(13, 13, 46, 46, new Color(.8f, .1f, .1f, .25f + .18f * Mathf.Sin(Time.time * 7))); UI.Sprite("k_portrait", 3, 2); UI.Text("body", s.xpLevel.ToString(), 36, 51, UI.Cream, Al.C);
        }
        static float ghostOf(PlayerController p) { var h = UIManager.I.hud; return h.ghost / p.maxHp; }
        void Gun(GameState s, PlayerController p, float dt)
        {
            var g = s.Equipped; if (g == null) return; var c = p.combat; var st = c.Stats; var wd = Database.Weapons[g.id]; int n = st.capacity; if (g.loaded < lastLoaded) spin = 1; lastLoaded = g.loaded; spin = Mathf.MoveTowards(spin, 0, dt * 6); float tx; if (wd.kind == WeaponKind.Revolver && n >= 5 && n <= 8)
            {
                float cx = 91, cy = 62, turn = 360f / n * ((n - g.loaded) - spin * spin); UI.Rot("k_cyl" + n, cx, cy, -turn, .86f, .86f); for (int i = 0; i < n; i++) { if (i < n - g.loaded) continue; float a = (360f / n * i - turn) * Mathf.Deg2Rad; UI.SpriteC("k_round", cx + Mathf.Sin(a) * 10.75f, cy - Mathf.Cos(a) * 10.75f, null, .8f); } tx = 114;
            }
            else { bool sh = wd.kind == WeaponKind.Shotgun; float x = 72; for (int i = 0; i < n; i++) UI.Sprite(sh ? "k_shell0" : "k_shell1", x + i * 7.5f, 47, i < g.loaded ? UI.White : new Color(.15f, .1f, .12f, .7f), 1.06f); tx = x + n * 7.5f + 5; }
            UI.Plate(tx - 6, 43, 78, 24, .8f); UI.Text("mid", g.loaded.ToString(), tx, 40, g.loaded == 0 ? UI.Red : UI.Cream); float w1 = UI.Width("mid", g.loaded.ToString()); UI.Text("body", "/" + c.Reserve, tx + w1 + 2, 46, UI.Dim); if (c.Reloading) UI.Text("body", "Loading", tx + 2, 63, UI.Gold); else if (g.loaded == 0 && c.Reserve > 0) UI.Hint(tx, 65, Act.Reload, "Reload"); else UI.Text("body", wd.displayName, tx, 63, UI.Cream);
        }
        static void Quick(GameState s, PlayerController p, WorldManager w)
        {
            var q = InventoryManager.QuickItem; Item(8, 76, q == null ? "ic_bandage" : "ic_" + Database.Items[q].icon, q == null ? 0 : s.Count(q), Act.Use); Item(38, 76, "ic_" + s.throwable, s.Count(s.throwable), Act.Throw); if (!p.mounted || w.horse == null) return; UI.Plate(74, 84, 104, 30, .9f); UI.SpriteC("ic_horse", 86, 99, null, .8f); UI.Text("body", s.horse.name, 100, 82, UI.Cream); UI.Bar(101, 103, 66, 4, w.horse.Stamina / w.horse.MaxStamina, UI.Green);
        }
        static void Item(float x, float y, string icon, int n, Act a) { UI.Panel("k_slot", x, y, 28, 28, null, 8, .9f); UI.Sprite(icon, x + 2, y + 2, n > 0 ? UI.White : new Color(1, 1, 1, .28f)); UI.Text("body", n.ToString(), x + 26, y + 12, n > 0 ? UI.Cream : UI.Dim, Al.R); if (!GameInput.UsingTouch) UI.Key(x + 6, y + 26, GameInput.Label(a)); }
        void Purse(GameState s)
        {
            if (lastMoney < 0) lastMoney = s.money; if (s.money != lastMoney) { moneyT = .5f; lastMoney += (int)Mathf.Sign(s.money - lastMoney) * Mathf.Max(1, Mathf.Abs(s.money - lastMoney) / 8); } moneyT -= Time.deltaTime; string m = "$" + lastMoney; float mw = UI.Width("mid", m) + 42; UI.Plate(636 - mw, 6, mw, 26); UI.SpriteC("ic_chip", 636 - mw + 15, 19, null, .8f); UI.Text("mid", m, 626, 5, moneyT > 0 ? UI.White : UI.Gold, Al.R);
            string day = "Day " + s.day + "   " + ((int)s.clock).ToString("00") + ":" + ((int)(s.clock % 1 * 60)).ToString("00"); float dw = UI.Width("body", day) + 22; UI.Plate(638 - mw - dw, 7, dw, 24, .85f); UI.Text("body", day, 627 - mw, 9, UI.Cream, Al.R); if (s.wanted > 0) { float ww = 20 + s.wanted * 15; UI.Plate(636 - ww, 33, ww, 20); for (int i = 0; i < 5; i++) if (i < s.wanted) UI.SpriteC("ic_star", 636 - ww + 17 + i * 15, 43, new Color(1, .5f, .4f), .72f + .05f * Mathf.Sin(Time.time * 6 + i)); }
        }
        void Objective(GameState s, WorldManager w, PlayerController p)
        {
            if (GameManager.I.bosses.active != null) return; var m = MissionManager.Current; string title, t; var opt = new List<string>(); float time = -1; if (m != null) { var d = Database.Missions[m.id]; if (m.stage >= d.objectives.Count) return; title = d.title; t = MissionManager.ProgressText(d, m, m.stage); for (int i = 0; i < d.objectives.Count; i++) if (d.objectives[i].optional && m.counts[i] < d.objectives[i].count) opt.Add("Also: " + MissionManager.ProgressText(d, m, i)); if (d.timeLimit > 0) time = m.timer; } else { title = null; t = null; }
            var job = GameManager.I.frontier.Job; if (job != null) { title = GameManager.I.frontier.JobTitle; t = job; opt.Clear(); } if (title == null) return; float pulse = UIManager.I.objPulse; var l = UI.Wrap("body", t, 184); var ol = new List<string>(); foreach (var o in opt) ol.AddRange(UI.Wrap("body", o, 184)); float hw = UI.Width("head", title) + 18; foreach (var q in l) hw = Mathf.Max(hw, UI.Width("body", q)); foreach (var q in ol) hw = Mathf.Max(hw, UI.Width("body", q)); hw = Mathf.Max(hw, 110);
            float h = 31 + (l.Count + ol.Count) * 15, x = 636 - hw - 24, y = s.wanted > 0 ? 56 : 36; UI.Inset(x, y, hw + 24, h, new Color(1, 1, 1, .92f)); if (pulse > 0) UI.Panel("k_glow", x - 5, y - 5, hw + 34, h + 10, new Color(1, .76f, .36f, Mathf.PingPong(pulse * 2, 1)), 12, .9f); UI.SpriteC("ic_quest", x + 16, y + 13, null, .75f); UI.Text("head", title, x + 26, y + 5, UI.Gold); UI.Rect_(x + 11, y + 22, hw + 2, 1, Line); for (int i = 0; i < l.Count; i++) UI.Text("body", l[i], x + 12, y + 23 + i * 15, UI.Cream); for (int i = 0; i < ol.Count; i++) UI.Text("body", ol[i], x + 12, y + 23 + (l.Count + i) * 15, UI.Dim);
            if (time >= 0) { string q = ((int)time / 60) + ":" + ((int)time % 60).ToString("00"); UI.Plate(560, y + h + 1, 76, 26); UI.Text("mid", q, 626, y + h, time < 30 ? UI.Red : UI.Cream, Al.R); }
        }
        void Way(WorldManager w, PlayerController p)
        {
            if (GameManager.I.bosses.active != null) return; var job = GameManager.I.frontier.Target; var wp = job ?? (MissionManager.Current == null ? null : MissionManager.Waypoint()); if (wp == null || w.InCombat && job == null) return; float dx = wp.Value - p.body.pos.x; var ui = CameraManager.I.WorldToUi(new Vector2(wp.Value, w.col.FloorBelow(wp.Value, p.body.pos.y + 60) + 92)); float bob = Mathf.Sin(Time.time * 4) * 2;
            if (ui.x > UI.L + 20 && ui.x < UI.R - 20) { if (Mathf.Abs(dx) > 34) UI.SpriteC("ic_quest", ui.x, Mathf.Max(60, ui.y) + bob + 8, new Color(1, 1, 1, .95f), .8f); return; } bool r = ui.x >= UI.R - 20; string yd = Mathf.RoundToInt(Mathf.Abs(dx) / 16) + " yd"; float yw = UI.Width("body", yd) + 24, x0 = r ? UI.R - yw - 2 : UI.L + 2; UI.Plate(x0, 158, yw, 42); UI.Rot("ic_quest", x0 + yw / 2 + (r ? 4 : -4) + bob * .6f, 170, r ? -90 : 90, .8f, .8f); UI.Text("body", yd, x0 + yw / 2, 179, UI.Cream, Al.C);
        }
        void Bars(WorldManager w, PlayerController p)
        {
            var boss = GameManager.I.bosses.active; if (boss != null && boss.introDone && !boss.dead) { UI.Plate(150, 6, 340, 44, .9f); UI.Head(320, 9, boss.title, UI.Cream); UI.Panel("k_slot", 176, 27, 288, 18, null, 8, .9f); float v = Mathf.Clamp01(boss.hp / boss.maxHp); UI.Fill("k_fill_red", 181, 32, 278 * v, 8); UI.Rect_(181, 32, 278 * v, 1, new Color(1, 1, 1, .3f)); for (int i = 1; i < 3; i++) UI.Rect_(181 + 278 * i / 3f, 31, 1.5f, 10, UI.Gold); UI.SpriteC("ic_skull", 172, 36); UI.SpriteC("ic_skull", 468, 36); }
            foreach (var a in w.actors) if (a is EnemyActor e && !e.dead && !e.isBoss && (e.hp < e.maxHp || e.bountyId != null || e.Chief) && !e.surrendered) { var u = CameraManager.I.WorldToUi(e.body.pos + new Vector2(0, e.Hitbox.height + 9)); if (u.x < UI.L - 20 || u.x > UI.R + 20) continue; bool big = e.bountyId != null || e.Chief; float hw = big ? 27 : 17; if (big) { float tw = UI.Width("body", e.displayName) + 22; UI.Plate(u.x - tw / 2, u.y - 21, tw, 18, .85f); UI.Text("body", e.displayName, u.x, u.y - 22, UI.Gold, Al.C); } UI.Rect_(u.x - hw - 1, u.y - 1, hw * 2 + 2, 6, new Color(.62f, .43f, .22f)); UI.Rect_(u.x - hw, u.y, hw * 2, 4, new Color(.07f, .03f, .04f)); UI.Fill("k_fill_red", u.x - hw, u.y, hw * 2 * Mathf.Clamp01(e.hp / e.maxHp), 4); }
        }
        void Chain(KillChain c)
        {
            if (c.count < 2) return; float k = Mathf.Clamp01(c.shown * 7), a = Mathf.Clamp01(c.left * 2); UI.alpha = a; float y = GameManager.I.bosses.active != null ? 58 : 44, pop = 1 + (1 - k) * .5f, w = UI.Width("title", c.label) + 96; UI.Strip("k_brush", 320 - w * pop / 2, y, w * pop, 36, null, 32 * pop); UI.Text("title", c.label, 320, y + 2, UI.Cream, Al.C); UI.Text("mid", "x" + c.count, 320 + w / 2 - 18, y - 4, UI.Gold, Al.C); UI.Rect_(270, y + 35, 100, 3, new Color(0, 0, 0, .6f)); UI.Rect_(270, y + 35, 100 * Mathf.Clamp01(c.left / KillChain.Window), 3, UI.Gold); UI.alpha = 1;
        }
        void Activities(GameManager gm, WorldManager w)
        {
            if (gm.waves.Active) { UI.Plate(262, 6, 116, 56, .9f); if (gm.waves.Endless) { UI.Text("body", "WAVE", 320, 5, UI.Gold, Al.C); UI.Text("huge", gm.waves.Wave.ToString(), 320, 16, UI.Cream, Al.C); UI.Plate(262, 62, 116, 20, .8f); UI.Text("body", gm.waves.Rest > 0 ? "Next in " + Mathf.CeilToInt(gm.waves.Rest) : w.CountEnemies("wave") + " left", 320, 62, UI.Cream, Al.C); } else { UI.Text("huge", Mathf.CeilToInt(gm.waves.left).ToString(), 320, 6, UI.Cream, Al.C); UI.Text("body", "Wave " + Mathf.Max(1, gm.waves.Wave), 320, 43, UI.Gold, Al.C); } }
            var r = gm.range; if (r.Active) { UI.Plate(246, 6, 148, 56, .9f); UI.Text("huge", r.score.ToString(), 320, 5, UI.Cream, Al.C); UI.Text("body", Mathf.CeilToInt(r.left) + "s    streak x" + Mathf.Min(4, 1 + r.streak / 4), 320, 43, UI.Gold, Al.C); }
            var h = gm.race; if (h.Active) { if (!h.Running) UI.Text("huge", h.count > 3 ? "Ready" : Mathf.CeilToInt(h.count).ToString(), 320, 120, UI.Gold, Al.C); else { UI.Plate(166, 4, 308, 44, .9f); UI.Text("mid", new[] { "", "1st", "2nd", "3rd", "4th" }[Mathf.Clamp(h.place, 1, 4)], 320, 4, UI.Cream, Al.C); UI.Rect_(180, 36, 280, 2, UI.Dim); foreach (var q in h.Rivals) UI.Rect_(180 + 278 * h.Progress(q.body.pos.x), 32, 4, 9, UI.Red); UI.Rect_(180 + 278 * h.Progress(w.player.body.pos.x), 30, 5, 13, UI.Gold); } UI.Hint(320, 330, Act.Dodge, "Spur    Jump the fences", Al.C); }
        }
        void Prompt(WorldManager w, PlayerController p) { var n = w.Nearest(); if (n == null || w.InCombat && n.priority < 3 || p.mounted || n.Label == "") return; var u = CameraManager.I.WorldToUi(new Vector2(n.pos.x, n.pos.y + (n.priority >= 3 ? 80 : 74))); float x = Mathf.Clamp(u.x, UI.L + 90, UI.R - 90), y = Mathf.Clamp(u.y - 8, 74, 300), tw = UI.Width("body", n.Label) + UI.Width("body", GameInput.Label(Act.Interact)) + 42; UI.Plate(x - tw / 2, y - 4, tw, 24); UI.Hint(x, y, Act.Interact, n.Label, Al.C); }
        /// <summary>No sight to steer: corner marks show who the next shot goes to.</summary>
        void Cross(PlayerController p)
        {
            var c = p.combat; var a = c.Target; if (c.drawn && a != null) { var hb = a.Hitbox; var lo = CameraManager.I.WorldToUi(new Vector2(hb.xMin - 5, hb.yMin - 1)); var hi = CameraManager.I.WorldToUi(new Vector2(hb.xMax + 5, hb.yMax + 5)); var k = a is EnemyActor e && e.Engaged || a is TargetActor ? UI.Red : UI.Gold; k.a = .85f; for (int i = 0; i < 4; i++) { bool r = i % 2 == 1, t = i > 1; float x = r ? hi.x : lo.x, y = t ? hi.y : lo.y; UI.Rect_(r ? x - 6 : x, y - .75f, 6, 1.5f, k); UI.Rect_(x - .75f, t ? y : y - 6, 1.5f, 6, k); } } if (c.hitMark <= 0) return; Vector2 u = CameraManager.I.WorldToUi(c.aimPoint); var km = c.hitKill ? UI.Red : UI.White; for (int i = 0; i < 4; i++) { float sx = i < 2 ? -1 : 1, sy = i % 2 == 0 ? -1 : 1; UI.Line(u.x + sx * 5, u.y + sy * 5, u.x + sx * 9, u.y + sy * 9, 1.4f, km); }
        }
        /// <summary>The Sight's own picture: burning edges and a brand on every man who means harm.</summary>
        static void Sight(DeadEye d)
        {
            float g = d.glow; UI.alpha = g; UI.Panel("k_vig", UI.L, 0, UI.FW, 360, new Color(1, .42f, .12f, .6f + .12f * Mathf.Sin(Time.time * 7)), 80); UI.Rect_(UI.L, 0, UI.FW, 10 * g, Color.black); UI.Rect_(UI.L, 360 - 10 * g, UI.FW, 10 * g, Color.black); foreach (var a in DeadEye.Marked()) { var u = CameraManager.I.WorldToUi(a.Center); UI.Rot("k_ret", u.x, u.y, Time.time * 50, .85f + (1 - g), .85f + (1 - g), new Color(1, .5f, .3f, .95f)); } UI.alpha = 1;
        }
        static void Tip(GameManager gm)
        {
            if (gm.tipT <= 0 || gm.tip == null) return; float a = Mathf.Clamp01(gm.tipT); UI.alpha *= a; bool th = GameInput.UsingTouch; var two = gm.tip.Split(new[] { " || " }, System.StringSplitOptions.None); var l = UI.Wrap("body", two[th ? two.Length - 1 : 0], th ? 300 : 380); float tw = 0; foreach (var z in l) tw = Mathf.Max(tw, UI.Width("body", z)); if (th && UIManager.I.Announcing) { UI.alpha = 1; return; } float y = th ? 58 : 322 - l.Count * 15; UI.Inset(320 - tw / 2 - 20, y, tw + 40, l.Count * 15 + 22); for (int i = 0; i < l.Count; i++) UI.Text("body", l[i], 320, y + 10 + i * 15, UI.Cream, Al.C); UI.alpha = 1;
        }
    }

    /// <summary>Conversation panel, document reader, and spoken captions during boss introductions.</summary>
    public class DialogueHud
    {
        static void Face(string f, float x, float y, float s) { UI.Rect_(x + 4, y + 4, s - 8, s - 8, new Color(.16f, .09f, .1f)); UI.SpriteC(f, x + s / 2, y + s / 2, null, (s - 10) / 64f); UI.Panel("k_glow", x - 1, y - 1, s + 2, s + 2, new Color(.9f, .62f, .3f, .35f), 12, .7f); var k = new Color(.72f, .5f, .24f); UI.Rect_(x + 3, y + 3, s - 6, 1.5f, k); UI.Rect_(x + 3, y + s - 4.5f, s - 6, 1.5f, k); UI.Rect_(x + 3, y + 3, 1.5f, s - 6, k); UI.Rect_(x + s - 4.5f, y + 3, 1.5f, s - 6, k); }
        public void Caption() { var d = DialogueManager.I; UI.Rect_(UI.L, 296, UI.FW, 64, new Color(0, 0, 0, .88f)); if (d.face != "") Face(d.face, 92, 298, 58); UI.Text("head", d.speaker, 162, 300, UI.Gold); UI.Block("body", d.caption, 162, 316, 400, UI.Cream); }
        public void Draw(float dt)
        {
            var d = DialogueManager.I; if (d.document) { var l = UI.Wrap("body", d.text, 344); float h = Mathf.Max(84, l.Count * 16 + 58), y0 = 180 - h / 2; UI.Rect_(UI.L, 0, UI.FW, 360, new Color(0, 0, 0, .45f)); UI.Paper(320 - 202, y0, 404, h); UI.Block("body", d.text, 320 - 172, y0 + 22, 344, UI.Ink, Al.L, (int)d.shown * 3, false); if (!d.Typing) UI.Hint(500, y0 + h - 8, Act.Accept, "Close", Al.R); if (d.Typing) d.shown += dt * 90; return; }
            int n = d.choices.Count; if (d.text == "" && n == 0) return; float y = 254; if (n > 0) y = 254 - Mathf.Max(0, n - 2) * 21; float bh = 354 - y; UI.Board(74, y, 492, bh); float tx = d.face != "" ? 180 : 100, tw = d.face != "" ? 362 : 440; if (d.face != "") { bool talk = d.Typing && (int)(Time.time * 9) % 2 == 0; Face(talk && Art.Has(d.face + "_t") ? d.face + "_t" : d.face, 92, y + 14, 76); } if (d.speaker != "") { float sw = UI.Width("head", d.speaker) + 60; UI.Strip("k_ribbon", tx - 20, y - 11, sw, 28, null, 26); UI.Text("head", d.speaker, tx - 20 + sw / 2, y - 7, UI.Ink, Al.C, false); }
            float ty = y + 17; float used = UI.Block(SettingsManager.S.largeText && n == 0 ? "mid" : "body", d.text, tx, ty, tw, d.speaker == "" ? new Color(.82f, .74f, .62f) : UI.Cream, Al.L, (int)d.shown); if (n > 0 && (!d.Typing || d.text == "")) { float cy = Mathf.Max(ty + used + 3, 354 - n * 21 - 11); for (int i = 0; i < n; i++) { if (UI.Row(tx - 6, cy, tw + 4, 20)) { d.Choose(i); break; } UI.Text("body", d.choices[i], tx + 6, cy + 1, UI.LastFocused ? UI.White : UI.Cream); cy += 21; } } else if (!d.Typing && Mathf.Sin(Time.time * 6) > -.2f) UI.Hint(548, 328, Act.Interact, "", Al.R);
        }
    }

    /// <summary>The duel's own presentation: letterbox, split close-ups of eyes and holster, the word, and the rising sight.</summary>
    public class DuelHud
    {
        static void Brush(string text, float y, string brush = "k_brush", string font = "huge", float pop = 1) { float w = UI.Width(font, text) + 130, h = Art.Fonts[font].height * 1.34f; UI.Strip(brush, 320 - w * pop / 2, y - h * (pop - 1) / 2, w * pop, 36, null, h * pop); UI.Text(font, text, 320, y + h / 2 - Art.Fonts[font].height / 2f, UI.Cream, Al.C); }
        static void Names(DuelManager d, float e)
        {
            var s = GameManager.I.state; float off = (1 - Mathf.Clamp01(e * 1.5f)) * 220; void One(float x, bool right, string name, int rating) { UI.Strip("k_ribbon", x, 30, 176, 28, null, 26); UI.Text("head", name, x + 88, 34, UI.Ink, Al.C, false); UI.Plate(x + 28, 55, 120, 18, .9f); UI.Text("body", DuelManager.Rank(rating), x + 88, 54, UI.Gold, Al.C); } One(UI.L + 8 - off, false, "Nathaniel Rook", s.duelRating); One(UI.R - 184 + off, true, d.foe.displayName, d.foe.rating);
        }
        public void Draw(DuelManager d, float dt)
        {
            var c = CameraManager.I; float lb = c.letterbox * 26; UI.Rect_(UI.L, 0, UI.FW, lb, Color.black); UI.Rect_(UI.L, 360 - lb, UI.FW, lb, Color.black); float e = d.eyeOpen; if (e > 0)
            {
                float ex = (UI.FW - 640) / 2, h = 52 * Mathf.Clamp01(e * 1.2f), sl = (1 - e) * (340 + ex); float y0 = 78; string fe = "eyes_" + d.foe.sprite; if (Art.Has(fe)) { UI.Rect_(UI.L, y0 - 2, UI.FW / 2 - sl, h + 4, Color.black); UI.Rect_(320 + sl, y0 - 2, UI.FW / 2, h + 4, Color.black); UI.Crop("eyes_rook", -sl, y0, new Rect(0, 26 - h / 2, 318, h)); UI.Crop(fe, 322 + sl, y0, new Rect(0, 26 - h / 2, 318, h), null, true); var k = new Color(.78f, .55f, .27f); UI.Rect_(UI.L, y0 - 3, UI.FW / 2 - sl, 1.5f, k); UI.Rect_(UI.L, y0 + h + 1.5f, UI.FW / 2 - sl, 1.5f, k); UI.Rect_(320 + sl, y0 - 3, UI.FW / 2, 1.5f, k); UI.Rect_(320 + sl, y0 + h + 1.5f, UI.FW / 2, 1.5f, k); }
                if (d.phase != DuelPhase.Approach) { int fr = d.phase == DuelPhase.Wait ? (Mathf.Sin(Time.time * 5) > .6f ? 1 : 0) : 0; UI.Panel("k_leather", 2 - sl, 212, 126, 126, null, 20, .7f); UI.Rect_(8 - sl, 218, 114, 114, UI.Shade); UI.Sprite("holster_" + fr, 9 - sl, 219); }
            }
            if (d.phase == DuelPhase.Stance || d.phase == DuelPhase.Wait || d.phase == DuelPhase.Draw) Names(d, e);
            switch (d.phase)
            {
                case DuelPhase.Approach: { float a = Mathf.Clamp01(d.t * 2); UI.alpha = a; UI.Plate(110, 268, 420, 64); Brush(d.foe.displayName, 212); UI.Head(320, 270, d.foe.title); UI.Text("body", "\"" + d.foe.intro + "\"", 320, 288, UI.Cream, Al.C); UI.Text("body", "Rating " + d.foe.rating + "   " + DuelManager.Rank(d.foe.rating) + (d.foe.rounds > 1 ? "   Best of " + d.foe.rounds : ""), 320, 305, UI.Dim, Al.C); UI.alpha = 1; break; }
                case DuelPhase.Stance: UI.Plate(140, 278, 360, 50); UI.Text("title", d.caption, 320, 278, UI.Cream, Al.C); UI.Text("body", Difficulty.AutoDuel ? "Tap when you see the word. One tap does it all." : "Draw when you see the word. Not before.", 320, 304, UI.Dim, Al.C); break;
                case DuelPhase.Wait: { float k = .5f + .5f * Mathf.Sin(Time.time * (3 + d.tension * 7)); UI.Panel("k_slot", 216, 302, 208, 16, null, 8, .8f); UI.Fill("k_fill_red", 320 - 98 * d.tension, 307, 196 * d.tension, 6, new Color(1, 1, 1, .6f + .4f * k)); UI.SpriteC("ic_skull", 320, 310, null, .9f + .12f * k * d.tension); if (d.feintT > 0) { UI.Plate(220, 274, 200, 22); UI.Text("body", d.feint, 320, 275, UI.Cream, Al.C); } break; }
                case DuelPhase.Draw: Sight(d); break; case DuelPhase.Foul: Brush("FOUL", 150); UI.Plate(170, 212, 300, 24); UI.Text("head", d.caption, 320, 215, UI.Cream, Al.C); break;
                case DuelPhase.Resolve: case DuelPhase.Round: UI.Plate(130, 282, 380, 36); UI.Text("title", d.caption, 320, 287, UI.Cream, Al.C); Score(d); break; case DuelPhase.End: End(d); break;
            }
        }
        void Score(DuelManager d) { if (d.foe.rounds < 2) return; UI.Plate(260, 252, 120, 28); UI.Text("mid", d.pWins + "  -  " + d.fWins, 320, 252, UI.Gold, Al.C); }
        void Sight(DuelManager d)
        {
            if (!d.playerDrawn) { float k = 1 + Mathf.Max(0, .18f - d.clock) * 4; Brush("DRAW!", 150, "k_brush", "huge", k); Brush("React!", 208, "k_brushd", "head"); UI.Hint(320, 240, Act.Fire, "Draw", Al.C); return; } if (d.caption != "") { UI.Plate(200, 138, 240, 24); UI.Text("head", d.caption, 320, 141, UI.Cream, Al.C); }
            // vertical gauge: hip to sky, with the zones drawn where the shot will land
            float x = UI.R - 46, y0 = 318, h = 168; UI.Inset(x - 60, y0 - h - 20, 96, h + 40); void Z(float a, float b, Color c) { UI.Rect_(x - 8, y0 - b * h, 16, (b - a) * h, c); } UI.Rect_(x - 10, y0 - h - 2, 20, h + 4, new Color(.62f, .43f, .22f)); UI.Rect_(x - 9, y0 - h - 1, 18, h + 2, UI.Shade); Z(0, 1, new Color(.25f, .17f, .16f)); Z(.28f, .415f, new Color(.55f, .48f, .3f)); Z(.415f, .585f, UI.Red); Z(.585f, .72f, new Color(.42f, .34f, .36f)); UI.Text("body", "hand", x - 14, y0 - .35f * h - 10, UI.Dim, Al.R); UI.Text("body", "heart", x - 14, y0 - .5f * h - 10, UI.Cream, Al.R); UI.Text("body", "hat", x - 14, y0 - .65f * h - 10, UI.Dim, Al.R); float s = d.Sight01, sy = y0 - s * h; UI.Rect_(x - 14, sy - 1, 28, 3, UI.White);
            var b = CameraManager.I.WorldToUi(Target(d, s)); UI.SpriteC("duelret", b.x, b.y, d.Zone == "chest" ? UI.Red : d.Zone == "" ? new Color(1, 1, 1, .6f) : UI.Gold); if (!d.playerFired) UI.Hint(320, 318, Act.Fire, "Fire", Al.C);
        }
        static Vector2 Target(DuelManager d, float s) { var p = d.FoePos; return new Vector2(p.x, p.y + Mathf.Lerp(4, 84, s)); }
        void End(DuelManager d)
        {
            var r = d.result; UI.Board(180, 84, 280, 222); Brush(r.won ? "Victory" : "Beaten", 62, r.won ? "k_brushg" : "k_brush", "huge"); UI.Block("body", "\"" + d.caption + "\"", 204, 120, 232, UI.Cream, Al.C); UI.Inset(200, 158, 240, 88); float y = 166; void L(string a, string b) { UI.Text("body", a, 214, y, UI.Dim); UI.Text("body", b, 362, y, UI.Cream, Al.R); y += 17; } L("Reaction", r.reactionMs > 0 ? r.reactionMs + " ms" : "-"); L("Shot landed", r.totalMs > 0 ? r.totalMs + " ms" : "-"); L("Accuracy", Mathf.RoundToInt(r.accuracy * 100) + "%"); L("Duel rating", GameManager.I.state.duelRating + (r.ratingDelta >= 0 ? "  +" : "  ") + r.ratingDelta); UI.Panel("k_slotsel", 374, 172, 56, 58, null, 8, 1.2f); UI.Text("huge", r.won ? r.grade.ToString() : "-", 402, 179, r.grade == 'S' ? UI.Gold : UI.Cream, Al.C); UI.Head(320, 252, DuelManager.Rank(GameManager.I.state.duelRating)); if (d.t > 1.2f) UI.Hint(320, 274, Act.Accept, "Continue", Al.C);
        }
    }
}
