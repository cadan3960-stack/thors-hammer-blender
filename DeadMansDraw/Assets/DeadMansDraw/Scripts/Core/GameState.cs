using System;
using System.Collections.Generic;
using UnityEngine;
namespace DeadMansDraw
{
    [Serializable] public class ItemStack { public string id; public int count; }
    [Serializable] public class WeaponInstance
    {
        public string id; public int loaded;
        public int grip, barrel, engraving, finish, stock;
        public int upAccuracy, upReload, upHandling, upDamage, upCapacity;
        public int PartIndex(PartSlot s) { switch (s) { case PartSlot.Grip: return grip; case PartSlot.Barrel: return barrel; case PartSlot.Engraving: return engraving; case PartSlot.Finish: return finish; default: return stock; } }
        public void SetPart(PartSlot s, int i) { switch (s) { case PartSlot.Grip: grip = i; break; case PartSlot.Barrel: barrel = i; break; case PartSlot.Engraving: engraving = i; break; case PartSlot.Finish: finish = i; break; default: stock = i; break; } }
        public WeaponInstance Clone() { return (WeaponInstance)MemberwiseClone(); }
    }
    [Serializable] public class MissionProgress { public string id; public int stage; public List<int> counts = new List<int>(); public bool done, failed; public float timer; public int bonus; }
    [Serializable] public class RegionRep { public string region; public int value; }
    [Serializable] public class BountyState { public string id; public int status; /* 0 unknown 1 accepted 2 located 3 killed 4 captured 5 paid 6 escaped */ }
    [Serializable] public class HorseState { public bool owned; public string name = "", coat = "bay"; public int speed, stamina; public float bond, condition = 100; public string level = ""; public float x; }

    /// <summary>Everything that is written to a save file. Plain serialisable data, no behaviour that touches the scene.</summary>
    [Serializable]
    public class GameState
    {
        public const int Version = 1;
        public int version = Version;
        public string level = "dusty_outskirts"; public float x = 160, y; public int facing = 1;
        public float hp = 100; public int money = 12, xp, xpLevel = 1, skillPoints;
        public int[] skills = new int[6];
        public List<ItemStack> items = new List<ItemStack>();
        public List<WeaponInstance> weapons = new List<WeaponInstance>();
        public int equipped, sidearm; public string throwable = "knife", consumable = "tonic";
        public List<string> ownedParts = new List<string>();
        public List<MissionProgress> missions = new List<MissionProgress>(); public string tracked = "";
        public List<string> flags = new List<string>();
        public List<string> taken = new List<string>();
        public List<string> discovered = new List<string>();
        public List<RegionRep> reputation = new List<RegionRep>();
        public List<BountyState> bounties = new List<BountyState>();
        public int honor, wanted; public float wantedHeat; public int bountyOnHead;
        public HorseState horse = new HorseState();
        public int duelRating = 1000, duelsWon, duelsLost, bestReactionMs = 9999;
        public List<ItemStack> tally = new List<ItemStack>(); public int fines;
        public int kills, captures, shotsFired, shotsHit, deaths;
        public float playSeconds, clock = 16.6f; public int day = 1;
        public string weather = "clear"; public float weatherLeft = 90;
        public string outfit = "";
        public float sight = .5f; public int bestChain, arenaBest, circuit, freshNext = 1, freshDay;
        /// <summary>Feats: how much has been done, and the medals earned. Hideouts: the day each was last cleared. Fresh: generated posters on the board (count = danger).</summary>
        public List<ItemStack> feats = new List<ItemStack>(), featRanks = new List<ItemStack>(), hideouts = new List<ItemStack>(), fresh = new List<ItemStack>();
        public List<HoldingState> holdings = new List<HoldingState>();

        public bool Has(string f) { return flags.Contains(f); }
        public int Count(string id) { foreach (var s in items) if (s.id == id) return s.count; return 0; }
        public int Rep(string region) { foreach (var r in reputation) if (r.region == region) return r.value; return 0; }
        public MissionProgress Mission(string id) { foreach (var m in missions) if (m.id == id) return m; return null; }
        public BountyState Bounty(string id) { foreach (var b in bounties) if (b.id == id) return b; var n = new BountyState { id = id }; bounties.Add(n); return n; }
        public int SkillRank(Skill s) { return skills[(int)s]; }
        public float MaxHp { get { return 100 + SkillRank(Skill.Health) * 15 + (Gold("hunt") ? 20 : 0) + (Gold("road") ? 20 : 0); } }
        bool Gold(string id) { foreach (var f in featRanks) if (f.id == id) return f.count >= 3; return false; }
        /// <summary>The character sheet that goes with the coat he is wearing.</summary>
        public string Look { get { return outfit == "coat_pale" ? "rook2" : outfit == "coat_green" ? "rook3" : "rook"; } }
        public WeaponInstance Equipped { get { return weapons.Count == 0 ? null : weapons[Mathf.Clamp(equipped, 0, weapons.Count - 1)]; } }
        public bool Night { get { return clock < 5.6f || clock > 19.6f; } }
    }
}
