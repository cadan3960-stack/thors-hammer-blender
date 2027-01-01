using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Base statistics of a firearm. Art layers are looked up as "w_{id}_{layer}_{big|hand}".</summary>
    [CreateAssetMenu(menuName = "Dead Man's Draw/Weapon")]
    public class WeaponData : ScriptableObject
    {
        public string id, displayName;
        [TextArea] public string description;
        public WeaponKind kind;
        public int price, capacity, pellets = 1, pierce;
        public float damage, fireInterval, reloadStart, reloadPerRound, range, spread, recoil, handling, drawSpeed, bulletSpeed, knockback;
        public bool breakAction;
        public string ammo, sfx;
        public int unlockLevel;
    }
}
