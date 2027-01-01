using UnityEngine;
namespace DeadMansDraw
{
    [CreateAssetMenu(menuName = "Dead Man's Draw/Bounty")]
    public class BountyData : ScriptableObject
    {
        public string id, targetName, alias, sprite, enemy, level, lastSeen, requires, escapeLine;
        [TextArea] public string crimes, description;
        public int reward, difficulty, gang;
        public string gangEnemy;
        public float x, hpScale = 1;
        public bool investigate, canFlee, nightOnly;
        public string clue;
    }
}
