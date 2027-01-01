using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Creates the right behaviour class for an enemy or boss id.</summary>
    public static class EnemySpawner
    {
        public static EnemyActor Spawn(Transform root, string id, Vector2 p, float patrol, string tag, int face)
        {
            var d = Database.Enemies[id]; var g = new GameObject("Enemy " + id); g.transform.SetParent(root, false); EnemyActor e;
            switch (id) { case "iron_deputy": e = g.AddComponent<IronDeputy>(); break; case "black_jack": e = g.AddComponent<BlackJack>(); break; case "widow": e = g.AddComponent<Widow>(); break; case "undertaker": e = g.AddComponent<Undertaker>(); break; default: e = g.AddComponent<EnemyActor>(); break; }
            e.Setup(d, p, patrol, tag ?? "", face); return e;
        }
    }
}
