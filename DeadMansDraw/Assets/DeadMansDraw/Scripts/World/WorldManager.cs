using System.Collections.Generic;
using UnityEngine;
namespace DeadMansDraw
{
    public class Sway { public Transform t; public float amp, speed = 1, phase, spin; public bool wind; }
    public class PropAnim { public SpriteRenderer r; public Sprite[] clip; public float fps, t; }
    public class ConditionalActor { public Placement p; public string key; public Actor actor; public bool active; }
    class NightGlow { public SpriteRenderer r; public float a; public bool night; public Color c; }

    /// <summary>Owns the loaded level: actors, projectiles, pickups, interactables, triggers, respawns and environmental motion.</summary>
    public class WorldManager : MonoBehaviour
    {
        public static WorldManager I; public LevelData level; public CollisionWorld col = new CollisionWorld(); public readonly List<Actor> actors = new List<Actor>(); public readonly ProjectileManager shots = new ProjectileManager(); public readonly List<Interactable> interact = new List<Interactable>(); public readonly List<Pickup> pickups = new List<Pickup>(); public readonly Dictionary<string, Vector2> spawns = new Dictionary<string, Vector2>();
        public readonly List<TriggerZone> exits = new List<TriggerZone>(), triggers = new List<TriggerZone>(); public readonly List<Sway> sway = new List<Sway>(); public readonly List<PropAnim> anims = new List<PropAnim>(); public readonly List<Vector2> smokes = new List<Vector2>(); public readonly List<ConditionalActor> conditional = new List<ConditionalActor>(); public readonly List<SpriteRenderer> nightGlows = new List<SpriteRenderer>(); readonly List<NightGlow> glows = new List<NightGlow>();
        public WeatherSystem weather; public Backdrop backdrop; public PlayerController player; public Horse horse; Transform root; float condT, smokeT; public Rect? arena; public float combatT; readonly Dictionary<string, int> cleared = new Dictionary<string, int>(); public float threat;
        public GameState State { get { return GameManager.I.state; } }
        public void Init() { I = this; backdrop = gameObject.AddComponent<Backdrop>(); weather = new WeatherSystem(); shade = new QuadBatch("Shade", Art.WorldMat, CameraManager.LWorld, 252, transform); Particles.I.ExtraDraw = (w, g, s) => { if (level == null) return; Shade(s); Telegraphs(w, g, s); shots.Draw(w, g, s); weather.Draw(w, g, s); }; GameEvents.FlagSet += f => condT = 0; GameEvents.Noise += OnNoise; }
        public void ResetCleared(GameState gs) { cleared.Clear(); foreach (var t in gs.taken) if (t.StartsWith("k:")) { int at = t.LastIndexOf('@'); if (int.TryParse(t.Substring(at + 1), out int d)) cleared[t.Substring(2, at - 2)] = d; } }
        public bool Cleared(string key) { return cleared.TryGetValue(key, out int d) && (d < 0 || State.day - d < 2); }
        public void MarkCleared(string key, bool forever) { if (string.IsNullOrEmpty(key)) return; State.taken.RemoveAll(t => t.StartsWith("k:" + key + "@")); int d = forever ? -1 : State.day; cleared[key] = d; State.taken.Add("k:" + key + "@" + d); }

        public void Load(string id, string spawn, Vector2? exact = null)
        {
            if (!Database.Levels.TryGetValue(id, out var lv)) { Debug.LogError("No level " + id); return; }
            foreach (var k in pickups) if (k.owed == State) InventoryManager.Collect(k.item, k.amount);
            foreach (var a in actors) if (a != null && a != player) Destroy(a.gameObject); actors.Clear(); shots.Clear(); interact.Clear(); pickups.Clear(); spawns.Clear(); exits.Clear(); triggers.Clear(); sway.Clear(); anims.Clear(); smokes.Clear(); conditional.Clear(); nightGlows.Clear(); glows.Clear(); track.Clear(); pass.Clear(); Moving = false; if (player != null) player.post = null; LightManager.I.Clear(); Particles.I.Clear(); arena = null; horse = null; threat = 0; combatT = 0;
            if (root != null) Destroy(root.gameObject); root = new GameObject("Level " + id).transform; level = lv; State.level = id; LightManager.I.overrideDark = -1; backdrop.Build(lv); LevelBuilder.Build(this, lv, root, State);
            var at = exact ?? (spawns.TryGetValue(spawn ?? "", out var s) ? s : spawns.Count > 0 ? First() : new Vector2(lv.left + 80, 0)); if (player == null) player = PlayerController.Create(transform); actors.Add(player); player.Place(at, State.facing); player.Dress(); CameraManager.I.SetBounds(lv.left, lv.right, lv.interior ? -44 : -56, lv.interior ? 316 : 4000); CameraManager.I.Snap(at);
            UpdateConditional(true); GameManager.I.horses.OnLevelLoaded(this); AudioManager.I.SetAmbience(lv.ambience); if (!string.IsNullOrEmpty(lv.region) && !State.discovered.Contains("r:" + lv.region)) { State.discovered.Add("r:" + lv.region); } if (!State.discovered.Contains("l:" + lv.id)) State.discovered.Add("l:" + lv.id); GameEvents.RaiseProgress("reach", id); GameEvents.RaiseLevelLoaded(); condT = .1f;
        }
        Vector2 First() { foreach (var v in spawns.Values) return v; return Vector2.zero; }
        public Transform Root { get { return root; } }
        public void AddActor(Actor a) { actors.Add(a); }
        public void AddInteract(Interactable i) { interact.Add(i); }
        static Color LightCol(string s) { switch (s) { case "fire": return new Color(1, .56f, .26f, 1); case "cold": return new Color(.56f, .74f, 1, 1); case "green": return new Color(.5f, .95f, .8f, 1); case "red": return new Color(1, .3f, .2f, 1); default: return new Color(1, .76f, .44f, 1); } }
        public LightSource AddLight(Vector2 p, float r, string c, float flicker, bool night) { var l = new LightSource { pos = p, radius = r, color = LightCol(c), flicker = flicker, nightOnly = night, phase = Rng.Range(0, 50f) }; LightManager.I.lights.Add(l); return l; }
        public void AddGlow(Vector2 p, float s, Color c, bool night) { var g = new GameObject("Glow"); g.layer = CameraManager.LGlow; g.transform.SetParent(root, false); g.transform.position = p; g.transform.localScale = new Vector3(s, s, 1); var r = g.AddComponent<SpriteRenderer>(); r.sprite = Art.Get("glow_s"); r.sharedMaterial = Art.AddMat; r.color = c; glows.Add(new NightGlow { r = r, a = c.a, night = night, c = c }); }

        // ------------------------------------------------------------ actors that appear when their condition becomes true
        void UpdateConditional(bool initial)
        {
            foreach (var c in conditional)
            {
                bool want = ScriptRunner.Check(c.p.cond) && !(c.p.type != "npc" && Cleared(c.key)); if (want == c.active) continue;
                if (want) { if (!initial && c.p.type == "enemy" && CameraManager.I.Visible(c.p.x, 30) && !c.p.data.Contains("ambush")) { } c.active = true; c.actor = Spawn(c); }
                else { c.active = false; if (c.actor != null && !c.actor.dead && !(c.actor is EnemyActor e && e.Engaged)) { actors.Remove(c.actor); c.actor.Removed(); Destroy(c.actor.gameObject); } c.actor = null; }
            }
        }
        Actor Spawn(ConditionalActor c)
        {
            var p = c.p; Actor a = null; switch (p.type) { case "npc": a = NPCController.Create(root, p); break; case "enemy": a = EnemySpawner.Spawn(root, p.id, new Vector2(p.x, p.y), p.w, p.data, p.flip ? -1 : 1); break; case "animal": a = Animal.Create(root, p); break; }
            a.key = c.key; actors.Add(a); return a;
        }
        public EnemyActor SpawnEnemy(string id, Vector2 p, string tag = "", bool alert = true) { var e = EnemySpawner.Spawn(root, id, p, 60, tag, player.body.pos.x > p.x ? 1 : -1); actors.Add(e); if (alert) e.Alert(player.body.pos, true); return e; }
        public NPCController FindNpc(string id) { foreach (var a in actors) if (a is NPCController n && n.id == id) return n; return null; }
        public int CountEnemies(string tag = null) { int n = 0; foreach (var a in actors) if (a is EnemyActor e && !e.dead && !e.surrendered && (tag == null || e.HasTag(tag))) n++; return n; }
        /// <summary>Footsteps and hooves alert enemies and game; only gunfire and explosions frighten townsfolk.</summary>
        void OnNoise(Vector2 p, float r) { bool loud = r > 200; r *= weather.Hush; foreach (var a in actors) if (!a.dead && (loud || !(a is NPCController)) && Vector2.Distance(a.body.pos, p) < r) a.HearNoise(p); }

        // ------------------------------------------------------------ items
        public void DropItem(string item, int amount, Vector2 p, string key = null)
        {
            string s = item == "money" ? "moneybag" : Art.Has(item) ? item : "ic_" + (Database.Items.TryGetValue(item, out var d) ? d.icon : "doc"); var g = new GameObject("Pickup " + item); g.transform.SetParent(root, false); var r = g.AddComponent<SpriteRenderer>(); r.sprite = Art.Get(s); r.sortingOrder = 24; r.sharedMaterial = Art.SpriteMat; if (s.StartsWith("ic_")) g.transform.localScale = new Vector3(.8f, .8f, 1);
            pickups.Add(new Pickup { item = item, amount = amount, pos = p, vel = key == null ? new Vector2(Rng.Range(-40, 40), Rng.Range(90, 150)) : Vector2.zero, go = g, key = key });
        }
        public void Loot(string spec, Vector2 p) { foreach (var e in spec.Split(',')) { var q = e.Trim().Split(':'); if (q[0] == "") continue; int n = q.Length > 1 ? int.Parse(q[1]) : 1; if (q[0] == "flag") { ScriptRunner.Run("flag " + q[1]); continue; } bool keep = Database.Weapons.ContainsKey(q[0]) || Database.Items.TryGetValue(q[0], out var d) && d.kind == ItemKind.Quest; if (keep && InventoryManager.Collect(q[0], n)) continue; DropItem(q[0], n, p); pickups[pickups.Count - 1].owed = State; } }
        public void DamageBox(Box b, float dmg, Actor by)
        {
            b.hp -= dmg; if (b.hp > 0) return; col.boxes.Remove(b); if (b.go != null) Destroy(b.go); var c = b.r.center; for (int i = 0; i < 14; i++) Particles.I.Dot(c + new Vector2(Rng.Range(-10, 10), Rng.Range(-10, 10)), new Vector2(Rng.Range(-110, 110), Rng.Range(40, 210)), Rng.Range(.5f, 1.2f), Rng.Range(2, 4.5f), Rng.Chance(.5f) ? new Color(.5f, .33f, .22f) : new Color(.33f, .2f, .15f)); AudioManager.I.PlayAt("hit_wood", c); if (b.tag == "tntcrate") Explode(c, 110, 90, by); else if (Rng.Chance(.3f)) DropItem("ammo_rev", Rng.Range(3, 7), c);
        }
        public void Explode(Vector2 p, float r, float damage, Actor by)
        {
            Particles.I.Explosion(p); CameraManager.I.AddShake(.75f); AudioManager.I.PlayAt("explosion", p); GameEvents.RaiseNoise(p, 700);
            bool spare = Trouble; foreach (var a in actors.ToArray()) { if (a.dead || spare && a is NPCController) continue; var c = a.Hitbox.center; float d = Vector2.Distance(c, p); if (d > r) continue; float k = 1 - d / r * .7f; if (a == by) k *= .6f; a.TakeHit(new Hit { damage = damage * k, dir = (c - p).normalized + Vector2.up * .6f, point = c, source = by, explosive = true, kind = "explosion", knock = 220 * k }); }
            foreach (var b in col.boxes.ToArray()) if (b.hp > 0 && Vector2.Distance(b.r.center, p) < r) DamageBox(b, damage * 2, by); GameEvents.RaiseProgress("event", "explosion");
        }
        // ------------------------------------------------------------ tick
        public Interactable Nearest()
        {
            if (player == null || player.dead) return null; Interactable best = null; float bs = float.MaxValue; var p = player.body.pos; foreach (var i in interact) { if (i.used || Mathf.Abs(i.pos.x - p.x) > i.radius || Mathf.Abs(i.pos.y - p.y) > i.height) continue; if (i.enabled != null && !i.enabled()) continue; if (!string.IsNullOrEmpty(i.cond) && !ScriptRunner.Check(i.cond)) continue; float s = Mathf.Abs(i.pos.x - p.x) - i.priority * 2.5f; if (s < bs) { bs = s; best = i; } } return best;
        }
        /// <summary>True when somebody standing at x would be in the way of a door.</summary>
        public bool DoorAt(float x) { foreach (var i in interact) if (i.priority == 1 && Mathf.Abs(i.pos.x - x) < 34) return true; return false; }
        public bool InCombat { get { return combatT > 0; } }
        /// <summary>A fight is on, has only just ended, or is about to start: a stray bullet now is nobody's crime, so bystanders are left out of it.</summary>
        public bool Trouble { get { if (InCombat || Time.time < calmAt) return true; foreach (var a in actors) if (a is EnemyActor e && !e.dead && !e.surrendered && e.team == Team.Outlaw && CameraManager.I.Visible(e.body.pos.x, 80)) { calmAt = Time.time + 4; return true; } return false; } }
        float calmAt;
        /// <summary>Everything but the player runs at dt; he runs at mine, which is quicker while the Sight is open.</summary>
        public void Tick(float dt, float mine)
        {
            condT -= dt; if (condT <= 0) { condT = .5f; UpdateConditional(false); }
            if (combatT > 0) calmAt = Time.time + 4; combatT = Mathf.Max(0, combatT - dt); threat = 0; for (int i = 0; i < actors.Count; i++) { var a = actors[i]; bool near = Mathf.Abs(a.body.pos.x - player.body.pos.x) < 900; if (near || a == player) a.Tick(a == player ? mine : dt); if (a is EnemyActor e && !e.dead && e.Engaged && near) { combatT = 3; threat++; } }
            for (int i = actors.Count - 1; i >= 0; i--) if (actors[i].expired) { var a = actors[i]; actors.RemoveAt(i); Destroy(a.gameObject); } shots.Tick(dt, this, dt > 0 ? mine / dt : 1); weather.Tick(dt, State, level); if (Moving) Roll(dt);
            for (int i = pickups.Count - 1; i >= 0; i--)
            {
                var p = pickups[i]; p.age += dt; p.vel.y -= 520 * dt; p.pos += p.vel * dt; float g = col.FloorBelow(p.pos.x, p.pos.y + 6) + 2; if (p.pos.y < g) { p.pos.y = g; p.vel = p.vel.y < -60 ? new Vector2(p.vel.x * .5f, -p.vel.y * .35f) : Vector2.zero; } p.pos.x = Mathf.Clamp(p.pos.x, level.left + 12, level.right - 12); p.go.transform.position = new Vector3(Mathf.Round(p.pos.x), Mathf.Round(p.pos.y + Mathf.Sin(p.age * 3) * 1.4f), 0);
                if (p.age > .35f && !player.dead && Mathf.Abs(p.pos.x - player.body.pos.x) < 20 && Mathf.Abs(p.pos.y - player.body.pos.y - 14) < 36 && InventoryManager.Collect(p.item, p.amount)) { if (p.key != null) State.taken.Add(p.key); Destroy(p.go); pickups.RemoveAt(i); }
            }
            var pp = player.body.pos; foreach (var t in triggers) { bool inside = t.r.Contains(pp); if (inside && !t.inside && (!t.once || !State.taken.Contains(t.key)) && ScriptRunner.Check(t.cond)) { if (t.once) State.taken.Add(t.key); t.inside = true; ScriptRunner.Run(t.commands); break; } if (!inside) t.inside = false; }
            if (!GameManager.I.Busy) foreach (var e in exits) if (e.r.Contains(pp) && ScriptRunner.Check(e.cond)) { var q = e.commands.Split('|'); if (arena == null) GameManager.I.Travel(q[0], q[1], false); break; }
            Ambient(dt);
        }
        /// <summary>Environment that keeps moving even while a conversation or duel is on screen.</summary>
        public void Ambient(float dt)
        {
            float wind = weather.wind / 40, t = Time.time; foreach (var s in sway) { if (s.t == null) continue; if (s.spin != 0) s.t.Rotate(0, 0, -s.spin * (.4f + wind * .7f) * dt); else if (CameraManager.I.Visible(s.t.position.x, 60)) s.t.localRotation = Quaternion.Euler(0, 0, (Mathf.Sin(t * s.speed + s.phase) * s.amp - (s.wind ? s.amp * .7f : 0)) * (s.wind ? Mathf.Min(2.4f, .5f + wind) : 1)); } foreach (var a in anims) { a.t += dt; a.r.sprite = a.clip[(int)(a.t * a.fps) % a.clip.Length]; }
            float night = 1 - LightManager.I.DayFactor; foreach (var g in nightGlows) g.color = new Color(1, 1, 1, Mathf.Max(0, night - .15f) * .9f); foreach (var g in glows) { float k = g.night ? night : 1; g.r.color = new Color(g.c.r, g.c.g, g.c.b, g.a * k * (.85f + .15f * Mathf.PerlinNoise(t * 6, g.a * 9))); }
            smokeT -= dt; if (smokeT <= 0) { smokeT = .34f; foreach (var s in smokes) if (CameraManager.I.Visible(s.x, 60)) Particles.I.Puff(s, new Vector2(weather.wind * .25f, 22), 2.2f, .5f, new Color(.62f, .58f, .6f, .36f), .5f); }
        }
        // ------------------------------------------------------------ the train: the cars stand still and the country goes past
        public bool Moving; public readonly List<Transform> track = new List<Transform>(); struct Pass { public Transform t; public float x, k, wrap; } readonly List<Pass> pass = new List<Pass>(); public float run; public const float TrainSpeed = 430;
        public void AddPass(Transform t, float x, float k, float wrap) { pass.Add(new Pass { t = t, x = x, k = k, wrap = wrap }); }
        void Roll(float dt)
        {
            run += TrainSpeed * dt; float off = Mathf.Repeat(run, 256); foreach (var t in track) t.position = new Vector3(-off, 0, 0); float c = CameraManager.I.center.x; foreach (var q in pass) { float x = Mathf.Repeat(q.x - run * q.k - c + q.wrap / 2, q.wrap) + c - q.wrap / 2; q.t.position = new Vector3(Mathf.Round(x), q.t.position.y, 0); }
            foreach (var a in actors) if (!a.expired && a.body.pos.y < 6 && a.body.grounded && a.body.ledge == null) { if (a == player) { if (player.dead) continue; player.TakeHit(new Hit { damage = 14, dir = Vector2.up, point = a.body.pos, kind = "fall" }); player.body.pos = player.lastSafe; player.body.vel = Vector2.zero; } else if (!a.dead) { a.hp = 0; a.Die(new Hit { dir = Vector2.left, source = player, kind = "fall" }); } else { a.body.pos.x -= TrainSpeed * dt; if (a.body.pos.x < c - 700) a.expired = true; } }
        }
        QuadBatch shade;
        /// <summary>Soft dark under everybody's boots, and the rails under the train.</summary>
        void Shade(Sprite white)
        {
            shade.Begin(); if (Moving) { float l = CameraManager.I.center.x - CameraManager.I.ViewW / 2 - 20, n = CameraManager.I.ViewW + 40, o = Mathf.Repeat(run + l, 18); for (float x = l - o; x < l + n; x += 18) shade.Line(new Vector2(x, -1), new Vector2(x + 9, -1), 4, white, new Color(.2f, .12f, .12f)); shade.Line(new Vector2(l, 3), new Vector2(l + n, 3), 2.4f, white, new Color(.34f, .33f, .4f)); shade.Line(new Vector2(l, 4), new Vector2(l + n, 4), .8f, white, new Color(.85f, .8f, .78f)); } var soft = Art.Get("glow"); foreach (var a in actors) { if (a.expired || a is TargetActor || !CameraManager.I.Visible(a.body.pos.x, 40)) continue; float g = a.body.grounded ? a.body.pos.y : col.GroundY(a.body.pos.x), up = Mathf.Clamp01(1 - (a.body.pos.y - g) / 90); if (up <= 0) continue; float w = a is Horse ? .8f : a.dead ? .52f : .36f; shade.Sprite(soft, new Vector2(a.body.pos.x, g - 1.5f), 0, w * (.6f + up * .4f), .07f, new Color(.03f, .01f, .05f, .62f * up)); } shade.End();
        }
        void Telegraphs(QuadBatch w, QuadBatch g, Sprite white) { foreach (var a in actors) a.DrawFx(w, g, white); }
    }
}
