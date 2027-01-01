using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Stages boss fights: introduction framing, arena lock, music, defeat sequences and the choices that follow.</summary>
    public class BossDirector
    {
        public BossActor active; float t; int step; bool intro, outro; BossActor fallen; float deathHold; string[] lines; int line; public bool Intro { get { return intro; } } public bool Outro { get { return outro; } }
        static string[] Lines(string id)
        {
            switch (id)
            {
                case "iron_deputy": return new[] { "Pike: You rode past a sign at the edge of town. Know what it says?", "Pike: Says PIKE. Everything after that is just scenery.", "Rook: Took the paint off it on my way in." };
                case "black_jack": return new[] { "Mercer: Nathaniel Rook. I put five dollars on your funeral. Best odds I ever lost.", "Rook: You could still collect.", "Mercer: Ha! Boys, set another chair. The dead man's buying in." };
                case "widow": return new[] { "The Widow: I've followed your boots for nine days. You favour the left heel. He did, too.", "Rook: Ma'am. I've no quarrel with you.", "The Widow: No. But I have a name carved in this rifle, and it's yours." };
                default: return new[] { "Moss: There he is. Plot nineteen. I dug you deep, Mister Rook.", "Rook: Not deep enough.", "Moss: The ledger doesn't balance with you breathing. Let us correct the entry." };
            }
        }
        public void Begin(string id)
        {
            var w = WorldManager.I; foreach (var a in w.actors) if (a is BossActor b && b.data.id == id && !b.dead) active = b; if (active == null) { var p = w.player.body.pos + new Vector2(230, 0); p.y = w.col.GroundY(p.x); active = (BossActor)w.SpawnEnemy(id, p, "story", false); }
            intro = true; t = 0; step = 0; line = -1; if (id != "undertaker") finalReached = false; lines = finalReached ? new[] { "Moss: You keep getting up, Mister Rook. Very well. One bell." } : Lines(id); w.player.Freeze(); w.player.combat.Holster(true); active.facing = w.player.body.pos.x > active.body.pos.x ? 1 : -1; CameraManager.I.Cinematic(active.body.pos + new Vector2(0, 44), 1.7f, 2.4f); AudioManager.I.Music("mus_duel"); AudioManager.I.Play("bell"); w.shots.Clear();
        }
        public bool Blocking { get { return intro || outro; } }
        public void Tick(float dt)
        {
            if (intro) TickIntro(dt); else if (outro) TickOutro(dt); else if (active != null && !active.dead && WorldManager.I.arena.HasValue) { var r = WorldManager.I.arena.Value; var b = WorldManager.I.player.body; b.pos.x = Mathf.Clamp(b.pos.x, r.xMin + 8, r.xMax - 8); foreach (var a in WorldManager.I.actors) if (a is EnemyActor) a.body.pos.x = Mathf.Clamp(a.body.pos.x, r.xMin + 8, r.xMax - 8); }
        }
        void TickIntro(float dt)
        {
            t += dt; var w = WorldManager.I; active.puppet.Play("stance", 5); active.puppet.armed = false; active.Sync(); active.puppet.Tick(dt); w.player.puppet.Tick(dt); bool skip = GameInput.Down(Act.Accept) || GameInput.Down(Act.Interact) || GameInput.Down(Act.Fire);
            if (line < 0) { if (t > 1.5f || skip) { line = 0; t = 0; Focus(); } return; } if (skip || t > 2f + lines[line].Length * .045f) { line++; t = 0; if (line >= lines.Length) { StartFight(); return; } Focus(); }
        }
        void Focus() { bool rook = lines[line].StartsWith("Rook:"); var a = rook ? (Actor)WorldManager.I.player : active; CameraManager.I.Cinematic(a.body.pos + new Vector2(0, 40), 1.9f, 4); DialogueManager.I.Caption(lines[line]); }
        public string TitleCard { get { return intro && line < 0 ? active.title : null; } } public float TitleT { get { return t; } }
        void StartFight()
        {
            intro = false; DialogueManager.I.Caption(null); CameraManager.I.EndCinematic(); var w = WorldManager.I; float cx = (active.body.pos.x + w.player.body.pos.x) / 2, half = 330; float l = Mathf.Max(w.level.left, cx - half), r = Mathf.Min(w.level.right, cx + half); w.arena = Rect.MinMaxRect(l, -500, r, 3000); CameraManager.I.SetBounds(l, r, w.level.interior ? -44 : -84, w.level.interior ? 316 : 4000); active.BeginFight(w.arena.Value); AudioManager.I.Music("mus_boss"); w.player.combat.DrawGun(); w.combatT = 5; if (finalReached && active is Undertaker u) u.SkipToDuel();
        }
        public void OnDefeated(BossActor b) { fallen = b; outro = true; t = 0; step = 0; AudioManager.I.Music(null); CameraManager.I.Cinematic(b.body.pos + new Vector2(0, 30), 1.8f, 3); GameManager.I.SlowMo(.25f, 1.1f); CameraManager.I.Desaturate(.35f); }
        void TickOutro(float dt)
        {
            t += dt; var w = WorldManager.I; if (step == 0 && t > 1.7f) { step = 1; AudioManager.I.Music("mus_victory", false); CameraManager.I.Cinematic(w.player.body.pos + new Vector2(0, 40), 1.9f, 3); w.player.facing = fallen.body.pos.x > w.player.body.pos.x ? 1 : -1; w.player.Sync(); w.player.combat.Holster(true); w.player.puppet.armed = false; w.player.puppet.Play("victory", 4, false, true); }
            if (step == 1 && t > 4.2f) { outro = false; step = 2; CameraManager.I.EndCinematic(); CameraManager.I.SetBounds(w.level.left, w.level.right, w.level.interior ? -44 : -84, w.level.interior ? 316 : 4000); string id = fallen.data.id; active = null; GameEvents.RaiseToast("VICTORY", fallen.title.Substring(0, 1) + fallen.title.Substring(1).ToLower() + " is beaten."); GameEvents.RaiseProgress("boss", id); ScriptRunner.Run("flag beat_" + id); if (Database.Dialogues.ContainsKey("after_" + id)) DialogueManager.I.Begin("after_" + id, null); GameManager.I.AutoSave(); }
            foreach (var a in w.actors) if (a == fallen) a.Tick(dt); else if (a == w.player) w.player.puppet.Tick(dt);
        }
        /// <summary>Once the last duel has been reached, losing it restarts at the duel and not at the top of the fight.</summary>
        bool finalReached;
        public void BeginFinalDuel(Undertaker u) { finalReached = true; u.facing = WorldManager.I.player.body.pos.x > u.body.pos.x ? 1 : -1; WorldManager.I.shots.Clear(); GameManager.I.duel.Begin("undertaker", u); }
        public void FinalDuelWon(Undertaker u) { finalReached = false; u.untargetable = false; u.invuln = 0; u.introDone = true; u.phase = 99; u.TakeHit(new Hit { damage = 99999, dir = new Vector2(-u.facing, .2f), point = u.Center, source = WorldManager.I.player }); }
        public void Reset() { active = null; intro = outro = false; }
    }
}
