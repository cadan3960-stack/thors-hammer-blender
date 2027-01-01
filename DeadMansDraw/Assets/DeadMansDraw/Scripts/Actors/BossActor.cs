using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Shared boss frame: intro, arena lock, phases driven by health, health bar data and a scripted ending.</summary>
    public abstract class BossActor : EnemyActor
    {
        public int phase = 1; protected int phases = 2; protected float st; protected int step; protected string state = "intro"; public string title = ""; protected float introT; public bool introDone; protected float stagger; protected Rect arenaRect;
        public override void Setup(EnemyData d, Vector2 p, float patrolW, string tag, int face) { base.Setup(d, p, patrolW, tag, face); isBoss = true; body.halfW = 11; mind = Mind.Scripted; untargetable = true; }
        public void BeginFight(Rect arena) { arenaRect = arena; untargetable = false; mind = Mind.Combat; aware = 1; introDone = true; Next("idle"); cool = 1; OnFightStart(); }
        protected virtual void OnFightStart() { }
        protected void Next(string s) { state = s; st = 0; step = 0; }
        protected bool After(float t, int s) { if (step == s && st >= t) { step++; return true; } return false; }
        protected override void Combat(float dt, bool see) { st += dt; lastSeen = P.body.pos; stagger = Mathf.Max(0, stagger - dt); if (state != "charge" && state != "lunge" && stagger <= 0) FaceTarget(); Think(dt); }
        protected abstract void Think(float dt);
        protected void AimAtPlayer(float rate, float dt, float lead = 0) { var sh = puppet.Shoulder; var at = P.Center + new Vector2(P.body.vel.x * lead, 2); float a = Mathf.Atan2(at.y - sh.y, at.x - sh.x) * Mathf.Rad2Deg; aimWorld = Mathf.MoveTowardsAngle(aimWorld, a, rate * dt); }
        protected virtual void OnPhase(int p) { }
        public override void TakeHit(Hit h)
        {
            if (!introDone) return; base.TakeHit(h); if (dead) return; int want = 1 + Mathf.Min(phases - 1, (int)((1 - hp / maxHp) * phases)); if (want > phase) { phase = want; invuln = 1.2f; CameraManager.I.AddShake(.5f); CameraManager.I.Flash(Color.white, .5f); OnPhase(phase); }
        }
        public override void Die(Hit h) { base.Die(h); W.arena = null; foreach (var a in W.actors) if (a is EnemyActor e && e != this && !e.dead && e.HasTag("adds")) e.Surrender(); GameManager.I.bosses.OnDefeated(this); }
        protected override void Animate()
        {
            puppet.armed = state != "melee" && state != "charge" && stagger <= 0; float l = Gun.Local(aimWorld, facing); puppet.aimAngle = Mathf.Lerp(puppet.aimAngle, Mathf.Clamp(l, -75, 80), .3f); float sp = Mathf.Abs(body.vel.x); if (stagger > 0) { puppet.Play("hurt", 4, false); return; } if (state == "melee") return; if (!body.grounded) puppet.Play(body.vel.y > 0 ? "jump" : "fall", 8); else if (sp > 84) puppet.Play("run", sp / 11.5f); else if (sp > 8) puppet.Play("walk", Mathf.Max(5, sp / 7)); else if (crouching) puppet.Play("crouch", 2); else puppet.Play("stance", 5); puppet.reloadT = reloadT > 0 ? reloadT : -1;
        }
        protected int Adds { get { return W.CountEnemies("adds"); } }
    }

    /// <summary>Deputy Harlan Pike. Plate armour turns bullets from the front; bait his charge into a wall, or shoot while he reloads with his visor up.</summary>
    public class IronDeputy : BossActor
    {
        bool visor = true; float hint = 4; public override void Setup(EnemyData d, Vector2 p, float w, string tag, int face) { base.Setup(d, p, w, tag, face); title = "THE IRON DEPUTY"; phases = 3; body.halfW = 13; }
        protected bool Open { get { return stagger > 0 || reloadT > 0 || !visor; } }
        protected override void Think(float dt)
        {
            hint -= dt; float ad = Mathf.Abs(DistX); if (reloadT > 0) { Reload(dt); moveX = 0; if (reloadT <= 0) Next("idle"); return; } if (stagger > 0) { moveX = 0; return; }
            switch (state)
            {
                case "idle": moveX = ad > 150 ? facing * data.walkSpeed : 0; AimAtPlayer(160, dt); if (st > (phase == 3 ? .5f : .9f)) { if (gun.loaded <= 0) { Say("Hold still, damn you!"); reloadT = .001f; } else if (ad < 46) Next("melee"); else if (ad > 130 && Rng.Chance(.55f)) { Next("windup"); Say(phase == 1 ? "I AM THE LAW!" : "RUN HIM DOWN!"); } else Next("blast"); } break;
                case "blast": moveX = 0; AimAtPlayer(110, dt); if (After(.55f, 0)) AudioManager.I.PlayAt("cock", body.pos); if (After(.8f, 1)) { Shoot(data.spread); CameraManager.I.AddShake(.3f); if (phase == 3) step = 1; if (phase == 3 && gun.loaded > 0) st = .35f; else step = 2; } if (step >= 2 && st > 1.2f) Next("idle"); break;
                case "windup": moveX = -facing * 18; if (st < .1f) AudioManager.I.PlayAt("hit_metal", body.pos); if (Rng.Chance(dt * 20)) Particles.I.Dust(body.pos - new Vector2(facing * 12, 0), 1, 30); if (st > .7f) { Next("charge"); } break;
                case "charge": moveX = facing * data.runSpeed * (phase == 3 ? 1.25f : 1); if (Rng.Chance(dt * 30)) Particles.I.Dust(body.pos, 1, 40); if (ad < 24 && Mathf.Abs(P.body.pos.y - body.pos.y) < 40 && step == 0 && P.invuln <= 0) { step = 1; P.TakeHit(new Hit { damage = 24, dir = new Vector2(facing, .5f), point = P.Center, source = this, melee = true, knock = 340, kind = "charge" }); } bool wall = body.blocked || body.pos.x < arenaRect.xMin + 18 || body.pos.x > arenaRect.xMax - 18; if (wall) { stagger = phase == 3 ? 1.5f : 2.3f; body.vel.x = -facing * 120; CameraManager.I.AddShake(.7f); AudioManager.I.PlayAt("hit_metal", body.pos, 1); Particles.I.Dust(body.pos, 8, 80); Say("Hhrk—"); Next("idle"); moveX = 0; } else if (st > 1.7f) Next("idle"); break;
                case "melee": moveX = 0; puppet.Play("melee", 6, false, st <= dt * 1.5f); if (After(.28f, 0)) { AudioManager.I.PlayAt("whip", body.pos); if (ad < 58 && Mathf.Abs(P.body.pos.y - body.pos.y) < 44) P.TakeHit(new Hit { damage = 18, dir = new Vector2(facing, .4f), point = P.Center, source = this, melee = true, knock = 260, kind = "melee" }); } if (st > .7f) Next("idle"); break;
            }
        }
        protected override void OnPhase(int p)
        {
            if (p == 2) { Say("DEPUTIES! On me!", 3); foreach (int s in new[] { -1, 1 }) { var d = W.SpawnEnemy("deputy", new Vector2(s < 0 ? arenaRect.xMin + 26 : arenaRect.xMax - 26, body.pos.y + 4), "adds"); d.hp = d.maxHp = 46; } } else { visor = false; puppet.SetCharacter("deputy2"); AudioManager.I.PlayAt("hit_metal", body.pos, 1); Particles.I.SpriteFx("casing", Center + Vector2.up * 30, new Vector2(-facing * 90, 200), 2, 500, 400, 3); Say("You... look at me. LOOK AT ME!", 3); gun = new WeaponInstance { id = "iron" }; ws = WeaponStats.Of(gun, null); gun.loaded = ws.capacity; puppet.SetWeapon(gun); } Next("idle"); reloadT = 0;
        }
        public override void TakeHit(Hit h)
        {
            bool front = Mathf.Sign(h.dir.x) != facing; if (introDone && !Open && front && !h.explosive && h.kind != "fall") { AudioManager.I.PlayAt("ricochet", h.point, .7f); Particles.I.Impact(h.point, h.dir, "metal"); h.damage *= .12f; h.knock = 0; hp = Mathf.Max(1, hp - h.damage); if (hint <= 0) { hint = 9; GameEvents.RaiseToast("Plate armour", "Bait his charge into a wall, get behind him, or fire while he reloads."); } GameEvents.RaiseHit(this, h); return; }
            if (Open) h.damage *= 1.25f; base.TakeHit(h);
        }
    }

    /// <summary>Black Jack Mercer. Aggression: fan-fire, dynamite, thrown cards, and a gang that keeps coming. Burns his own camp in phase two.</summary>
    public class BlackJack : BossActor
    {
        readonly System.Collections.Generic.List<Vector2> fires = new System.Collections.Generic.List<Vector2>(); float fireT, addT = 9; public override void Setup(EnemyData d, Vector2 p, float w, string tag, int face) { base.Setup(d, p, w, tag, face); title = "BLACK JACK MERCER"; phases = 3; }
        protected override void Think(float dt)
        {
            float ad = Mathf.Abs(DistX); addT -= dt; Burn(dt); if (reloadT > 0) { Reload(dt); moveX = -facing * data.walkSpeed; if (Rng.Chance(dt * .5f)) Jump(); return; }
            switch (state)
            {
                case "idle": AimAtPlayer(260, dt); moveX = ad > 210 ? facing * data.runSpeed * .8f : ad < 90 ? -facing * data.walkSpeed * 1.4f : 0; if (st > (phase > 1 ? .55f : .85f)) { if (gun.loaded <= 1) { reloadT = .001f; Say(Rng.Pick(new[] { "Count 'em again, boy!", "House always reloads." })); break; } if (addT <= 0 && Adds < 2 && phase < 3) { addT = 16; Say("Boys! Deal him in!"); W.SpawnEnemy(phase == 1 ? "outlaw" : "gunslinger", new Vector2(Rng.Chance(.5f) ? arenaRect.xMin + 24 : arenaRect.xMax - 24, body.pos.y + 6), "adds"); } float r = Rng.Value; if (ad > 120 && r < .3f) Next("dynamite"); else if (r < .55f) Next("cards"); else Next("fan"); } break;
                case "fan": moveX = 0; AimAtPlayer(st < .45f ? 240 : 70, dt); if (After(.02f, 0)) { AudioManager.I.PlayAt("cock", body.pos); } if (step >= 1 && step <= 6 && st > .5f + (step - 1) * .11f && gun.loaded > 0) { step++; Shoot(data.spread * (1 + step * .25f), (step - 3.5f) * 2.2f * facing); } if (st > 1.4f) Next("idle"); break;
                case "dynamite": moveX = 0; if (After(.25f, 0)) { ThrowDynamite(); } if (phase >= 2 && After(.6f, 1)) { var f = puppet.Shoulder; W.shots.Spawn(this, f, PlayerCombat.Lob(f, P.body.pos + new Vector2(70 * facing, 0), 620), 46, 9999, "dynamite"); } if (phase == 3 && After(.9f, 2)) { var f = puppet.Shoulder; W.shots.Spawn(this, f, PlayerCombat.Lob(f, P.body.pos - new Vector2(70 * facing, 0), 620), 46, 9999, "dynamite"); } if (st > 1.3f) Next("idle"); break;
                case "cards": moveX = -facing * 40; AimAtPlayer(400, dt); if (st > .3f && step < 3 + phase && st > .3f + step * .09f) { float a = aimWorld + (step - 1.5f - phase * .5f) * 9; var q = W.shots.Spawn(this, puppet.Shoulder, Gun.Dir(a) * 330, 9, 520, "card"); q.knock = 20; step++; AudioManager.I.PlayAt("card", body.pos, .8f); } if (st > 1.1f) Next("idle"); break;
            }
            if (body.grounded && phase >= 2 && W.shots.Threat(this, .14f) && dodgeCd <= 0) { dodgeCd = 2.2f; facing = Rng.Chance(.5f) ? facing : -facing; rollT = .4f; puppet.Play("dodge", 14, false, true); }
        }
        void Burn(float dt) { if (phase < 2) return; fireT -= dt; foreach (var f in fires) { if (Rng.Chance(dt * 16)) { Particles.I.Dot(f + new Vector2(Rng.Range(-16, 16), 2), new Vector2(Rng.Range(-8, 8), Rng.Range(30, 90)), Rng.Range(.4f, .9f), Rng.Range(2, 4), Rng.Chance(.5f) ? new Color(1, .7f, .25f) : new Color(.95f, .35f, .12f), -30, true, false); } if (!P.dead && Mathf.Abs(P.body.pos.x - f.x) < 17 && P.body.pos.y - f.y < 20 && fireT <= 0) { fireT = .5f; P.TakeHit(new Hit { damage = 6, dir = Vector2.up, point = P.body.pos + Vector2.up * 10, source = this, kind = "fire", knock = 0 }); } } }
        protected override void OnPhase(int p) { Next("idle"); reloadT = 0; gun.loaded = ws.capacity; if (p == 2) { Say("You want this camp? HAVE IT BURNING!", 3.2f); AudioManager.I.Play("explosion", .6f); for (int i = 1; i <= 3; i++) { float x = arenaRect.xMin + arenaRect.width * i / 4f; var f = new Vector2(x, W.col.GroundY(x)); fires.Add(f); W.AddLight(f + Vector2.up * 20, 120, "fire", .4f, false); } } else { Say("Nobody walks away from my table!", 3); speedMul = 1.25f; } }
        public override void DrawFx(QuadBatch w, QuadBatch g, Sprite white) { if (fires.Count > 0 && !dead) { int k = (int)(Time.time * 9); foreach (var f in fires) for (int i = -1; i <= 1; i++) { var s = Art.Get("fire_" + ((k + i + 4) & 3)); w.Sprite(s, f + new Vector2(i * 10, -4), 0, 1, 1.25f, Color.white); g.Sprite(s, f + new Vector2(i * 10, -4), 0, 1, 1.25f, new Color(1, .7f, .4f, .5f)); } } base.DrawFx(w, g, white); }
    }

    /// <summary>Evangeline Marsh. Patience and deception: smoke, veiled doubles (only she glints), a tracked rifle shot, and darkness in phase two.</summary>
    public class Widow : BossActor
    {
        class Decoy { public Vector2 p; public int f; public bool real; public float a = 1; } readonly System.Collections.Generic.List<Decoy> decoys = new System.Collections.Generic.List<Decoy>(); float dark; public override void Setup(EnemyData d, Vector2 p, float w, string tag, int face) { base.Setup(d, p, w, tag, face); title = "THE WIDOW"; phases = 3; body.halfW = 7; }
        protected override void Think(float dt)
        {
            float ad = Mathf.Abs(DistX); LightManager.I.overrideDark = Mathf.MoveTowards(Mathf.Max(0, LightManager.I.overrideDark), dark, dt * .8f);
            switch (state)
            {
                case "idle": crouching = false; AimAtPlayer(200, dt); moveX = ad < 150 ? -facing * data.walkSpeed * 1.5f : 0; if (gun.loaded <= 0) { gun.loaded = ws.capacity; AudioManager.I.PlayAt("reload_end", body.pos); } if (st > 1f - phase * .15f) { float r = Rng.Value; if (ad < 70 || r < .42f) Next("vanish"); else if (r < .75f) Next("snipe"); else Next("stance"); } break;
                case "snipe": moveX = 0; crouching = true; AimAtPlayer(st < .75f ? 130 : 12, dt, .1f); if (After(.01f, 0)) AudioManager.I.PlayAt("cock", body.pos, .7f); if (After(.8f, 1)) AudioManager.I.PlayAt("glint", body.pos); if (After(1.02f, 2)) Shoot(.3f); if (phase > 1 && step == 3 && st < 1.5f) AimAtPlayer(160, dt); if (phase > 1 && After(1.55f, 3)) Shoot(.5f); if (st > (phase > 1 ? 1.9f : 1.5f)) Next("idle"); break;
                case "stance": moveX = 0; if (After(.01f, 0)) { Say("Shoot. I'll wait."); } AimAtPlayer(300, dt); if (st > 2f) Next("vanish"); break;
                case "vanish": moveX = 0; if (After(.01f, 0)) { Smoke(body.pos); AudioManager.I.PlayAt("throw", body.pos); puppet.alpha = 0; untargetable = true; MakeDecoys(2 + phase); } if (st > .5f && step == 1) { step = 2; foreach (var q in decoys) Smoke(q.p); } if (step == 2 && st > 1.9f - phase * .2f) { step = 3; Emerge(); } if (st > 2.5f) Next(Rng.Chance(.5f) ? "snipe" : "idle"); break;
            }
        }
        void Smoke(Vector2 p) { for (int i = 0; i < 12; i++) Particles.I.Puff(p + new Vector2(Rng.Range(-10, 10), Rng.Range(0, 56)), new Vector2(Rng.Range(-40, 40), Rng.Range(-4, 22)), Rng.Range(.5f, 1.1f), Rng.Range(.7f, 1.2f), new Color(.5f, .46f, .6f, .8f)); }
        void MakeDecoys(int n) { decoys.Clear(); int real = Rng.Range(0, n); for (int i = 0; i < n; i++) { float x = Mathf.Lerp(arenaRect.xMin + 40, arenaRect.xMax - 40, (i + .5f + Rng.Range(-.25f, .25f)) / n); if (Mathf.Abs(x - P.body.pos.x) < 50) x += x < P.body.pos.x ? -50 : 50; x = Mathf.Clamp(x, arenaRect.xMin + 20, arenaRect.xMax - 20); decoys.Add(new Decoy { p = new Vector2(x, W.col.GroundY(x)), real = i == real, f = P.body.pos.x > x ? 1 : -1 }); } foreach (var q in decoys) if (q.real) { body.pos = q.p; facing = q.f; } untargetable = false; }
        void Emerge() { puppet.alpha = 1; untargetable = false; foreach (var q in decoys) if (!q.real) Smoke(q.p); decoys.Clear(); aimWorld = facing > 0 ? 0 : 180; AimAtPlayer(3600, 1); Shoot(1.4f); if (phase == 3 && gun.loaded > 0) { Shoot(2.2f, 5 * facing); } }
        public override void TakeHit(Hit h)
        {
            if (state == "vanish" && decoys.Count > 0) { h.damage *= 1.7f; puppet.alpha = 1; foreach (var q in decoys) if (!q.real) Smoke(q.p); decoys.Clear(); Say("...sharp eyes."); stagger = .8f; base.TakeHit(h); if (!dead) Next("idle"); return; }
            if (state == "stance" && introDone && !h.explosive && h.kind != "knife") { Say("Too eager."); AudioManager.I.PlayAt("ricochet", body.pos); h.damage *= .25f; base.TakeHit(h); if (dead) return; AimAtPlayer(3600, 1); if (gun.loaded <= 0) gun.loaded = 2; Shoot(.4f); Next("idle"); return; } base.TakeHit(h);
        }
        protected override void OnPhase(int p) { decoys.Clear(); puppet.alpha = 1; untargetable = false; if (p == 2) { dark = .8f; AudioManager.I.Play("glass", .8f); Say("Let's see you without your light.", 3); } else Say("He held my hand when he died. Did you know that?", 4); Next("vanish"); }
        public override void Die(Hit h) { LightManager.I.overrideDark = -1; puppet.alpha = 1; base.Die(h); }
        protected override void Animate() { base.Animate(); if (state == "vanish" && step < 3) puppet.Play("stance", 5); }
        // decoys live on the character atlas, so each gets its own renderer instead of a quad in the effects batch
        readonly System.Collections.Generic.List<SpriteRenderer> ghosts = new System.Collections.Generic.List<SpriteRenderer>();
        void Ghost(int i, Sprite s, Vector2 p, int f)
        {
            while (ghosts.Count <= i) { var o = new GameObject("Decoy"); o.transform.SetParent(transform.parent, false); var n = o.AddComponent<SpriteRenderer>(); n.sharedMaterial = Art.SpriteMat; n.sortingOrder = 100; ghosts.Add(n); }
            var r = ghosts[i]; r.enabled = true; r.sprite = s; r.color = new Color(.62f, .56f, .78f, .92f); r.transform.position = p; r.transform.localScale = new Vector3(f, 1, 1);
        }
        void OnDestroy() { foreach (var r in ghosts) if (r != null) Destroy(r.gameObject); }
        public override void DrawFx(QuadBatch w, QuadBatch g, Sprite white)
        {
            foreach (var r in ghosts) r.enabled = false;
            if (state == "vanish" && step == 2) { var c = Art.Clip("widow", "stance"); int fr = (int)(Time.time * 5); int i = 0; foreach (var q in decoys) { Ghost(i, c[(fr + i * 2) % c.Length], q.p, q.f); if (q.real && Mathf.Sin(Time.time * 9) > .2f) g.Sprite(Art.Get("glint"), q.p + new Vector2(q.f * 18, 34), Time.time * 60, 1.2f, 1.2f, new Color(1, .9f, .7f, 1)); i++; } }
            if (state == "snipe" && step < 3 && !dead) { var m = puppet.Muzzle(puppet.aimAngle); float wa = facing > 0 ? puppet.aimAngle : 180 - puppet.aimAngle; var d = Gun.Dir(wa); w.Line(m, m + d * 700, .8f, white, new Color(.9f, .2f, .4f, .2f + .5f * Mathf.Min(1, st))); g.Line(m, m + d * 700, .8f, white, new Color(.9f, .2f, .4f, .3f)); }
        }
    }

    /// <summary>Ezekiel Moss. Bell-timed volleys, a shovel, and coffins that open. His last phase is settled the old way: see BossDirector.</summary>
    public class Undertaker : BossActor
    {
        class Grave { public Vector2 p; public float t; public bool open; } readonly System.Collections.Generic.List<Grave> graves = new System.Collections.Generic.List<Grave>(); int bell; public bool awaitingDuel; public override void Setup(EnemyData d, Vector2 p, float w, string tag, int face) { base.Setup(d, p, w, tag, face); title = "THE UNDERTAKER"; phases = 3; body.height = 78; }
        protected override void Think(float dt)
        {
            if (awaitingDuel) { moveX = 0; return; } float ad = Mathf.Abs(DistX); foreach (var q in graves) { q.t += dt; if (!q.open && q.t > 1.1f) { q.open = true; AudioManager.I.PlayAt("hit_wood", q.p); Particles.I.Dust(q.p, 7, 50); if (Adds < 3) W.SpawnEnemy("hollow", q.p + Vector2.up * 2, "adds"); } } graves.RemoveAll(q => q.t > 4);
            switch (state)
            {
                case "idle": moveX = ad > 120 ? facing * data.walkSpeed : 0; AimAtPlayer(220, dt); if (gun.loaded <= 0) gun.loaded = ws.capacity; if (st > 1f - phase * .12f) { float r = Rng.Value; if (ad < 60) Next("melee"); else if (r < .3f && Adds < 2) Next("raise"); else if (r < .65f) Next("toll"); else Next("walk"); } break;
                case "melee": moveX = 0; puppet.Play("melee", 5, false, st <= dt * 1.5f); if (After(.34f, 0)) { AudioManager.I.PlayAt("hit_metal", body.pos); if (ad < 66 && Mathf.Abs(P.body.pos.y - body.pos.y) < 50) P.TakeHit(new Hit { damage = 22, dir = new Vector2(facing, .5f), point = P.Center, source = this, melee = true, knock = 300, kind = "shovel" }); } if (st > .85f) Next("idle"); break;
                case "raise": moveX = 0; if (After(.1f, 0)) { Say(Rng.Pick(new[] { "Up, now. You're still owing.", "I never bury a man I can use.", "Rise and work it off." })); AudioManager.I.PlayAt("laugh", body.pos); int n = phase; for (int i = 0; i < n; i++) { float x = Mathf.Clamp(P.body.pos.x + Rng.Range(-170, 170), arenaRect.xMin + 30, arenaRect.xMax - 30); graves.Add(new Grave { p = new Vector2(x, W.col.GroundY(x)) }); } } if (st > 1.6f) Next("idle"); break;
                case "toll": moveX = 0; AimAtPlayer(150, dt, .12f); int shots = 2 + phase; if (step < shots && st > .7f + step * .62f) { step++; AudioManager.I.Play("bell", .7f); Shoot(1.2f); if (phase > 1) { Shoot(1, 9); Shoot(1, -9); gun.loaded = Mathf.Max(gun.loaded, 1); } } if (st > 1f + shots * .62f) Next("idle"); break;
                case "walk": moveX = facing * data.walkSpeed * 1.8f; AimAtPlayer(220, dt); puppet.alpha = .55f + .3f * Mathf.Sin(st * 9); if (ad < 64) { puppet.alpha = 1; Next("melee"); } if (st > 2) { puppet.alpha = 1; Next("toll"); } break;
            }
        }
        public void SkipToDuel() { hp = maxHp * .3f; phase = 3; OnPhase(3); }
        protected override void OnPhase(int p) { puppet.alpha = 1; if (p == 2) { Say("Every plot in this yard is paid for. Yours most of all.", 3.4f); State.weather = "fog"; State.weatherLeft = 200; Next("raise"); } else { awaitingDuel = true; Next("idle"); untargetable = true; graves.Clear(); foreach (var a in W.actors) if (a is EnemyActor e && e.HasTag("adds") && !e.dead) e.TakeHit(new Hit { damage = 999, dir = Vector2.up, source = this }); GameManager.I.bosses.BeginFinalDuel(this); } }
        public override void DrawFx(QuadBatch w, QuadBatch g, Sprite white) { foreach (var q in graves) { float k = Mathf.Clamp01(q.t / 1.0f); w.Sprite(Art.Get(q.open ? "coffin_open" : "coffin"), q.p + new Vector2(0, -60 * (1 - k)), q.open ? 0 : Mathf.Sin(q.t * 40) * 2, 1, 1, new Color(1, 1, 1, Mathf.Clamp01(4 - q.t))); g.Sprite(Art.Get("glow_s"), q.p + Vector2.up * 8, 0, 2, .8f, new Color(.4f, .95f, .8f, .5f * (1 - k * .5f))); } }
    }
}
