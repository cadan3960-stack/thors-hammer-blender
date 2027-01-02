using System.Collections.Generic;
using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Turns LevelData placements into scene objects, colliders, lights, interactables and actors.</summary>
    public static class LevelBuilder
    {
        static Transform root; static WorldManager W;
        static SpriteRenderer Sprite(string s, float x, float y, int order, bool flip = false, int layer = 0)
        {
            var g = new GameObject(s); g.layer = layer; g.transform.SetParent(root, false); g.transform.position = new Vector3(Mathf.Round(x), Mathf.Round(y), 0); var r = g.AddComponent<SpriteRenderer>(); r.sprite = Art.Get(s); r.sortingOrder = order; r.flipX = flip; r.sharedMaterial = layer == CameraManager.LGlow ? Art.AddMat : Art.SpriteMat; return r;
        }
        /// <summary>Adds a plain sprite to the running level.</summary>
        public static SpriteRenderer Prop(string s, Vector2 at, int order) { root = WorldManager.I.Root; W = WorldManager.I; return Sprite(s, at.x, at.y, order); }
        static GameObject MeshObj(string n, List<Vector3> v, List<Vector2> uv, List<int> t, string tex, int order, List<Color32> c = null)
        {
            var g = new GameObject(n); g.transform.SetParent(root, false); var m = new Mesh(); m.SetVertices(v); m.SetUVs(0, uv); if (c == null) { c = new List<Color32>(); for (int i = 0; i < v.Count; i++) c.Add(Color.white); } m.SetColors(c); m.SetTriangles(t, 0); m.RecalculateBounds(); g.AddComponent<MeshFilter>().sharedMesh = m; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = Art.NewMat("DMDSprite", Art.Tex(tex)); r.sortingOrder = order; return g;
        }
        static readonly float[] Depth = { 0, 14, 60, 150, 900 }; static readonly Color32[] Shade = { new Color32(255, 255, 255, 255), new Color32(226, 220, 224, 255), new Color32(160, 148, 158, 255), new Color32(92, 80, 94, 255), new Color32(60, 50, 62, 255) };
        static void Terrain(LevelData lv)
        {
            var v = new List<Vector3>(); var uv = new List<Vector2>(); var t = new List<int>(); var v2 = new List<Vector3>(); var uv2 = new List<Vector2>(); var t2 = new List<int>(); float u = 0; var pts = new List<Vector2>(lv.terrain); pts.Insert(0, new Vector2(lv.left - 400, pts[0].y)); pts.Add(new Vector2(lv.right + 400, pts[pts.Count - 1].y)); var c = new List<Color32>();
            for (int i = 0; i + 1 < pts.Count; i++)
            {
                var a = pts[i]; var b = pts[i + 1]; int k;
                // earth darkens with depth below the surface, whatever the slope
                for (int d = 0; d + 1 < Depth.Length; d++) { k = v.Count; float d0 = Depth[d], d1 = Depth[d + 1]; foreach (var q in new[] { new Vector2(a.x, a.y - d1), new Vector2(a.x, a.y - d0), new Vector2(b.x, b.y - d0), new Vector2(b.x, b.y - d1) }) { v.Add(q); uv.Add(new Vector2(q.x / 256, q.y / 128)); } c.Add(Shade[d + 1]); c.Add(Shade[d]); c.Add(Shade[d]); c.Add(Shade[d + 1]); t.AddRange(new[] { k, k + 1, k + 2, k, k + 2, k + 3 }); }
                float dx = b.x - a.x, len = (b - a).magnitude; if (dx < 1 || Mathf.Abs(b.y - a.y) / dx > 2.2f) continue; k = v2.Count; float u1 = u + len / 256; v2.Add(a + new Vector2(0, -12)); v2.Add(a + new Vector2(0, 8)); v2.Add(b + new Vector2(0, 8)); v2.Add(b + new Vector2(0, -12)); uv2.Add(new Vector2(u, 0)); uv2.Add(new Vector2(u, 1)); uv2.Add(new Vector2(u1, 1)); uv2.Add(new Vector2(u1, 0)); u = u1; t2.AddRange(new[] { k, k + 1, k + 2, k, k + 2, k + 3 });
            }
            var m0 = MeshObj("Terrain", v, uv, t, "gr_" + lv.ground, 240, c); var m1 = MeshObj("Terrain edge", v2, uv2, t2, "ge_" + lv.ground, 250); if (lv.id == "express") Train(m0, m1);
        }
        static void Train(GameObject a, GameObject b)
        {
            W.Moving = true; W.track.Add(a.transform); W.track.Add(b.transform); void P(string s, float x, float y, int order, float k, float wrap, float sc = 1, float dark = 1) { var r = Sprite(s, x, y, order); r.color = new Color(dark, dark * .9f, dark * .96f); r.transform.localScale = new Vector3(sc, sc, 1); W.AddPass(r.transform, x, k, wrap); }
            for (int i = 0; i < 3; i++) P("telegraph", i * 420, 0, -94, 1, 1260); string[] far = { "cactus0", "rock0", "bush", "cactus1", "rock1", "deadtree0", "bush", "cactus2", "b_g_cabin", "bush", "watertower", "rock0" }; for (int i = 0; i < far.Length; i++) P(far[i], i * 173, 1, -96, .86f, 2076, .9f, .86f); string[] near = { "bush", "grass0", "rock1", "grass1", "bush" }; for (int i = 0; i < near.Length; i++) P(near[i], i * 331, -44, 720, 1.5f, 1655, 2, .2f);
        }
        public static void Build(WorldManager w, LevelData lv, Transform parent, GameState gs)
        {
            W = w; root = parent; var col = w.col = new CollisionWorld { left = lv.left, right = lv.right }; col.terrain.AddRange(lv.terrain);
            if (lv.interior && !string.IsNullOrEmpty(lv.room)) { var g = new GameObject("Room"); g.transform.SetParent(root, false); g.transform.position = new Vector3(0, -40, 0); var r = g.AddComponent<SpriteRenderer>(); r.sprite = Art.Whole(lv.room); r.sortingOrder = -500; r.sharedMaterial = Art.SpriteMat; float rw = Art.Size(r.sprite).x; foreach (float ex in new[] { 0f, rw * 2 }) { /* the walls run on past a small room, so a wide view never shows a bare edge */ var g2 = new GameObject("Room edge"); g2.transform.SetParent(root, false); g2.transform.position = new Vector3(ex, -40, 0); var r2 = g2.AddComponent<SpriteRenderer>(); r2.sprite = r.sprite; r2.flipX = true; r2.sortingOrder = -501; r2.sharedMaterial = Art.SpriteMat; r2.color = new Color(.45f, .42f, .45f, 1); }
                if (lv.room != "room_ghost") { float bay = Mathf.Abs(rw - 660) < 2 ? 165 : 160; for (float lx = bay; lx < rw - bay * .5f; lx += bay) { W.AddLight(new Vector2(lx, 118), 170, "warm", .14f, false); W.AddGlow(new Vector2(lx, 121), .62f, new Color(1, .7f, .3f, .55f), true); } } } else Terrain(lv);
            for (int i = 0; i < lv.objects.Count; i++) Place(lv.objects[i], lv, gs, lv.id + "#" + i);
        }
        static string[] D(Placement p) { return (p.data ?? "").Split('|'); }
        static string Arg(string[] a, int i, string def = "") { return i < a.Length ? a[i] : def; }
        static void Place(Placement p, LevelData lv, GameState gs, string key)
        {
            var col = W.col; var a = D(p); float gy = p.y; bool condActor = p.type == "npc" || p.type == "enemy" || p.type == "animal"; if (!string.IsNullOrEmpty(p.cond) && !condActor && p.type != "door" && p.type != "trigger" && p.type != "inspect" && p.type != "use" && p.type != "exit" && p.type != "chest" && !ScriptRunner.Check(p.cond)) return;
            switch (p.type)
            {
                case "prop": { var r = Sprite(p.id, p.x, gy, p.order, p.flip); Dress(p, r); break; }
                case "building": { Sprite(p.id, p.x, gy, -300 + p.order, p.flip); if (Art.Has(p.id + "_glow")) { var s = Sprite(p.id + "_glow", p.x, gy, 0, p.flip, CameraManager.LGlow); W.nightGlows.Add(s); } break; }
                case "cover": { var r = Sprite(p.id, p.x, gy, 30 + p.order, p.flip); var sp = r.sprite; float cw = p.w > 0 ? p.w : Art.Size(sp).x - 6, ch = p.h > 0 ? p.h : Art.Size(sp).y - 3; var b = new Box { r = new Rect(p.x - cw / 2, gy, cw, ch), cover = true, mat = p.id.StartsWith("rock") || p.id == "well" ? "dirt" : p.id == "safe" ? "metal" : "wood", go = r.gameObject, tag = p.id }; if (p.id.Contains("crate") || p.id == "barrel") b.hp = 90; if (p.id == "tntcrate") b.hp = 10; col.boxes.Add(b); break; }
                case "solid": col.boxes.Add(new Box { r = new Rect(p.x, p.y, p.w, p.h), mat = Arg(a, 0, "dirt") == "" ? "dirt" : a[0] }); if (!string.IsNullOrEmpty(p.id)) Sprite(p.id, p.x + p.w / 2, p.y, p.order); break;
                case "platform": if (!string.IsNullOrEmpty(p.id)) Sprite(p.id, p.x, gy, -100 + p.order, p.flip); col.ledges.Add(new Ledge { x0 = p.x - p.w / 2, x1 = p.x + p.w / 2, y = gy }); break;
                case "ladder": { int n = p.data == "hidden" ? 0 : Mathf.CeilToInt(p.h / 132f); for (int i = 0; i < n; i++) Sprite("ladder", p.x, gy + Mathf.Max(0, Mathf.Min(i * 132, p.h - 138)), -95); col.ladders.Add(new Rect(p.x - 9, gy, 18, p.h)); break; }
                case "light": W.AddLight(new Vector2(p.x, gy), p.w > 0 ? p.w : 110, p.id, .25f, p.flip); break;
                case "gate": { Sprite("gate", p.x, gy, p.order); break; }
                case "spawn": W.spawns[p.id] = new Vector2(p.x, gy); break;
                case "door": W.AddInteract(new Interactable { pos = new Vector2(p.x, gy), radius = 20, label = Arg(a, 1, "Enter"), priority = 1, cond = "", use = () => { if (ScriptRunner.Check(p.cond)) GameManager.I.Travel(a[0], Arg(a, 2, "door"), true); else { AudioManager.I.Play("ui_error"); GameEvents.RaiseToast(Arg(a, 3, "Locked."), ""); } } }); break;
                case "exit": W.exits.Add(new TriggerZone { r = new Rect(p.x - p.w / 2, gy - 400, p.w, 1600), commands = p.data, cond = p.cond }); break;
                case "trigger": W.triggers.Add(new TriggerZone { r = new Rect(p.x - p.w / 2, gy - 200, p.w, p.h > 0 ? p.h : 900), commands = p.data.Replace("|", "\n"), cond = p.cond, key = "t:" + key, once = !p.flip }); break;
                case "pickup": if (!gs.taken.Contains(key)) W.DropItem(p.id, Mathf.Max(1, (int)p.w), new Vector2(p.x, gy + 4), key); break;
                case "chest": { bool open = gs.taken.Contains(key) && !MissionManager.Lost(p.data); var r = Sprite(open ? "chest_open" : "chest", p.x, gy, 20, p.flip); if (!open) { var it = new Interactable { pos = new Vector2(p.x, gy), label = "Open", priority = 2, go = r.gameObject }; it.enabled = () => ScriptRunner.Check(p.cond); it.use = () => { r.sprite = Art.Get("chest_open"); gs.taken.Add(key); it.used = true; AudioManager.I.Play("chest"); W.Loot(p.data, new Vector2(p.x, gy + 22)); }; W.AddInteract(it); } break; }
                case "inspect": { if (!string.IsNullOrEmpty(Arg(a, 2))) Sprite(a[2], p.x, gy, 10 + p.order, p.flip); W.AddInteract(new Interactable { pos = new Vector2(p.x, gy), radius = p.w > 0 ? p.w : 24, label = Arg(a, 0, "Examine"), cond = p.cond, priority = 2, use = () => { DialogueManager.I.Say(Arg(a, 1), p.id); } }); break; }
                case "use": { if (!string.IsNullOrEmpty(Arg(a, 2))) Sprite(a[2], p.x, gy, 10 + p.order, p.flip); W.AddInteract(new Interactable { pos = new Vector2(p.x, gy), radius = p.w > 0 ? p.w : 26, label = a[0], cond = p.cond, priority = 1, use = () => ScriptRunner.Run(a[1].Replace(";", "\n")) }); break; }
                case "gatling": GunPost.Create(new Vector2(p.x, gy), p.flip); break;
                case "npc": W.conditional.Add(new ConditionalActor { p = p, key = key }); break;
                case "enemy": if (!W.Cleared(key)) W.conditional.Add(new ConditionalActor { p = p, key = key }); break;
                case "animal": if (!W.Cleared(key)) W.conditional.Add(new ConditionalActor { p = p, key = key }); break;
                case "landmark": W.triggers.Add(new TriggerZone { r = new Rect(p.x - p.w / 2, p.y > 0 ? p.y - 12 : -500, p.w, 2500), commands = "discover " + p.id + "|" + p.data, cond = "", key = "d:" + p.id, once = true }); break;
                default: Debug.LogError("Unknown placement type '" + p.type + "' in " + lv.id); break;
            }
        }
        /// <summary>Living details attached to particular props: flames, lantern light, chimney smoke, turning mills, swaying grass.</summary>
        static void Dress(Placement p, SpriteRenderer r)
        {
            string s = p.id; var at = new Vector2(p.x, p.y);
            if (s == "lamp") { W.AddLight(at + new Vector2(0, 82), 120, "warm", .12f, true); W.AddGlow(at + new Vector2(0, 82), .8f, new Color(1, .7f, .3f, .5f), true); }
            else if (s == "lantern") { W.AddLight(at + new Vector2(0, 8), 130, "warm", .22f, false); W.AddGlow(at + new Vector2(0, 8), .7f, new Color(1, .7f, .3f, .4f), false); W.sway.Add(new Sway { t = r.transform, amp = 3, speed = 1.3f }); }
            else if (s == "chandelier") { W.AddLight(at + new Vector2(0, 26), 210, "warm", .14f, false); W.AddGlow(at + new Vector2(0, 30), 1.2f, new Color(1, .7f, .35f, .35f), false); }
            else if (s == "stove") { W.AddLight(at + new Vector2(0, 12), 90, "fire", .4f, false); W.AddGlow(at + new Vector2(0, 11), .6f, new Color(1, .5f, .2f, .5f), false); }
            else if (s == "fire_0") { W.anims.Add(new PropAnim { r = r, clip = new[] { Art.Get("fire_0"), Art.Get("fire_1"), Art.Get("fire_2"), Art.Get("fire_3") }, fps = 9 }); W.AddLight(at + new Vector2(0, 12), 170, "fire", .35f, false); W.AddGlow(at + new Vector2(0, 10), 1.1f, new Color(1, .5f, .2f, .5f), false); W.smokes.Add(at + new Vector2(0, 26)); }
            else if (s.StartsWith("tr_") && s != "tr_wheel") { float half = s == "tr_tender" ? 38 : 86; if (s != "tr_loco") foreach (float wx in new[] { -half - 13, -half + 13, half - 13, half + 13 }) { var q = Sprite("tr_wheel", p.x + wx, p.y + 11.5f, p.order + 2); W.sway.Add(new Sway { t = q.transform, spin = 900 }); } if (s == "tr_loco") W.smokes.Add(at + new Vector2(92, 118)); }
            else if (s == "windmill") { var b = Sprite("blades", p.x, p.y + 153, p.order + 1); W.sway.Add(new Sway { t = b.transform, spin = 46 }); }
            else if (s.StartsWith("grass") || s.StartsWith("fern") || s == "bush" || s == "bushg") W.sway.Add(new Sway { t = r.transform, amp = s.StartsWith("bush") ? 1.2f : 5, speed = 2.1f, phase = p.x * .03f, wind = true });
            else if (s.StartsWith("pine")) W.sway.Add(new Sway { t = r.transform, amp = .6f, speed = .8f, phase = p.x * .02f, wind = true });
            else if (s == "b_cabin" || s == "stump" && p.data == "smoke") W.smokes.Add(at + new Vector2(42, 142));
        }
    }
}
