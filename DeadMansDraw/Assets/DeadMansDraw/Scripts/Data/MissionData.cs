using System;
using System.Collections.Generic;
using UnityEngine;
namespace DeadMansDraw
{
    [Serializable]
    public class Objective
    {
        public ObjectiveKind kind;
        public string target, text, level;
        public int count = 1;
        public bool optional;
        public float x;
        public int bonusMoney;
        [TextArea] public string onBegin;
    }
    [CreateAssetMenu(menuName = "Dead Man's Draw/Mission")]
    public class MissionData : ScriptableObject
    {
        public string id, title, giver, giverLevel;
        [TextArea] public string description;
        public MissionType type;
        public string requires;
        public List<Objective> objectives = new List<Objective>();
        public int money, xp, reputation;
        public string rewardItem;
        public int rewardCount;
        public string onStart, onComplete, completeText;
        public float timeLimit;
        public bool failOnDeath, hidden;
    }
}
