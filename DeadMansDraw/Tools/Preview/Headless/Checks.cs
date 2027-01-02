using System; using System.Collections.Generic; using System.Linq; using UnityEngine; using DeadMansDraw;
/// <summary>Fast structural checks: every level builds and can be walked, every conversation branch ends, every screen survives random input.</summary>
static class Checks
{
    static int fails; static void Bad(string s) { fails++; Console.WriteLine("FAIL " + s); }
    static GameManager G => GameManager.I;
    public static int Run(string part)
    {
        Program.NewGame(); G.GodMode = true; if (part is "all" or "levels") Levels(); if (part is "all" or "talk") Talk(); if (part is "all" or "screens") Screens(); if (part is "all" or "frontier") Frontier();
        foreach (var e in ScriptRunner.Errors.Concat(DialogueManager.Errors).Concat(UnityEngine.Debug.ErrorLog).Distinct()) Bad("logged: " + e);
        Console.WriteLine(fails == 0 ? part + ": ALL CHECKS PASSED" : fails + " FAILURES"); return fails == 0 ? 0 : 1;
    }
    static void Levels()
    {
        var s = G.state;
        foreach (var lv in Database.Levels.Values.OrderBy(l => l.id))
        {
            Program.Quiet(); WorldManager.I.Load(lv.id, null); Program.Frames(2); var col = WorldManager.I.col; var from = WorldManager.I.spawns.Values.First(); var nav = new Nav(col, from); int things = 0;
            foreach (var sp in WorldManager.I.spawns) if (!nav.Near(sp.Value, 14, 10, out _)) Bad(lv.id + ": spawn " + sp.Key + " cut off from the first spawn");
            foreach (var p in lv.objects)
            {
                float dx = 20, dy = 40; switch (p.type) { case "door": dx = 16; break; case "exit": dx = p.w / 2; dy = 300; break; case "chest": case "inspect": case "use": case "npc": break; case "pickup": dx = 14; dy = 20; break; case "landmark": dx = p.w / 2; dy = p.y > 0 ? 14 : 400; break; case "trigger": dx = p.w / 2; dy = 150; break; case "enemy": dy = 60; break; default: continue; }
                things++; if (!nav.Near(new Vector2(p.x, p.y), dx, dy, out _)) Bad($"{lv.id}: {p.type} '{p.id}{(p.type == "door" ? p.data : "")}' at {p.x},{p.y} can not be reached");
            }
            foreach (var sp in WorldManager.I.spawns) foreach (var e in WorldManager.I.exits) if (e.r.Contains(sp.Value)) Bad(lv.id + ": spawn " + sp.Key + " sits inside an exit");
            // can you get back from everywhere?  pits that only let you in are soft locks
            foreach (var k in nav.at.Where((x, i) => i % 37 == 0)) { var back = new Nav(col, k.Value, p => Mathf.Abs(p.x - from.x) < 14 && Mathf.Abs(p.y - from.y) < 12); if (!back.Near(from, 14, 12, out _)) { Bad($"{lv.id}: no way back from {k.Value.x:0},{k.Value.y:0}"); break; } }
            Console.WriteLine($"level {lv.id,-18} {things,3} things, {nav.at.Count,5} standing spots, {WorldManager.I.actors.Count,2} actors");
        }
    }
    static void Talk()
    {
        var s = G.state; // conversations: random walks with random world state until every label has been seen
        int lines = 0; var R = new System.Random(3); foreach (var d in Database.Dialogues.Values)
        {
            var seen = new HashSet<string>(); for (int run = 0; run < 900; run++)
            {
                Program.Quiet(); G.Transition(null); typeof(GameManager).GetField("pending", (System.Reflection.BindingFlags)36).SetValue(G, null); s.flags.Clear(); s.missions.Clear(); s.items.Clear(); s.tally.Clear(); G.duel.Abort(); G.waves.Stop(); G.race.Stop(); G.range.Stop(); s.money = R.Next(0, 400); foreach (var t in d.script.Split('\n').Where(x => x.Contains("->")).OrderBy(_ => R.Next())) foreach (var q in t.Split("->")[0].Trim('?', '*', ' ').Split(new[] { ' ', '|' })) Force(q.Trim(), R.Next(2) == 0); int guard = 0; DialogueManager.I.Begin(d.id, null);
                while (DialogueManager.I.Active && guard++ < 200) { seen.Add(DialogueManager.I.text); DialogueManager.I.shown = 999; if (DialogueManager.I.choices.Count > 0) { foreach (var c in DialogueManager.I.choices) seen.Add(c); DialogueManager.I.Choose(R.Next(DialogueManager.I.choices.Count)); } else { GameInput.ClearInjected(); GameInput.Poll(.02f); GameInput.Inject(Act.Accept, true); GameInput.Poll(.02f); DialogueManager.I.Tick(.2f); } }
                if (guard >= 200) { Bad("dialogue " + d.id + " does not end"); break; }
            }
            int n = 0, all = 0; foreach (var l in d.script.Split('\n').Select(x => x.Trim())) { if (l == "" || ":#!?".Contains(l[0]) || l.StartsWith("->")) continue; all++; string t = l[0] == '*' ? l.Substring(1).Split("->")[0].Split('|')[0].Trim() : l.Substring(l.IndexOf(':') + 1).Trim(); if (seen.Any(x => x == t || t.Contains('{') && x != null && x.StartsWith(t.Split('{')[0]))) n++; else Bad($"dialogue {d.id}: never shown: {t}"); } lines += n;
        }
        Console.WriteLine($"dialogue: {Database.Dialogues.Count} conversations, {lines} lines and choices all seen");
    }
    static void Screens()
    {
        var s = G.state; var R = new System.Random(5); // screens under random input
        foreach (var make in new Func<GameScreen>[] { () => new PauseScreen(), () => new BookScreen(0), () => new BookScreen(1), () => new BookScreen(2), () => new BookScreen(3), () => new MapScreen(), () => new ShopScreen("store"), () => new ShopScreen("guns"), () => new GunsmithScreen(), () => new StableScreen(), () => new BountyScreen(), () => new PokerScreen(2), () => new SettingsScreen(), () => new CreditsScreen(), () => new EndingScreen(), () => new SlotScreen(SlotMode.Save), () => new BookScreen(4), () => new BookScreen(5), () => new CircuitScreen(), () => new CrackScreen("money:5", "x"), () => new ShopScreen("trader") })
        {
            Program.NewGameFast(); G.state.money = 3000; foreach (var w in Database.Weapons.Keys.Take(4)) InventoryManager.GiveWeapon(w); foreach (var i in Database.Items.Keys) InventoryManager.Give(i, 2); var scr = make(); string name = scr.GetType().Name; try { UIManager.I.Open(scr); Act[] keys = { Act.Up, Act.Down, Act.Left, Act.Right, Act.Accept, Act.Accept, Act.TabL, Act.TabR, Act.Back }; for (int i = 0; i < 1500; i++) { GameInput.ClearInjected(); if (i % 2 == 0) GameInput.Inject(keys[R.Next(keys.Length)], true); Program.Frames(1); if (!UIManager.I.AnyOpen) { if (G.mode != GameMode.Playing || DialogueManager.I.Active || G.Transitioning) { Program.NewGameFast(); G.state.money = 3000; } UIManager.I.Open(make()); } } } catch (Exception e) { Bad(name + " threw " + e.Message + "\n" + e.StackTrace.Split('\n')[0]); } UIManager.I.CloseAll();
        }
        Console.WriteLine("screens: 21 screens x 1500 random presses"); SettingsManager.S.gamepad = true;
        // save and load round trip
        Program.NewGameFast(); s = G.state; s.money = 777; s.flags.Add("x"); InventoryManager.Give("dynamite", 3); s.weapons[0].barrel = 2; string a = JsonUtility.ToJson(s); SaveManager.Save(2, s); var g = SaveManager.Load(2); if (g == null || JsonUtility.ToJson(g) != a) Bad("save round trip differs"); else Console.WriteLine("save: written, read back, identical (" + a.Length + " bytes)");
    }
    /// <summary>Everything the open country can throw at somebody: each kind of meeting on each road, hideouts, raids, treasure, safes, the stand, the circuit, the turret, the train and generated bounties.</summary>
    static void Frontier()
    {
        Program.NewGameFast(); var s = G.state; G.GodMode = true; var w = WorldManager.I; s.xpLevel = 6; s.kills = 40; s.missions.Add(new MissionProgress { id = "grave", done = true }); s.missions.Add(new MissionProgress { id = "dead_man", done = true }); int ran = 0; var fm = G.frontier; InventoryManager.Give("ammo_rev", 400);
        void KillAll(string tag) { foreach (var a in w.actors.ToArray()) if (a is EnemyActor e && !e.dead && (tag == null || e.HasTag(tag))) { e.hp = 0; e.Die(new Hit { source = w.player, dir = Vector2.right, damage = 999, kind = "bullet" }); } else if (a is Animal n && !n.dead && n.displayName != "Deer") { n.hp = 1; n.TakeHit(new Hit { source = w.player, dir = Vector2.right, damage = 999, kind = "bullet" }); } }
        void Clear() { Program.Quiet(); int g = 0; while (g++ < 900 && (G.Busy || G.Transitioning || DialogueManager.I.Active || UIManager.I.AnyOpen)) { Program.Quiet(); if (G.duel.Active) G.duel.Abort(); Program.Frames(1); } }
        foreach (var lv in new[] { "dusty_outskirts", "dusty_creek", "red_rock", "salt_flats", "deadmans_canyon", "blackwater", "high_pass", "ghost_town" }) foreach (FrontierManager.Kind k in Enum.GetValues(typeof(FrontierManager.Kind)))
        {
            if (k == FrontierManager.Kind.None) continue; Clear(); w.Load(lv, w.spawns.Count > 0 && Database.Levels[lv].objects.Any(o => o.type == "spawn" && o.id == "west") ? "west" : null); Program.Frames(3); s.flags.RemoveAll(f => f.StartsWith("map_")); int was = Challenges.Count("road"); if (!fm.Begin(k)) { w.player.facing = -w.player.facing; if (!fm.Begin(k)) { Console.WriteLine($"  no room for {k} in {lv}"); continue; } } ran++;
            Program.Frames(30); if (fm.Target == null) Bad($"{lv}/{k}: nowhere to point"); if (fm.Job == null) Bad($"{lv}/{k}: no job line"); foreach (var a in w.actors) if (a.body.pos.y < w.col.GroundY(a.body.pos.x) - 30) Bad($"{lv}/{k}: {a.displayName} under the ground"); if (k is FrontierManager.Kind.Trader or FrontierManager.Kind.Pedlar or FrontierManager.Kind.Challenger) ScriptRunner.Run("event met"); else KillAll("enc"); Program.Frames(4);
            if (k == FrontierManager.Kind.Wagon) { var it = w.interact.FirstOrDefault(i => i.label != null && i.label.StartsWith("Break open")); if (it == null) Bad(lv + ": no strongbox"); else it.use(); } Program.Frames(4); if (fm.current != FrontierManager.Kind.None) Bad($"{lv}/{k} does not end"); if (k != FrontierManager.Kind.Challenger && Challenges.Count("road") != was + 1) Bad($"{lv}/{k} not counted");
        }
        Console.WriteLine("meetings on the road: " + ran + " staged and resolved");
        foreach (var h in new[] { "hornet_gulch", "drowned_fort", "bandit_mesa" }) { Clear(); w.Load(h, "west"); Program.Frames(3); int n = Hideouts.Men, m = s.money; if (n < 6 || fm.Job == null) Bad(h + " has nobody in it"); if (!w.actors.Any(a => a is EnemyActor e && e.Chief)) Bad(h + " has no chief"); KillAll("camp"); Program.Frames(3); if (Hideouts.Left(h) != 2 || s.money <= m) Bad(h + " did not pay out"); w.Load(h, "west"); Program.Frames(3); if (Hideouts.Men != 0) Bad(h + " refilled at once"); s.day += 3; w.Load(h, "west"); Program.Frames(3); if (Hideouts.Men != n) Bad(h + " did not refill: " + Hideouts.Men); Console.WriteLine($"hideout {h}: {n} men, chief, pay, empty for two days, back on the third"); }
        foreach (var d in Holdings.All) { Clear(); s.money = 9000; if (!Holdings.Buy(d)) Bad("could not buy " + d.id); Holdings.Improve(d); var hs = Holdings.Get(d.id); int m = s.money; s.day++; hs.paidDay = s.day - 1; Holdings.Morning(); if (!s.holdings.Any(x => x.raided) && s.money <= m) Bad(d.id + " did not pay"); foreach (var x in s.holdings) x.raided = false; hs.raided = true; w.Load(d.level, null); Program.Frames(3); if (Holdings.RaidersLeft < 3) Bad(d.id + ": no raiders"); KillAll("raid"); Program.Frames(3); if (hs.raided) Bad(d.id + ": raid does not end"); } Console.WriteLine("holdings: 6 bought, improved, paid, raided and defended");
        foreach (var t in Treasures.All) { Clear(); s.flags.Remove("map_" + t.id); Treasures.GiveMap(t.id); w.Load(t.level, null); Program.Frames(3); var nav = new Nav(w.col, w.spawns.Values.First()); if (!nav.Near(new Vector2(t.x, w.col.GroundY(t.x)), 20, 20, out _)) Bad(t.id + " can not be reached"); var it = w.interact.FirstOrDefault(i => i.label == "Dig"); if (it == null) { Bad(t.id + " not placed"); continue; } it.use(); Program.Frames(3); if (!Treasures.Dug(t.id)) Bad(t.id + " not dug"); } Console.WriteLine("treasure: 8 maps, 8 holes");
        // the stand
        Clear(); w.Load("boot_hill", "west"); Program.Frames(3); G.waves.BeginEndless(); int top = 0; for (int i = 0; i < 60 * 400 && G.waves.Wave < 11; i++) { Program.Frames(1); if (i % 40 == 0) KillAll("wave"); top = Math.Max(top, G.waves.Wave); } if (top < 11) Bad("the stand stalls at wave " + top); int mm = s.money; G.waves.Stop(); if (s.money <= mm) Bad("the stand does not pay"); Console.WriteLine($"the stand: {top} waves, best {s.arenaBest}, paid ${s.money - mm}"); G.waves.BeginEndless(); Program.Frames(400); G.GodMode = false; w.player.hp = 1; w.player.TakeHit(new Hit { damage = 50, dir = Vector2.up, kind = "bullet" }); Program.Frames(300); if (w.player.dead || G.waves.Active || G.mode != GameMode.Playing) Bad("falling in the stand does not put you back on your feet"); G.GodMode = true;
        // the circuit: generated people must be sane and distinct enough
        for (int i = 0; i < 40; i++) { var d = Circuit.Foe(i); if (Art.Get("face_" + d.sprite) == null || d.reaction < .3f || d.displayName.Length > 22) Bad("circuit " + i + " " + d.displayName); } Clear(); w.Load("range_yard", null); Program.Frames(3); int c0 = s.circuit; Circuit.Start(); for (int i = 0; i < 60 * 60 && G.duel.Active; i++) { GameInput.ClearInjected(); if (G.duel.phase == DuelPhase.Draw && i % 8 == 0 || G.duel.phase == DuelPhase.End && i % 30 == 0) GameInput.Inject(Act.Fire, true); Program.Frames(1); } GameInput.ClearInjected(); if (G.duel.Active) Bad("circuit duel does not end"); Console.WriteLine("the circuit: 40 rivals sane, one fought, rung " + c0 + " -> " + s.circuit);
        // safes, by pressing the button when the mark is green
        for (int k = 0; k < 2; k++) { Clear(); Difficulty_(k == 1); UIManager.I.Open(new CrackScreen("money:50", "test_safe" + k)); for (int i = 0; i < 60 * 60 && UIManager.I.Top is CrackScreen cs; i++) { GameInput.ClearInjected(); if (cs.Hot) GameInput.Inject(Act.Accept, true); Program.Frames(1); } GameInput.ClearInjected(); if (!s.Has("test_safe" + k)) Bad("the safe does not open, touch=" + (k == 1)); } Difficulty_(false); Console.WriteLine("safes: opened by button on both rule sets");
        // the gatling
        Clear(); w.Load("drowned_fort", "west"); Program.Frames(3); { var g = w.interact.First(i => i.label == "Man the gatling"); w.player.Place(g.pos, 1); g.use(); int k0 = s.kills; for (int i = 0; i < 60 * 12; i++) { GameInput.ClearInjected(); GameInput.Inject(Act.Fire, true); Program.Frames(1); } GameInput.ClearInjected(); if (w.player.post == null) Bad("thrown off the gatling"); GameInput.Inject(Act.Jump, true); Program.Frames(2); GameInput.ClearInjected(); if (w.player.post != null) Bad("can not leave the gatling"); Console.WriteLine("gatling: 12 seconds, " + (s.kills - k0) + " down, and off again"); }
        // the train: stand on every car for a while, and fall off once
        Clear(); w.Load("express", "west"); Program.Frames(60); if (!w.Moving || w.player.body.pos.y < 20) Bad("not standing on the train: " + w.player.body.pos); G.GodMode = false; w.player.hp = 100; w.player.body.pos = new Vector2(300, 2); w.player.body.ledge = null; Program.Frames(40); if (w.player.body.pos.y < 20 || w.player.hp > 90) Bad($"falling off the train: y {w.player.body.pos.y} hp {w.player.hp}"); G.GodMode = true; Program.Frames(600); int under = w.actors.Count(a => !a.dead && a.body.pos.y < 20); if (under > 0) Bad(under + " men standing on the track"); Console.WriteLine("the train: rides, and puts back whoever falls");
        // generated bounties over thirty days
        Clear(); w.Load("dusty_creek", null); var seen = new HashSet<string>(); for (int d = 0; d < 30; d++) { s.day++; BountyManager.Refresh(); var l = Database.Bounties.Values.Where(BountyManager.Fresh).ToList(); if (l.Count != 3) Bad("board holds " + l.Count); foreach (var b in l) { seen.Add(b.id); if (!Database.Enemies.ContainsKey(b.enemy) || !Database.Levels.ContainsKey(b.level) || Art.Get("face_" + b.sprite) == null) Bad("bad poster " + b.id + " " + b.enemy); } if (d % 3 == 0) s.Bounty(l[0].id).status = 5; }
        { var b = Database.Bounties.Values.First(BountyManager.Fresh); BountyManager.Accept(b.id); s.Bounty(b.id).status = 2; w.Load(b.level, null); Program.Frames(3); if (!w.actors.Any(a => a is EnemyActor e && e.bountyId == b.id)) Bad("fresh bounty " + b.targetName + " is not in " + b.level); string js = JsonUtility.ToJson(s); SaveManager.Save(2, s); if (JsonUtility.ToJson(SaveManager.Load(2)) != js) Bad("save with the new state differs"); } Console.WriteLine("fresh bounties: " + seen.Count + " posters in thirty days, one found where it said");
        // the Sight
        Clear(); w.Load("red_rock", "west"); Program.Frames(3); s.sight = 1; G.sight.Toggle(); float x0 = w.player.body.pos.x; GameInput.Inject(Act.Right, true); Program.Frames(60); GameInput.ClearInjected(); if (!G.sight.Active || w.player.body.pos.x - x0 < 30) Bad("the Sight: moved " + (w.player.body.pos.x - x0)); Program.Frames(60 * 9); if (G.sight.Active) Bad("the Sight never closes"); Console.WriteLine("the Sight: opens, he still moves, closes");
    }
    static void Difficulty_(bool touch) { GameInput.UsingTouch = touch; }
    static void Force(string q, bool on) { var s = G.state; bool neg = q.StartsWith("!"); if (neg) { q = q.Substring(1); on = !on; } var a = q.Split(':'); if (a[0] == "f" && a.Length > 1) { s.flags.Remove(a[1]); if (on) s.flags.Add(a[1]); } else if (a[0] == "night") s.clock = on ? 22 : 12; else if (a[0] == "wanted") { s.wanted = on ? 1 : 0; s.bountyOnHead = on ? 20 : 0; } else if (a[0] == "item") { if (on) InventoryManager.Give(a[1], 1); } else if (a[0] is "m" or "md" or "mo" or "mg" or "ms") { var d = Database.Missions[a[1]]; if (a[0] == "ms" && !on) return; s.missions.RemoveAll(m => m.id == a[1]); if (a[0] == "ms") { if (on) foreach (var r in d.requires.Split(' ')) if (r != "") Force(r, true); return; } if (!on) return; var p = new MissionProgress { id = a[1], done = a[0] == "md" || a[0] == "mo" && Rng.Chance(.3f), stage = a.Length > 2 ? int.Parse(a[2]) : 0 }; foreach (var _ in d.objectives) p.counts.Add(0); if (p.done) s.flags.Add("done_" + a[1]); s.missions.Add(p); } else if (q.StartsWith("rating>")) s.duelRating = on ? 1400 : 900; }
}
