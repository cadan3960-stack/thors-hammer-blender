using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Firing behaviour shared by the player and enemies.</summary>
    public static class Gun
    {
        public static void Fire(Actor owner, WeaponInstance w, WeaponStats s, float worldAngle, float extraSpread, float damageScale, float speedScale)
        {
            var d = Database.Weapons[w.id]; var mz = owner.puppet.Muzzle(owner.puppet.aimAngle); if (w.barrel == 1) mz += Dir(worldAngle) * 3;
            // never let the barrel poke through a wall
            var sh = owner.puppet.Shoulder; if (WorldManager.I.col.Ray(sh, mz, out float t, out _, owner.body.pos.x)) mz = sh + (mz - sh) * Mathf.Max(0, t - .1f);
            for (int i = 0; i < s.pellets; i++) { float spr = s.spread + extraSpread, a = worldAngle + Rng.Range(-spr, spr) * (s.pellets > 1 ? 1 : .5f + .5f * Rng.Value); var p = WorldManager.I.shots.Spawn(owner, mz, Dir(a) * s.speed * speedScale * (s.pellets > 1 ? Rng.Range(.85f, 1.1f) : 1), s.damage * damageScale, s.range, s.pellets > 1 ? "pellet" : "bullet"); p.pierce = s.pierce; p.knock = s.knock; }
            float big = d.kind == WeaponKind.Shotgun ? 1.25f : d.kind == WeaponKind.Rifle ? 1.05f : .62f + s.damage / 120; Particles.I.Muzzle(mz, worldAngle, big); owner.puppet.recoil = Mathf.Clamp(s.recoil / 7, .3f, 1.5f); AudioManager.I.PlayAt(d.sfx, mz, 1, Rng.Range(.94f, 1.06f)); if (d.kind != WeaponKind.Revolver && !d.breakAction) Particles.I.Casing(owner.puppet.Shoulder + new Vector2(0, 2), owner.facing); GameEvents.RaiseNoise(owner.body.pos, d.kind == WeaponKind.Revolver ? 520 : 680);
        }
        public static Vector2 Dir(float deg) { return new Vector2(Mathf.Cos(deg * Mathf.Deg2Rad), Mathf.Sin(deg * Mathf.Deg2Rad)); }
        /// <summary>Converts a world angle to the puppet's local angle for a facing.</summary>
        public static float Local(float world, int facing) { return facing > 0 ? Mathf.DeltaAngle(0, world) : Mathf.DeltaAngle(0, 180 - world); }
    }
}
