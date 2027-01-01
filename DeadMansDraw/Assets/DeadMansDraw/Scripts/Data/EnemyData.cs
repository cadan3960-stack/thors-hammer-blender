using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Tactical profile of an opponent: EnemyActor reads these values, so new enemy types need no code.</summary>
    [CreateAssetMenu(menuName = "Dead Man's Draw/Enemy")]
    public class EnemyData : ScriptableObject
    {
        public string id, displayName, sprite, weapon;
        public Team team = Team.Outlaw;
        public float hp, walkSpeed, runSpeed, spread, reaction, aimTime, burstGap, detectRange, minRange, maxRange, damageScale = 1;
        public int burst = 1, xp, moneyMin, moneyMax;
        public bool usesCover, charges, sniper, flanks, callsHelp, throwsDynamite, fearless;
        public float retreatAt, dodgeChance, surrenderChance, meleeDamage;
        public string lootItem;
        public float lootChance;
        public string[] alertLines, hurtLines, searchLines;
    }
}
