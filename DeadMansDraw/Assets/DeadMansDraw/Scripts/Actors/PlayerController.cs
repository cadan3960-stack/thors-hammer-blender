using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Movement and animation of Nathaniel Rook. Weapons live in PlayerCombat.</summary>
    public class PlayerController : Actor
    {
        public PlayerCombat combat; public bool rolling, climbing, mounted, controllable = true; public float rollT, rollCd, coyote, jumpBuf, landT, actT, turnT, steadyT, safeT; string act; public Vector2 lastSafe; public GunPost post; bool jumpHeld; float airTop; int prevFace = 1; float regenT;
        const float Jog = 140, Walk = 62, CrouchSpeed = 44, JumpV = 334;
        public static PlayerController Create(Transform parent)
        {
            var g = new GameObject("Player"); g.transform.SetParent(parent, false); var p = g.AddComponent<PlayerController>(); p.team = Team.Player; p.displayName = "Rook"; p.puppet = Puppet.Create("rook", g.transform, 100); p.puppet.OnFrame = (a, f) => { p.Footstep(a, f, .6f); if (a.StartsWith("run") && f % 4 == 0 && p.W.level != null) GameEvents.RaiseNoise(p.body.pos, 90); };
            p.combat = g.AddComponent<PlayerCombat>(); p.combat.Init(p); p.gravity = 840; p.body.halfW = 7; return p;
        }
        /// <summary>Puts on whatever coat he owns and wears.</summary>
        public void Dress() { puppet.SetCharacter(GameManager.I.mode == GameMode.Title ? "rook" : State.Look); }
        public void Respawn() { Dress(); dead = false; deadT = 0; hp = State.hp; maxHp = State.MaxHp; rolling = climbing = false; crouching = false; puppet.spin = 0; puppet.alpha = 1; invuln = 1.2f; act = null; actT = 0; untargetable = false; combat.ResetState(); puppet.Play("idle", 5); }
        public void Act(string anim, float time) { act = anim; actT = time; puppet.Play(anim, Mathf.Max(3, (Art.Clip(puppet.character, anim)?.Length ?? 1) / time), false, true); }
        public void Freeze() { body.vel.x = 0; rolling = false; if (!dead) { puppet.armed = combat.drawn; if (body.grounded && !mounted) puppet.Play("idle", 5); } }
        public override void Tick(float dt)
        {
            maxHp = State.MaxHp; Common(dt); State.hp = hp; State.x = body.pos.x; State.y = body.pos.y; State.facing = facing; steadyT = Mathf.Max(0, steadyT - dt); if (dead) { body.vel.x = Mathf.MoveTowards(body.vel.x, 0, 400 * dt); Physics(dt); puppet.armed = false; puppet.Play("die", 8, false); puppet.Tick(dt); return; }
            if (post != null) { post.Tick(dt, controllable && GameManager.I.PlayerHasControl); puppet.Tick(dt); return; } if (mounted) { combat.Tick(dt, true); puppet.Tick(dt); return; }
            bool ctl = controllable && GameManager.I.PlayerHasControl; float mx = ctl ? GameInput.MoveX : 0; rollCd -= dt; landT -= dt; actT -= dt; turnT -= dt; jumpBuf -= dt; coyote = body.grounded ? .1f : coyote - dt;
            if (ctl && GameInput.Down(DeadMansDraw.Act.Jump)) jumpBuf = .13f; if (actT <= 0) act = null;
            if (climbing) { Climb(dt, ctl); combat.Tick(dt, false); puppet.Tick(dt); return; }
            if (ctl && (GameInput.Held(DeadMansDraw.Act.Up) || (GameInput.Held(DeadMansDraw.Act.Down) && body.grounded)) && W.col.OnLadder(body.pos + new Vector2(0, GameInput.Held(DeadMansDraw.Act.Up) ? 4 : -4), out var lad) && !rolling && Mathf.Abs(mx) < .5f && (GameInput.Held(DeadMansDraw.Act.Up) ? body.pos.y < lad.yMax - 2 : body.pos.y > lad.yMin + 4)) { climbing = true; body.pos.x = lad.center.x; body.vel = Vector2.zero; combat.Holster(true); if (!GameInput.Held(DeadMansDraw.Act.Up)) body.pos.y -= 3; return; }
            crouching = !rolling && body.grounded && ctl && GameInput.Held(DeadMansDraw.Act.Crouch);
            if (ctl && GameInput.Down(DeadMansDraw.Act.Dodge) && rollCd <= 0 && !rolling && body.grounded) { rolling = true; rollT = 0; act = null; actT = 0; int d = mx != 0 ? (int)Mathf.Sign(mx) : facing; facing = d; combat.CancelReload(); puppet.Play("dodge", 14, false, true); AudioManager.I.Play("roll", .6f); Particles.I.Dust(body.pos, 4, 40); }
            if (rolling)
            {
                rollT += dt; float dur = .44f, k = rollT / dur; body.vel.x = facing * Mathf.Lerp(300, 120, k); float i0 = .05f, i1 = .30f + State.SkillRank(Skill.Dodge) * .025f; if (rollT > i0 && rollT < i1) invuln = Mathf.Max(invuln, dt * 1.5f); if (rollT >= dur) { rolling = false; rollCd = .34f - State.SkillRank(Skill.Dodge) * .04f; }
            }
            else
            {
                bool walk = GameInput.Held(DeadMansDraw.Act.Run) || (GameInput.UsingPad && Mathf.Abs(mx) < .8f) || combat.Aiming || combat.Reloading && !body.grounded; float spd = crouching ? CrouchSpeed : walk ? Walk : Jog; if (combat.Reloading && !crouching) spd = Mathf.Min(spd, 104); if (act != null && body.grounded) spd = 0; if (W.level.interior && !W.InCombat && W.level.safe) spd = Mathf.Min(spd, 104); float want = Mathf.Sign(mx) * (Mathf.Abs(mx) > .2f ? spd : 0) + (W.level.interior ? 0 : W.weather.Push * (body.grounded ? .35f : .8f)); float acc = body.grounded ? (mx == 0 ? 1500 : 1250) : 680; if (hurtT <= 0) body.vel.x = Mathf.MoveTowards(body.vel.x, want, acc * dt); else body.vel.x = Mathf.MoveTowards(body.vel.x, 0, 500 * dt);
                if (!combat.ControlsFacing && mx != 0 && Mathf.Abs(mx) > .2f) { int f = (int)Mathf.Sign(mx); if (f != facing && body.grounded && Mathf.Abs(body.vel.x) > 70) turnT = .09f; facing = f; }
            }
            if (jumpBuf > 0 && coyote > 0 && !rolling)
            {
                if (crouching && (body.ledge != null || OnCover())) { body.dropT = .22f; body.pos.y -= 2; body.grounded = false; } else { body.vel.y = JumpV; body.grounded = false; jumpHeld = true; AudioManager.I.Play("jump", .5f); Particles.I.Dust(body.pos, 2, 18); } jumpBuf = 0; coyote = 0; act = null;
            }
            if (jumpHeld && !GameInput.Held(DeadMansDraw.Act.Jump)) { jumpHeld = false; if (body.vel.y > 120) body.vel.y *= .5f; } if (body.vel.y <= 0) jumpHeld = false; airTop = body.grounded ? body.pos.y : Mathf.Max(airTop, body.pos.y);
            Physics(dt); if (body.fell) { float fall = airTop - body.pos.y; if (fall > 10) { AudioManager.I.Play("land", Mathf.Clamp01(fall / 160) * .7f + .2f); Particles.I.Dust(body.pos, fall > 60 ? 5 : 2, 30); landT = fall > 60 ? .16f : .07f; } if (fall > 330) TakeHit(new Hit { damage = (fall - 330) * .18f, dir = Vector2.up, point = body.pos + Vector2.up * 10, kind = "fall" }); airTop = body.pos.y; }
            if (body.grounded && !W.InCombat) { safeT += dt; if (safeT > .5f && W.col.GroundY(body.pos.x) > -150) { safeT = 0; lastSafe = body.pos; } } if (W.Moving && body.ledge != null) lastSafe = body.pos; if (body.pos.y < -230) { TakeHit(new Hit { damage = 18, dir = Vector2.up, point = body.pos, kind = "fall" }); body.pos = lastSafe; body.vel = Vector2.zero; CameraManager.I.Flash(Color.black, 1); }
            regenT += dt; if (!W.InCombat && regenT > 1 && hp < maxHp * Difficulty.RestTo) { regenT = 0; hp = Mathf.Min(maxHp * Difficulty.RestTo, hp + Difficulty.RestRate); }
            combat.Tick(dt, false); if (facing != prevFace) prevFace = facing; Animate(); Sync(); puppet.Tick(dt);
        }
        bool OnCover() { foreach (var b in W.col.boxes) if (b.cover && Mathf.Abs(body.pos.y - b.r.yMax) < 2 && body.pos.x > b.r.xMin - 8 && body.pos.x < b.r.xMax + 8) return true; return false; }
        void Climb(float dt, bool ctl)
        {
            crouching = false; float v = ctl ? (GameInput.Held(DeadMansDraw.Act.Up) ? 1 : 0) - (GameInput.Held(DeadMansDraw.Act.Down) ? 1 : 0) : 0; body.pos.y += v * 84 * dt; bool on = W.col.OnLadder(body.pos, out var r); float g = W.col.GroundY(body.pos.x); if (body.pos.y <= g) { body.pos.y = g; climbing = false; body.grounded = true; } else if (!on || body.pos.y >= r.yMax - 1) { climbing = false; if (on || v > 0) body.pos.y = Mathf.Max(body.pos.y, r.yMax) + 1; } airTop = body.pos.y; body.vel = Vector2.zero; if (jumpBuf > 0) { climbing = false; body.vel = new Vector2(GameInput.MoveX * 110, 220); jumpBuf = 0; } Sync(); puppet.armed = false; if (v != 0) puppet.Play("climb", 8); 
        }
        void Animate()
        {
            puppet.armed = combat.drawn && act == null; if (rolling) return; if (act != null) return; float sp = Mathf.Abs(body.vel.x), dir = Mathf.Sign(body.vel.x) * facing;
            if (hurtT > .05f && body.grounded && !combat.drawn) { puppet.Play("hurt", 9, false); return; } if (!body.grounded) { puppet.Play(body.vel.y > 40 ? "jump" : "fall", body.vel.y > 40 ? 14 : 7, body.vel.y <= 40); return; } if (crouching) { puppet.Play(sp > 8 ? "cwalk" : "crouch", sp > 8 ? 9 : 2.4f); return; }
            if (landT > 0 && sp < 60) { puppet.Play("land", 12, false); return; } if (turnT > 0) { puppet.Play("turn", 22, false); return; } if (sp > 92) puppet.Play("run", sp / 11.5f * (dir < 0 ? .8f : 1)); else if (sp > 10) puppet.Play("walk", Mathf.Max(6, sp / 7.2f)); else puppet.Play("idle", 5);
        }
        public override void OnNearMiss() { if (rolling) GameEvents.RaiseProgress("event", "dodge"); }
        public override bool IsHostileTo(Actor a) { return a.team == Team.Outlaw || a.team == Team.Beast; }
        public override void TakeHit(Hit h)
        {
            if (dead || GameManager.I.GodMode) return; if (invuln > 0) { OnNearMiss(); return; } if (h.head) { h.damage /= 1.25f; } float armour = State.outfit == "coat_lined" ? .85f : 1; if (Challenges.Gold("stand")) armour *= .92f; if (post != null) armour *= .6f; h.damage *= armour * Difficulty.Taken; if (mounted && W.horse != null && Rng.Chance(.3f)) W.horse.Dismount(); base.TakeHit(h); invuln = Mathf.Max(invuln, .28f); combat.CancelReload(); CameraManager.I.AddShake(.35f + h.damage / 90); CameraManager.I.Flash(new Color(.7f, .05f, .05f), .35f); AudioManager.I.Play("hurt", .7f); State.hp = hp;
        }
        public override void Die(Hit h) { base.Die(h); if (mounted && W.horse != null) W.horse.Dismount(); combat.drawn = false; puppet.armed = false; climbing = rolling = false; AudioManager.I.Play("die", .8f); State.deaths++; GameManager.I.OnPlayerDeath(h); }
        public void Heal(float n) { hp = Mathf.Min(maxHp, hp + n); State.hp = hp; for (int i = 0; i < 8; i++) Particles.I.Dot(Center + new Vector2(Rng.Range(-10, 10), Rng.Range(-16, 10)), new Vector2(0, Rng.Range(20, 50)), .7f, 1.6f, new Color(.6f, 1, .6f), -20, true, false); }
        public override void DrawFx(QuadBatch w, QuadBatch g, Sprite white) { combat.DrawFx(w, g, white); }
    }
}
