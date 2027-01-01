using System; using System.Collections.Generic; using System.Linq; using UnityEngine; using DeadMansDraw;
/// <summary>Fast structural checks: every level builds and can be walked, every conversation branch ends, every screen survives random input.</summary>
static class Checks
{
    static int fails; static void Bad(string s) { fails++; Console.WriteLine("FAIL " + s); }
    static GameManager G => GameManager.I;
    public static int Run(string part)
    {
        Program.NewGame(); G.GodMode = true; if (part is "all" or "levels") Levels(); if (part is "all" or "talk") Talk(); if (part is "all" or "screens") Screens();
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
            var seen = new HashSet<string>(); for (int run = 0; run < 260; run++)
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
        foreach (var make in new Func<GameScreen>[] { () => new PauseScreen(), () => new BookScreen(0), () => new BookScreen(1), () => new BookScreen(2), () => new BookScreen(3), () => new MapScreen(), () => new ShopScreen("store"), () => new ShopScreen("guns"), () => new GunsmithScreen(), () => new StableScreen(), () => new BountyScreen(), () => new PokerScreen(2), () => new SettingsScreen(), () => new CreditsScreen(), () => new EndingScreen(), () => new SlotScreen(SlotMode.Save) })
        {
            Program.NewGameFast(); G.state.money = 3000; foreach (var w in Database.Weapons.Keys.Take(4)) InventoryManager.GiveWeapon(w); foreach (var i in Database.Items.Keys) InventoryManager.Give(i, 2); var scr = make(); string name = scr.GetType().Name; try { UIManager.I.Open(scr); Act[] keys = { Act.Up, Act.Down, Act.Left, Act.Right, Act.Accept, Act.Accept, Act.TabL, Act.TabR, Act.Back }; for (int i = 0; i < 1500; i++) { GameInput.ClearInjected(); if (i % 2 == 0) GameInput.Inject(keys[R.Next(keys.Length)], true); Program.Frames(1); if (!UIManager.I.AnyOpen) { if (G.mode != GameMode.Playing || DialogueManager.I.Active || G.Transitioning) { Program.NewGameFast(); G.state.money = 3000; } UIManager.I.Open(make()); } } } catch (Exception e) { Bad(name + " threw " + e.Message + "\n" + e.StackTrace.Split('\n')[0]); } UIManager.I.CloseAll();
        }
        Console.WriteLine("screens: 16 screens x 1500 random presses"); SettingsManager.S.gamepad = true;
        // save and load round trip
        Program.NewGameFast(); s = G.state; s.money = 777; s.flags.Add("x"); InventoryManager.Give("dynamite", 3); s.weapons[0].barrel = 2; string a = JsonUtility.ToJson(s); SaveManager.Save(2, s); var g = SaveManager.Load(2); if (g == null || JsonUtility.ToJson(g) != a) Bad("save round trip differs"); else Console.WriteLine("save: written, read back, identical (" + a.Length + " bytes)");
    }
    static void Force(string q, bool on) { var s = G.state; bool neg = q.StartsWith("!"); if (neg) { q = q.Substring(1); on = !on; } var a = q.Split(':'); if (a[0] == "f" && a.Length > 1) { s.flags.Remove(a[1]); if (on) s.flags.Add(a[1]); } else if (a[0] == "night") s.clock = on ? 22 : 12; else if (a[0] == "wanted") { s.wanted = on ? 1 : 0; s.bountyOnHead = on ? 20 : 0; } else if (a[0] == "item") { if (on) InventoryManager.Give(a[1], 1); } else if (a[0] is "m" or "md" or "mo" or "mg" or "ms") { var d = Database.Missions[a[1]]; if (a[0] == "ms" && !on) return; s.missions.RemoveAll(m => m.id == a[1]); if (a[0] == "ms") { if (on) foreach (var r in d.requires.Split(' ')) if (r != "") Force(r, true); return; } if (!on) return; var p = new MissionProgress { id = a[1], done = a[0] == "md" || a[0] == "mo" && Rng.Chance(.3f), stage = a.Length > 2 ? int.Parse(a[2]) : 0 }; foreach (var _ in d.objectives) p.counts.Add(0); if (p.done) s.flags.Add("done_" + a[1]); s.missions.Add(p); } else if (q.StartsWith("rating>")) s.duelRating = on ? 1400 : 900; }
}
