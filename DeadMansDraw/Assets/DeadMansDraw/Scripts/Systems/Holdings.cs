using System;
using System.Collections.Generic;
using UnityEngine;
namespace DeadMansDraw
{
    [Serializable] public class HoldingState { public string id; public int level, paidDay; public bool raided; }
    public class HoldingDef { public string id, name, text, icon, level; public int price, income; public float x; }
    /// <summary>Businesses the Stranger can buy into. They pay every morning, can be improved twice, and now and then somebody tries to take them.</summary>
    public static class Holdings
    {
        public static readonly HoldingDef[] All = {
            new HoldingDef { id = "yard", name = "The Shooting Yard", text = "Half of Ruth's targets, half of her takings.", icon = "ic_bullet", price = 160, income = 9, level = "dusty_outskirts", x = 1900 },
            new HoldingDef { id = "bar", name = "The Last Call", text = "A quarter share. Odalys keeps the books and the good whiskey.", icon = "ic_whiskey", price = 320, income = 18, level = "dusty_creek", x = 1500 },
            new HoldingDef { id = "fur", name = "Pell's Trap Line", text = "Forty miles of traps and one old man who knows where they are.", icon = "ic_pelt", price = 480, income = 28, level = "blackwater", x = 1500 },
            new HoldingDef { id = "mine", name = "The Harker Claim", text = "Silver, slowly. Gus digs, you pay for the powder.", icon = "ic_gold", price = 760, income = 45, level = "red_rock", x = 1500 },
            new HoldingDef { id = "stage", name = "The Canyon Stage Line", text = "Four coaches, eleven horses, and a road everybody wants.", icon = "ic_horse", price = 1150, income = 70, level = "deadmans_canyon", x = 1400 },
            new HoldingDef { id = "rail", name = "Shares in the Night Express", text = "Paper, mostly. But the paper pays.", icon = "ic_train", price = 1900, income = 120, level = "salt_flats", x = 1700 } };
        static GameState S { get { return GameManager.I.state; } }
        public static HoldingState Get(string id) { foreach (var h in S.holdings) if (h.id == id) return h; return null; } public static HoldingDef Def(string id) { foreach (var d in All) if (d.id == id) return d; return null; }
        public static int Income(HoldingDef d, int level) { return d.income * (4 + level * 2) / 6; }
        public static int UpgradeCost(HoldingDef d, int level) { return d.price * (level + 1) / 2; }
        public static int Daily { get { int n = 0; foreach (var h in S.holdings) if (!h.raided) n += Income(Def(h.id), h.level); return n; } }
        public static bool Buy(HoldingDef d) { if (Get(d.id) != null || !InventoryManager.Spend(d.price)) return false; S.holdings.Add(new HoldingState { id = d.id, level = 1, paidDay = S.day }); GameEvents.RaiseToast(d.name, "Yours, in part. It pays every morning."); GameEvents.RaiseProgress("event", "holding"); return true; }
        public static bool Improve(HoldingDef d) { var h = Get(d.id); if (h == null || h.level >= 3 || !InventoryManager.Spend(UpgradeCost(d, h.level))) return false; h.level++; AudioManager.I.Play("quest_done", .5f); return true; }
        public static HoldingDef Raided { get { foreach (var h in S.holdings) if (h.raided) return Def(h.id); return null; } }
        /// <summary>Called as days pass. Pays at most three mornings at once, so money cannot be slept for.</summary>
        public static void Morning()
        {
            int sum = 0; foreach (var h in S.holdings) { int d = Mathf.Min(3, S.day - h.paidDay); if (d <= 0) continue; h.paidDay = S.day; if (!h.raided) sum += d * Income(Def(h.id), h.level); } if (sum > 0) { S.money += sum; AudioManager.I.Play("coin", .7f); GameEvents.RaiseToast("Your holdings paid $" + sum, ""); }
            if (S.holdings.Count > 0 && Raided == null && Rng.Chance(.22f)) { var h = S.holdings[Rng.Range(0, S.holdings.Count)]; h.raided = true; var d = Def(h.id); GameEvents.RaiseToast("Trouble at " + d.name, "Men with guns want it. It pays nothing until they are gone. " + Database.Levels[d.level].displayName + "."); }
        }
        public static void OnLevel() { var d = Raided; var w = WorldManager.I; if (d == null || w.level.id != d.level) return; string[] k = { "outlaw", "cutthroat", "outlaw2", "rifleman", "bomber" }; int n = 3 + Mathf.Min(2, S.xpLevel / 5); for (int i = 0; i < n; i++) { float x = Mathf.Clamp(d.x + (i - n / 2) * 52, w.level.left + 60, w.level.right - 60); w.SpawnEnemy(k[i], new Vector2(x, w.col.GroundY(x)), "raid", false); } armed = true; }
        static bool armed; public static void Tick() { if (!armed) return; var w = WorldManager.I; var d = Raided; if (d == null || w.level.id != d.level) { armed = false; return; } if (w.CountEnemies("raid") > 0) return; armed = false; var h = Get(d.id); h.raided = false; int pay = Income(d, h.level) * 2; GameEvents.RaiseToast(d.name + " is safe", "They will think twice. $" + pay + " from a grateful partner."); InventoryManager.AddMoney(pay); ProgressionManager.AddXp(90); GameEvents.RaiseProgress("event", "defended"); }
        public static float? Mark { get { var d = Raided; return d != null && armed ? d.x : (float?)null; } }
        public static int RaidersLeft { get { return armed ? WorldManager.I.CountEnemies("raid") : 0; } }
    }
}
