using System;
using System.Collections.Generic;
using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>One thing in a level. The meaning of w/h/data depends on "type"; see LevelBuilder.</summary>
    [Serializable]
    public class Placement
    {
        public string type, id;
        public float x, y, w, h;
        public bool flip;
        public int order;
        public string data, cond;
    }
    [CreateAssetMenu(menuName = "Dead Man's Draw/Level")]
    public class LevelData : ScriptableObject
    {
        public string id, displayName, region, sky, ground, music, ambience, room;
        public bool interior, safe;
        public float left, right, darkness;
        public string[] layers, weather;
        public List<Vector2> terrain = new List<Vector2>();
        public List<Placement> objects = new List<Placement>();
    }
}
