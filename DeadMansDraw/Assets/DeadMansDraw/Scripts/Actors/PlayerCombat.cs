using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Aiming (mouse, stick or assisted), firing, per-round reloading, switching, throwables and consumables.</summary>
    public class PlayerCombat : MonoBehaviour
    {
        PlayerController p; public bool drawn; public float aimWorld, bloom, cool, switchT, idleT, drawT; bool reloading; float reloadT, reloadStep; bool reloadStarted; WeaponStats stats; int statsFor = -1; public float throwCd; public Vector2 aimPoint; bool freeAim; Actor assist; public float hitMark; public bool hitKill; bool fireLatch;
        GameState S { get { return GameManager.I.state; } } public WeaponInstance Gun_ { get { return S.Equipped; } } public bool Reloading { get { return reloading; } } public float ReloadProgress { get { return reloading ? reloadT : 0; } }
        public WeaponStats Stats { get { if (statsFor != S.equipped) Refresh(); return stats; } }
        public bool Aiming { get { return drawn && GameManager.I.PlayerHasControl && GameInput.Held(Act.Aim); } }
        public bool ControlsFacing { get { return drawn && (freeAim || Aiming || idleT < .7f) && !p.rolling; } }
        public float Spread { get { float s = Stats.spread * (Aiming ? .5f : 1) * (p.crouching ? .75f : 1) * (p.steadyT > 0 ? .6f : 1) + bloom; if (!p.body.grounded && !p.mounted) s += 5; s += Mathf.Abs(p.body.vel.x) / 60 / Stats.handling; return s; } }
        public void Init(PlayerController pc) { p = pc; GameEvents.ActorHit += (a, h) => { if (h.source == p && a != p) { hitMark = .16f; hitKill = a.dead || a.hp <= 0; S.shotsHit++; } }; }
        public void Refresh() { statsFor = S.equipped; if (Gun_ == null) return; stats = WeaponStats.Of(Gun_, S); Gun_.loaded = Mathf.Min(Gun_.loaded, stats.capacity); p.puppet.SetWeapon(Gun_); }
        public void ResetState() { reloading = false; drawn = false; bloom = 0; cool = 0; switchT = 0; Refresh(); p.puppet.reloadT = -1; }
        public int Reserve { get { return Gun_ == null ? 0 : S.Count(Database.Weapons[Gun_.id].ammo); } }
        public void Holster(bool instant = false) { if (!drawn) return; drawn = false; CancelReload(); AudioManager.I.Play("holster", .5f); if (!instant && p.body.grounded && !p.mounted) p.Act("interact", .22f); }
        public void DrawGun() { if (drawn || Gun_ == null) return; drawn = true; drawT = Mathf.Max(.06f, Stats.draw * .45f); cool = Mathf.Max(cool, drawT); idleT = 0; AudioManager.I.Play("draw", .6f); }
        public void CancelReload() { reloading = false; p.puppet.reloadT = -1; }
        public void Switch(int dir) { if (S.weapons.Count < 2) return; CancelReload(); S.equipped = (S.equipped + dir + S.weapons.Count) % S.weapons.Count; switchT = .28f; cool = Mathf.Max(cool, .3f / Mathf.Max(.5f, Database.Weapons[Gun_.id].handling)); Refresh(); AudioManager.I.Play("holster", .5f); drawn = true; idleT = 0; }
        void Aim(float dt)
        {
            var sh = p.puppet.Shoulder; freeAim = false; float want = p.facing > 0 ? 0 : 180; assist = null;
            if (GameInput.UsingInjectedAim) { var d = GameInput.InjectedAim - sh; want = Mathf.Atan2(d.y, d.x) * Mathf.Rad2Deg; freeAim = true; aimPoint = GameInput.InjectedAim; }
            else if (GameInput.UsingPad) { if (GameInput.RStick.sqrMagnitude > 0) { want = Mathf.Atan2(GameInput.RStick.y, GameInput.RStick.x) * Mathf.Rad2Deg; freeAim = true; } want = Assist(sh, want, 16 + 14 * SettingsManager.S.aimAssist); aimPoint = sh + Gun.Dir(want) * 150; }
            else if (GameInput.MouseIdle < 4 || GameInput.Held(Act.Aim)) { aimPoint = CameraManager.I.UiToWorld(CameraManager.I.ScreenToUi(GameInput.MouseScreen)); var d = aimPoint - sh; want = Mathf.Atan2(d.y, d.x) * Mathf.Rad2Deg; freeAim = true; }
            else { want = Assist(sh, want, 34); aimPoint = sh + Gun.Dir(want) * 150; }
            if (drawn && freeAim && !p.rolling && !p.mounted) p.facing = Mathf.Abs(Mathf.DeltaAngle(0, want)) < 90 ? 1 : -1; if (!freeAim || p.mounted) { float l = Mathf.Clamp(Gun.Local(want, p.facing), -80, 80); want = p.facing > 0 ? l : 180 - l; }
            aimWorld = want; p.puppet.aimAngle = Mathf.MoveTowards(p.puppet.aimAngle, Mathf.Clamp(Gun.Local(want, p.facing), -82, 86), dt * 1100);
        }
        float Assist(Vector2 from, float want, float cone) { float best = cone, outA = want; foreach (var a in p.W.actors) { if (a == p || a.dead || a.untargetable || (a.team != Team.Outlaw && a.team != Team.Beast && !(a.team == Team.Law && S.wanted > 0))) continue; if (a is EnemyActor e && e.surrendered) continue; var d = a.Center - from; if (d.magnitude > 420) continue; float an = Mathf.Atan2(d.y, d.x) * Mathf.Rad2Deg, df = Mathf.Abs(Mathf.DeltaAngle(want, an)); if (df < best) { best = df; outA = an; assist = a; } } return outA; }
        public void Tick(float dt, bool mounted)
        {
            if (statsFor != S.equipped) Refresh(); cool -= dt; switchT -= dt; throwCd -= dt; hitMark -= dt; drawT -= dt; bloom = Mathf.MoveTowards(bloom, 0, dt * 9 * Stats.handling); if (drawn) idleT += dt; bool ctl = p.controllable && GameManager.I.PlayerHasControl && !p.climbing; Aim(dt); if (!ctl) { fireLatch = true; return; } bool gunOk = Gun_ != null && (!p.W.level.safe || p.W.InCombat || p.W.level.id.StartsWith("range"));
            if (GameInput.Down(Act.NextWeapon)) Switch(1); if (GameInput.Down(Act.PrevWeapon)) Switch(-1); if (GameInput.Down(Act.Draw)) { if (drawn) Holster(); else if (gunOk) DrawGun(); } if (drawn && !gunOk) Holster(); if (drawn && idleT > 9 && !p.W.InCombat) Holster();
            if (!GameInput.Held(Act.Fire)) fireLatch = false; if (GameInput.Held(Act.Aim) && gunOk) { DrawGun(); idleT = Mathf.Min(idleT, .5f); }
            if (GameInput.Down(Act.Use)) InventoryManager.UseQuick(); if (GameInput.Down(Act.Throw) && throwCd <= 0 && !p.rolling) Throw();
            if (GameInput.Down(Act.Fire) || (GameInput.Held(Act.Fire) && !fireLatch && cool <= 0 && Gun_ != null && Gun_.loaded > 0 && idleT < 3))
            {
                if (!gunOk) { if (GameInput.Down(Act.Fire) && p.W.level.safe) GameEvents.RaiseToast("House rules", "Keep it holstered in here."); } else if (!drawn) { DrawGun(); } else if (p.rolling) { } else if (cool <= 0) Fire();
            }
            if (GameInput.Down(Act.Reload) && drawn) StartReload(); if (GameInput.Down(Act.Reload) && !drawn && gunOk) { DrawGun(); StartReload(); } if (reloading) Reload(dt);
        }
        void Fire()
        {
            if (Gun_.loaded <= 0) { if (reloading) return; AudioManager.I.Play("dry", .7f); cool = .25f; if (Reserve > 0) StartReload(); else if (GameInput.Down(Act.Fire)) GameEvents.RaiseToast("Out of ammunition", "Switch weapons or find more."); return; }
            CancelReload(); Gun_.loaded--; S.shotsFired++; idleT = 0; float world = p.facing > 0 ? p.puppet.aimAngle : 180 - p.puppet.aimAngle; Gun.Fire(p, Gun_, stats, world, Spread - stats.spread, 1, 1); bloom = Mathf.Min(14, bloom + stats.recoil * .55f); cool = stats.interval; CameraManager.I.AddShake(.13f + stats.recoil / 50); if (!p.body.grounded || Database.Weapons[Gun_.id].kind == WeaponKind.Shotgun) p.body.vel.x -= p.facing * stats.recoil * 5; ReputationManager.ShotFired(p.body.pos);
        }
        public void StartReload() { if (reloading || Gun_ == null || Gun_.loaded >= stats.capacity || Reserve <= 0 || p.rolling) return; reloading = true; reloadT = 0; reloadStarted = false; reloadStep = 0; AudioManager.I.Play("cock", .5f); }
        void Reload(float dt)
        {
            reloadT += dt; p.puppet.reloadT = reloadT; idleT = 0; if (!reloadStarted) { if (reloadT >= stats.reloadStart) { reloadStarted = true; if (Database.Weapons[Gun_.id].kind == WeaponKind.Revolver) for (int i = 0; i < 3; i++) Particles.I.Casing(p.puppet.Shoulder, p.facing); } return; }
            reloadStep += dt; if (reloadStep < stats.reloadPer) return; reloadStep = 0; var d = Database.Weapons[Gun_.id]; int n = d.breakAction ? stats.capacity - Gun_.loaded : 1; n = Mathf.Min(n, Reserve); InventoryManager.Remove(d.ammo, n); Gun_.loaded += n; AudioManager.I.Play("reload", .55f, Rng.Range(.95f, 1.08f)); if (Gun_.loaded >= stats.capacity || Reserve <= 0) { CancelReload(); AudioManager.I.Play("reload_end", .6f); cool = .12f; }
        }
        void Throw()
        {
            string it = S.throwable; if (S.Count(it) <= 0) { it = it == "knife" ? "dynamite" : "knife"; if (S.Count(it) <= 0) { AudioManager.I.Play("ui_error", .5f); return; } S.throwable = it; } if (p.W.level.safe && !p.W.InCombat) return; InventoryManager.Remove(it, 1); throwCd = .5f; CancelReload(); AudioManager.I.Play("throw", .6f); if (p.body.grounded && !p.mounted) p.Act("throw", .22f); var from = p.puppet.Shoulder + new Vector2(p.facing * 10, 4); var dir = Gun.Dir(aimWorld); float dmg = Database.Items[it].damage;
            if (it == "dynamite") { var v = freeAim ? Lob(from, aimPoint, 620) : new Vector2(p.facing * 250, 190); p.W.shots.Spawn(p, from, v, dmg, 9999, "dynamite"); AudioManager.I.Play("fuse", .5f); } else { var q = p.W.shots.Spawn(p, from, dir * 560 + new Vector2(0, 26), dmg, 420, "knife"); q.knock = 50; } idleT = 0;
        }
        public static Vector2 Lob(Vector2 a, Vector2 b, float g) { var d = b - a; float t = Mathf.Clamp(Mathf.Abs(d.x) / 300, .35f, .95f); var v = new Vector2(d.x / t, d.y / t + .5f * g * t); return Vector2.ClampMagnitude(v, 560); }
        public void DrawFx(QuadBatch w, QuadBatch g, Sprite white)
        {
            if (!drawn || p.dead || !GameManager.I.PlayerHasControl || reloading) return; if (Aiming || GameInput.UsingPad) { var m = p.puppet.Muzzle(p.puppet.aimAngle); float wa = p.facing > 0 ? p.puppet.aimAngle : 180 - p.puppet.aimAngle; var d = Gun.Dir(wa); float len = 200; if (p.W.col.Ray(m, m + d * len, out float t, out _, p.body.pos.x)) len *= t; for (float q = 10; q < len; q += 12) w.Line(m + d * q, m + d * (q + 4), 1, white, new Color(1, .9f, .7f, .34f * (1 - q / 210))); }
        }
    }
}
