using UnityEngine;
namespace DeadMansDraw
{
    public enum GameMode { Title, Playing, Dead, Ending }
    /// <summary>Owns the session and runs every system in a fixed order. One Update in the whole game, so behaviour is easy to follow and to test.</summary>
    public class GameManager : MonoBehaviour
    {
        public static GameManager I; public GameState state; public GameMode mode = GameMode.Title; public bool GodMode, titleSeen; public HorseManager horses; public DuelManager duel; public BossDirector bosses; public TargetRange range; public HorseRace race; public WaveDirector waves; public DeadEye sight = new DeadEye(); public KillChain chain = new KillChain(); public FrontierManager frontier = new FrontierManager(); public WorldManager world; public int slot = 1; string checkpoint; float fade = 1; System.Action pending; float pendT, slowT, slow = 1, deadT; string deathWhy = ""; public string tip; public float tipT; int tipN; float musicHold; public bool externalDrive; float saveT;
        public float Fade { get { return fade; } } public bool Transitioning { get { return pending != null; } }
        public bool Paused { get { return mode == GameMode.Playing && UIManager.I.AnyOpen; } }
        public bool Busy { get { return pending != null || mode != GameMode.Playing || duel.Active || bosses.Blocking || DialogueManager.I.Active || UIManager.I.AnyOpen; } }
        public bool PlayerHasControl { get { return !Busy && !race.Hold; } }
        public bool CanSave { get { return mode == GameMode.Playing && state != null && !world.InCombat && world.arena == null && !duel.Active && !bosses.Blocking && !waves.Active && !race.Active && !range.Active && !world.player.dead; } }
        public bool CanFastTravel { get { return CanSave && !world.level.interior && world.level.darkness < .5f; } }

        public void Init()
        {
            I = this; Application.runInBackground = false; SettingsManager.Load(); SettingsManager.ApplyVideo(); Database.Load(); Art.Load(); T Make<T>(string n) where T : Component { var g = new GameObject(n); g.transform.SetParent(transform, false); return g.AddComponent<T>(); }
            Make<CameraManager>("Camera").Init(); Make<LightManager>("Lights").Init(); Make<Particles>("Particles").Init(); Make<AudioManager>("Audio").Init(); Make<UIManager>("UI").Init(); DialogueManager.I = new DialogueManager(); duel = new DuelManager(); bosses = new BossDirector(); horses = new HorseManager(); range = new TargetRange(); race = new HorseRace(); waves = new WaveDirector(); world = Make<WorldManager>("World"); world.Init(); MissionManager.Hook(); Challenges.Hook(); frontier.Hook(); GameEvents.LevelLoaded += OnLevel; ToTitleNow();
        }
        void Update() { if (!externalDrive) Step(Mathf.Min(Time.deltaTime, .034f)); }
        // ------------------------------------------------------------ session
        static GameState Fresh() { var s = new GameState(); s.weapons.Add(new WeaponInstance { id = "frontier", loaded = 6 }); void A(string i, int n) { s.items.Add(new ItemStack { id = i, count = n }); } A("ammo_rev", 24); A("bandage", 2); A("knife", 3); return s; }
        public void NewGame(int s) { slot = s; Transition(() => { state = Fresh(); Enter(true); }); }
        public void LoadSlot(int s) { var g = SaveManager.Load(s); if (g == null) { AudioManager.I.Play("ui_error"); return; } Transition(() => { slot = s == 0 ? Mathf.Max(1, slot) : s; state = g; Enter(false); }); }
        void Enter(bool fresh)
        {
            UIManager.I.CloseAll(); UIManager.I.ClearNotices(); DialogueManager.I.Abort(); duel.Abort(); bosses.Reset(); waves.Abort(); range.Stop(); race.Stop(); Calm(); BountyManager.Refresh(); ReputationManager.Reset(); CameraManager.I.EndCinematic(); CameraManager.I.letterbox = 0; LightManager.I.overrideDark = -1; mode = GameMode.Playing; deadT = 0; world.ResetCleared(state); var p = state; horses.arriveMounted = false; world.Load(p.level, "start", fresh ? (Vector2?)null : new Vector2(p.x, p.y)); world.player.Respawn(); world.player.hp = Mathf.Max(1, state.hp); SaveCheckpoint(); if (fresh) { titleSeen = true; ScriptRunner.Run("start grave\ndialogue intro"); }
        }
        public void SaveCheckpoint() { checkpoint = JsonUtility.ToJson(state); }
        public void Retry() { int deaths = state.deaths; float play = state.playSeconds; Transition(() => { state = JsonUtility.FromJson<GameState>(checkpoint); state.deaths = deaths; state.playSeconds = play; state.hp = Mathf.Max(state.hp, state.MaxHp * .8f); foreach (var w in state.weapons) w.loaded = WeaponStats.Of(w, state).capacity; if (state.Count("bandage") < 2) { state.items.RemoveAll(i => i.id == "bandage"); state.items.Add(new ItemStack { id = "bandage", count = 2 }); } Enter(false); }); }
        public bool SaveTo(int s) { slot = s; bool ok = SaveManager.Save(s, state); GameEvents.RaiseToast(ok ? "Saved" : "Save failed", ok ? "" : "The disk would not take it."); return ok; }
        public void AutoSave() { if (!CanSave && !(mode == GameMode.Playing && state != null && !world.InCombat && world.arena == null && !world.player.dead)) return; if (world.player != null) { state.x = world.player.body.pos.x; state.y = world.player.body.pos.y; } SaveCheckpoint(); SaveManager.Save(0, state); }
        public void ToTitle() { Transition(ToTitleNow); }
        void ToTitleNow() { mode = GameMode.Title; UIManager.I.CloseAll(); UIManager.I.ClearNotices(); DialogueManager.I.Abort(); duel.Abort(); bosses.Reset(); waves.Abort(); range.Stop(); race.Stop(); Calm(); duel.Forget(); state = Fresh(); state.clock = 18.35f; state.flags.Add("title"); CameraManager.I.EndCinematic(); CameraManager.I.letterbox = 0; world.ResetCleared(state); world.Load("dusty_creek", "title"); world.player.puppet.Show(false); UIManager.I.Open(new TitleScreen()); AudioManager.I.Music("mus_menu"); AudioManager.I.SetAmbience("amb_wind", .6f); }
        public void Transition(System.Action a) { if (pending != null) return; pending = a; pendT = 0; }
        public void Travel(string level, string spawn, bool door) { if (pending != null || mode != GameMode.Playing) return; bool ride = world.player.mounted; if (door) AudioManager.I.Play("door"); world.player.Freeze(); Transition(() => { if (world.player.mounted) { world.player.mounted = false; world.player.puppet.offset = Vector2.zero; world.player.puppet.spin = 0; } horses.arriveMounted = ride && !Database.Levels[level].interior; waves.Stop(); range.Stop(); race.Stop(); Calm(); world.Load(level, spawn); bosses.Reset(); AutoSave(); }); }
        /// <summary>One-time hints for the things nobody in the story explains.</summary>
        void Teach()
        {
            if (tipT > 0 || !PlayerHasControl) return; bool Once(string id) { if (state.Has("tip_" + id)) return false; state.flags.Add("tip_" + id); return true; }
            if (world.InCombat) { if (sight.Ready && !state.Has("e:sight") && Once("sight")) Tip(GameInput.Label(Act.Sight) + " opens Dead Man's Sight. The world slows, and you do not miss. || Tap Eye when it glows. The world slows, and you do not miss.", 6); return; }
            var m = state.Mission("dead_man"); if (m == null || !m.done || world.level.interior) return; if (Once("free")) Tip("You are free to roam. Ride the roads, clear camps on the map, dig for treasure, or press on with the story.", 8); else if (state.money >= 200 && state.holdings.Count == 0 && Once("holdings")) Tip("You could buy into a business. " + GameInput.Label(Act.Inventory) + ", then Holdings. It pays every morning. || You could buy into a business. Tap Bag, then Holdings. It pays every morning.", 7);
        }
        /// <summary>Everything that belongs to one fight and must not follow the player out of it.</summary>
        void Calm() { sight.Reset(); chain.Reset(); if (world.player != null && world.player.post != null) world.player.post.Leave(); }
        public static int TravelHours(MapScreen.Node a, MapScreen.Node b) { return Mathf.Max(1, Mathf.RoundToInt(Vector2.Distance(new Vector2(a.x, a.y), new Vector2(b.x, b.y)) / (Challenges.Gold("find") ? 90 : 45))); }
        public void FastTravel(MapScreen.Node n) { int h = TravelHours(MapScreen.At(world.level.id), n); UIManager.I.CloseAll(); AudioManager.I.Play("hoof"); Transition(() => { if (world.player.mounted) { world.player.mounted = false; world.player.puppet.offset = Vector2.zero; } Advance(state.horse.owned ? h : h * 2); horses.arriveMounted = state.horse.owned; world.Load(n.level, n.spawn); bosses.Reset(); AutoSave(); }); }
        void Advance(float h) { state.clock += h; while (state.clock >= 24) { state.clock -= 24; state.day++; Dawn(); } }
        void Dawn() { Holdings.Morning(); BountyManager.Refresh(); }
        public void Sleep(float h) { Transition(() => { Advance(h); world.player.hp = state.hp = world.player.maxHp; state.weatherLeft = 0; world.Load(state.level, null, world.player.body.pos); GameEvents.RaiseToast("Day " + state.day, state.Night ? "Night, and a clear head." : "You wake rested."); GameEvents.RaiseProgress("event", "sleep"); AutoSave(); }); }
        void OnLevel()
        {
            if (mode == GameMode.Title) return; world.player.puppet.Show(true); BountyManager.OnLevelLoaded(); frontier.OnLevel(); var l = world.level; if (shownRegion != l.displayName) { shownRegion = l.displayName; UIManager.I.Place(l.displayName, l.interior ? "" : l.region == l.displayName ? (state.Night ? "Night" : "Day") + " " + state.day : l.region); } musicHold = 0;
        }
        string shownRegion = "";
        public void Discover(string id, string name) { if (state.discovered.Contains("d:" + id)) return; state.discovered.Add("d:" + id); ProgressionManager.AddXp(25); GameEvents.RaiseToast("Discovered", name); AudioManager.I.Play("secret", .7f); GameEvents.RaiseProgress("reach", id); GameEvents.RaiseProgress("event", "discover"); if (!state.Has("e:disc_" + id)) { state.flags.Add("e:disc_" + id); GameEvents.RaiseProgress("event", "disc_" + id); } }
        public void BeginBoss(string id) { if (state.Has("beat_" + id) || bosses.Blocking || bosses.active != null) return; state.hp = world.player.hp; SaveCheckpoint(); bosses.Begin(id); }
        public void OnPlayerDeath(Hit h) { Calm(); if (waves.Endless) { SlowMo(.35f, 1.4f); CameraManager.I.Desaturate(.25f); Transition(() => { waves.Stop(); CameraManager.I.EndCinematic(); state.hp = state.MaxHp; world.Load(world.level.id, "west"); world.player.Respawn(); AutoSave(); }); return; } frontier.Clear(); mode = GameMode.Dead; deadT = 0; SlowMo(.35f, 1.2f); CameraManager.I.Desaturate(.25f); AudioManager.I.Music("mus_death", false); waves.Stop(); range.Stop(); race.Stop(); deathWhy = h.kind == "fall" ? "The ground came up quicker than expected." : h.kind == "explosion" ? "There was not much left to bury." : h.source is EnemyActor e ? "Killed by " + e.displayName + "." : h.source is Animal ? "The wolves do not bury anyone." : "The frontier keeps what it takes."; }
        public void BeginEnding() { Transition(() => { mode = GameMode.Ending; CameraManager.I.EndCinematic(); AudioManager.I.Music("mus_story"); UIManager.I.CloseAll(); UIManager.I.Open(new EndingScreen()); }); }
        public void AfterEnding() { Transition(() => { mode = GameMode.Playing; UIManager.I.CloseAll(); world.Load("dusty_creek", "trailhead"); world.player.Respawn(); AutoSave(); }); }
        public void SlowMo(float s, float t) { slow = s; slowT = t; }
        public void Tip(string s, float t = 6) { tip = s; tipT = t; }

        // ------------------------------------------------------------ frame
        public void Step(float real)
        {
            GameInput.Poll(real); float dt = real; if (slowT > 0) { slowT -= real; dt *= slow; }
            if (pending != null) { pendT += real; fade = Mathf.Min(1, fade + real * 4.5f); if (fade >= 1) { var a = pending; pending = null; a(); } } else fade = Mathf.Max(0, fade - real * 2.6f);
            var p = world.player; float pdt = dt; float simDt = dt; bool sim = pending == null || fade < 1;
            if (mode == GameMode.Title) { simDt = real; Clockless(simDt); }
            else if (mode == GameMode.Ending) simDt = 0;
            else if (UIManager.I.AnyOpen && mode == GameMode.Playing) simDt = 0;
            else if (sim)
            {
                state.playSeconds += real; tipT -= real; if (duel.Active) { duel.Tick(dt); Idle(dt, false); } else if (bosses.Blocking) { bosses.Tick(dt); world.shots.Tick(dt, world); Idle(dt, false); } else if (DialogueManager.I.Active) { DialogueManager.I.Tick(real); Idle(dt, true); }
                else { sight.Tick(real); pdt = dt * sight.World * sight.Player; dt *= sight.World; simDt = dt; Clock(dt); chain.Tick(pdt); world.Tick(dt, pdt); bosses.Tick(dt); frontier.Tick(dt); Teach(); ReputationManager.Tick(dt); BountyManager.Tick(); MissionManager.Tick(dt); waves.Tick(dt); range.Tick(dt); race.Tick(dt); horses.Tick(dt); if (mode == GameMode.Playing && !Busy) Keys(); if (mode == GameMode.Playing && !DialogueManager.I.Active) ScriptRunner.Flush(); }
                if (mode == GameMode.Dead) { deadT += real; if (deadT > 2.2f && !UIManager.I.AnyOpen) UIManager.I.Open(new GameOverScreen(deathWhy)); }
            }
            p = world.player; var look = Vector2.zero; if (p.combat.Aiming && PlayerHasControl) look = new Vector2(p.facing * 40, 0); CameraManager.I.frame = p.mounted ? CameraManager.Wide : world.arena != null ? 1.3f : world.InCombat && world.threat > 1 ? 1.4f : CameraManager.Base; if (!Paused) CameraManager.I.Tick(real, p.body.pos, p.facing, p.body.vel.x, look, p.body.grounded);
            LightManager.I.Tick(simDt, state, world.level, world.weather.rain * .45f + world.weather.sand * .3f + world.weather.fog * .35f); world.backdrop.Tick(simDt, state, CameraManager.I.center, world.weather.cloud); Particles.I.Tick(simDt); MusicLogic(real); AudioManager.I.Duck(DialogueManager.I.Active || Paused ? .6f : 1); AudioManager.I.Tick(real); Cursor.visible = false; UIManager.I.Draw(real);
        }
        void Clockless(float dt) { world.Ambient(dt); world.weather.Tick(dt, state, world.level); foreach (var a in world.actors) if (a is NPCController) a.Tick(dt); }
        void Idle(float dt, bool actors) { world.Ambient(dt); world.weather.Tick(dt, state, world.level); if (!actors) { foreach (var a in world.actors) if (a is NPCController && a != duel.Opponent) a.Tick(dt); else if (a is EnemyActor && a.dead) a.Tick(dt); return; } world.combatT = 0; foreach (var a in world.actors.ToArray()) if (a is NPCController || a is Horse || a == world.player || a.dead) a.Tick(dt); }
        void Clock(float dt) { if (world.level.id == "crypt") return; state.clock += dt / 52f; if (state.clock >= 24) { state.clock -= 24; state.day++; Dawn(); } }
        void Keys()
        {
            if (GameInput.Down(Act.Pause)) { GameInput.Consume(Act.Pause); UIManager.I.Open(new PauseScreen()); return; } if (race.Active || range.Active) return; if (GameInput.Down(Act.Sight)) sight.Toggle(); if (world.player.post != null) return; if (GameInput.Down(Act.Inventory)) { GameInput.Consume(Act.Inventory); UIManager.I.Open(new BookScreen(0)); return; } if (GameInput.Down(Act.Journal)) { UIManager.I.Open(new BookScreen(3)); return; } if (GameInput.Down(Act.Map)) { GameInput.Consume(Act.Map); UIManager.I.Open(new MapScreen()); return; } if (GameInput.Down(Act.Horse) && !world.player.mounted) horses.Whistle();
            if (GameInput.Down(Act.Interact) && !world.player.mounted && !world.player.climbing && !world.player.rolling && world.player.body.grounded) { var n = world.Nearest(); if (n != null && (!world.InCombat || n.priority >= 3) && n.Label != "") { GameInput.Consume(Act.Interact); n.use(); } }
        }
        void MusicLogic(float dt)
        {
            if (mode != GameMode.Playing || duel.Active || bosses.Blocking || bosses.active != null) return; var l = world.level; if (AudioManager.I.MusicName == "mus_victory" && !AudioManager.I.StingerDone) return; musicHold = world.InCombat && world.threat > 0 ? 6 : musicHold - dt; AudioManager.I.Music(musicHold > 0 ? "mus_combat" : string.IsNullOrEmpty(l.music) ? null : l.music);
        }
    }
    /// <summary>Starts the game from any scene, so there is nothing to wire up in the editor.</summary>
    public static class Bootstrap { [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)] public static void Boot() { if (GameManager.I != null) return; var g = new GameObject("Dead Man's Draw"); Object.DontDestroyOnLoad(g); g.AddComponent<GameManager>().Init(); } }
}
