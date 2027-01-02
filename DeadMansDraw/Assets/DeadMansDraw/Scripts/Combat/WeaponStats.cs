using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Final numbers for a weapon: base data + barrel/grip/stock parts + workshop upgrades + character skills.</summary>
    public struct WeaponStats
    {
        public float damage, spread, interval, reloadStart, reloadPer, range, handling, draw, speed, knock; public int capacity, pellets, pierce;
        public static WeaponStats Of(WeaponInstance w, GameState gs)
        {
            var d = Database.Weapons[w.id]; var s = new WeaponStats { damage = d.damage, spread = d.spread, interval = d.fireInterval, reloadStart = d.reloadStart, reloadPer = d.reloadPerRound, range = d.range, handling = d.handling, draw = d.drawSpeed, speed = d.bulletSpeed, knock = d.knockback, capacity = d.capacity, pellets = Mathf.Max(1, d.pellets), pierce = d.pierce };
            float acc = 1, hand = 1, rec = 1, dr = 1, rng = 1, rel = 1, dmg = 1;
            foreach (PartSlot slot in new[] { PartSlot.Grip, PartSlot.Barrel, PartSlot.Engraving, PartSlot.Finish, PartSlot.Stock }) { var p = Database.Part(slot, w.PartIndex(slot)); if (p == null) continue; acc += p.accuracy; hand += p.handling; rec += p.recoil; dr += p.draw; rng += p.range; rel += p.reload; dmg += p.damage; }
            acc += w.upAccuracy * .12f; rel += w.upReload * .12f; hand += w.upHandling * .12f; rec -= w.upHandling * .07f; dmg += w.upDamage * .08f; if (d.capacity > 2) s.capacity += w.upCapacity;
            if (gs != null) { acc += gs.SkillRank(Skill.Accuracy) * .07f; rel += gs.SkillRank(Skill.Reload) * .09f; dr += gs.SkillRank(Skill.Draw) * .08f; hand += gs.SkillRank(Skill.Handling) * .08f; rec -= gs.SkillRank(Skill.Handling) * .05f; }
            s.damage *= dmg; s.spread /= Mathf.Max(.3f, acc); s.reloadPer /= rel; s.reloadStart /= rel; s.range *= rng; s.interval *= Mathf.Lerp(1, Mathf.Clamp(rec, .3f, 1.6f), .4f); /* a steadier gun is ready for the next shot sooner */ s.handling *= hand; s.draw /= dr; return s;
        }
        /// <summary>0..1 bars for the comparison screens: damage, fire rate, reload, accuracy, range, handling.</summary>
        public float[] Bars() { float full = reloadStart + reloadPer * capacity; return new[] { Mathf.Clamp01(damage * pellets / 130), Mathf.Clamp01(.22f / interval), Mathf.Clamp01(1.15f - full / 4.6f), Mathf.Clamp01(1.05f - spread / 11), Mathf.Clamp01(range / 950), Mathf.Clamp01(handling / 1.7f) }; }
        public static readonly string[] BarNames = { "Damage", "Fire rate", "Reload speed", "Accuracy", "Range", "Handling" };
    }
}
