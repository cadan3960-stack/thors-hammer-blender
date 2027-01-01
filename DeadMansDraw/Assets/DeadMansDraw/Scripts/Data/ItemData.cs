using UnityEngine;
namespace DeadMansDraw
{
    [CreateAssetMenu(menuName = "Dead Man's Draw/Item")]
    public class ItemData : ScriptableObject
    {
        public string id, displayName, icon;
        [TextArea] public string description;
        public ItemKind kind;
        public int price, sellPrice, maxStack = 99;
        public float heal, steady, stamina, damage;
    }
}
