using UnityEngine;
namespace DeadMansDraw
{
    [CreateAssetMenu(menuName = "Dead Man's Draw/Shop")]
    public class ShopData : ScriptableObject
    {
        public string id, title, keeper, greeting, region;
        public string[] items, weapons;
        public bool buysGoods;
    }
}
