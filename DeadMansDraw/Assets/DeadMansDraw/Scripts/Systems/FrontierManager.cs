using System.Collections.Generic;
using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Gang hideouts: three camps that can be cleared for pay, and that fill up again two days later.</summary>
    public static class Hideouts
    {
        struct Def { public string level, name, boss; public int pay; }
        static readonly Def[] All = { new Def { level = "hornet_gulch", name = "Hornet Gulch", boss = "Dutch Hornet", pay = 110 }, new Def { level = "drowned_fort", name = "The Drowned Fort", boss = "Captain Sorrow", pay = 160 }, new Def { level = "bandit_mesa", name = "Bandit Mesa", boss = "King Callum", pay = 230 } };
        static GameState S { get { return GameManager.I.state; } } static bool armed; static int start;
        static Def? Find(string level) { foreach (var d in All) if (d.level == level) return d; return null; }
        public static bool Is(string level) { return Find(level) != null; } public static string Boss(string level) { var d = Find(level); return d == null ? "Gang captain" : d.Value.boss; }
        /// <summary>Days until a cleared gang is back.</summary>
        public static int Left(string level) { foreach (var h in S.hideouts) if (h.id == level) return Mathf.Max(0, h.count + 2 - S.day); return 0; }
        public static int Men { get { return armed ? WorldManager.I.CountEnemies("camp") : 0; } } public static string Name { get { var d = Find(WorldManager.I.level.id); return d == null ? "" : d.Value.name; } }
        public static void OnLevel() { start = Is(WorldManager.I.level.id) ? WorldManager.I.CountEnemies("camp") : 0; armed = start > 0; }
        public static void Tick()
        {
            if (!armed || WorldManager.I.CountEnemies("camp") > 0) return; armed = false; var d = Find(WorldManager.I.level.id); if (d == null) return; var v = d.Value; bool first = !S.hideouts.Exists(h => h.id == v.level); S.hideouts.RemoveAll(h => h.id == v.level); S.hideouts.Add(new ItemStack { id = v.level, count = S.day });
            int pay = (v.pay + S.xpLevel * 6) * (Challenges.Gold("raid") ? 2 : 1); if (!first) pay = pay * 2 / 3; InventoryManager.AddMoney(pay); ProgressionManager.AddXp(first ? 260 : 150); GameManager.I.SlowMo(.3f, .9f); AudioManager.I.Play("quest_done"); GameEvents.RaiseToast(v.name + " cleared", "The county pays $" + pay + ". They will be back in two days. They always are."); GameEvents.RaiseProgress("event", "hideout"); ScriptRunner.Run("event hideout_" + v.level);
        }
    }

    /// <summary>Generated rivals, each a little quicker than the last, for the duelling circuit and for strangers met on the road.</summary>
    public static class Circuit
    {
        static GameState S { get { return GameManager.I.state; } }
        static readonly string[] first = { "Ezra", "Cole", "Abel", "Wade", "Jubal", "Silvio", "Amos", "Harlan", "Perry", "Lyle", "Otis", "Quincy", "Rafe", "Tobias", "Virgil", "Zeb" }, last = { "Pope", "Larkin", "Strand", "Vickers", "Boone", "Marsh", "Teague", "Rusk", "Holloway", "Crowe", "Dalton", "Pike", "Sawyer", "Voss", "Mudd", "Lovelace" };
        static readonly string[] title = { "Has Never Been Hit", "Paid in Advance", "Left-handed on Sundays", "The Abilene Whisper", "Sleeps With One Boot On", "Nobody's Friend", "The Polite One", "Counts Out Loud", "Buried Two Brothers", "Quick, and Sorry About It" };
        static readonly string[] looks = { "cutthroat", "outlaw", "gunslinger", "rifleman", "bomber", "hunter", "outlaw2", "ledgerman", "captain", "sheriffman" }, guns = { "frontier", "outlaw", "ranger", "long", "heavy", "ranger", "antique" };
        static readonly string[] intro = { "I came a long way to see if it was true.", "Nothing personal. There's a list.", "They say you're already dead. Saves me the trouble.", "My mother thinks I sell hats.", "When you're ready. Or before." }, win = { "Huh. I expected more.", "Send his boots to my hotel.", "Next." }, lose = { "Well, I'll be...", "That's... that's fair.", "Tell them I was quick.", "Oh. That's what it's like." };
        static int H(int n, int k, int m) { return (int)((uint)(n * 73856093 ^ k * 19349663 ^ 0x5bd1e995) % (uint)m); }
        public static DuelistData Foe(int n, string id = "circuit") { string nm = first[H(n, 1, first.Length)] + " " + last[H(n, 2, last.Length)]; return Make(id, nm, title[H(n, 3, title.Length)], looks[(n + H(n, 9, 3)) % looks.Length], n); }
        public static DuelistData Make(string id, string name, string ttl, string look, int n)
        {
            var d = ScriptableObject.CreateInstance<DuelistData>(); string f = name.Split(' ')[0]; d.id = id; d.displayName = name; d.title = ttl; d.sprite = look; d.weapon = guns[H(n, 4, guns.Length)]; d.intro = f + ": " + intro[H(n, 5, intro.Length)]; d.winLine = win[H(n, 6, win.Length)]; d.loseLine = lose[H(n, 7, lose.Length)]; d.rating = 960 + n * 38; d.rounds = n % 5 == 4 ? 3 : 1; d.reaction = Mathf.Max(.33f, .62f - n * .016f); d.reactionJitter = .05f; d.accuracy = Mathf.Min(.9f, .6f + n * .018f); d.hesitation = Mathf.Max(.04f, .3f - n * .02f); d.feints = Mathf.Min(3, n / 3); d.fakeBells = n >= 6 && n % 3 == 0; d.distance = 220; d.purse = Base(n); d.xp = 70 + n * 12; d.honor = 1; d.winCommands = d.loseCommands = ""; return d;
        }
        static int Base(int n) { return 20 + n * 11; } public static int Purse(int n) { return Base(n) * (Challenges.Gold("duel") ? 2 : 1); }
        public static void Start() { Database.Duelists["circuit"] = Foe(S.circuit); GameManager.I.duel.Begin("circuit"); }
        public static void Won() { S.circuit++; ScriptRunner.Run("event circuit" + S.circuit); GameEvents.RaiseToast("Up the ladder", "Next in line: " + Foe(S.circuit).displayName + ". $" + Purse(S.circuit) + "."); }
    }

    /// <summary>What happens between one place and the next. Every minute or so on the open road something comes up: a fight, a favour, a trader, a stranger who has heard of you.</summary>
    public class FrontierManager
    {
        public enum Kind { None, Ambush, Stranger, Wagon, Challenger, Trader, Wolves, Pedlar, Posse, Robber, Legend }
        public Kind current; Kind last; public float wait = 26; float t; NPCController npc; readonly List<Animal> beasts = new List<Animal>(); EnemyActor runner; SpriteRenderer prop; string job, title; bool met; GameState S { get { return GameManager.I.state; } } WorldManager W { get { return WorldManager.I; } }
        static readonly Dictionary<string, Kind[]> roads = new Dictionary<string, Kind[]> {
            { "dusty_outskirts", new[] { Kind.Ambush, Kind.Stranger, Kind.Wagon, Kind.Challenger, Kind.Trader, Kind.Pedlar, Kind.Posse, Kind.Robber } }, { "dusty_creek", new[] { Kind.Trader, Kind.Challenger, Kind.Pedlar, Kind.Robber } },
            { "red_rock", new[] { Kind.Ambush, Kind.Stranger, Kind.Wagon, Kind.Challenger, Kind.Trader, Kind.Pedlar, Kind.Posse, Kind.Robber } }, { "salt_flats", new[] { Kind.Ambush, Kind.Stranger, Kind.Wagon, Kind.Trader, Kind.Posse, Kind.Robber } }, { "deadmans_canyon", new[] { Kind.Ambush, Kind.Stranger, Kind.Challenger, Kind.Posse, Kind.Pedlar } },
            { "blackwater", new[] { Kind.Wolves, Kind.Legend, Kind.Stranger, Kind.Trader, Kind.Ambush, Kind.Wolves, Kind.Pedlar } }, { "high_pass", new[] { Kind.Wolves, Kind.Legend, Kind.Stranger } }, { "ghost_town", new[] { Kind.Wolves, Kind.Stranger, Kind.Posse, Kind.Legend } } };

        /// <summary>The line on the quest card while something is going on here, or null.</summary>
        public string Job { get { if (current != Kind.None && job != null) { int n = Left; return n > 0 ? job + ": " + n + " left" : job; } int r = Holdings.RaidersLeft; if (r > 0) return "Drive them off: " + r + " left"; int m = Hideouts.Men; return m > 0 ? m + " of the gang left" : null; } }
        public string JobTitle { get { if (current != Kind.None && job != null) return title; if (Holdings.RaidersLeft > 0) return Holdings.Raided.name; return Hideouts.Men > 0 ? Hideouts.Name : null; } }
        int Left { get { if (current == Kind.Wolves || current == Kind.Legend) { int n = 0; foreach (var b in beasts) if (b != null && !b.dead) n++; return n; } return current == Kind.Robber ? 0 : W.CountEnemies("enc"); } }
        /// <summary>Where to look for it.</summary>
        public float? Target
        {
            get
            {
                if (current != Kind.None && job != null) { if (Left > 0 && current != Kind.Wolves && current != Kind.Legend) return Nearest("enc"); if (beasts.Count > 0) { foreach (var b in beasts) if (b != null && !b.dead) return b.body.pos.x; } if (runner != null && !runner.dead) return runner.body.pos.x; if (npc != null) return npc.body.pos.x; if (prop != null) return prop.transform.position.x; }
                if (Holdings.RaidersLeft > 0) return Nearest("raid") ?? Holdings.Mark; return Hideouts.Men > 0 ? Nearest("camp") : null;
            }
        }
        float? Nearest(string tag) { float? b = null; float x = W.player.body.pos.x; foreach (var a in W.actors) if (a is EnemyActor e && !e.dead && !e.surrendered && e.HasTag(tag) && (b == null || Mathf.Abs(e.body.pos.x - x) < Mathf.Abs(b.Value - x))) b = e.body.pos.x; return b; }
        public void OnLevel() { Clear(); wait = Mathf.Max(wait, 14); Hideouts.OnLevel(); Holdings.OnLevel(); Treasures.OnLevel(); }
        public void Clear() { current = Kind.None; job = null; npc = null; runner = null; prop = null; beasts.Clear(); met = false; }
        public void Hook() { GameEvents.Progress += (k, id, n) => { if (k == "event" && id == "met" && npc != null) met = true; else if (k == "duel") { if (id == "circuit") Circuit.Won(); else if (id == "roadside" && current == Kind.Challenger) Done("He asked for it", "And he paid for the asking.", 0); } else if (k == "duel_lost" && id == "roadside") Clear(); }; }

        bool Quiet { get { var gm = GameManager.I; var w = W; if (!roads.ContainsKey(w.level.id) || !gm.PlayerHasControl || w.InCombat || w.arena != null || gm.waves.Active || gm.race.Active || gm.range.Active || gm.bosses.active != null || w.player.dead || S.wanted > 0 || Holdings.RaidersLeft > 0) return false; var g = S.Mission("grave"); if (g == null || !g.done) return false; var o = MissionManager.CurrentObjective; return o == null || o.level != w.level.id || o.kind != ObjectiveKind.Kill && o.kind != ObjectiveKind.Boss && o.kind != ObjectiveKind.Survive; } }
        /// <summary>Open, level ground out of the picture, on the side he is heading for if there is room.</summary>
        float Spot(float dist, int side = 0)
        {
            var p = W.player; int f = side != 0 ? side : p.facing; for (int k = 0; k < (side != 0 ? 1 : 2); k++, f = -f) for (int i = 0; i < 5; i++) { float x = p.body.pos.x + f * (dist + i * 46); if (x < W.level.left + 70 || x > W.level.right - 70) continue; float y = W.col.GroundY(x); if (y < -60 || Mathf.Abs(y - p.body.pos.y) > 150 || Mathf.Abs(y - W.col.GroundY(x - 50)) > 26 || Mathf.Abs(y - W.col.GroundY(x + 50)) > 26) continue; return x; }
            return float.NaN;
        }
        Vector2 At(float x) { return new Vector2(x, W.col.GroundY(x)); } float Off { get { return CameraManager.I.ViewW / 2 + 70; } }
        EnemyActor Foe(string id, float x, bool alert, string tag = "enc") { x = Mathf.Clamp(x, W.level.left + 40, W.level.right - 40); return W.SpawnEnemy(id, At(x), tag, alert); }
        static readonly string[] gang = { "outlaw", "cutthroat", "outlaw2", "rifleman", "gunslinger", "bomber" }; string Man { get { return gang[Rng.Range(0, Mathf.Clamp(2 + S.xpLevel / 2, 2, gang.Length))]; } } int Men { get { return Mathf.Min(Difficulty.Touch ? 3 : 4, 2 + S.xpLevel / 4); } }
        NPCController Person(string id, float x, string talk) { var n = NPCController.Create(W.Root, new Placement { type = "npc", id = id, x = x, y = W.col.GroundY(x), data = talk, w = 0, flip = W.player.body.pos.x < x }); W.AddActor(n); return n; }

        /// <summary>Starts something at random, or the given kind (used by tests). Returns false if there was no room for it.</summary>
        public bool Begin(Kind k)
        {
            float x = Spot(Off); if (float.IsNaN(x)) return false; Clear(); t = 0; switch (k)
            {
                case Kind.Ambush: { title = "Ambush"; job = "Fight your way out"; int n = Men; for (int i = 0; i < n; i++) { float q = i % 2 == 0 ? Spot(Off + i * 20, W.player.facing) : Spot(Off + i * 20, -W.player.facing); if (float.IsNaN(q)) q = x + i * 30; var e = Foe(Man, q, true); if (i == 0) e.Say(Rng.Pick(new[] { "That's far enough, dead man!", "Toll road! As of now!", "Boots, money, gun. In that order." }), 3); } AudioManager.I.Play("shot_far", .8f); break; }
                case Kind.Stranger: { title = "Somebody in trouble"; job = "Help the traveller"; npc = Person(Rng.Chance(.5f) ? "traveller" : "pilgrim", x, ""); npc.Say("Help! Somebody!", 5); int n = Mathf.Max(2, Men - 1); for (int i = 0; i < n; i++) Foe(Man, x + (i % 2 == 0 ? -1 : 1) * (44 + i * 16), false); AudioManager.I.Play("shot_far", .8f); break; }
                case Kind.Wagon: { title = "The guarded wagon"; job = "Take the wagon from the gang"; prop = LevelBuilder.Prop("wagon", At(x), -40); int n = Men; for (int i = 0; i < n; i++) Foe(i == 0 ? "rifleman" : Man, x + (i % 2 == 0 ? -1 : 1) * (56 + i * 26), false); W.AddInteract(Box(x)); break; }
                case Kind.Challenger: { title = "Somebody is waiting"; job = "A stranger wants a word"; npc = Person(Rng.Pick(new[] { "gun1", "gun2", "gun3" }), x, ""); Database.Duelists["roadside"] = Circuit.Make("roadside", npc.displayName, "Heard About You", npc.who.sprite, Mathf.Clamp(S.duelsWon + Rng.Range(-1, 2), 0, 18)); npc.Say("Rook! I'd know that hat anywhere!", 4); break; }
                case Kind.Trader: title = "The travelling trader"; job = "See what he has"; npc = Person("trader", x, "enc_trader"); prop = LevelBuilder.Prop("wagon", At(x + 66), -60); npc.Say("Goods! Some of them mine!", 4); break;
                case Kind.Pedlar: if (Treasures.Maps >= Treasures.All.Length) return false; title = "The map pedlar"; job = "He says he has a map"; npc = Person("pedlar", x, "enc_pedlar"); npc.Say("Psst. You look like a man with a shovel.", 4); break;
                case Kind.Wolves: { title = "Wolves"; job = "Keep them off"; int n = Difficulty.Touch ? 3 : 4; for (int i = 0; i < n; i++) Beast(x + (i - 1) * 26, null); AudioManager.I.Play("howl", .9f); break; }
                case Kind.Legend: title = "A legend"; job = "Hunt Old Grey"; Beast(x, "Old Grey"); AudioManager.I.Play("howl", 1, .7f); GameEvents.RaiseToast("Old Grey", "Pell has been after that wolf for nine winters."); break;
                case Kind.Posse: { title = "They came back for you"; job = "Put them down"; var c = Foe("captain", x, true, "enc chief"); c.displayName = Rng.Pick(new[] { "Mad Lem Tully", "One-Eye Carver", "Brother Judd", "Sadie's Husband" }); c.Say("You killed my brother! Half of 'em were my brother!", 4); for (int i = 1; i < Men; i++) Foe(Man, x + i * 34, true); break; }
                case Kind.Robber: { float b = Spot(150, -W.player.facing); if (float.IsNaN(b)) return false; title = "Stop, thief!"; job = "Catch the robber"; runner = Foe("cutthroat", b, false); runner.displayName = "Robber"; runner.Run(W.player.facing); runner.Say("Out of the way!", 3); GameEvents.RaiseToast("Stop, thief!", "He has somebody's wages on his back."); break; }
                default: return false;
            }
            current = last = k; UIManager.I.objPulse = 1.5f; return true;
        }
        void Beast(float x, string legend) { x = Mathf.Clamp(x, W.level.left + 40, W.level.right - 40); var a = Animal.Create(W.Root, new Placement { type = "animal", id = "wolf", x = x, y = W.col.GroundY(x) }); if (legend != null) a.Legend(legend); W.AddActor(a); beasts.Add(a); }
        Interactable Box(float x) { var it = new Interactable { pos = At(x), radius = 44, label = "Break open the strongbox", priority = 3 }; it.enabled = () => W.CountEnemies("enc") == 0; it.use = () => { it.used = true; AudioManager.I.Play("chest"); W.player.Act("interact", .5f); int m = 24 + S.xpLevel * 5; W.Loot("money:" + Rng.Range(m, m * 2) + ",ammo_rev:8," + Rng.Pick(new[] { "dynamite:2", "whiskey:2", "silver_ore:2", "tonic:1", "watch:1", "gold_tooth:1" }), At(x) + new Vector2(0, 26)); Done("The gang's wagon", "They will have to walk home and explain it.", 0); }; return it; }
        void Done(string head, string body, int money) { Clear(); wait = Rng.Range(50, 105); AudioManager.I.Play("quest_done", .6f); GameEvents.RaiseToast(head, body); if (money > 0) InventoryManager.AddMoney(money); ProgressionManager.AddXp(55 + S.xpLevel * 5); ReputationManager.Change(W.level.region, 2); GameManager.I.sight.Add(.2f); GameEvents.RaiseProgress("event", "encounter"); }

        public void Tick(float dt)
        {
            Hideouts.Tick(); Holdings.Tick(); if (current == Kind.None) { if (!Quiet) return; wait -= dt; if (wait > 0) return; wait = Rng.Range(45, 95); var l = roads[W.level.id]; var k = Rng.Pick(l); if (k == last) k = Rng.Pick(l); if (k == Kind.Posse && S.kills < 25 || k == Kind.Challenger && (S.xpLevel < 2 || W.level.id == "dusty_creek" && S.Night) || k == Kind.Legend && !S.Night || k == Kind.Pedlar && Treasures.Open > 1) k = W.level.region == "Blackwater Ridge" ? Kind.Wolves : W.level.id == "dusty_creek" ? Kind.Trader : Kind.Ambush; Begin(k); return; }
            t += dt; var p = W.player.body.pos; switch (current)
            {
                case Kind.Ambush: case Kind.Posse: if (Left == 0) Done(current == Kind.Posse ? "Nobody left to be angry" : "The road is clear", current == Kind.Posse ? "There was a price on that one." : "They picked the wrong dead man.", current == Kind.Posse ? 40 + S.xpLevel * 5 : 0); break;
                case Kind.Stranger: if (Left == 0) { var n = npc; int m = 12 + S.xpLevel * 3; bool map = Treasures.Open == 0 && Rng.Chance(.35f); n.Say(map ? "Take this. I was never going to dig it up." : "Bless you! Here, it's most of what I have.", 5); S.honor += 4; W.DropItem("money", m, n.Center); Done("Much obliged", "Word of that will get around.", 0); if (map) Treasures.GiveMap(); } break;
                case Kind.Wagon: if (Left == 0) job = "Break open the strongbox"; break;
                case Kind.Challenger: case Kind.Trader: case Kind.Pedlar: if (met) { var k = current; if (k == Kind.Challenger) { Clear(); wait = Rng.Range(40, 80); } else Done(k == Kind.Trader ? "A fair trade" : "Well met", k == Kind.Trader ? "He will be along again." : "One way or the other.", 0); } break;
                case Kind.Wolves: case Kind.Legend: { foreach (var b in beasts) if (b != null && !b.dead && Mathf.Abs(b.body.pos.x - p.x) > 620 && t > 8) { b.body.pos = At(Mathf.Clamp(p.x + Mathf.Sign(b.body.pos.x - p.x) * 420, W.level.left + 40, W.level.right - 40)); } if (Left == 0) { bool leg = current == Kind.Legend; Done(leg ? "Old Grey is dead" : "The pack breaks", leg ? "Nine winters. Somebody ought to tell Pell." : "What is left of it.", leg ? 60 : 0); } break; }
                case Kind.Robber: if (runner == null || runner.expired && !runner.dead) { Clear(); GameEvents.RaiseToast("He got away", "Somebody goes unpaid this week."); } else if (runner.dead || runner.surrendered) { S.honor += 3; Done("The wages go home", "They let you keep a tenth.", 18 + S.xpLevel * 4); } break;
            }
            float? at = current == Kind.None ? null : Target; if (at != null && t > 20 && Mathf.Abs(at.Value - p.x) > 1100) { Clear(); wait = Rng.Range(30, 60); }
        }
    }
}
