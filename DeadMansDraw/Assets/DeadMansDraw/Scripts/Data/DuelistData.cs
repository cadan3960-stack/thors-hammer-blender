using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>An opponent for the quick-draw system.</summary>
    [CreateAssetMenu(menuName = "Dead Man's Draw/Duelist")]
    public class DuelistData : ScriptableObject
    {
        public string id, displayName, title, sprite, weapon, intro, winLine, loseLine;
        public int rating, rounds = 1, purse, xp, honor;
        public float reaction, reactionJitter, accuracy, hesitation, distance = 220;
        public int feints;
        public bool dirty, fakeBells;
        public string winCommands, loseCommands;
    }
}
