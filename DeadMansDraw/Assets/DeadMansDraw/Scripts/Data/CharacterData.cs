using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>A named inhabitant: who they are, what they sound like, where their day takes them.</summary>
    [CreateAssetMenu(menuName = "Dead Man's Draw/Character")]
    public class CharacterData : ScriptableObject
    {
        public string id, displayName, sprite, role;
        [TextArea] public string personality;
        public int voice;
        public string dialogue;
        public string[] barks, nightBarks, fearBarks, respectBarks;
    }
}
