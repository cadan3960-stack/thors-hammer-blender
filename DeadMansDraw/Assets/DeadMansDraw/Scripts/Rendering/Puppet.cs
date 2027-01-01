using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>
    /// Draws one character: body clip plus gun arms (baked every 7.5 degrees so their light never turns with them) and a layered weapon, so customised guns are visible in hand.
    /// Animation events (footsteps, whip of the draw) are reported through OnFrame.
    /// </summary>
    public class Puppet : MonoBehaviour
    {
        public string character; public bool armed; public float aimAngle, recoil, reloadT = -1; public int facing = 1; public Color tint = Color.white; public System.Action<string, int> OnFrame; public float alpha = 1, flash, spin, scale = 1;
        SpriteRenderer body, armN, armF, wG, wM, wE, wD; string anim = ""; Sprite[] clip; float time, fps; bool loop; int frame; WeaponInstance gun; WeaponData gunData; bool twoHanded; public Vector2 offset;
        static Color Dark(Color c, float k) { return new Color(c.r * k, c.g * k, c.b * k, c.a); }
        SpriteRenderer R(string n, int order) { var g = new GameObject(n); g.transform.SetParent(transform, false); var r = g.AddComponent<SpriteRenderer>(); r.sharedMaterial = Art.SpriteMat; r.sortingOrder = order; return r; }
        public static Puppet Create(string character, Transform parent, int order)
        {
            var g = new GameObject("Puppet " + character); g.transform.SetParent(parent, false); var p = g.AddComponent<Puppet>(); p.character = character;
            p.armF = p.R("Far arm", order); p.body = p.R("Body", order + 1); p.wG = p.R("Grip", order + 2); p.wM = p.R("Metal", order + 3); p.wE = p.R("Engraving", order + 4); p.wD = p.R("Wrap", order + 5); p.armN = p.R("Gun arm", order + 6);
            p.LoadArms(); p.Play("idle", 5); return p;
        }
        public void SetOrder(int order) { armF.sortingOrder = order; body.sortingOrder = order + 1; wG.sortingOrder = order + 2; wM.sortingOrder = order + 3; wE.sortingOrder = order + 4; wD.sortingOrder = order + 5; armN.sortingOrder = order + 6; }
        public void SetCharacter(string c) { if (c == character) return; character = c; LoadArms(); var a = anim; anim = ""; Play(a, fps, loop); }
        Sprite[] arm1, arm2, arm3; const float ArmStep = 7.5f;
        void LoadArms() { arm1 = Art.Clip(character, "arm"); arm2 = Art.Clip(character, "arm2"); arm3 = Art.Clip(character, "armf"); }
        /// <summary>Picks the baked arm closest to the angle and turns it by the few degrees that remain.</summary>
        static void Pose(SpriteRenderer r, Sprite[] set, Vector2 at, float deg) { int i = Mathf.Clamp(Mathf.RoundToInt((deg + 90) / ArmStep), 0, set.Length - 1); r.sprite = set[i]; r.transform.localPosition = at; r.transform.localRotation = Quaternion.Euler(0, 0, deg - (i * ArmStep - 90)); }
        public void SetWeapon(WeaponInstance w)
        {
            gun = w; if (w == null) { gunData = null; return; }
            gunData = Database.Weapons[w.id]; twoHanded = gunData.kind != WeaponKind.Revolver; Layers(w, "hand", out var g, out var m, out var e, out var d); wG.sprite = g; wM.sprite = m; wE.sprite = e; wD.sprite = d;
        }
        /// <summary>Resolves the art layers for a customised weapon.</summary>
        public static void Layers(WeaponInstance w, string size, out Sprite grip, out Sprite metal, out Sprite engraving, out Sprite wrap)
        {
            var b = Database.Part(PartSlot.Barrel, w.barrel); var e = Database.Part(PartSlot.Engraving, w.engraving); var s = Database.Part(PartSlot.Stock, w.stock);
            grip = Art.Get("w_" + w.id + "_g_" + size); metal = Art.Get("w_" + w.id + "_m" + (b != null ? b.variant : 0) + "_" + size); engraving = e != null && e.variant > 0 ? Art.Get("w_" + w.id + "_e" + e.variant + "_" + size) : null; wrap = s != null && s.variant > 0 ? Art.Get("w_" + w.id + "_d_" + size) : null;
        }
        public static Color Tint(WeaponInstance w, PartSlot s) { var p = Database.Part(s, w.PartIndex(s)); return p != null ? p.tint : Color.white; }
        public string Anim { get { return anim; } } public int Frame { get { return frame; } } public bool Finished { get { return !loop && clip != null && time * fps >= clip.Length; } }
        public void Play(string a, float rate, bool looping = true, bool restart = false)
        {
            fps = rate; loop = looping; if (a == anim && !restart) return; anim = a; clip = Art.Clip(character, a) ?? Art.Clip(character, "idle"); time = 0; frame = -1;
        }
        public void Tick(float dt)
        {
            time += dt; if (clip == null) return; int n = clip.Length, f = (int)(time * fps); f = loop ? f % n : Mathf.Min(f, n - 1);
            if (f != frame) { frame = f; OnFrame?.Invoke(anim, f); }
            recoil = Mathf.MoveTowards(recoil, 0, dt * 9); flash = Mathf.MoveTowards(flash, 0, dt * 7);
            var c = clip; bool arms = armed && gun != null && arm1 != null && arm2 != null && arm3 != null; if (arms) { var na = Art.Clip(character, anim + "_na"); if (na != null) c = na; else arms = false; }
            transform.localScale = new Vector3(facing * scale, scale, 1); transform.localPosition = new Vector3(Mathf.Round(offset.x * 2) * .5f, Mathf.Round(offset.y * 2) * .5f, 0); transform.localRotation = Quaternion.Euler(0, 0, spin);
            body.sprite = c[Mathf.Min(frame, c.Length - 1)]; var col = new Color(tint.r, tint.g, tint.b, tint.a * alpha); body.sharedMaterial = flash > .5f ? Art.FlashMat : Art.SpriteMat; body.color = flash > .5f ? Color.white : col;
            armN.enabled = arms; wG.enabled = wM.enabled = arms; armF.enabled = arms && twoHanded; wE.enabled = arms && wE.sprite != null; wD.enabled = arms && wD.sprite != null; if (!arms) return;
            var j = Art.JointAt(character, anim, frame); float ang = aimAngle + recoil * 24, tilt = 0; if (reloadT >= 0) { ang = Mathf.Lerp(aimAngle, -28, Mathf.Min(1, reloadT * 6)); tilt = twoHanded ? 24 : 52; ang += Mathf.Sin(reloadT * 26) * 4; }
            float a = ang * Mathf.Deg2Rad; var dir = new Vector2(Mathf.Cos(a), Mathf.Sin(a)); var hand = j.near + dir * ((twoHanded ? 13 : 19.5f) - recoil * 5);
            Pose(armN, twoHanded ? arm2 : arm1, j.near - dir * (recoil * 5), ang); armN.color = col;
            float g = (ang + tilt) * Mathf.Deg2Rad; var gp = hand + new Vector2(3.3f * Mathf.Cos(g) - 2.3f * Mathf.Sin(g), 3.3f * Mathf.Sin(g) + 2.3f * Mathf.Cos(g)); var gr = Quaternion.Euler(0, 0, ang + tilt);
            foreach (var r in new[] { wG, wM, wE, wD }) { r.transform.localPosition = gp; r.transform.localRotation = gr; }
            wG.color = Mul(Tint(gun, PartSlot.Grip), col); wM.color = Mul(Tint(gun, PartSlot.Finish), col); if (wE.enabled) wE.color = Mul(Tint(gun, PartSlot.Engraving), col); if (wD.enabled) wD.color = Mul(Tint(gun, PartSlot.Stock), col);
            if (twoHanded) { var grip = hand + dir * 15 + new Vector2(-dir.y, dir.x) * .5f; var reach = grip - j.far; Pose(armF, arm3, grip - reach.normalized * 19.5f, Mathf.Atan2(reach.y, reach.x) * Mathf.Rad2Deg); armF.color = Dark(col, .85f); }
        }
        static Color Mul(Color a, Color b) { return new Color(a.r * b.r, a.g * b.g, a.b * b.b, b.a); }
        public float MuzzleLength { get { if (gunData == null) return 20; var s = wM.sprite; return 3.3f + (s.rect.width - s.pivot.x) / s.pixelsPerUnit; } }
        /// <summary>World position of the muzzle for the current pose.</summary>
        public Vector2 Muzzle(float aim)
        {
            var j = Art.JointAt(character, anim, Mathf.Max(0, frame)); float a = aim * Mathf.Deg2Rad; float reach = (twoHanded ? 13 : 19.5f) + MuzzleLength; var l = j.near + new Vector2(Mathf.Cos(a) * reach - Mathf.Sin(a) * 3.5f, Mathf.Sin(a) * reach + Mathf.Cos(a) * 3.5f);
            var p = transform.position; return new Vector2(p.x + l.x * facing * scale, p.y + l.y * scale);
        }
        public Vector2 Shoulder { get { var j = Art.JointAt(character, anim, Mathf.Max(0, frame)); var p = transform.position; return new Vector2(p.x + j.near.x * facing * scale, p.y + j.near.y * scale); } }
        public void Show(bool on) { gameObject.SetActive(on); }
    }
}
