using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>A gunsmith customisation option. "variant" selects the art layer, "tint" colours it.</summary>
    [CreateAssetMenu(menuName = "Dead Man's Draw/Weapon Part")]
    public class PartData : ScriptableObject
    {
        public string id, displayName;
        [TextArea] public string description;
        public PartSlot slot;
        public int index, variant, price;
        public Color tint = Color.white;
        public float accuracy, handling, recoil, draw, range, reload, damage;
    }
}
