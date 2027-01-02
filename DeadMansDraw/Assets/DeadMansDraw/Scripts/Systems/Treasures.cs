using UnityEngine;
namespace DeadMansDraw
{
    public class TreasureDef { public string id, name, riddle, level, loot; public float x; }
    /// <summary>Buried money. Each needs its map; the map shows the country, the words give the place, and the ground gives it away to somebody who is looking.</summary>
    public static class Treasures
    {
        public static readonly TreasureDef[] All = {
            new TreasureDef { id = "t1", name = "The Drover's Savings", level = "dusty_outskirts", x = 1930, loot = "money:70,watch:1", riddle = "Where the big wheel turns and waters nobody, ten steps towards the grave." },
            new TreasureDef { id = "t2", name = "The Payroll That Never Came", level = "red_rock", x = 2260, loot = "money:120,silver_ore:3", riddle = "Past the dry wash, in the red dust, where the road forgets where it was going." },
            new TreasureDef { id = "t3", name = "Trapper's Winter", level = "blackwater", x = 2120, loot = "money:110,wolf_pelt:3", riddle = "High country. Leave the last cabin behind you and count the pines until you lose count." },
            new TreasureDef { id = "t4", name = "The Toll Chest", level = "deadmans_canyon", x = 1700, loot = "money:160,dynamite:3", riddle = "Big Sal took a dollar from every man who passed. He had to put them somewhere between the ledges." },
            new TreasureDef { id = "t5", name = "The Salt Widow's Dowry", level = "salt_flats", x = 1560, loot = "money:200,gold_tooth:2", riddle = "Nothing grows here, and nothing hides here, except this. Halfway across, where you would least like to stop." },
            new TreasureDef { id = "t6", name = "Mercy's Collection Plate", level = "ghost_town", x = 760, loot = "money:190,star_old:1", riddle = "The last parson of Mercy did not trust the Lord to keep it. Dig where the bell can see you." },
            new TreasureDef { id = "t7", name = "Hornet Honey", level = "hornet_gulch", x = 1980, loot = "money:260,gold_bar:1", riddle = "The gang buries its share behind its own beds, and does not sleep well on it." },
            new TreasureDef { id = "t8", name = "The Drowned Captain's Chest", level = "drowned_fort", x = 300, loot = "money:320,gold_bar:2", riddle = "Before the fort drowned, the captain buried his pay outside the wall. He was right about his men." } };
        static GameState S { get { return GameManager.I.state; } } public static bool HasMap(string id) { return S.Has("map_" + id); } public static bool Dug(string id) { return S.Has("dug_" + id); }
        public static int Maps { get { int n = 0; foreach (var t in All) if (HasMap(t.id)) n++; return n; } } public static int Open { get { int n = 0; foreach (var t in All) if (HasMap(t.id) && !Dug(t.id)) n++; return n; } }
        /// <summary>Hands over the next map the player lacks. Returns false when he has them all.</summary>
        public static bool GiveMap(string id = null) { foreach (var t in All) if (!HasMap(t.id) && (id == null || t.id == id)) { S.flags.Add("map_" + t.id); GameEvents.RaiseToast("Treasure map", t.name + ". The page is in your saddlebag."); AudioManager.I.Play("page"); GameEvents.RaiseProgress("event", "map"); if (WorldManager.I.level != null && WorldManager.I.level.id == t.level) Place(t); return true; } return false; }
        public static void OnLevel() { foreach (var t in All) if (t.level == WorldManager.I.level.id && HasMap(t.id)) Place(t); }
        static void Place(TreasureDef t)
        {
            var w = WorldManager.I; var at = new Vector2(t.x, w.col.GroundY(t.x)); var r = LevelBuilder.Prop(Dug(t.id) ? "dighole" : "digx", at, 6); if (Dug(t.id)) return; var it = new Interactable { pos = at, radius = 30, label = "Dig", priority = 3, go = r.gameObject };
            it.use = () => { it.used = true; S.flags.Add("dug_" + t.id); r.sprite = Art.Get("dighole"); for (int i = 0; i < 26; i++) Particles.I.Dot(at + new Vector2(Rng.Range(-12, 12), 4), new Vector2(Rng.Range(-120, 120), Rng.Range(90, 260)), Rng.Range(.5f, 1.1f), Rng.Range(2, 4.5f), new Color(.45f, .3f, .2f)); CameraManager.I.AddShake(.3f); AudioManager.I.Play("dig"); w.player.Act("interact", .5f); w.Loot(t.loot, at + new Vector2(0, 18)); GameEvents.RaiseToast(t.name, "Exactly where a frightened man would put it."); ProgressionManager.AddXp(140); GameEvents.RaiseProgress("event", "dug"); if (Rng.Chance(.45f)) for (int i = 0; i < 2; i++) { float x = Mathf.Clamp(at.x + (i == 0 ? -330 : 330), w.level.left + 30, w.level.right - 30); var e = w.SpawnEnemy(i == 0 ? "outlaw" : "cutthroat", new Vector2(x, w.col.GroundY(x)), "claimjump", true); if (i == 0) e.Say("Much obliged for the digging!", 3); } }; w.AddInteract(it);
        }
    }
}
