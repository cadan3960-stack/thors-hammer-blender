using System.Collections.Generic;
using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Loads every ScriptableObject under Resources/Data once and indexes it by id.</summary>
    public static class Database
    {
        public static readonly Dictionary<string, WeaponData> Weapons = new Dictionary<string, WeaponData>();
        public static readonly Dictionary<string, ItemData> Items = new Dictionary<string, ItemData>();
        public static readonly Dictionary<string, EnemyData> Enemies = new Dictionary<string, EnemyData>();
        public static readonly Dictionary<string, CharacterData> Characters = new Dictionary<string, CharacterData>();
        public static readonly Dictionary<string, DialogueData> Dialogues = new Dictionary<string, DialogueData>();
        public static readonly Dictionary<string, MissionData> Missions = new Dictionary<string, MissionData>();
        public static readonly Dictionary<string, LevelData> Levels = new Dictionary<string, LevelData>();
        public static readonly Dictionary<string, DuelistData> Duelists = new Dictionary<string, DuelistData>();
        public static readonly Dictionary<string, BountyData> Bounties = new Dictionary<string, BountyData>();
        public static readonly Dictionary<string, ShopData> Shops = new Dictionary<string, ShopData>();
        public static readonly List<PartData> Parts = new List<PartData>();
        static bool loaded;

        public static void Load()
        {
            if (loaded) return;
            loaded = true;
            foreach (var w in All<WeaponData>("Weapons")) Weapons[w.id] = w;
            foreach (var w in All<ItemData>("Items")) Items[w.id] = w;
            foreach (var w in All<EnemyData>("Enemies")) Enemies[w.id] = w;
            foreach (var w in All<CharacterData>("Characters")) Characters[w.id] = w;
            foreach (var w in All<DialogueData>("Dialogues")) Dialogues[w.id] = w;
            foreach (var w in All<MissionData>("Missions")) Missions[w.id] = w;
            foreach (var w in All<LevelData>("Levels")) Levels[w.id] = w;
            foreach (var w in All<DuelistData>("Duelists")) Duelists[w.id] = w;
            foreach (var w in All<BountyData>("Bounties")) Bounties[w.id] = w;
            foreach (var w in All<ShopData>("Shops")) Shops[w.id] = w;
            Parts.AddRange(All<PartData>("Parts"));
            Parts.Sort((a, b) => a.slot != b.slot ? a.slot.CompareTo(b.slot) : a.index.CompareTo(b.index));
        }
        static T[] All<T>(string folder) where T : ScriptableObject { return Resources.LoadAll<T>("Data/" + folder); }

        public static PartData Part(PartSlot slot, int index)
        {
            foreach (var p in Parts) if (p.slot == slot && p.index == index) return p;
            return null;
        }
        public static List<PartData> PartsFor(PartSlot slot) { return Parts.FindAll(p => p.slot == slot); }
        public static string NameOf(string id)
        {
            if (Items.TryGetValue(id, out var i)) return i.displayName;
            if (Weapons.TryGetValue(id, out var w)) return w.displayName;
            if (Characters.TryGetValue(id, out var c)) return c.displayName;
            return id;
        }
    }
}
