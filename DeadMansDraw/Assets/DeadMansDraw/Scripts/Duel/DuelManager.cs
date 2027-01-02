using System.Collections.Generic;
using UnityEngine;
namespace DeadMansDraw
{
    public enum DuelPhase { None, Approach, Stance, Wait, Draw, Resolve, Foul, Round, End }
    public struct DuelResult { public bool won, disarmed; public int reactionMs, totalMs; public float accuracy; public int fouls; public char grade; public int ratingDelta; }

    /// <summary>
    /// The signature quick-draw. Rules the player can learn:
    ///  1. Nothing counts until the bell AND the word DRAW appear together. Feints (crows, tumbleweed, muffled bells) never show the word.
    ///  2. Drawing early is a foul: honour drops and your hand is unsteady for the next draw. A second foul forfeits.
    ///  3. After the draw the barrel rises through the opponent. Fire while the sight is on him: chest wins, gun hand disarms, hat only rattles.
    ///  4. The opponent's own clock is reaction + draw + aim; whoever lands first wins. A miss by either side costs that side time.
    /// The wait is random between 1.6 and 6 s, but never shorter than the tension build, so it can not be unfairly sudden.
    /// </summary>
    public class DuelManager
    {
        public DuelPhase phase; public DuelistData foe; public float t, waitFor, clock, steady = 1, sight, tension, resolveT; public int round, pWins, fWins, fouls; public DuelResult result; public bool playerDrawn, playerFired, foeFired, signal; public string caption = "", feint = ""; public float feintT; Actor foeActor; Puppet foePuppet; bool ownsActor; float foeShootAt, foeDrawAt, sightV; Vector2 pPos, fPos; float[] feintAt = new float[3]; int feintN; bool pHit, fHit; float pAcc; int reactMs, totalMs; int dir = 1; bool fromDialogue; float beat; public bool friendly; public float eyeOpen; string zone = ""; public string Zone { get { return zone; } } int saveWeapon; bool opponentMissed; public int lastReact { get { return reactMs; } } public Vector2 FoePos { get { return fPos; } }
        PlayerController P { get { return WorldManager.I.player; } } GameState S { get { return GameManager.I.state; } } public bool Active { get { return phase != DuelPhase.None; } } public Actor Opponent { get { return foeActor; } }
        static readonly string[] feintWords = { "A crow.", "Just the wind.", "A shutter bangs.", "Somebody coughs.", "A muffled bell..." };

        /// <summary>Losing teaches him something: each defeat by the same man makes that man 6% slower to read, up to four times.</summary>
        readonly Dictionary<string, int> lost = new Dictionary<string, int>(); public void Forget() { lost.Clear(); }
        float Learned { get { int n = 0; for (int i = 1; i <= 4; i++) if (S.Has("beaten_by_" + foe.id + i)) n++; if (lost.TryGetValue(foe.id, out int m)) n = Mathf.Max(n, Mathf.Min(4, m)); return 1 + n * .06f; } }
        public void Begin(string id, Actor existing = null)
        {
            if (!Database.Duelists.ContainsKey(id)) Database.Duelists[id] = Circuit.Foe(Mathf.Max(0, GameManager.I.state.duelsWon), id); foe = Database.Duelists[id]; var w = WorldManager.I; w.shots.Clear(); w.player.Freeze(); w.player.combat.CancelReload(); if (w.player.mounted && w.horse != null) w.horse.Dismount(); w.player.rolling = false; round = 1; pWins = fWins = fouls = 0; friendly = id == "ruth_friendly";
            if (existing == null) { foreach (var a in w.actors) if (a is NPCController n && !n.dead && n.who.sprite == foe.sprite && Mathf.Abs(n.body.pos.x - P.body.pos.x) < 500) existing = n; } foeActor = existing; ownsActor = existing == null; dir = existing != null ? (existing.body.pos.x >= P.body.pos.x ? 1 : -1) : P.facing;
            // find flat, open ground for both
            float mid = P.body.pos.x + dir * foe.distance * .5f, half = foe.distance / 2; mid = Mathf.Clamp(mid, w.level.left + half + 40, w.level.right - half - 40); if (w.arena.HasValue) mid = Mathf.Clamp(mid, w.arena.Value.xMin + half + 20, w.arena.Value.xMax - half - 20); float bestM = mid, bs = 1e9f; for (int i = -12; i <= 12; i++) { float m = mid + i * 20; if (m - half < w.level.left + 20 || m + half > w.level.right - 20) continue; float d = Mathf.Abs(w.col.GroundY(m - half) - w.col.GroundY(m + half)) * 6 + Mathf.Abs(i) * 4; if (d < bs) { bs = d; bestM = m; } } mid = bestM;
            pPos = new Vector2(mid - dir * half, w.col.GroundY(mid - dir * half)); fPos = new Vector2(mid + dir * half, w.col.GroundY(mid + dir * half));
            if (foeActor == null) { var g = new GameObject("Duelist"); g.transform.SetParent(w.Root, false); foePuppet = Puppet.Create(foe.sprite, g.transform, 60); g.transform.position = fPos; } else { foePuppet = foeActor.puppet; foeActor.body.pos = fPos; foeActor.facing = -dir; foeActor.Sync(); } foePuppet.facing = -dir; foePuppet.SetWeapon(new WeaponInstance { id = foe.weapon }); foePuppet.armed = false; foePuppet.reloadT = -1;
            P.Place(pPos, dir); P.combat.drawn = false; P.puppet.armed = false; saveWeapon = S.equipped; int best = -1; for (int i = 0; i < S.weapons.Count; i++) if (Database.Weapons[S.weapons[i].id].kind == WeaponKind.Revolver && (i == S.equipped || best < 0)) best = i; if (best >= 0) S.equipped = best; P.combat.Refresh(); AudioManager.I.Music("mus_duel"); AudioManager.I.SetAmbience(w.level.interior ? w.level.ambience : "amb_wind", 1.6f); Set(DuelPhase.Approach); caption = foe.intro; LightManager.I.overrideDark = -1;
        }
        void Set(DuelPhase p) { phase = p; t = 0; }
        void NewRound()
        {
            playerDrawn = playerFired = foeFired = signal = pHit = fHit = opponentMissed = false; clock = 0; sight = 0; zone = ""; reactMs = totalMs = 0; pAcc = 0; tension = 0; feint = ""; feintT = 0; feintN = 0; P.puppet.armed = false; foePuppet.armed = false; P.puppet.aimAngle = -70; foePuppet.aimAngle = -70; waitFor = Rng.Range(1.9f, 5.6f) + (round > 1 ? -.3f : 0); int nf = Mathf.Min(foe.feints, waitFor > 3.4f ? 3 : waitFor > 2.4f ? 1 : 0); for (int i = 0; i < 3; i++) feintAt[i] = i < nf ? Mathf.Lerp(.9f, waitFor - .75f, (i + Rng.Range(.2f, .8f)) / nf) : 999; beat = 0; Set(DuelPhase.Stance);
        }
        /// <summary>How fast the barrel rises; steadier hands and a better gun slow the sweep through the target.</summary>
        float SightSpeed { get { float s = 1.22f * Difficulty.SightSpeed - S.SkillRank(Skill.Draw) * .05f - S.SkillRank(Skill.Accuracy) * .03f; s /= Mathf.Clamp(P.combat.Stats.handling, .7f, 1.5f); if (steady < 1) s *= 1.35f; if (SettingsManager.S.slowDuels) s *= .7f; return s; } }
        public float DrawTime { get { return Mathf.Max(.05f, P.combat.Stats.draw * .55f); } }
        public void Tick(float dt)
        {
            if (phase == DuelPhase.None) return; t += dt; feintT = Mathf.Max(0, feintT - dt); var cam = CameraManager.I; var mid = (pPos + fPos) / 2; bool press = GameInput.Down(Act.Fire) || GameInput.Down(Act.Accept) || GameInput.Down(Act.Jump); float z = Mathf.Min(2.2f, 560f / (foe.distance + 90)); P.Sync(); P.puppet.Tick(dt); if (foePuppet != null) foePuppet.Tick(dt);
            switch (phase)
            {
                case DuelPhase.Approach: cam.Cinematic(t < 1.5f ? fPos + new Vector2(0, 42) : mid + new Vector2(0, 46), t < 1.5f ? 2.3f : z, 2.6f); P.puppet.Play("idle", 5); foePuppet.Play("idle", 5); eyeOpen = Mathf.MoveTowards(eyeOpen, t > 1.7f ? 1 : 0, dt * 2.4f); if (t > 4.4f || (t > .5f && press)) NewRound(); break;
                case DuelPhase.Stance: cam.Cinematic(mid + new Vector2(0, 46), z, 3); P.puppet.Play("stance", 4); foePuppet.Play("stance", 4); eyeOpen = Mathf.MoveTowards(eyeOpen, 1, dt * 2); caption = round > 1 ? "Round " + round : steady < 1 ? "Your hand is unsteady..." : "Wait for the bell."; cam.Desaturate(.72f); if (press && t > .4f && !Difficulty.AutoDuel) { Foul(); break; } if (t > 1.3f) { caption = ""; Set(DuelPhase.Wait); } break;
                case DuelPhase.Wait:
                    tension = Mathf.Clamp01(t / waitFor); beat -= dt; if (beat <= 0) { AudioManager.I.Play("heart", .35f + tension * .5f); beat = Mathf.Lerp(1.05f, .55f, tension); } cam.targetZoom = z + .22f * tension; if (feintN < 3 && t >= feintAt[feintN]) { int k = foe.fakeBells && feintN == 0 ? 4 : Rng.Range(0, 4); feint = feintWords[k]; feintT = .9f; AudioManager.I.Play(k == 0 ? "crow" : k == 4 ? "bell" : k == 2 ? "hit_wood" : "tick", k == 4 ? .35f : .5f); feintN++; } if (press) { if (!Difficulty.AutoDuel) { Foul(); break; } feint = "Wait for the word..."; feintT = .8f; } if (t >= waitFor) { signal = true; clock = 0; AudioManager.I.Play("signal"); cam.Flash(Color.white, .5f); cam.AddShake(.25f); Set(DuelPhase.Draw); float r = foe.reaction + Rng.Range(-foe.reactionJitter, foe.reactionJitter); if (Rng.Chance(foe.hesitation)) r += Rng.Range(.12f, .3f); for (int i = 1; i <= 4; i++) if (S.Has("beaten_by_" + foe.id + i)) r += .022f; /* a man who keeps winning gets careless */ r = r * Difficulty.RivalScale + Difficulty.RivalDelay; if (SettingsManager.S.slowDuels) r *= 1.35f; r *= Learned; foeDrawAt = r; foeShootAt = r + .30f + Rng.Range(0, .08f); eyeOpen = 0; } break;
                case DuelPhase.Draw: Exchange(dt, press); break;
                case DuelPhase.Resolve: if (t > 1.5f) Conclude(); break;
                case DuelPhase.Foul: P.puppet.Play("hurt", 3, false); if (t > 1.7f) { if (fouls >= 2) { pHit = false; fHit = true; Finish(false, true); } else { steady = .6f; NewRound(); } } break;
                case DuelPhase.Round: P.puppet.armed = foePuppet.armed = false; P.puppet.Play("idle", 5); foePuppet.Play("idle", 5); if (t > 1.6f) { round++; NewRound(); } break;
                case DuelPhase.End: if (t > 1.2f && press || t > 9) Close(); break;
            }
        }
        void Foul() { fouls++; S.honor -= 4; caption = fouls >= 2 ? "Twice early. The crowd turns its back." : "TOO EARLY. A foul draw."; AudioManager.I.Play("ui_error"); AudioManager.I.Play("cock", .6f); CameraManager.I.AddShake(.2f); Set(DuelPhase.Foul); }
        void Exchange(float dt, bool press)
        {
            clock += dt; if (!playerDrawn && press) { playerDrawn = true; reactMs = Mathf.RoundToInt(clock * 1000); sight = -DrawTime * SightSpeed; AudioManager.I.Play("draw"); P.puppet.armed = true; P.puppet.Play("stance", 4); press = false; }
            if (playerDrawn && !playerFired) { sight += SightSpeed * dt; float s = Sight01; P.puppet.aimAngle = Mathf.Lerp(-64, 22, s); zone = ZoneAt(s); if (Difficulty.AutoDuel) { press = s >= .5f; if (press) { s = .5f; zone = "chest"; P.puppet.aimAngle = 0; } } if (press && sight > 0) { playerFired = true; totalMs = Mathf.RoundToInt(clock * 1000); pAcc = Mathf.Clamp01(1 - Mathf.Abs(s - .5f) / .16f); FireFx(P.puppet, dir); pHit = zone == "chest" || zone == "hand"; if (pHit && !fHit) { HitFoe(); return; } caption = zone == "hat" ? "Took his hat off. He's still standing!" : "Missed!"; if (zone == "hat") Particles.I.SpriteFx("casing", fPos + new Vector2(0, 66), new Vector2(dir * 90, 160), 1.2f, 600, 500, 2); } }
            else if (playerFired && !pHit) { if (press && clock * 1000 > totalMs + 420) { playerFired = false; sight = 0; caption = ""; } }
            if (!foePuppet.armed && clock >= foeDrawAt) { foePuppet.armed = true; AudioManager.I.Play("draw", .5f); } if (foePuppet.armed) foePuppet.aimAngle = Mathf.Lerp(-64, 2, Mathf.Clamp01((clock - foeDrawAt) / Mathf.Max(.05f, foeShootAt - foeDrawAt)));
            if (!foeFired && clock >= foeShootAt) { foeFired = true; FireFx(foePuppet, -dir); if (Rng.Chance(foe.accuracy * Difficulty.RivalAccuracy)) { fHit = true; HitPlayer(); return; } opponentMissed = true; caption = "He missed! Finish it!"; Particles.I.Impact(pPos + new Vector2(-dir * 20, 10), new Vector2(-dir, 0), "dirt"); foeShootAt = clock + Rng.Range(.62f, .9f); foeFired = false; }
        }
        /// <summary>Sight position: 0 hip, .5 heart, 1 sky. Bounces if you wait too long.</summary>
        public float Sight01 { get { return Mathf.PingPong(Mathf.Max(0, sight), 1); } }
        static string ZoneAt(float s) { float d = Mathf.Abs(s - .5f); if (d < .085f) return "chest"; if (s > .28f && s <= .415f) return "hand"; if (s >= .585f && s < .72f) return "hat"; return ""; }
        void FireFx(Puppet p, int d) { var m = p.Muzzle(p.aimAngle); Particles.I.Muzzle(m, d > 0 ? p.aimAngle : 180 - p.aimAngle, 1.1f); AudioManager.I.Play("shot_heavy", 1, p == P.puppet ? 1.05f : .92f); var b = new Vector2(m.x + d * 500, m.y + Mathf.Tan(p.aimAngle * Mathf.Deg2Rad) * 500); Particles.I.Tracer(m, Vector2.Lerp(m, b, Mathf.Min(1, foe.distance / 500)), 2, new Color(1, .95f, .8f, .9f), .16f); }
        void HitFoe() { GameManager.I.SlowMo(.3f, .8f); bool hand = zone == "hand"; caption = hand ? "Shot the gun from his hand." : "Dead centre."; if (!hand) { Particles.I.Impact(fPos + new Vector2(0, 46), new Vector2(dir, .2f), "flesh"); AudioManager.I.Play("hit_flesh"); } else { AudioManager.I.Play("ricochet"); Particles.I.Impact(fPos + new Vector2(-dir * 18, 42), new Vector2(dir, .2f), "metal"); foePuppet.armed = false; } result.disarmed = hand; bool last = pWins + 1 > foe.rounds / 2; foePuppet.armed = false; foePuppet.Play(hand || !last ? "hurt" : "die", 7, false, true); pWins++; Set(DuelPhase.Resolve); }
        void HitPlayer() { GameManager.I.SlowMo(.3f, .8f); caption = "Too slow."; AudioManager.I.Play("hit_flesh"); Particles.I.Impact(pPos + new Vector2(0, 46), new Vector2(-dir, .2f), "flesh"); CameraManager.I.Flash(new Color(.6f, 0, 0), .8f); bool last = fWins + 1 > foe.rounds / 2; P.puppet.armed = false; P.puppet.Play(last ? "die" : "hurt", 7, false, true); fWins++; Set(DuelPhase.Resolve); }
        void Conclude() { if (pWins > foe.rounds / 2) Finish(true, false); else if (fWins > foe.rounds / 2) Finish(false, false); else { caption = pWins > fWins ? "First blood to you." : pWins < fWins ? "He drew first blood." : "Even."; Set(DuelPhase.Round); } }
        void Finish(bool won, bool forfeit)
        {
            result.won = won; result.reactionMs = reactMs; result.totalMs = totalMs; result.accuracy = pAcc; result.fouls = fouls; result.grade = Grade(won, reactMs, totalMs, pAcc, fouls); int before = S.duelRating; float exp = 1f / (1 + Mathf.Pow(10, (foe.rating - S.duelRating) / 400f)); int delta = Mathf.RoundToInt(36 * ((won ? 1 : 0) - exp)); if (!won) delta = Mathf.Max(delta, -14); S.duelRating = Mathf.Max(600, S.duelRating + delta); result.ratingDelta = S.duelRating - before; if (won) { S.duelsWon++; if (reactMs > 0) S.bestReactionMs = Mathf.Min(S.bestReactionMs, reactMs); } else S.duelsLost++; caption = won ? foe.loseLine : forfeit ? "You forfeit the ground." : foe.winLine; AudioManager.I.Music(won ? "mus_victory" : "mus_death", false); if (won) P.puppet.Play("victory", 4, false, true); CameraManager.I.EndCinematic(); CameraManager.I.targetLetterbox = 1; CameraManager.I.Cinematic((pPos + fPos) / 2 + new Vector2(0, 46), 1.3f, 2); Set(DuelPhase.End);
        }
        public static char Grade(bool won, int react, int total, float acc, int fouls) { if (!won) return 'F'; int s = 0; s += react < 230 ? 3 : react < 300 ? 2 : react < 400 ? 1 : 0; s += total < 620 ? 2 : total < 850 ? 1 : 0; s += acc > .75f ? 2 : acc > .45f ? 1 : 0; s -= fouls * 2; return s >= 6 ? 'S' : s >= 4 ? 'A' : s >= 2 ? 'B' : 'C'; }
        public static string Rank(int rating) { return rating < 950 ? "Greenhorn" : rating < 1080 ? "Steady Hand" : rating < 1200 ? "Gunhand" : rating < 1330 ? "Quick" : rating < 1470 ? "Deadeye" : rating < 1600 ? "Living Legend" : "The Dead Man"; }
        void Close()
        {
            bool won = result.won; phase = DuelPhase.None; eyeOpen = 0; CameraManager.I.EndCinematic(); S.equipped = Mathf.Clamp(saveWeapon, 0, S.weapons.Count - 1); P.combat.ResetState(); steady = 1; caption = ""; P.puppet.Play("idle", 5); var w = WorldManager.I; AudioManager.I.SetAmbience(w.level.ambience);
            if (foeActor is Undertaker u) { if (won) { ScriptRunner.Run(foe.winCommands); GameManager.I.bosses.FinalDuelWon(u); } else { /* the yard is replayed from a save, so this is remembered outside it */ lost[foe.id] = (lost.TryGetValue(foe.id, out int k) ? k : 0) + 1; P.hp = 0; P.invuln = 0; P.TakeHit(new Hit { damage = 1, dir = new Vector2(-dir, .2f), point = P.Center, source = u }); } return; }
            if (won) { if (foe.purse > 0) InventoryManager.AddMoney(foe.purse * (Challenges.Gold("duel") ? 2 : 1)); ProgressionManager.AddXp(foe.xp + (result.grade == 'S' ? 60 : result.grade == 'A' ? 30 : 0)); S.honor += foe.honor + (result.disarmed ? 3 : 0); ReputationManager.Change(w.level.region, 4); S.hp = P.hp; ScriptRunner.Run("flag duel_" + foe.id); GameEvents.RaiseProgress("duel", foe.id); ScriptRunner.Run(foe.winCommands); } else { for (int i = 1; i <= 4; i++) if (!S.Has("beaten_by_" + foe.id + i)) { S.flags.Add("beaten_by_" + foe.id + i); break; } P.hp = Mathf.Max(1, friendly ? P.hp : P.maxHp * .3f); P.dead = false; if (!friendly) { int lose = Mathf.Min(S.money, 15 + S.money / 12); S.money -= lose; GameEvents.RaiseToast("You lived. Barely.", "The doctor took $" + lose + " for the stitches."); } GameEvents.RaiseProgress("duel_lost", foe.id); ScriptRunner.Run(foe.loseCommands); }
            if (ownsActor && foePuppet != null) { Object.Destroy(foePuppet.transform.parent.gameObject); } else if (foeActor is NPCController n) { n.puppet.Play("idle", 5); if (won && !result.disarmed && !friendly) { w.actors.Remove(n); n.Removed(); Object.Destroy(n.gameObject); } } foePuppet = null; GameManager.I.AutoSave();
        }
        public void Abort() { phase = DuelPhase.None; eyeOpen = 0; }
    }
}
