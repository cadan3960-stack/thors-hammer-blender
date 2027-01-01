using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Items, money, ammunition and owned weapons.</summary>
    public static class InventoryManager
    {
        static GameState S { get { return GameManager.I.state; } }
        public static bool Collect(string item, int n)
        {
            if (item == "money") { AddMoney(n); return true; } if (Database.Weapons.ContainsKey(item)) { GiveWeapon(item); return true; } if (!Database.Items.TryGetValue(item, out var d)) { Debug.LogError("No item " + item); return true; }
            if (S.Count(item) >= d.maxStack) return false; Give(item, n); return true;
        }
        public static void Give(string item, int n)
        {
            if (n <= 0) return; if (!Database.Items.TryGetValue(item, out var d)) { Debug.LogError("No item " + item); return; } ItemStack st = null; foreach (var i in S.items) if (i.id == item) st = i; if (st == null) { st = new ItemStack { id = item }; S.items.Add(st); } int before = st.count; st.count = Mathf.Min(d.maxStack, st.count + n); if (d.kind == ItemKind.Clothing) S.outfit = item; AudioManager.I.Play("pickup", .6f); UIManager.I.Feed("+" + (st.count - before) + "  " + d.displayName, "ic_" + d.icon); GameEvents.RaiseProgress("collect", item, n);
        }
        public static void Remove(string item, int n) { foreach (var i in S.items) if (i.id == item) { i.count -= n; if (i.count <= 0) S.items.Remove(i); return; } }
        public static void AddMoney(int n) { if (n <= 0) return; S.money += n; AudioManager.I.Play("coin", .7f); UIManager.I.Feed("+$" + n, "ic_chip"); }
        public static bool Spend(int n) { if (S.money < n) { AudioManager.I.Play("ui_error"); return false; } S.money -= n; AudioManager.I.Play("buy", .7f); return true; }
        public static void GiveWeapon(string id) { if (S.weapons.Exists(w => w.id == id)) { Give(Database.Weapons[id].ammo, 12); return; } S.weapons.Add(new WeaponInstance { id = id, loaded = Database.Weapons[id].capacity }); AudioManager.I.Play("cock"); GameEvents.RaiseToast("New weapon", Database.Weapons[id].displayName); GameEvents.RaiseProgress("collect", id); }
        /// <summary>Uses a healing or focus item. Returns false when it would be wasted.</summary>
        public static bool Use(string id)
        {
            if (S.Count(id) <= 0) return false; var d = Database.Items[id]; if (d.kind != ItemKind.Consumable) return false; var p = WorldManager.I.player; if (d.heal > 0 && d.steady <= 0 && p.hp >= p.maxHp - 1) { AudioManager.I.Play("ui_error", .6f); UIManager.I.Feed("Already in good health", "ic_heart"); return false; }
            Remove(id, 1); if (d.heal > 0) p.Heal(d.heal); if (d.steady > 0) p.steadyT = Mathf.Max(p.steadyT, d.steady); AudioManager.I.Play(d.icon == "jerky" || d.icon == "meat" ? "eat" : "gulp"); return true;
        }
        static readonly string[] order = { "bandage", "jerky", "whiskey", "tonic", "medicine", "bigtonic" };
        public static string QuickItem { get { if (S.Count(S.consumable) > 0) return S.consumable; foreach (var o in order) if (S.Count(o) > 0) return o; return null; } }
        public static void UseQuick() { var q = QuickItem; if (q == null) { AudioManager.I.Play("ui_error", .5f); UIManager.I.Feed("Nothing left to patch up with", "ic_bandage"); return; } Use(q); }
        public static void CycleThrowable() { S.throwable = S.throwable == "knife" ? "dynamite" : "knife"; }
    }

    /// <summary>Experience, levels and the six gunfighter skills.</summary>
    public static class ProgressionManager
    {
        static GameState S { get { return GameManager.I.state; } } public const int MaxRank = 5;
        public static int Need(int level) { return 200 + level * 130; }
        public static void AddXp(int n) { if (n <= 0) return; S.xp += n; while (S.xp >= Need(S.xpLevel)) { S.xp -= Need(S.xpLevel); S.xpLevel++; S.skillPoints++; AudioManager.I.Play("levelup"); GameEvents.RaiseToast("Level " + S.xpLevel, "A skill point is waiting in your journal."); var p = WorldManager.I.player; if (p != null) p.hp = Mathf.Min(S.MaxHp, p.hp + 30); } }
        public static bool Learn(Skill s) { if (S.skillPoints <= 0 || S.skills[(int)s] >= MaxRank) { AudioManager.I.Play("ui_error"); return false; } S.skillPoints--; S.skills[(int)s]++; AudioManager.I.Play("levelup", .7f); WorldManager.I.player.combat.Refresh(); return true; }
        public static string Describe(Skill s) { switch (s) { case Skill.Accuracy: return "Tighter groups: spread -7% per rank. Steadier duelling sight."; case Skill.Reload: return "Fingers that know the work: reload +9% per rank."; case Skill.Draw: return "Clear leather sooner: draw +8% per rank, in fights and duels."; case Skill.Handling: return "Less kick, faster recovery between shots, quicker swaps."; case Skill.Health: return "Hard to put down: +15 health per rank."; default: return "Longer untouchable window in a roll and a shorter wait between rolls."; } }
    }

    /// <summary>Prices, resale and how a town's opinion of you moves them.</summary>
    public static class EconomyManager
    {
        static GameState S { get { return GameManager.I.state; } }
        public static float PriceFactor { get { int r = S.Rep(WorldManager.I.level.region); return Mathf.Clamp(1 - r * .0025f + S.wanted * .06f, .8f, 1.3f); } }
        public static int Buy(int price) { return Mathf.Max(1, Mathf.RoundToInt(price * PriceFactor)); }
        public static int Sell(ItemData d) { return d.sellPrice > 0 ? d.sellPrice : d.price / 3; }
        public static int UpgradeCost(WeaponInstance w, int current) { return Mathf.RoundToInt((35 + Database.Weapons[w.id].price * .22f) * (current + 1)); }
    }
}
