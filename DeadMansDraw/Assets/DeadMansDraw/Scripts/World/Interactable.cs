using System;
using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Anything that offers a prompt when the player stands next to it.</summary>
    public class Interactable { public Vector2 pos; public float radius = 26, height = 60; public string label, cond; public Action use; public Func<string> dynamicLabel; public Func<bool> enabled; public GameObject go; public int priority; public bool used; public string Label { get { return dynamicLabel != null ? dynamicLabel() : label; } } }
    public class Pickup { public string item; public int amount; public Vector2 pos, vel; public GameObject go; public string key; public float age; public GameState owed; /* out of a chest that is now empty: never lost by walking away */ }
    public class TriggerZone { public Rect r; public string commands, cond, key; public bool once, inside; }
}
