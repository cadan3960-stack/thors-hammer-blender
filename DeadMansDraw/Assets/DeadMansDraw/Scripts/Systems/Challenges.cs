using System.Collections.Generic;
using UnityEngine;
namespace DeadMansDraw
{
    public class ChallengeDef { public string id, name, text, icon, gold; public int[] goal; }
    /// <summary>Long-running feats with three ranks each. Ranks pay money and experience; the last rank of each gives something for good.</summary>
    public static class Challenges
    {
        static ChallengeDef C(string id, string name, string text, string icon, int a, int b, int c, string gold) { return new ChallengeDef { id = id, name = name, text = text, icon = icon, goal = new[] { a, b, c }, gold = gold }; }
        public static readonly ChallengeDef[] All = {
            C("guns", "Gunfighter", "Put down {0} armed men", "ic_skull", 20, 80, 200, "Damage +8%"),
            C("chain", "Hot Barrel", "Make {0} chains of three or more", "ic_ammo_rev", 3, 12, 35, "Chains last 2 seconds longer"),
            C("sight", "Dead Man's Sight", "Kill {0} with the Sight open", "ic_hour", 8, 35, 100, "The Sight lasts a third longer"),
            C("head", "Hat Trick", "Land {0} head shots", "ic_bullet", 5, 25, 80, "A skill point"),
            C("blade", "Quiet Work", "Kill {0} with thrown knives", "ic_knife", 3, 15, 40, "A skill point"),
            C("blast", "Powder Monkey", "Kill {0} with explosions", "ic_dynamite", 4, 15, 40, "A skill point"),
            C("hunt", "Trapper", "Bring down {0} animals", "ic_pelt", 4, 15, 40, "Health +20"),
            C("duel", "Quick Draw", "Win {0} duels", "ic_star", 3, 8, 20, "Duel purses doubled"),
            C("bounty", "Lawbringer", "Collect {0} bounties", "ic_doc", 2, 7, 18, "Bounties pay a quarter more"),
            C("raid", "Hornet's Nest", "Clear {0} gang hideouts", "ic_bullet", 1, 4, 10, "Hideouts pay double"),
            C("road", "Good Samaritan", "See {0} meetings on the road through", "ic_horseshoe", 3, 10, 30, "Health +20"),
            C("find", "Pathfinder", "Discover {0} places", "ic_compass", 6, 14, 24, "Travel takes half as long"),
            C("dig", "Fortune Hunter", "Dig up {0} treasures", "ic_shovel", 1, 4, 8, "A skill point"),
            C("crack", "Light Fingers", "Open {0} safes", "ic_lock", 1, 4, 10, "Safes forgive one slip"),
            C("stand", "Last Man Standing", "Reach wave {0} on Boot Hill", "ic_trophy", 4, 8, 15, "Damage taken -8%") };
        static readonly int[] money = { 30, 90, 250 }, xp = { 80, 200, 500 }; static GameState S { get { return GameManager.I.state; } }
        static ItemStack Find(List<ItemStack> l, string id) { foreach (var c in l) if (c.id == id) return c; return null; }
        public static ChallengeDef Def(string id) { foreach (var d in All) if (d.id == id) return d; return null; }
        public static int Count(string id) { var c = S == null ? null : Find(S.feats, id); return c == null ? 0 : c.count; }
        public static int Rank(string id) { var c = S == null ? null : Find(S.featRanks, id); return c == null ? 0 : c.count; }
        public static bool Gold(string id) { return Rank(id) >= 3; }
        public static int Done { get { int n = 0; foreach (var d in All) n += Rank(d.id); return n; } }
        public static void Add(string id, int n = 1) { if (S == null || GameManager.I.mode == GameMode.Title) return; Set(id, Count(id) + n); }
        /// <summary>Records a new total, for feats that count a best and not a sum.</summary>
        public static void Best(string id, int total) { if (S != null && total > Count(id)) Set(id, total); }
        static void Set(string id, int total)
        {
            var c = Find(S.feats, id); if (c == null) S.feats.Add(c = new ItemStack { id = id }); c.count = total; var d = Def(id); int r = Rank(id); while (r < 3 && total >= d.goal[r])
            {
                r++; var k = Find(S.featRanks, id); if (k == null) S.featRanks.Add(k = new ItemStack { id = id }); k.count = r; S.money += money[r - 1]; GameEvents.RaiseToast(d.name + ", " + new[] { "bronze", "silver", "gold" }[r - 1], "$" + money[r - 1] + (r == 3 ? "  and for good: " + d.gold : "")); AudioManager.I.Play("quest_done", .7f); ProgressionManager.AddXp(xp[r - 1]); if (r == 3 && d.gold == "A skill point") S.skillPoints++; GameEvents.RaiseProgress("event", "feat");
            }
        }
        public static void Hook()
        {
            GameEvents.ActorKilled += (a, h) =>
            {
                var gm = GameManager.I; if (gm.mode != GameMode.Playing || a == WorldManager.I.player || h.source != WorldManager.I.player && h.kind != "explosion" && h.kind != "fall") return; if (a is Animal) { Add("hunt"); gm.sight.Add(.08f); return; } var e = a as EnemyActor; if (e == null || gm.duel.Active) return; Add("guns"); if (h.head) Add("head"); if (h.kind == "knife") Add("blade"); if (h.kind == "explosion") Add("blast"); if (gm.sight.Active) Add("sight"); gm.sight.Add(h.head ? .2f : .13f); gm.chain.Kill(a, h.head);
            };
            GameEvents.ActorHit += (a, h) => { var gm = GameManager.I; if (gm.mode == GameMode.Playing && h.source == WorldManager.I.player && a is EnemyActor && !gm.sight.Active) gm.sight.Add(.02f); };
            GameEvents.Progress += (k, id, n) => { if (k == "duel") Add("duel"); else if (k == "event") { if (id == "bounty_paid") Add("bounty"); else if (id == "discover") Add("find"); else if (id == "encounter") Add("road"); else if (id == "hideout") Add("raid"); else if (id == "dug") Add("dig"); else if (id == "safe") Add("crack"); } };
        }
    }
}
