using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>A gatling gun anybody can stand behind. Six barrels, no patience: it fires as long as the trigger is held and has to cool when it glows.</summary>
    public class GunPost
    {
        public Vector2 pos; public SpriteRenderer r; public int dir = 1; public float heat; public bool jammed; float cool, held; PlayerController user; int nr; public bool Busy { get { return user != null; } }
        public static GunPost Create(Vector2 at, bool left)
        {
            var g = new GunPost { pos = at, dir = left ? -1 : 1, r = LevelBuilder.Prop("gatling", at, 46) }; g.r.flipX = left; WorldManager.I.AddInteract(new Interactable { pos = at, radius = 36, priority = 3, label = "Man the gatling", enabled = () => g.user == null, use = () => g.Take(WorldManager.I.player) }); return g;
        }
        void Take(PlayerController p) { user = p; p.post = this; held = 0; p.combat.Holster(true); AudioManager.I.Play("cock"); GameManager.I.Tip(Difficulty.Touch ? "It fires by itself. Jump to leave it." : GameInput.Label(Act.Fire) + " to fire, " + GameInput.Label(Act.Jump) + " to leave it.", 4); }
        public void Leave() { if (user == null) return; user.post = null; user = null; AudioManager.I.Play("holster", .5f); }
        public void Tick(float dt, bool ctl)
        {
            var p = user; var w = WorldManager.I; held += dt; cool -= dt; heat = Mathf.Max(0, heat - dt * (jammed ? .42f : .2f)); if (jammed && heat <= 0) jammed = false; float mx = ctl ? GameInput.MoveX : 0; if (Mathf.Abs(mx) > .3f) dir = (int)Mathf.Sign(mx); var t = p.combat.Ahead(dir); if (Difficulty.Touch && t == null && p.combat.Ahead(-dir) != null) { dir = -dir; t = p.combat.Ahead(dir); }
            r.flipX = dir < 0; p.facing = dir; p.body.pos = pos + new Vector2(-dir * 30, 0); p.body.vel = Vector2.zero; p.body.grounded = true; p.crouching = false; p.puppet.armed = false; p.puppet.Play("idle", 5); p.Sync(); if (ctl && held > .3f && (GameInput.Down(Act.Jump) || GameInput.Down(Act.Interact) || GameInput.Down(Act.Dodge))) { GameInput.Consume(Act.Jump); GameInput.Consume(Act.Interact); Leave(); return; }
            bool fire = ctl && !jammed && (GameInput.Held(Act.Fire) || Difficulty.AutoFire && t != null && CameraManager.I.Visible(t.body.pos.x, 0)); if (!fire || cool > 0) return; cool = .085f; heat += .021f; if (heat >= 1) { jammed = true; AudioManager.I.Play("dry"); UIManager.I.Float("Too hot!", pos + new Vector2(0, 70), UI.Red); }
            var m = pos + new Vector2(dir * 33, 34 + (nr++ % 3) * 1.5f); float a = dir > 0 ? 0 : 180; if (t != null) { var d = t.Center + t.body.vel * .12f - m; float up = Mathf.Clamp(Mathf.Atan2(d.y, Mathf.Abs(d.x)) * Mathf.Rad2Deg, -35, 35); a = dir > 0 ? up : 180 - up; } a += Rng.Range(-2.6f, 2.6f); var q = w.shots.Spawn(p, m, Gun.Dir(a) * 1050, 17, 760); q.knock = 30; q.pierce = 1; Particles.I.Muzzle(m, a, .8f); if (nr % 2 == 0) Particles.I.Casing(pos + new Vector2(0, 32), -dir); AudioManager.I.PlayAt("shot_rev", m, .75f, Rng.Range(1.12f, 1.25f)); GameEvents.RaiseNoise(pos, 700); CameraManager.I.AddShake(.03f);
        }
    }
}
