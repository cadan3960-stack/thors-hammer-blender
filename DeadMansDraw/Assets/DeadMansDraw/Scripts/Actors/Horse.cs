using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>The player's horse: follows when called, carries you at a gallop while stamina lasts, and bonds with care.</summary>
    public class Horse : Actor
    {
        SpriteRenderer r; float animT, stamina = 100, hoofT, idleT; string anim = "idle"; public bool ridden; bool called; HorseState H { get { return State.horse; } } public float Stamina { get { return stamina; } } public float MaxStamina { get { return 80 + H.stamina * 25 + H.bond * .3f; } } int lastF;
        public override Rect Hitbox { get { return new Rect(0, -9999, 1, 1); } }
        public static Horse Create(Transform root, Vector2 p)
        {
            var g = new GameObject("Horse"); g.transform.SetParent(root, false); var h = g.AddComponent<Horse>(); h.team = Team.Civilian; h.untargetable = true; h.body.height = 60; h.body.halfW = 12; h.r = g.AddComponent<SpriteRenderer>(); h.r.sharedMaterial = Art.SpriteMat; h.r.sortingOrder = 92; h.Place(p, 1); h.stamina = h.MaxStamina; h.displayName = h.H.name;
            h.W.AddInteract(new Interactable { radius = 34, priority = 0, dynamicLabel = () => h.ridden ? "" : "Ride " + h.H.name, enabled = () => !h.ridden, use = h.Mount, go = g }); return h;
        }
        public void Call() { called = true; idleT = 0; AudioManager.I.PlayAt("neigh", body.pos, .5f); }
        public void Mount() { if (W.level.interior) return; ridden = true; var p = W.player; p.mounted = true; p.combat.Holster(true); p.crouching = false; p.facing = facing; AudioManager.I.Play("step_wood1"); H.bond = Mathf.Min(100, H.bond + .5f); GameEvents.RaiseProgress("event", "mount"); }
        public void Dismount() { ridden = false; var p = W.player; p.mounted = false; p.puppet.offset = Vector2.zero; p.puppet.spin = 0; p.body.pos = body.pos + new Vector2(-facing * 8, 10); p.body.vel = new Vector2(0, 90); p.body.grounded = false; p.puppet.Play("land", 10, false); }
        public override void Tick(float dt)
        {
            foreach (var i in W.interact) if (i.go == gameObject) i.pos = body.pos; H.level = W.level.id; H.x = body.pos.x; float want = 0; var p = W.player; float baseV = 190 + H.speed * 22;
            if (ridden)
            {
                bool ctl = GameManager.I.PlayerHasControl && !p.dead; float mx = ctl ? GameInput.MoveX : 0; bool gallop = Mathf.Abs(mx) > .2f && !GameInput.Held(Act.Run) && stamina > 2; if (mx != 0) facing = (int)Mathf.Sign(mx); want = Mathf.Abs(mx) < .2f ? 0 : facing * (gallop ? baseV + (GameInput.Held(Act.Dodge) && stamina > 10 ? 70 : 0) : 84); float drain = Mathf.Abs(body.vel.x) > 130 ? (GameInput.Held(Act.Dodge) ? 15 : 5) : -14; stamina = Mathf.Clamp(stamina - drain * dt, 0, MaxStamina); if (ctl && GameInput.Down(Act.Jump) && body.grounded) { body.vel.y = 345; AudioManager.I.PlayAt("hoof", body.pos); } if (ctl && (GameInput.Down(Act.Interact) || GameInput.Down(Act.Crouch) && Mathf.Abs(body.vel.x) < 20 || GameInput.Down(Act.Horse))) { Dismount(); GameInput.Consume(Act.Interact); }
            }
            else { stamina = Mathf.Min(MaxStamina, stamina + 16 * dt); float dx = p.body.pos.x - body.pos.x; if (called) { if (Mathf.Abs(dx) > 50) { facing = dx > 0 ? 1 : -1; want = facing * (Mathf.Abs(dx) > 160 ? baseV : 80); if (body.blocked && body.grounded) body.vel.y = 330; } else called = false; } else { idleT += dt; } }
            body.vel.x = Mathf.MoveTowards(body.vel.x, want, (Mathf.Abs(want) > Mathf.Abs(body.vel.x) ? 300 : 460) * dt); Physics(dt); float sp = Mathf.Abs(body.vel.x); anim = !body.grounded ? "gallop" : sp > 120 ? "gallop" : sp > 8 ? "walk" : idleT % 16 > 9 && !ridden ? "graze" : "idle"; animT += dt * (anim == "gallop" ? 7 + sp / 32 : anim == "walk" ? 4 + sp / 12 : 1.6f); var c = Art.Clip("horse_" + H.coat, anim); int f = (int)animT % c.Length; if (!body.grounded) f = 1; r.sprite = c[f]; r.flipX = facing < 0; if (f != lastF) { lastF = f; if ((anim == "gallop" && (f == 1 || f == 2 || f == 5)) || anim == "walk" && f % 2 == 0) { AudioManager.I.PlayAt("hoof", body.pos, anim == "gallop" ? .5f : .25f, Rng.Range(.9f, 1.15f)); if (anim == "gallop") Particles.I.Dust(body.pos - new Vector2(facing * 16, 0), 2, 26); } }
            if (ridden) { p.facing = facing; p.body.pos = body.pos; p.body.vel = body.vel; p.body.grounded = body.grounded; p.puppet.offset = new Vector2(-2 * facing, 32 + (anim == "gallop" ? Mathf.Sin(animT * .8f) * 2.5f : 0)); p.puppet.Play("ride", anim == "gallop" ? 11 : 3); p.puppet.armed = p.combat.drawn; p.Sync(); GameEvents.RaiseNoise(body.pos, sp > 120 ? 130 : 30); }
        }
        public override void TakeHit(Hit h) { }
    }
}
