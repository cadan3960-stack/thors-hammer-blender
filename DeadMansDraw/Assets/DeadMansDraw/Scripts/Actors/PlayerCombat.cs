using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Straight-ahead shooting, firing, per-round reloading, switching, throwables and consumables.</summary>
    public class PlayerCombat : MonoBehaviour
    {
        PlayerController p; public bool drawn; public float aimWorld, cool, switchT, idleT, drawT; bool reloading; float reloadT, reloadStep; bool reloadStarted; WeaponStats stats; int statsFor = -1; public float throwCd; public Vector2 aimPoint; Actor assist; public float hitMark; public bool hitKill; bool fireLatch;
        GameState S { get { return GameManager.I.state; } } public WeaponInstance Gun_ { get { return S.Equipped; } } public bool Reloading { get { return reloading; } } public float ReloadProgress { get { return reloading ? reloadT : 0; } }
        public WeaponStats Stats { get { if (statsFor != S.equipped) Refresh(); return stats; } }
        public bool Aiming { get { return drawn && GameManager.I.PlayerHasControl && GameInput.Held(Act.Aim); } }
        /// <summary>Holding the steady button keeps him facing the same way while he backs off.</summary>
        public bool ControlsFacing { get { return Aiming && !p.rolling; } }
        public void Init(PlayerController pc) { p = pc; GameEvents.ActorHit += (a, h) => { if (h.source == p && a != p) { hitMark = .16f; hitKill = a.dead || a.hp <= 0; S.shotsHit++; } }; }
        public void Refresh() { statsFor = S.equipped; if (Gun_ == null) return; stats = WeaponStats.Of(Gun_, S); Gun_.loaded = Mathf.Min(Gun_.loaded, stats.capacity); p.puppet.SetWeapon(Gun_); }
        public void ResetState() { reloading = false; drawn = false; cool = 0; switchT = 0; Refresh(); p.puppet.reloadT = -1; }
        public int Reserve { get { return Gun_ == null ? 0 : S.Count(Database.Weapons[Gun_.id].ammo); } }
        public void Holster(bool instant = false) { if (!drawn) return; drawn = false; CancelReload(); AudioManager.I.Play("holster", .5f); if (!instant && p.body.grounded && !p.mounted) p.Act("interact", .22f); }
        public void DrawGun() { if (drawn || Gun_ == null) return; drawn = true; drawT = Mathf.Max(.06f, Stats.draw * .45f); cool = Mathf.Max(cool, drawT); idleT = 0; AudioManager.I.Play("draw", .6f); }
        public void CancelReload() { reloading = false; p.puppet.reloadT = -1; }
        public void Switch(int dir) { if (S.weapons.Count < 2) return; CancelReload(); S.equipped = (S.equipped + dir + S.weapons.Count) % S.weapons.Count; switchT = .28f; cool = Mathf.Max(cool, .3f / Mathf.Max(.5f, Database.Weapons[Gun_.id].handling)); Refresh(); AudioManager.I.Play("holster", .5f); drawn = true; idleT = 0; }
        /// <summary>The gun always points straight ahead. What this picks is the height a shot leaves for, so anybody in front, on a roof or in a ditch, can be hit without aiming.</summary>
        void Aim(float dt)
        {
            assist = Ahead(p.facing); crate = assist == null ? CrateAhead() : null; aimWorld = p.facing > 0 ? 0 : 180; p.puppet.aimAngle = Mathf.MoveTowards(p.puppet.aimAngle, 0, dt * 1100);
            aimPoint = assist != null ? assist.Center : crate != null ? crate.r.center : p.puppet.Shoulder + new Vector2(p.facing * 150, 0);
        }
        /// <summary>The nearest enemy on that side with a clear line to him. Men already fighting come before men who are not.</summary>
        public Actor Ahead(int side)
        {
            var from = p.puppet.Shoulder; Actor best = null; float bs = 1e9f; foreach (var a in p.W.actors)
            {
                float dx = (a.body.pos.x - p.body.pos.x) * side; if (dx < 4 || dx > Reach || a == p || a.dead || a.untargetable) continue; if (a.team != Team.Outlaw && a.team != Team.Beast && !(a.team == Team.Law && S.wanted > 0)) continue; var e = a as EnemyActor; if (e != null && e.surrendered) continue;
                float dy = a.Center.y - from.y; if (Mathf.Abs(dy) > dx * .95f + 26) continue; float s = dx + Mathf.Abs(dy) * 1.3f - (e != null && e.Engaged ? 70 : 0) + (a is Animal && a.displayName == "Deer" ? 60 : 0); if (s < bs && p.W.col.Clear(from, a.Center)) { bs = s; best = a; }
            }
            return best;
        }
        const float Reach = 430; Box crate; Box CrateAhead() { foreach (var b in p.W.col.boxes) if (b.tag == "tntcrate" && (b.r.center.x - p.body.pos.x) * p.facing > 30 && (b.r.center.x - p.body.pos.x) * p.facing < 300 && Mathf.Abs(b.r.center.y - p.body.pos.y) < 90) return b; return null; }
        public Actor Target { get { return assist; } }
        /// <summary>World angle of the next shot: level whenever a level shot would hit.</summary>
        float ShotAngle()
        {
            var m = p.puppet.Muzzle(0); float flat = p.facing > 0 ? 0 : 180; if (assist == null && crate == null) return flat; var hb = assist != null ? assist.Hitbox : crate.r; var at = assist != null ? assist.Center + assist.body.vel * (Vector2.Distance(m, assist.Center) / Mathf.Max(200, stats.speed)) * (assist.body.grounded ? 1 : .6f) : crate.r.center; float dx = (at.x - m.x) * p.facing; if (dx < 12) return flat;
            if (m.y > hb.yMin + 6 && m.y < hb.yMax - 3 && p.W.col.Clear(m, new Vector2(at.x, m.y))) return flat; float up = Mathf.Clamp(Mathf.Atan2(at.y - m.y, dx) * Mathf.Rad2Deg, -62, 62); return p.facing > 0 ? up : 180 - up;
        }
        public void Tick(float dt, bool mounted)
        {
            if (statsFor != S.equipped) Refresh(); cool -= dt; switchT -= dt; throwCd -= dt; hitMark -= dt; drawT -= dt; if (drawn) idleT += dt; bool ctl = p.controllable && GameManager.I.PlayerHasControl && !p.climbing; Aim(dt); if (!ctl) { fireLatch = true; return; } bool gunOk = Gun_ != null && (!p.W.level.safe || p.W.InCombat || p.W.level.id.StartsWith("range"));
            if (GameInput.Down(Act.NextWeapon)) Switch(1); if (GameInput.Down(Act.PrevWeapon)) Switch(-1); if (GameInput.Down(Act.Draw)) { if (drawn) Holster(); else if (gunOk) DrawGun(); } if (drawn && !gunOk) Holster(); if (drawn && idleT > 9 && !p.W.InCombat) Holster();
            if (!GameInput.Held(Act.Fire)) fireLatch = false; if (GameInput.Held(Act.Aim) && gunOk) { DrawGun(); idleT = Mathf.Min(idleT, .5f); }
            if (GameInput.Down(Act.Use)) InventoryManager.UseQuick(); if (GameInput.Down(Act.Throw) && throwCd <= 0 && !p.rolling) Throw();
            if (GameInput.Down(Act.Fire) || (GameInput.Held(Act.Fire) && !fireLatch && cool <= 0 && Gun_ != null && Gun_.loaded > 0 && idleT < 3))
            {
                if (!gunOk) { if (GameInput.Down(Act.Fire) && p.W.level.safe) GameEvents.RaiseToast("House rules", "Keep it holstered in here."); } else if (!drawn) { DrawGun(); } else if (p.rolling) { } else if (cool <= 0) Fire();
            }
            if (Difficulty.AutoFire && gunOk) AutoShoot(); if (GameInput.Down(Act.Reload) && drawn) StartReload(); if (GameInput.Down(Act.Reload) && !drawn && gunOk) { DrawGun(); StartReload(); } if (reloading) Reload(dt);
        }
        /// <summary>Touch play: no aiming and no tapping. He draws on an enemy in front of him, turns to one behind when standing still, and reloads or changes guns when he has to.</summary>
        void AutoShoot()
        {
            if (p.rolling || GameInput.Held(Act.Fire)) return; if (Hunted(assist) == null && GameInput.MoveX == 0 && !p.mounted && Hunted(Ahead(-p.facing)) != null) { p.facing = -p.facing; p.Sync(); Aim(0); }
            if (Hunted(assist) != null) { if (!drawn) { DrawGun(); return; } idleT = 0; if (cool > 0 || reloading) return; if (Gun_.loaded > 0) Fire(); else if (Reserve > 0) StartReload(); else for (int i = 1; i < S.weapons.Count; i++) { var w = S.weapons[(S.equipped + i) % S.weapons.Count]; if (w.loaded > 0 || S.Count(Database.Weapons[w.id].ammo) > 0) { Switch(i); break; } } }
            else if (drawn && !reloading && Gun_.loaded < stats.capacity && Reserve > 0 && idleT > 1) StartReload();
        }
        /// <summary>Only what is a danger or a target: outlaws and attacking animals in the picture, deer only on a hunt and never with buckshot, and the law only once it is shooting.</summary>
        Actor Hunted(Actor a) { if (a == null || !CameraManager.I.Visible(a.body.pos.x, 0) || a is Animal && a.displayName == "Deer" && !(stats.pellets <= 1 && MissionManager.CurrentObjective is Objective o && o.kind == ObjectiveKind.Hunt && o.target == "deer") || a is EnemyActor e && e.team == Team.Law && !e.Engaged) return null; return a; }
        void Fire()
        {
            if (Gun_.loaded <= 0) { if (reloading) return; AudioManager.I.Play("dry", .7f); cool = .25f; if (Reserve > 0) StartReload(); else if (GameInput.Down(Act.Fire)) GameEvents.RaiseToast("Out of ammunition", "Switch weapons or find more."); return; }
            CancelReload(); Gun_.loaded--; S.shotsFired++; idleT = 0; if (assist == null && GameInput.MoveX == 0 && !p.mounted && !Aiming && p.W.InCombat && Ahead(-p.facing) != null) { p.facing = -p.facing; p.Sync(); Aim(0); } /* standing still with the only enemy behind him, he turns to face it */ p.puppet.aimAngle = 0; bool eye = GameManager.I.sight.Active; Gun.Fire(p, Gun_, stats, ShotAngle(), eye ? -stats.spread * (stats.pellets > 1 ? .5f : 1) : stats.pellets > 1 ? 0 : -stats.spread * (Aiming || p.crouching ? .9f : .65f), eye ? 1.35f : 1, 1); cool = stats.interval * (p.steadyT > 0 ? .8f : 1); ReputationManager.ShotFired(p.body.pos);
        }
        public void StartReload() { if (reloading || Gun_ == null || Gun_.loaded >= stats.capacity || Reserve <= 0 || p.rolling) return; reloading = true; reloadT = 0; reloadStarted = false; reloadStep = 0; AudioManager.I.Play("cock", .5f); }
        void Reload(float dt)
        {
            reloadT += dt; p.puppet.reloadT = reloadT; idleT = 0; if (!reloadStarted) { if (reloadT >= stats.reloadStart) { reloadStarted = true; if (Database.Weapons[Gun_.id].kind == WeaponKind.Revolver) for (int i = 0; i < 3; i++) Particles.I.Casing(p.puppet.Shoulder, p.facing); } return; }
            reloadStep += dt; if (reloadStep < stats.reloadPer) return; reloadStep = 0; var d = Database.Weapons[Gun_.id]; int n = d.breakAction ? stats.capacity - Gun_.loaded : 1; n = Mathf.Min(n, Reserve); InventoryManager.Remove(d.ammo, n); Gun_.loaded += n; AudioManager.I.Play("reload", .55f, Rng.Range(.95f, 1.08f)); if (Gun_.loaded >= stats.capacity || Reserve <= 0) { CancelReload(); AudioManager.I.Play("reload_end", .6f); cool = .12f; }
        }
        void Throw()
        {
            string it = S.throwable; if (S.Count(it) <= 0) { it = it == "knife" ? "dynamite" : "knife"; if (S.Count(it) <= 0) { AudioManager.I.Play("ui_error", .5f); return; } S.throwable = it; } if (p.W.level.safe && !p.W.InCombat) return; InventoryManager.Remove(it, 1); throwCd = .5f; CancelReload(); AudioManager.I.Play("throw", .6f); if (p.body.grounded && !p.mounted) p.Act("throw", .22f); var from = p.puppet.Shoulder + new Vector2(p.facing * 10, 4); float dmg = Database.Items[it].damage;
            if (it == "dynamite") { var v = assist != null ? Lob(from, assist.body.pos + new Vector2(0, 8), 620) : new Vector2(p.facing * 250, 190); p.W.shots.Spawn(p, from, v, dmg, 9999, "dynamite"); AudioManager.I.Play("fuse", .5f); } else { var q = p.W.shots.Spawn(p, from, ((assist != null ? assist.Center : from + new Vector2(p.facing * 100, 0)) - from).normalized * 560 + new Vector2(0, 26), dmg, 420, "knife"); q.knock = 50; } idleT = 0;
        }
        public static Vector2 Lob(Vector2 a, Vector2 b, float g) { var d = b - a; float t = Mathf.Clamp(Mathf.Abs(d.x) / 300, .35f, .95f); var v = new Vector2(d.x / t, d.y / t + .5f * g * t); return Vector2.ClampMagnitude(v, 560); }
        public void DrawFx(QuadBatch w, QuadBatch g, Sprite white) { }
    }
}
