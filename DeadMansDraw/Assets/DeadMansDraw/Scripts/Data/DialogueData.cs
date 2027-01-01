using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>
    /// A conversation in the project's small script format:
    ///   :label            jump target            Name: text        spoken line ("Rook" is the player)
    ///   ? cond -> label   conditional jump       * text | cond -> label     player choice
    ///   -> label          jump                   !command args     see ScriptRunner
    /// </summary>
    [CreateAssetMenu(menuName = "Dead Man's Draw/Dialogue")]
    public class DialogueData : ScriptableObject
    {
        public string id;
        [TextArea(10, 60)] public string script;
    }
}
