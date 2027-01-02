using System; using System.Collections.Generic; using System.Linq; using System.Reflection; using UnityEngine; using DeadMansDraw;
/// <summary>
/// Plays the game through the same buttons a person uses. It reads objectives the way the HUD shows them, walks there, talks, shoots and duels.
/// Its aim wobbles and it reacts late on purpose, so deaths and ammunition use say something about difficulty.
/// Anything it can not do with buttons is listed as "assist" in the report.
/// </summary>
class Bot
{
    readonly System.Random R; readonly bool mainOnly; readonly bool touch = Environment.GetCommandLineArgs().Contains("-touch"); readonly HashSet<Act> hold = new(), last = new(); long frame; readonly List<string> log = new(), assists = new(); readonly Dictionary<string, int> used = new(); readonly HashSet<string> want = new();
    GameManager G => GameManager.I; GameState S => G.state; WorldManager W => WorldManager.I; PlayerController P => W.player; float T => frame * Program.Dt;
    public Bot(int seed, bool main) { R = new System.Random(seed); mainOnly = main; }
    void Say(string s) { string l = $"{(int)T / 60,3}:{(int)T % 60:00} {W.level?.id,-17} hp{(int)P.hp,3} ${S.money,-4} {s}"; log.Add(l); Console.WriteLine(l); }
    void Tap(Act a) { if (!last.Contains(a)) hold.Add(a); } void Hold(Act a) => hold.Add(a);
    static object F(object o, string n) { for (var t = o.GetType(); t != null; t = t.BaseType) { var f = t.GetField(n, BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public | BindingFlags.DeclaredOnly); if (f != null) return f.GetValue(o); } return null; }

    static readonly string[] Side = { "proper_tool", "paper", "legs", "quick_list", "whiskey", "crane_case", "doc_orders", "winter_meat", "flats", "maps", "missing_boy", "hold_mine", "hornets", "fortune", "ladder", "stand", "roads", "night_train", "deposit", "powder", "mesa", "stake" };
    public int Run()
    {
        // from the title screen, like anybody else
        Program.Frames(200); G.NewGame(1); Program.Frames(40); string was = ""; int deaths = 0; float stuckT = 0; string stage = ""; float limit = (mainOnly ? 75 : 190) * 60; int money = S.money; bool ended = false; string sideNow = null; var clock = System.Diagnostics.Stopwatch.StartNew();
        while (T < limit)
        {
            if (W.level.id != was) { was = W.level.id; nav = null; }
            if (S.deaths != deaths) { deaths = S.deaths; Say("DIED. " + F(G, "deathWhy") + " boss=" + (G.bosses.active == null ? "-" : G.bosses.active.title + " " + (int)G.bosses.active.hp + "/" + (int)G.bosses.active.maxHp) + " heals=" + Heals); nav = null; }
            foreach (var m in S.missions) if (m.done && doneSeen.Add(m.id)) Say("MISSION DONE " + m.id);
            var cur = MissionManager.Current; string st = (cur?.id ?? "-") + ":" + (cur?.stage ?? 0); if (st != stage) { stage = st; stuckT = 0; var o = MissionManager.CurrentObjective; Say("-> " + st + " " + (o?.text ?? "")); } else if (G.mode == GameMode.Playing) stuckT += Program.Dt;
            if (stuckT > (mainOnly ? 240 : 600)) { Say("STUCK on " + stage + " at x=" + (int)P.body.pos.x + " y=" + (int)P.body.pos.y + " goal=" + goalNote + " dlg=" + DialogueManager.I.Active + " busy=" + G.Busy + " top=" + (UIManager.I.Top?.GetType().Name ?? "-") + " duel=" + G.duel.phase + " screenT=" + screenT + " combat=" + W.InCombat + " near=" + (W.Nearest()?.label ?? "-") + " P[gr=" + P.body.grounded + " climb=" + P.climbing + " roll=" + P.rolling + " ledge=" + (P.body.ledge != null) + " v=" + P.body.vel + " mounted=" + P.mounted + " ctl=" + G.PlayerHasControl + " stuckN=" + stuckN + "] path=" + (path == null ? "null" : pi + "/" + path.Count + (pi < path.Count ? " " + path[pi].k + path[pi].from + path[pi].to : "")) + " actors=" + string.Join(",", W.actors.Where(a => a != P).Select(a => a.displayName + "@" + (int)a.body.pos.x + (a.dead ? "x" : "") + (a is EnemyActor e ? e.mind.ToString()[..3] : "")))); break; }
            if (S.Has("ledger_burned") && G.mode == GameMode.Playing && doneSeen.Contains("balance")) { ended = true; if (mainOnly) break; }
            if (S.wanted > wantedWas) Say("WANTED " + S.wanted + " flags: bounty $" + S.bountyOnHead + " foe=" + (foe?.displayName ?? "-") + " combat=" + W.InCombat + " wounded near=" + string.Join(",", W.actors.Where(a => a is NPCController && F(a, "wounded") is true).Select(a => a.displayName))); wantedWas = S.wanted;
            hold.Clear(); GameInput.UsingTouch = touch; Think(ref sideNow); Apply(); G.Step(Program.Dt); Host.Frame(Program.Dt); frame++;
            if (ended && sideNow == "finished") break; if (UnityEngine.Debug.Errors > 0 && errSeen != UnityEngine.Debug.Errors) { errSeen = UnityEngine.Debug.Errors; Say("ERROR " + UnityEngine.Debug.ErrorLog.Last()); }
        }
        var done = S.missions.Where(m => m.done).Select(m => m.id).ToList(); var miss = Database.Missions.Keys.Except(done).ToList();
        Console.WriteLine($"\n=== {(ended ? "STORY FINISHED" : "STORY NOT FINISHED")} in {T / 60:0.0} game minutes ({clock.Elapsed.TotalSeconds:0}s real), day {S.day}\nmissions {done.Count}/{Database.Missions.Count}; missing: {string.Join(" ", miss)}\ndeaths {S.deaths}, kills {S.kills}, captures {S.captures}, shots {S.shotsFired} hit {S.shotsHit}, duels {S.duelsWon}-{S.duelsLost} (rating {S.duelRating}, best {S.bestReactionMs} ms), level {S.xpLevel}, money {S.money}, honour {S.honor}\nflags {string.Join(" ", S.flags.Where(f => !f.StartsWith("i:") && !f.StartsWith("e:") && !f.StartsWith("done_")))}\nerrors {UnityEngine.Debug.Errors} script {ScriptRunner.Errors.Count} dialogue {DialogueManager.Errors.Count}\nassists: {(assists.Count == 0 ? "none" : string.Join("; ", assists.GroupBy(x => x).Select(g => g.Key + " x" + g.Count())))}");
        bool ok = ended && UnityEngine.Debug.Errors == 0 && ScriptRunner.Errors.Count == 0 && (mainOnly || miss.Count == 0); Console.WriteLine(ok ? "PLAYTHROUGH OK" : "PLAYTHROUGH INCOMPLETE"); return ok ? 0 : 1;
    }
    readonly HashSet<string> doneSeen = new(); int errSeen, wantedWas;
    void Apply() { foreach (Act a in Enum.GetValues(typeof(Act))) GameInput.Inject(a, hold.Contains(a)); last.Clear(); foreach (var a in hold) last.Add(a); }

    // ------------------------------------------------------------ deciding
    float duelPressAt; bool sawSignal; int screenT;
    void Think(ref string side)
    {
        if (G.Transitioning) return; if (UIManager.I.AnyOpen) { Screen(); return; } screenT = 0; if (G.duel.Active) { Duel(); return; } if (G.bosses.Blocking) { if (frame % 20 == 0) Tap(Act.Accept); return; } if (DialogueManager.I.Active) { Talk(); return; }
        if (G.mode != GameMode.Playing || P.dead) return; if (G.race.Active) { Race(); return; } if (G.range.Active) { Range(); return; }
        if (S.skillPoints > 0) { int i = Enumerable.Range(0, S.skills.Length).OrderBy(k => S.skills[k]).First(); S.skills[i]++; S.skillPoints--; assists.Add("skill point spent directly"); }
        if (Fight()) return; Pick(ref side); if (Shopping()) return; Work();
    }
    void Pick(ref string side)
    {
        if (job != null && T - pickT < .4f) return; pickT = T; want.Clear(); string m = S.missions.FirstOrDefault(x => !x.done && !x.failed && Database.Missions[x.id].type == MissionType.Story)?.id;
        if (!mainOnly) foreach (var id in Side) { var p = S.Mission(id); if (p != null && p.done || skipped.Contains(id)) continue; if (p == null && !ScriptRunner.Check(Database.Missions[id].requires)) continue; if (id == "maps" && p != null && p.stage == 0 && S.Mission("mercy")?.done != true) continue; if (id == "proper_tool" && S.money < 90) continue; if (id == "legs" && S.money < 150 && !S.horse.owned) continue; if (id == "quick_list" && p != null && (S.money < 60 || S.Mission("cards")?.done != true)) continue; if (id == "flats" && S.money < 40) continue; if ((id is "mesa" or "powder") && S.xpLevel < 6) continue; if (id == "stake" && S.money < 170) continue; if (id == "paper" && S.xpLevel < 3) continue; m = id; break; }
        if (!mainOnly && m == null && S.Mission("stones")?.done != true) m = "stones"; if (m == null) { side = "finished"; return; } if (side != m) { side = m; Say("* working on " + m); giveT = T; }
        var mp = S.Mission(m); if (mp != null && !mp.done && !Database.Missions[m].hidden) S.tracked = m; job = m; if (T - giveT > 1500) { Say("GAVE UP on " + m); skipped.Add(m); }
    }
    float pickT; string job, goalNote = ""; float giveT; readonly HashSet<string> skipped = new();
    void Work()
    {
        if (job == null) return;
        var d = Database.Missions[job]; var p = S.Mission(job); if (p == null) { if (d.hidden) { Inspect("lonely_*", null); return; } want.Add("start " + job); TalkTo(d.giver, d.giverLevel); return; } if (p.done) return; var o = d.objectives[p.stage]; string lv = string.IsNullOrEmpty(o.level) ? W.level.id : o.level; string t = o.target;
        switch (o.kind)
        {
            case ObjectiveKind.Talk: TalkTo(t, o.level); break;
            case ObjectiveKind.Reach: if (Trip(t)) { } break;
            case ObjectiveKind.Kill: if (Trip(lv)) { var e = W.actors.OfType<EnemyActor>().Where(x => !x.dead && !x.surrendered && x.HasTag(t)).OrderBy(x => Mathf.Abs(x.body.pos.x - P.body.pos.x)).FirstOrDefault(); if (e != null) Go(e.body.pos, 150, "hunt " + e.data.id); else Go(new Vector2(o.x, 0), 30, "where are they"); } break;
            case ObjectiveKind.Collect: Collect(t, lv); break;
            case ObjectiveKind.Inspect: Inspect(t, lv); break;
            case ObjectiveKind.Duel: foreach (var (q, n, l) in new[] { ("tully", "tully", "dusty_creek"), ("calloway", "calloway", "saloon"), ("ruth", "ruth", "range_yard"), ("silas", "silas", "saloon") }) if (t.Split(',').Contains(q) && !S.Has("duel_" + q)) { want.Add("duel " + q); TalkTo(n, l); break; } break;
            case ObjectiveKind.Boss: if (Trip(lv)) { var z = W.level.objects.First(x => x.type == "trigger" && x.data.Contains("boss " + t)); Supplies(); Go(new Vector2(z.x + 4, z.y), 6, "boss " + t); } break;
            case ObjectiveKind.Survive: want.Add("waves " + t); if (t == "raid") TalkTo("sheriff", "dusty_creek"); else if (t == "fort" && !G.waves.Active) { if (Trip(lv)) UseAt(new Vector2(o.x, W.col.GroundY(o.x)), "inspect signal"); } else if (Trip(lv) && !G.waves.Active) { Go(new Vector2(o.x + (wander ? 90 : 0), 0), 12, "muster"); if (Mathf.Abs(P.body.pos.x - o.x - (wander ? 90 : 0)) < 16) wander = !wander; } break;
            case ObjectiveKind.Deliver: TalkTo("trapper", "trapper_cabin"); break;
            case ObjectiveKind.Hunt: if (Trip(lv)) { var a = W.actors.OfType<Animal>().Where(x => !x.dead && x.displayName.ToLower() == t).OrderBy(x => Mathf.Abs(x.body.pos.x - P.body.pos.x)).FirstOrDefault(); if (a == null) { Wait(t + " to come back", 24); break; } float ad = Mathf.Abs(a.body.pos.x - P.body.pos.x); if (ad > 210 || !See(a)) { Go(a.body.pos, 150, "stalk " + t); if (ad < 330 && !P.combat.drawn) Tap(Act.Draw); } else Shoot(a); } break;
            case ObjectiveKind.Event: Event(t, o); break;
        }
    }
    bool wander; static readonly string[] Heal = { "bandage", "tonic", "jerky", "medicine", "whiskey", "venison", "bigtonic" }; int Heals => Heal.Sum(h => S.Count(h));
    /// <summary>Stock up in Dusty Creek when low, as a person with money in hand would.</summary>
    bool Shopping()
    {
        if (W.level.id is not ("dusty_creek" or "store") || S.Mission("dead_man")?.done != true || G.waves.Active) return false; bool low = Heals < 5 || S.Count("ammo_rev") < 36; if (!low || S.money < 20) return false; if (W.level.id == "dusty_creek" && T - shopT < 240) return false; if (!Trip("store")) return true; shopT = T;
        void Buy(string i, int n) { var d = Database.Items[i]; int lot = d.kind == ItemKind.Ammo ? 12 : 1, c = EconomyManager.Buy(d.price); while (S.Count(i) < n && S.money >= c + 4) { S.money -= c; InventoryManager.Give(i, lot); } } Buy("ammo_rev", 48); Buy("tonic", S.money > 70 ? 5 : 2); Buy("bandage", 5); Buy("jerky", 4); assists.Add("bought supplies at the counter directly"); Say("shopped: heals=" + Heals); return false;
    }
    float shopT = -999;
    void Event(string t, Objective o)
    {
        if (t.StartsWith("disc_")) { foreach (var l in Database.Levels.Values.OrderBy(x => x.id == W.level.id ? 0 : 1)) foreach (var z in l.objects.Where(z => z.type == "landmark" && !S.Has("e:disc_" + z.id))) { if (MissionManager.NextHop(W.level.id, l.id) == null && l.id != W.level.id) continue; if (Trip(l.id)) Go(new Vector2(z.x, z.y), 12, "landmark " + z.id); return; } return; }
        if (t.StartsWith("hideout_")) { string h = t.Substring(8); if (Hideouts.Left(h) > 0 && W.level.id != h) { Wait("the gang to come back", 24); return; } if (!Trip(h)) return; var e = W.actors.OfType<EnemyActor>().Where(x => !x.dead && !x.surrendered && x.HasTag("camp")).OrderBy(x => Mathf.Abs(x.body.pos.x - P.body.pos.x)).FirstOrDefault(); if (e != null) Go(e.body.pos, 150, "gang " + e.data.id); else Wait("the gang to come back", 24); return; }
        if (t.StartsWith("stand")) { if (Trip("boot_hill") && !G.waves.Active) UseAt(new Vector2(740, 22), "the bell"); return; } if (t.StartsWith("circuit")) { want.Add("circuit"); TalkTo("ruth", "range_yard"); return; }
        switch (t)
        {
            case "brake": if (Trip("express")) UseAt(new Vector2(2650, 34), "door brake"); break; case "dug": if (Trip("dusty_outskirts")) UseAt(new Vector2(1930, W.col.GroundY(1930)), "chest"); break; case "holding": if (!Holdings.Buy(Holdings.All[0])) skipped.Add(job); else assists.Add("share bought directly"); break;
            case "encounter": { if (G.frontier.current == FrontierManager.Kind.None) { if (W.level.id != "dusty_outskirts") { Trip("dusty_outskirts"); break; } Go(new Vector2(wander ? 900 : 2300, 0), 20, "out on the road"); if (Mathf.Abs(P.body.pos.x - (wander ? 900 : 2300)) < 30) wander = !wander; break; } want.Add("event met"); var at = G.frontier.Target; var near = W.actors.FirstOrDefault(a => a is NPCController && at != null && Mathf.Abs(a.body.pos.x - at.Value) < 2); if (near != null && W.CountEnemies("enc") == 0) UseAt(near.body.pos, "talk " + near.displayName, 34); else if (at != null && W.CountEnemies("enc") == 0) UseAt(new Vector2(at.Value, W.col.GroundY(at.Value)), "chest"); else if (at != null) Go(new Vector2(at.Value, W.col.GroundY(at.Value)), 140, "trouble"); break; }
            case "race": want.Add("race"); TalkTo("townswoman2", "salt_flats"); break; case "customized": want.Add("gunsmith"); TalkTo("gunsmith", "gunsmith"); break; case "horse": want.Add("stable"); TalkTo("stablehand", "stable"); break;
            case "mount": if (W.level.interior) Trip("dusty_creek"); else if (!P.mounted) { if (W.horse == null || Mathf.Abs(W.horse.body.pos.x - P.body.pos.x) > 60) { if (frame % 60 == 0) Tap(Act.Horse); } else UseAt(W.horse.body.pos, "horse"); } break;
            case "bounty_paid": Bounty(); break; default: Say("no idea how to do " + t); skipped.Add(job); break;
        }
    }
    void Bounty()
    {
        if (S.bounties.Any(b => b.status == 3 || b.status == 4)) { want.Add("bounty"); Trip2("sheriff", "sheriff"); return; } var a = BountyManager.Active; if (a == null) { want.Add("bounty"); Trip2("sheriff", "sheriff"); return; }
        if (S.Bounty(a.id).status == 1) { Trip2("hotel", "hotel"); return; } if (!Trip(a.level)) return; var e = W.actors.OfType<EnemyActor>().FirstOrDefault(x => x.bountyId == a.id && !x.dead); if (e == null) Go(new Vector2(a.x, 0), 20, "bounty ground"); else if (e.surrendered && !e.bound) UseAt(e.body.pos, "tie " + a.id); else Go(e.body.pos, 140, "bounty " + a.id);
    }
    void Trip2(string level, string _) { if (Trip(level)) { var u = W.level.objects.First(x => x.type == "use" && (x.data.Contains("|bounty") || x.data.Contains("register"))); UseAt(new Vector2(u.x, u.y), u.data.Split('|')[0]); } }
    float waitFrom; void Wait(string why, float h) { if (waitFrom == 0) waitFrom = T; if (T - waitFrom < 2) return; waitFrom = 0; if (!G.CanSave) return; S.clock += Mathf.Min(h, 6); if (S.clock >= 24) { S.clock -= 24; S.day++; } assists.Add("clock moved on, waiting for " + why); if (h >= 24) { S.day += 2; W.Load(W.level.id, W.spawns.Keys.First()); nav = null; } }
    void TalkTo(string who, string level)
    {
        if (who == "townswoman" && S.Night) level = "saloon"; else if (who == "townswoman") level = "dusty_creek"; if (!Trip(level)) return; var n = W.FindNpc(who); if (n == null) { Wait(who, 6); return; } if (n.body.pos.y > P.body.pos.y + 80) return; UseAt(n.body.pos, "talk " + who, 34);
    }
    void Collect(string item, string lv) { if (!Trip(lv)) return; if (W.pickups.Count > 0) { var k = W.pickups.OrderBy(x => Mathf.Abs(x.pos.x - P.body.pos.x)).First(); if (Mathf.Abs(k.pos.x - P.body.pos.x) < 200 && k.age > .3f && k.age < 20) { Go(k.pos, 4, "pick up " + k.item); return; } } var c = W.level.objects.FirstOrDefault(x => (x.type == "chest" || x.type == "use" && x.data.Contains("|crack ")) && x.data.Contains(item + ":")); if (c != null) UseAt(new Vector2(c.x, c.y), "chest"); }
    void Inspect(string t, string lv)
    {
        bool M(string id) => t.EndsWith("*") ? id.StartsWith(t.TrimEnd('*')) : id == t; foreach (var l in Database.Levels.Values.OrderBy(x => x.id == W.level.id ? 0 : 1)) foreach (var z in l.objects.Where(z => z.type == "inspect" && M(z.id) && !S.Has("i:" + z.id))) { if (Trip(l.id)) UseAt(new Vector2(z.x, z.y), "inspect " + z.id); return; }
    }

    // ------------------------------------------------------------ moving
    Nav nav; List<(Nav.K k, int dir, Vector2 from, Vector2 to)> path; int pi; Vector2 pathGoal; float planT, legT; float lastX, moveT;
    bool Trip(string level)
    {
        if (W.level.id == level) return true; var x = MissionManager.NextHop(W.level.id, level); if (x == null) { goalNote = "no way to " + level; Wait("a road to " + level, 1); return false; } var e = W.level.objects.Where(o => (o.type == "door" || o.type == "exit" || o.type == "use" && o.data.Contains("goto ")) && Mathf.Abs(o.x - x.Value) < 1).First(); if (e.type == "exit") Go(new Vector2(e.x, 0), 2, "exit to " + level, 600); else UseAt(new Vector2(e.x, e.y), "door to " + level); return false;
    }
    void UseAt(Vector2 at, string note, float reach = 12)
    {
        if (!Go(at, reach, note)) return; var n = W.Nearest(); if (W.InCombat) return; if (n != null && Mathf.Abs(n.pos.x - at.x) < (note.StartsWith("door") || note.StartsWith("inspect") || note == "chest" ? 3 : note.StartsWith("talk") ? 8 : 40)) { if (frame % 8 == 0) Tap(Act.Interact); } else if (n == null) { reach = 2; Go(at, 2, note + " (closer)"); } else Go(at, 1, note + " (past " + n.Label + ")");
    }
    /// <summary>True once there.</summary>
    bool Go(Vector2 t, float tol, string note, float dy = 46)
    {
        if (note + W.level.id != loopNote) { loopNote = note + W.level.id; loopT = T; } else if (T - loopT > 45 && W.level.interior == false) { loopT = T - 20; wanderT = T + 3; wanderA = R.Next(2) == 0 ? Act.Left : Act.Right; path = null; }
        goalNote = note; if (P.mounted && note != "ride") { Tap(Act.Interact); return false; } var p = P.body.pos; if (Mathf.Abs(t.x - p.x) <= tol && (Mathf.Abs(t.y - p.y) <= dy) && P.body.grounded) return true; if (P.mounted || P.climbing && path == null && T >= wanderT) { Hold(Act.Up); return false; }
        if (Mathf.Abs(p.x - lastX) > 6) { lastX = p.x; moveT = T; } if (T < wanderT) { Hold(wanderA); if (R.Next(25) == 0) Tap(Act.Jump); return false; } bool stuck = T - moveT > 2.5f; bool grounded = P.body.grounded && !P.rolling;
        if (path == null || pi >= path.Count || (pathGoal - t).magnitude > 30 || stuck || T - legT > 3.5f) { if (!grounded && !P.climbing) return false; if (stuck) { moveT = T; if (++stuckN % 4 == 0) { wanderT = T + 2; wanderA = R.Next(2) == 0 ? Act.Left : Act.Right; path = null; return false; } if (R.Next(3) == 0) { Tap(Act.Jump); Hold(R.Next(2) == 0 ? Act.Left : Act.Right); return false; } } nav = new Nav(W.col, p, q => Mathf.Abs(q.x - t.x) < tol + 4 && Mathf.Abs(q.y - t.y) < dy); pathGoal = t; legT = T; pi = 0; if (!nav.Near(t, Mathf.Max(14, tol + 8), dy, out int key)) { nav.Near(t, 400, 600, out key); } path = key >= 0 ? nav.Path(key) : null; if (path == null || path.Count == 0) { Hold(t.x > p.x ? Act.Right : Act.Left); return false; } }
        var e = path[pi]; switch (e.k)
        {
            case Nav.K.Walk: if ((e.to.x - p.x) * e.dir <= 0 || !grounded && Mathf.Abs(e.to.y - p.y) < 8 && Mathf.Abs(e.to.x - p.x) < 4) { pi++; legT = T; if (pi < path.Count) Go2(path[pi], p, grounded); } else Hold(e.dir > 0 ? Act.Right : Act.Left); break;
            default: Go2(e, p, grounded); break;
        }
        return false;
    }
    string loopNote = ""; float loopT; int stuckN; float wanderT; Act wanderA; bool launched; float launchT;
    void Go2((Nav.K k, int dir, Vector2 from, Vector2 to) e, Vector2 p, bool grounded)
    {
        Act d = e.dir > 0 ? Act.Right : Act.Left; void Next() { pi++; legT = T; launched = false; } switch (e.k)
        {
            case Nav.K.Walk: Hold(d); break;
            case Nav.K.Jump: case Nav.K.JumpUp: if (!launched) { if (!grounded) return; if (Mathf.Abs(p.x - e.from.x) > 9) { Hold(p.x < e.from.x ? Act.Right : Act.Left); return; } Tap(Act.Jump); if (e.k == Nav.K.Jump) Hold(d); if (hold.Contains(Act.Jump)) { launched = true; launchT = T; } } else { Hold(Act.Jump); if (e.k == Nav.K.Jump || T - launchT > .27f) Hold(d); if (grounded && T - launchT > .12f) { if ((p - e.to).magnitude < 26) Next(); else { path = null; launched = false; } } } break;
            case Nav.K.Up: if (!P.climbing && p.y > e.to.y - 6) { Next(); return; } if (!P.climbing && Mathf.Abs(p.x - e.to.x) > 3) Hold(p.x < e.to.x ? Act.Right : Act.Left); else Hold(Act.Up); break;
            case Nav.K.Down: if (!P.climbing && grounded && p.y < e.to.y + 6) { Next(); return; } if (!P.climbing && Mathf.Abs(p.x - e.to.x) > 3) Hold(p.x < e.to.x ? Act.Right : Act.Left); else Hold(Act.Down); break;
            case Nav.K.Drop: if (!grounded || p.y < e.from.y - 8) { if (grounded) Next(); return; } Hold(Act.Crouch); if (P.crouching) Tap(Act.Jump); break;
        }
    }

    // ------------------------------------------------------------ fighting
    float react, dodgeThink; Actor foe;
    bool See(Actor a) { var m = P.puppet.Shoulder; return W.col.Clear(m, a.Center) && (a.Center - m).magnitude < 460; }
    bool Fight()
    {
        if (P.hp < P.maxHp * .55f && frame % 30 == 0 && (S.Count("bandage") + S.Count("tonic") + S.Count("jerky") + S.Count("medicine") + S.Count("whiskey") + S.Count("venison") + S.Count("bigtonic") > 0)) { Tap(Act.Use); }
        if (W.level.safe) return false; var foes = W.actors.Where(a => !a.dead && !a.untargetable && (a is EnemyActor e && !e.surrendered && (e.Engaged && e.IsHostileTo(P) || e.isBoss && G.bosses.active == e || e.team == Team.Outlaw && See(a) && (a.Center - P.Center).magnitude < 260) || a is Animal n && n.displayName == "Wolf" && (a.Center - P.Center).magnitude < 200)).OrderBy(a => (a.Center - P.Center).magnitude - (a is BossActor ? 60 : 0)).ToList();
        if (G.waves.Endless && S.arenaBest >= 4) { Say("the stand: left after wave " + S.arenaBest); G.waves.Stop(); foreach (var e in W.actors.OfType<EnemyActor>()) if (e.HasTag("wave") && !e.dead) e.Break(); assists.Add("walked off Boot Hill directly"); } if (!P.combat.Reloading && G.sight.Ready && !G.sight.Active && foes.Count >= 3 && !touch) Tap(Act.Sight); if (foes.Count == 0 || W.level.darkness > .5f && false) { foe = null; if (P.combat.Gun_.loaded < P.combat.Stats.capacity && P.combat.Reserve > 0 && !P.combat.Reloading && frame % 20 == 0 && P.combat.drawn) Tap(Act.Reload); if (G.waves.Active) { var n = W.actors.OfType<EnemyActor>().Where(x => !x.dead && !x.surrendered).OrderBy(x => Mathf.Abs(x.body.pos.x - P.body.pos.x)).FirstOrDefault(); if (n != null) Go(n.body.pos, 160, "wave"); return true; } return G.bosses.active != null; }
        if (P.mounted) { Tap(Act.Interact); return true; } if (foe != foes[0]) { foe = foes[0]; react = T + .22f + (float)R.NextDouble() * .18f; } path = null; float dx = foe.body.pos.x - P.body.pos.x, ad = Mathf.Abs(dx); bool see = See(foe), shoot = see && T > react;
        // bullets close by: a person rolls some of the time
        if (T > dodgeThink && W.shots.Threat(P, .22f)) { dodgeThink = T + .5f; if (R.NextDouble() < .5) { Tap(Act.Dodge); Hold(R.Next(2) == 0 ? Act.Left : Act.Right); } } var dyn = W.shots.NearDynamite(P.body.pos, 95); if (dyn != null) { Hold(dyn.p.x > P.body.pos.x ? Act.Left : Act.Right); if (R.Next(20) == 0) Tap(Act.Dodge); return true; }
        string bs = foe is BossActor ? (string)F(foe, "state") : ""; if (foe is IronDeputy pike)
        {
            float stag = (float)F(pike, "stagger"), rel = (float)F(pike, "reloadT"); bool open = stag > 0 || rel > 0 || !(bool)F(pike, "visor"); bool behind = Mathf.Sign(P.body.pos.x - pike.body.pos.x) != pike.facing; var ar = W.arena ?? new Rect(0, 0, 1, 1); if (bs == "blast" && (float)F(pike, "st") is > .70f and < .80f && ad < 300 && R.Next(12) < 5) { Tap(Act.Dodge); Hold(R.Next(2) == 0 ? Act.Left : Act.Right); } if (bs == "melee" && ad < 70) { Tap(Act.Dodge); Hold(dx > 0 ? Act.Left : Act.Right); } if (bs == "charge" && ad < 95) { Tap(Act.Dodge); Hold(dx > 0 ? Act.Right : Act.Left); return true; } if (!open && !behind) { shoot = false; bool leftRoom = pike.body.pos.x - ar.xMin > ar.xMax - pike.body.pos.x; float edge = leftRoom ? ar.xMin + 50 : ar.xMax - 50; if (ad < 60 && Mathf.Sign(edge - P.body.pos.x) == Mathf.Sign(dx)) Tap(Act.Dodge); if (Mathf.Abs(P.body.pos.x - edge) > 14) Hold(edge > P.body.pos.x ? Act.Right : Act.Left); if (P.combat.Gun_.loaded < P.combat.Stats.capacity && !P.combat.Reloading) Tap(Act.Reload); return true; }
        }
        if (foe is Widow) { if (bs == "stance") shoot = false; if (bs == "vanish" && (float)F(foe, "st") < 1.1f) shoot = false; if (bs == "snipe" && (float)F(foe, "st") is > .93f and < 1.0f && R.Next(3) > 0) Tap(Act.Dodge); }
        float keep = Database.Weapons[P.combat.Gun_.id].kind == WeaponKind.Shotgun ? 110 : 190; if (!see) { var q = new Nav(W.col, P.body.pos, v => Mathf.Abs(v.x - foe.body.pos.x) < 60 && Mathf.Abs(v.y - foe.body.pos.y) < 90); if (frame % 6 == 0 || path == null) { } Go(foe.body.pos, 50, "close in", 90); if (ad < 60 && !see) Hold(dx > 0 ? Act.Left : Act.Right); return true; }
        if (P.combat.Gun_.loaded == 0 && !P.combat.Reloading) { if (P.combat.Reserve > 0) { if (frame % 10 == 0) Tap(Act.Reload); } else if (S.weapons.Any(w => S.Count(Database.Weapons[w.id].ammo) > 0 || w.loaded > 0)) { if (frame % 30 == 0) Tap(Act.NextWeapon); } else { assists.Add("ran dry, 12 cartridges given"); InventoryManager.Give("ammo_rev", 12); } }
        if (shoot) Shoot(foe); if (!P.rolling) { bool rl = P.combat.Reloading; if (ad < (rl ? 200 : 70)) { if (!rl && P.facing == (dx > 0 ? 1 : -1)) Hold(Act.Aim); Hold(dx > 0 ? Act.Left : Act.Right); } else if (ad > keep + 40 && !rl) Hold(dx > 0 ? Act.Right : Act.Left); else if (rl && P.body.grounded) Hold(Act.Crouch); } return true;
    }
    /// <summary>Turn to face him, then press fire once the game marks somebody ahead. There is nothing to aim.</summary>
    void Shoot(Actor a) { int side = a.body.pos.x > P.body.pos.x ? 1 : -1; if (P.facing != side) { Hold(side > 0 ? Act.Right : Act.Left); return; } if (touch) return; /* fires by itself */ if (!P.combat.drawn) { if (frame % 10 == 0) Tap(Act.Fire); return; } if (P.combat.cool <= 0 && frame % 14 == 0 && (P.combat.Target != null || a is BossActor)) Tap(Act.Fire); }
    void Supplies() { }

    // ------------------------------------------------------------ everything that is not walking or shooting
    void Talk()
    {
        var d = DialogueManager.I; if (d.choices.Count == 0) { if (frame % 6 == 0) Tap(Act.Accept); return; } if (frame % 10 != 0) return; if (d.Typing && d.text != "") { Tap(Act.Accept); return; } var tg = (List<string>)F(d, "targets"); var lines = (string[])F(d, "lines"); string id = (string)F(d, "id"); int best = 0; float bs = -1e9f;
        for (int i = 0; i < tg.Count; i++) { float s = -3 * used.GetValueOrDefault(id + "|" + d.choices[i]) - i * .1f; int far = Steps(lines, tg[i]); if (far < 9) s += 1000 - far * 100; if (tg[i] == "ride" && want.Contains("race")) s += 500; if (tg[i] == "end") s += 0.5f; if (id == "after_widow") s = tg[i] == (mainOnly ? "spare" : "truth") ? 5 : 0; if (s > bs) { bs = s; best = i; } }
        if (Environment.GetEnvironmentVariable("TALK") != null) Say("talk " + id + " want=" + string.Join("/", want) + " -> " + d.choices[best] + "   of " + string.Join("|", d.choices) + " score " + bs);
        string key = id + "|" + d.choices[best]; used[key] = used.GetValueOrDefault(key) + 1; if (bs >= 500 && Steps(lines, tg[best]) == 0) want.Clear(); d.Choose(best);
    }
    void Duel()
    {
        var d = G.duel; if (d.phase != DuelPhase.Draw) { sawSignal = false; if (d.phase == DuelPhase.End && frame % 30 == 0) Tap(Act.Fire); return; } if (!sawSignal) { sawSignal = true; duelPressAt = touch ? .4f + (float)R.NextDouble() * .35f : .19f + (float)R.NextDouble() * .09f; aimErr = ((float)R.NextDouble() - .5f) * .16f; } if (!d.playerDrawn) { if (d.clock >= duelPressAt) Tap(Act.Fire); } else if (!d.playerFired && d.Sight01 >= .5f + aimErr) Tap(Act.Fire); else if (d.playerFired && frame % 12 == 0) Tap(Act.Fire);
    }
    float aimErr;
    /// <summary>How many labels away a wanted command is, following jumps and choices.</summary>
    int Steps(string[] lines, string label) { var q = new Queue<(string, int)>(); var seen = new HashSet<string>(); q.Enqueue((label, 0)); while (q.Count > 0) { var (l, n) = q.Dequeue(); if (!seen.Add(l)) continue; int k = Array.IndexOf(lines, ":" + l); if (k < 0) continue; for (int j = k + 1; j < lines.Length; j++) { var x = lines[j]; if (x.StartsWith("!") && want.Any(w => x.Substring(1).StartsWith(w))) return n; if (x.StartsWith("->")) { q.Enqueue((x.Substring(2).Trim(), n + 1)); break; } if (x.StartsWith("*")) q.Enqueue((x.Substring(x.LastIndexOf("->") + 2).Trim(), n + 1)); } } return 9; }
    void Race() { if (!G.race.Running) return; Hold(Act.Right); var h = W.horse; if (h == null) return; if (!P.mounted) { UseAt(h.body.pos, "ride"); return; } foreach (var b in W.col.boxes) if (!b.cover && b.r.xMin > h.body.pos.x && b.r.xMin - h.body.pos.x < h.body.vel.x * .22f + 12) Tap(Act.Jump); if (h.Stamina > 35) Hold(Act.Dodge); }
    void Range() { var t = W.actors.OfType<TargetActor>().Where(x => !x.untargetable && !x.expired).OrderBy(x => Mathf.Abs(x.body.pos.x - P.body.pos.x)).FirstOrDefault(); if (P.combat.Gun_.loaded == 0) { if (frame % 10 == 0) Tap(Act.Reload); return; } if (t == null) return; if (foe != t) { foe = t; react = T + .2f; } if (T > react) Shoot(t); }
    void Screen()
    {
        screenT++; var s = UIManager.I.Top; string n = s.GetType().Name; if (n == "GameOverScreen") { if (screenT > 90 && frame % 30 == 0) Tap(Act.Accept); return; } if (n == "EndingScreen") { if (frame % 20 == 0) Tap(Act.Accept); return; }
        if (n == "CrackScreen") { if (((CrackScreen)s).Hot && R.Next(3) > 0) Tap(Act.Accept); return; } if (n == "CircuitScreen") { if (S.circuit >= 3) Tap(Act.Back); else if (frame % 20 == 0) Tap(Act.Accept); return; } if (n == "BountyScreen" && S.bounties.Any(b => b.status is 3 or 4)) { BountyManager.TurnIn(); assists.Add("bounty collected directly"); } else if (n == "BountyScreen" && BountyManager.Active == null) { var b = Database.Bounties.Values.Where(x => BountyManager.Available(x) && S.Bounty(x.id).status == 0 && !x.nightOnly).OrderBy(x => x.difficulty).FirstOrDefault(); if (b != null) { BountyManager.Accept(b.id); assists.Add("bounty accepted directly"); Say("bounty " + b.id); } }
        if (n == "StableScreen" && !S.horse.owned) { if (S.money >= 120 && G.horses.Buy(HorseManager.Stable[0], "Biscuit")) assists.Add("horse bought directly"); }
        bool busy = n == "GunsmithScreen" && !S.Has("e:customized") && screenT < 3600 && S.money > 30; if (busy) { if (frame % 4 == 0) Tap(new[] { Act.Down, Act.Down, Act.Up, Act.Accept, Act.Accept }[R.Next(5)]); return; } if (screenT > 20 && frame % 20 == 0) Tap(Act.Back);
    }
}
