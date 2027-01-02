using System.Collections.Generic;
using UnityEngine;
namespace DeadMansDraw
{
    public struct Hit { public float damage, knock; public Vector2 dir, point; public Actor source; public bool melee, head, explosive; public string kind; }
    public class Projectile { public Vector2 p, v, start; public Actor owner; public Team team; public float damage, left, life, knock, rot, fuse, grav, range; public int pierce; public string kind; public bool live; public readonly List<Actor> hit = new List<Actor>(); }

    /// <summary>Swept bullets and thrown objects. Bullets are visible and dodgeable; nothing is instant-hit.</summary>
    public class ProjectileManager
    {
        readonly List<Projectile> pool = new List<Projectile>(); Sprite knife, dyn, card; public int Live { get { int n = 0; foreach (var p in pool) if (p.live) n++; return n; } }
        public Projectile Spawn(Actor owner, Vector2 p, Vector2 v, float damage, float range, string kind = "bullet")
        {
            Projectile q = null; foreach (var o in pool) if (!o.live) { q = o; break; } if (q == null) { q = new Projectile(); pool.Add(q); }
            q.p = q.start = p; q.v = v; q.owner = owner; q.team = owner != null ? owner.team : Team.Beast; q.damage = damage; q.left = q.range = range; q.kind = kind; q.live = true; q.life = 6; q.pierce = 0; q.knock = 60; q.rot = 0; q.fuse = kind == "dynamite" ? 1.35f : 0; q.grav = kind == "dynamite" || kind == "bottle" ? 620 : kind == "knife" ? 120 : 0; q.hit.Clear(); return q;
        }
        public void Clear() { foreach (var p in pool) p.live = false; }
        /// <summary>Is something about to hit this actor? Used by dodging enemies.</summary>
        public bool Threat(Actor a, float horizon) { foreach (var p in pool) if (p.live && Hostile(p, a) && Mathf.Sign(a.body.pos.x - p.p.x) == Mathf.Sign(p.v.x) && Mathf.Abs(a.body.pos.x - p.p.x) < Mathf.Abs(p.v.x) * horizon && Mathf.Abs(p.p.y - a.body.pos.y - 34) < 40) return true; return false; }
        public Projectile NearDynamite(Vector2 p, float r) { foreach (var q in pool) if (q.live && q.kind == "dynamite" && Vector2.Distance(q.p, p) < r) return q; return null; }
        static bool Hostile(Projectile p, Actor a) { if (a == p.owner || a.dead || a.untargetable) return false; if (p.owner == null) return true; if (p.owner.team == Team.Player) return !(a is Horse); return a.team != p.team && !(p.team == Team.Law && a.team == Team.Civilian) && !(a.team == Team.Civilian) && (a.team == Team.Player || p.owner.IsHostileTo(a)); }
        /// <param name="mine">How much quicker than the world the player's own shots run.</param>
        public void Tick(float all, WorldManager w, float mine = 1)
        {
            for (int i = 0; i < pool.Count; i++)
            {
                var p = pool[i]; if (!p.live) continue; float dt = p.owner != null && p.owner.team == Team.Player ? all * Mathf.Max(1, mine * 1.15f) : all; if (mine <= 1) dt = all; p.life -= dt; p.v.y -= p.grav * dt; var a = p.p; var b = a + p.v * dt; p.rot += (p.kind == "dynamite" ? 620 : p.kind == "knife" ? 900 : 0) * dt * Mathf.Sign(p.v.x);
                if (p.kind == "dynamite")
                {
                    p.fuse -= dt; if (Rng.Chance(dt * 40)) Particles.I.Dot(a + new Vector2(6, 6), new Vector2(Rng.Range(-20, 20), Rng.Range(10, 60)), .25f, 1.6f, new Color(1, .8f, .3f), 60, true, false); float g = w.col.FloorBelow(b.x, a.y) + 3; if (b.y < g) { b.y = g; p.v = new Vector2(p.v.x * .45f, -p.v.y * .3f); if (Mathf.Abs(p.v.y) < 40) p.v.y = 0; } p.p = b; if (p.fuse <= 0) { p.live = false; w.Explode(b, 74, p.damage, p.owner); } continue;
                }
                float best = 2; Actor target = null; if (w.col.Ray(a, b, out float tw, out Box box, p.owner != null && p.start == a ? p.owner.body.pos.x : p.owner != null ? p.owner.body.pos.x : float.NaN)) best = tw; else box = null;
                foreach (var t in w.actors) { if (!Hostile(p, t) || p.hit.Contains(t)) continue; if (t is NPCController && (w.InCombat || GameManager.I.range.Active)) continue; /* in a gunfight, bystanders keep their heads down */ if (t.invuln > 0 && t.team == Team.Player) { if (CollisionWorld.HitRect(a, b, t.Hitbox, out _)) t.OnNearMiss(); continue; } if (CollisionWorld.HitRect(a, b, t.Hitbox, out float u) && u < best) { best = u; target = t; } }
                var d = p.v.normalized; var at = a + (b - a) * Mathf.Min(1, best);
                if (target != null)
                {
                    p.hit.Add(target); bool head = at.y > target.Hitbox.yMax - 13 && p.kind != "pellet" && !(target is Animal); float fall = Mathf.Lerp(1, .45f, Mathf.Clamp01((p.range - p.left) / p.range * 1.3f - .3f)); var h = new Hit { damage = p.damage * fall * (head ? 1.75f : 1), dir = d, point = at, source = p.owner, head = head, kind = p.kind, knock = p.knock };
                    target.TakeHit(h); if (p.pierce-- <= 0) p.live = false; continue;
                }
                if (best <= 1)
                {
                    p.live = false; string m = box != null ? box.mat : "dirt"; Particles.I.Impact(at, d, m); AudioManager.I.PlayAt(m == "metal" ? "ricochet" : m == "wood" ? "hit_wood" : "hit_dirt", at, .5f); if (box != null && box.hp > 0) w.DamageBox(box, p.damage, p.owner); if (p.kind == "knife") w.DropItem("knife", 1, at - d * 6); if (p.kind == "bottle") { AudioManager.I.PlayAt("glass", at); }
                    continue;
                }
                p.left -= (b - a).magnitude; if (p.left <= 0 || p.life <= 0) { p.live = false; if (p.kind == "knife") w.DropItem("knife", 1, b); continue; } p.p = b;
            }
        }
        public void Draw(QuadBatch world, QuadBatch glow, Sprite white)
        {
            if (knife == null) { knife = Art.Get("knife"); dyn = Art.Get("dynamite"); card = Art.Get("card"); }
            foreach (var p in pool)
            {
                if (!p.live) continue; if (p.kind == "dynamite") { world.Sprite(dyn, p.p, p.rot, 1, 1, Color.white); continue; } if (p.kind == "knife") { world.Sprite(knife, p.p, p.rot, 1, 1, Color.white); continue; } if (p.kind == "card") { world.Sprite(card, p.p, Time.time * 900, 1, 1, Color.white); continue; }
                var d = p.v.normalized; float len = Mathf.Min(p.kind == "pellet" ? 14 : 24, (p.p - p.start).magnitude); bool foe = p.team != Team.Player; Color c = foe ? new Color(1, .62f, .42f, .95f) : new Color(1, .93f, .66f, .95f); world.Line(p.p - d * len, p.p, p.kind == "pellet" ? 1.2f : 2f, white, c); glow.Line(p.p - d * len * .7f, p.p, foe ? 2.4f : 1.6f, white, new Color(c.r, c.g, c.b, .5f));
            }
        }
    }
}
