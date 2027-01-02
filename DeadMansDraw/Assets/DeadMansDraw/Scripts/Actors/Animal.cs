using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Deer graze and bolt; wolves circle in packs, lunge and break off when hurt.</summary>
    public class Animal : Actor
    {
        string kind; SpriteRenderer r; float t, animT, cool, flee, wander; int dir = 1; Vector2 home; bool looted; string anim = "idle"; float lunge; bool predator;
        public override Rect Hitbox { get { float k = legend ? 1.5f : 1; return new Rect(body.pos.x - 15 * k, body.pos.y, 30 * k, (predator ? 24 : 40) * k); } }
        public static Animal Create(Transform root, Placement p)
        {
            var g = new GameObject("Animal " + p.id); g.transform.SetParent(root, false); var a = g.AddComponent<Animal>(); a.kind = p.id; a.predator = p.id == "wolf"; a.team = a.predator ? Team.Beast : Team.Beast; a.displayName = a.predator ? "Wolf" : "Deer"; a.hp = a.maxHp = a.predator ? 46 : 40; a.home = new Vector2(p.x, p.y); a.body.height = a.predator ? 24 : 40; a.body.halfW = 10; a.r = g.AddComponent<SpriteRenderer>(); a.r.sharedMaterial = Art.SpriteMat; a.r.sortingOrder = 40; a.Place(a.home, 1); a.wander = Rng.Range(1, 5f); return a;
        }
        bool legend; /// <summary>One animal everybody has a story about: bigger, harder, and it does not run.</summary>
        public void Legend(string n) { legend = true; displayName = n; hp = maxHp = Difficulty.Touch ? 190 : 300; transform.localScale = new Vector3(1.5f, 1.5f, 1); r.color = new Color(.82f, .88f, 1); }
        public override void HearNoise(Vector2 p) { if (!predator) { flee = 6; dir = p.x > body.pos.x ? -1 : 1; } }
        public override bool IsHostileTo(Actor a) { return predator && a.team == Team.Player; }
        public override void Tick(float dt)
        {
            Common(dt); t += dt; cool -= dt; flee -= dt; var pl = W.player; float dx = pl.body.pos.x - body.pos.x, ad = Mathf.Abs(dx), want = 0;
            if (dead) { anim = "dead"; } else if (predator && ad < 330 && !pl.dead && flee <= 0) { W.combatT = 2.5f; facing = dx > 0 ? 1 : -1; if (lunge > 0) { lunge -= dt; anim = "bite"; if (ad < 26 && Mathf.Abs(pl.body.pos.y - body.pos.y) < 34 && cool < 0) { cool = 1.5f; pl.TakeHit(new Hit { damage = legend ? 20 : 11, dir = new Vector2(facing, .3f), point = pl.Center, source = this, melee = true, knock = 120, kind = "bite" }); AudioManager.I.PlayAt("bite", body.pos); } want = facing * 230; } else if (ad < 84 && cool <= 0 && body.grounded) { lunge = .42f; body.vel.y = 190; } else { float ring = cool > 0 ? 120 : 30; want = (ad > ring ? facing : -facing) * 150; anim = "run"; if (cool > 0 && Mathf.Abs(ad - ring) < 16) { want = 0; anim = "idle"; } } }
            else if (flee > 0) { facing = dir; want = dir * 215; anim = "run"; if (body.blocked) { dir = -dir; } }
            else { if (!predator && ad < 130 && !pl.crouching || !predator && ad < 54) HearNoise(pl.body.pos); wander -= dt; if (wander < 0) { wander = Rng.Range(3, 8f); dir = Mathf.Abs(body.pos.x - home.x) > 120 ? (home.x > body.pos.x ? 1 : -1) : Rng.Sign; } if (wander < 2) { facing = dir; want = dir * 30; anim = "walk"; } else anim = "idle"; }
            body.vel.x = Mathf.MoveTowards(body.vel.x, want, 900 * dt); Physics(dt); animT += dt * (anim == "run" ? 13 : anim == "walk" ? 7 : 1.4f); int n = 0; while (Art.Has(kind + "_" + anim + "_" + n)) n++; if (n == 0) { anim = "idle"; n = 4; } r.sprite = Art.Get(kind + "_" + anim + "_" + (int)animT % n); r.flipX = facing < 0; r.sharedMaterial = hurtT > .12f ? Art.FlashMat : Art.SpriteMat; if (deadT > 60) expired = true;
        }
        public override void TakeHit(Hit h) { if (dead) return; base.TakeHit(h); if (!dead && !legend && hp < maxHp * .4f) { flee = 5; dir = h.dir.x > 0 ? 1 : -1; } else if (!predator) HearNoise(W.player.body.pos); }
        public override void Die(Hit h) { base.Die(h); W.MarkCleared(key, false); if (h.source != W.player) return; GameEvents.RaiseProgress("hunt", kind); ProgressionManager.AddXp(predator ? 18 : 12); bool clean = h.kind != "pellet" && h.kind != "explosion"; W.AddInteract(new Interactable { pos = body.pos, radius = 28, label = "Skin the " + displayName.ToLower(), priority = 3, enabled = () => dead && !looted && this != null, use = () => { looted = true; W.player.Act("kneel", .7f); InventoryManager.Give(legend ? "grey_pelt" : predator ? "wolf_pelt" : "deer_hide", clean || legend ? 1 : 0); InventoryManager.Give("venison", predator ? 0 : 2); if (!clean) GameEvents.RaiseToast("Hide ruined", "Buckshot and dynamite leave nothing worth selling."); AudioManager.I.Play("holster"); } }); }
    }
}
