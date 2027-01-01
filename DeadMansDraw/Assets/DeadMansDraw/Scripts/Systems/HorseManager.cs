using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Ownership, calling, care and training of the player's horse.</summary>
    public class HorseManager
    {
        public struct Offer { public string coat, breed, blurb; public int price, speed, stamina; }
        public static readonly Offer[] Stable = {
            new Offer { coat = "bay", breed = "Ranch Bay", blurb = "Steady, honest, and not impressed by gunfire.", price = 120, speed = 0, stamina = 1 },
            new Offer { coat = "roan", breed = "Canyon Roan", blurb = "Born on ledges. Jumps before you ask.", price = 190, speed = 1, stamina = 1 },
            new Offer { coat = "pale", breed = "Pale Runner", blurb = "Quick as a rumour and about as easy to hold.", price = 290, speed = 2, stamina = 1 },
            new Offer { coat = "grey", breed = "Ridge Grey", blurb = "Will climb all day and look bored doing it.", price = 320, speed = 1, stamina = 3 },
            new Offer { coat = "black", breed = "Midnight", blurb = "The last owner said he bites. The last owner is missing two fingers.", price = 520, speed = 3, stamina = 2 } };
        HorseState H { get { return GameManager.I.state.horse; } } public bool arriveMounted;
        public void OnLevelLoaded(WorldManager w)
        {
            if (!H.owned || w.level.interior || w.level.darkness > .5f) { arriveMounted = false; return; } bool here = arriveMounted || H.level == w.level.id; if (!here) return; var p = arriveMounted ? w.player.body.pos : new Vector2(Mathf.Clamp(H.x, w.level.left + 30, w.level.right - 30), 0); if (!arriveMounted) p.y = w.col.GroundY(p.x); Spawn(w, p); if (arriveMounted) w.horse.Mount(); arriveMounted = false;
        }
        void Spawn(WorldManager w, Vector2 p) { if (w.horse != null) return; w.horse = Horse.Create(w.Root, p); w.AddActor(w.horse); }
        /// <summary>Whistle: the horse comes from wherever it was left.</summary>
        public void Whistle()
        {
            var w = WorldManager.I; if (!H.owned) { GameEvents.RaiseToast("No horse", "The stable in Dusty Creek sells sound animals."); return; } if (w.level.interior || w.level.darkness > .5f) { GameEvents.RaiseToast("Not here", "No horse would follow you in here."); return; } if (w.horse != null && w.horse.ridden) return; AudioManager.I.Play("glint", .5f, .7f); if (w.horse == null) { float side = -w.player.facing, x = CameraManager.I.center.x + side * 370; if (x < w.level.left + 30 || x > w.level.right - 30) x = CameraManager.I.center.x - side * 370; x = Mathf.Clamp(x, w.level.left + 30, w.level.right - 30); Spawn(w, new Vector2(x, w.col.GroundY(x))); } w.horse.Call();
        }
        public void Grant(string coat, string name) { H.owned = true; H.coat = coat; H.name = name; H.level = ""; H.bond = Mathf.Max(H.bond, 10); foreach (var o in Stable) if (o.coat == coat) { H.speed = Mathf.Max(H.speed, o.speed); H.stamina = Mathf.Max(H.stamina, o.stamina); } var w = WorldManager.I; if (w.horse != null) { if (w.horse.ridden) w.horse.Dismount(); w.actors.Remove(w.horse); w.interact.RemoveAll(i => i.go == w.horse.gameObject); Object.Destroy(w.horse.gameObject); w.horse = null; } GameEvents.RaiseToast(name, "Press " + GameInput.Label(Act.Horse) + " outdoors to whistle."); GameEvents.RaiseProgress("event", "horse"); }
        public bool Buy(Offer o, string name) { if (!InventoryManager.Spend(EconomyManager.Buy(o.price))) return false; H.speed = o.speed; H.stamina = o.stamina; H.bond = 10; Grant(o.coat, name); return true; }
        public int TrainCost(int cur) { return 60 + cur * 50; }
        public bool Train(bool speed) { int c = speed ? H.speed : H.stamina; if (c >= 5 || !InventoryManager.Spend(TrainCost(c))) return false; if (speed) H.speed++; else H.stamina++; AudioManager.I.Play("neigh", .5f); return true; }
        public bool Feed(string item) { var s = GameManager.I.state; if (s.Count(item) <= 0) return false; InventoryManager.Remove(item, 1); H.bond = Mathf.Min(100, H.bond + (item == "apple" ? 6 : 3)); H.condition = Mathf.Min(100, H.condition + 20); AudioManager.I.Play("neigh", .4f); return true; }
        float dayWear; public void Tick(float dt) { if (!H.owned) return; dayWear += dt; if (dayWear > 20) { dayWear = 0; H.condition = Mathf.Max(35, H.condition - .6f); } }
    }
}
