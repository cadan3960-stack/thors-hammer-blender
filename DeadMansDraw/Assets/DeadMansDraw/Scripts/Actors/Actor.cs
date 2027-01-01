using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Common body, health and presentation for everything alive.</summary>
    public abstract class Actor : MonoBehaviour
    {
        public readonly Body body = new Body(); public int facing = 1; public float hp = 100, maxHp = 100, invuln, hurtT, deadT, headT; public bool dead, crouching, expired, untargetable; public Team team; public Puppet puppet; public string key, displayName = "";
        protected float gravity = 900; string bark; float barkT; public string Bark { get { return barkT > 0 ? bark : null; } }
        public virtual Rect Hitbox { get { return body.Box(crouching ? 42 : body.height); } }
        public Vector2 Center { get { return new Vector2(body.pos.x, body.pos.y + (crouching ? 22 : body.height * .55f)); } }
        public WorldManager W { get { return WorldManager.I; } }
        public GameState State { get { return GameManager.I.state; } }
        public abstract void Tick(float dt);
        public virtual bool IsHostileTo(Actor a) { return false; }
        public virtual void OnNearMiss() { }
        public virtual void HearNoise(Vector2 p) { }
        public virtual void Removed() { }
        public virtual void DrawFx(QuadBatch w, QuadBatch g, Sprite white) { }
        public void Say(string s, float t = 2.6f) { if (string.IsNullOrEmpty(s)) return; bark = s; barkT = t; }
        public void Place(Vector2 p, int face) { body.pos = p; body.vel = Vector2.zero; body.grounded = true; facing = face == 0 ? 1 : face; Sync(); }
        protected void Physics(float dt) { body.vel.y -= (body.vel.y > 0 ? gravity : gravity * 1.25f) * dt; body.vel.y = Mathf.Max(body.vel.y, -760); W.col.Move(body, dt); Sync(); }
        protected void Common(float dt) { invuln = Mathf.Max(0, invuln - dt); hurtT = Mathf.Max(0, hurtT - dt); barkT -= dt; if (dead) deadT += dt; }
        public void Sync() { transform.position = new Vector3(Mathf.Round(body.pos.x), Mathf.Round(body.pos.y), 0); if (puppet != null) puppet.facing = facing; }
        public virtual void TakeHit(Hit h)
        {
            if (dead) return; if (invuln > 0) { OnNearMiss(); return; }
            hp -= h.damage; if (puppet != null) puppet.flash = 1; hurtT = .22f; body.vel.x += Mathf.Sign(h.dir.x) * h.knock; GameEvents.RaiseHit(this, h);
            if (!h.explosive) { Particles.I.Impact(h.point, h.dir, "flesh"); AudioManager.I.PlayAt(h.melee ? "punch" : "hit_flesh", h.point, .8f); } if (hp <= 0) Die(h);
        }
        public virtual void Die(Hit h) { dead = true; deadT = 0; hp = 0; GameEvents.RaiseKilled(this, h); }
        protected void Footstep(string anim, int f, float vol = .5f) { if ((anim.StartsWith("run") && (f == 0 || f == 4)) || (anim.StartsWith("walk") && (f == 0 || f == 4)) || (anim == "cwalk" && f == 0)) { bool wood = W.level.interior && W.level.darkness < .5f || body.ledge != null; AudioManager.I.PlayAt((wood ? "step_wood" : "step_dirt") + Rng.Range(1, 3), body.pos, vol * (anim.StartsWith("run") ? 1 : .5f)); if (!wood && anim.StartsWith("run")) Particles.I.Dust(body.pos - new Vector2(facing * 4, 0), 1, 12); } }
    }
}
