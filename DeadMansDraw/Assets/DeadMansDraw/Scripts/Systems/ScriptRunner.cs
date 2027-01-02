using System.Collections.Generic;
using System.Globalization;
using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>
    /// The small command language used by dialogue, missions, triggers and props.
    /// Conditions are space separated and all must hold; "!" negates:
    ///   f:flag  m:mission(active)  md:mission(done)  mo:mission:stage  ms:mission(available)  night day  wanted  horse  item:id[:n]  bounty:id:status  money>n rep>n honor>n rating>n level>n kills>n
    /// </summary>
    public static class ScriptRunner
    {
        static GameState S { get { return GameManager.I.state; } }
        static readonly List<string> deferred = new List<string>(); public static readonly List<string> Errors = new List<string>();
        static readonly HashSet<string> modal = new HashSet<string> { "duel", "boss", "shop", "gunsmith", "stable", "bounty", "poker", "target", "race", "goto", "sleep", "end", "dialogue", "waves", "fight", "arena", "crack", "circuit" };
        static float F(string s) { return float.Parse(s, CultureInfo.InvariantCulture); }
        static void Bad(string s) { Errors.Add(s); Debug.LogError("Script: " + s); }

        public static bool Check(string cond)
        {
            if (string.IsNullOrEmpty(cond)) return true; if (GameManager.I == null || S == null) return true;
            foreach (var raw in cond.Split(' ')) { if (raw == "") continue; bool neg = raw[0] == '!'; var t = neg ? raw.Substring(1) : raw; if (One(t) == neg) return false; }
            return true;
        }
        static bool One(string t)
        {
            int c = t.IndexOfAny(new[] { '<', '>' }); if (c > 0)
            {
                float v = 0; string rg = WorldManager.I != null && WorldManager.I.level != null ? WorldManager.I.level.region : ""; switch (t.Substring(0, c)) { case "money": v = S.money; break; case "rep": v = S.Rep(rg); break; case "honor": v = S.honor; break; case "rating": v = S.duelRating; break; case "level": v = S.xpLevel; break; case "kills": v = S.kills; break; case "stagekills": v = S.kills; break; default: Bad("unknown value '" + t + "'"); return false; }
                float n = F(t.Substring(c + 1)); return t[c] == '>' ? v > n : v < n;
            }
            var p = t.Split(':'); switch (p[0])
            {
                case "f": return S.Has(p[1]); case "night": return S.Night; case "day": return !S.Night; case "wanted": return S.wanted > 0; case "horse": return S.horse.owned;
                case "m": { if (!Database.Missions.ContainsKey(p[1])) Bad("unknown mission '" + p[1] + "'"); var m = S.Mission(p[1]); return m != null && !m.done && !m.failed; }
                case "md": { if (!Database.Missions.ContainsKey(p[1])) Bad("unknown mission '" + p[1] + "'"); var m = S.Mission(p[1]); return m != null && m.done; }
                case "mo": { var m = S.Mission(p[1]); return m != null && !m.done && !m.failed && m.stage == int.Parse(p[2]); }
                case "mg": { var m = S.Mission(p[1]); return m != null && (m.done || !m.failed && m.stage >= int.Parse(p[2])); }
                case "ms": return MissionManager.Available(p[1]);
                case "item": return S.Count(p[1]) >= (p.Length > 2 ? int.Parse(p[2]) : 1);
                case "weapon": return S.weapons.Exists(w => w.id == p[1]);
                case "bounty": return S.Bounty(p[1]).status == int.Parse(p[2]);
                case "level": return WorldManager.I.level != null && WorldManager.I.level.id == p[1];
                default: Bad("unknown condition '" + t + "'"); return false;
            }
        }
        public static void Run(string commands)
        {
            if (string.IsNullOrEmpty(commands)) return; foreach (var l in commands.Split('\n')) { var s = l.Trim(); if (s == "") continue; string c = s.Split(' ')[0]; if (modal.Contains(c) && DialogueManager.I != null && DialogueManager.I.Active) { deferred.Add(s); continue; } Exec(s); }
        }
        public static void Clear() { deferred.Clear(); }
        /// <summary>Runs commands that had to wait for a conversation to finish.</summary>
        public static void Flush() { if (deferred.Count == 0) return; var q = deferred.ToArray(); deferred.Clear(); foreach (var s in q) { if (DialogueManager.I.Active) deferred.Add(s); else Exec(s); } }
        static void Exec(string s)
        {
            int sp = s.IndexOf(' '); string c = sp < 0 ? s : s.Substring(0, sp), r = sp < 0 ? "" : s.Substring(sp + 1).Trim(); var a = r.Split(' '); var gm = GameManager.I;
            try
            {
                switch (c)
                {
                    case "flag": if (!S.Has(r)) { S.flags.Add(r); GameEvents.RaiseFlag(r); } break; case "unflag": S.flags.Remove(r); GameEvents.RaiseFlag(r); break;
                    case "start": MissionManager.Start_(r); break; case "fail": MissionManager.Fail(r, "Failed."); break; case "event": if (!S.Has("e:" + r)) S.flags.Add("e:" + r); GameEvents.RaiseProgress("event", r); GameEvents.RaiseFlag(r); break; case "deliver": GameEvents.RaiseProgress("deliver", r); break;
                    case "give": if (Database.Weapons.ContainsKey(a[0])) InventoryManager.GiveWeapon(a[0]); else InventoryManager.Give(a[0], a.Length > 1 ? int.Parse(a[1]) : 1); break; case "take": InventoryManager.Remove(a[0], a.Length > 1 ? int.Parse(a[1]) : 1); break;
                    case "money": { int n = int.Parse(r); if (n >= 0) InventoryManager.AddMoney(n); else InventoryManager.Spend(-n); break; }
                    case "rep": ReputationManager.Change(WorldManager.I.level.region, int.Parse(r)); break; case "honor": S.honor += int.Parse(r); break; case "xp": ProgressionManager.AddXp(int.Parse(r)); break;
                    case "duel": gm.duel.Begin(r); break; case "boss": gm.BeginBoss(r); break; case "fight": foreach (var x in WorldManager.I.actors) if (x is EnemyActor e && e.HasTag(r)) e.Alert(WorldManager.I.player.body.pos, true); break;
                    case "shop": UIManager.I.Open(new ShopScreen(r)); break; case "gunsmith": UIManager.I.Open(new GunsmithScreen()); break; case "stable": UIManager.I.Open(new StableScreen()); break; case "bounty": UIManager.I.Open(new BountyScreen()); break; case "poker": UIManager.I.Open(new PokerScreen(r == "" ? 5 : int.Parse(r))); break;
                    case "target": gm.range.Begin(r); break; case "race": gm.race.Begin(); break; case "waves": gm.waves.Begin(a); break; case "arena": gm.waves.BeginEndless(); break; case "crack": UIManager.I.Open(new CrackScreen(a[0], a[1])); break; case "circuit": UIManager.I.Open(new CircuitScreen()); break; case "map": Treasures.GiveMap(r == "" ? null : r); break; case "payfine": ReputationManager.PayFine(); break; case "turnin": BountyManager.TurnIn(); break;
                    case "sleep": gm.Sleep(r == "" ? 8 : F(r)); break; case "heal": WorldManager.I.player.Heal(r == "" ? 999 : F(r)); break; case "goto": gm.Travel(a[0], a.Length > 1 ? a[1] : "start", true); break; case "tip": { string tip = r; foreach (Act k in System.Enum.GetValues(typeof(Act))) tip = tip.Replace("{" + k + "}", GameInput.Label(k)); gm.Tip(tip, 7); break; } case "toast": { var q = r.Split('|'); GameEvents.RaiseToast(q[0], q.Length > 1 ? q[1] : ""); break; }
                    case "wanted": S.wanted = Mathf.Clamp(int.Parse(r), 0, 5); break; case "music": AudioManager.I.Music(r); break; case "sound": AudioManager.I.Play(r); break; case "discover": { var q = r.Split('|'); gm.Discover(q[0], q.Length > 1 ? q[1] : q[0]); break; }
                    case "spawn": { float x = F(a[1]); var w = WorldManager.I; var e = w.SpawnEnemy(a[0], new Vector2(x, w.col.GroundY(x)), a.Length > 2 ? string.Join(" ", a, 2, a.Length - 2) : "", true); break; }
                    case "horse": gm.horses.Grant(a[0], a.Length > 1 ? string.Join(" ", a, 1, a.Length - 1) : "Widowmaker"); break; case "outfit": S.outfit = r; break; case "weather": S.weather = r; S.weatherLeft = 120; break; case "time": S.clock = F(r); break; case "save": gm.AutoSave(); break; case "dialogue": DialogueManager.I.Begin(r, null); break; case "say": { var q = r.Split('|'); var n = WorldManager.I.FindNpc(q[0]); if (n != null) n.Say(q[1], 4); break; }
                    case "shake": CameraManager.I.AddShake(F(r)); break; case "explode": WorldManager.I.Explode(new Vector2(F(a[0]), WorldManager.I.col.GroundY(F(a[0]))), 90, a.Length > 1 ? F(a[1]) : 0, null); break; case "end": gm.BeginEnding(); break;
                    default: Bad("unknown command '" + s + "'"); break;
                }
            }
            catch (System.FormatException e) { Bad("malformed '" + s + "': " + e.Message); } catch (System.IndexOutOfRangeException) { Bad("missing argument in '" + s + "'"); }
        }
    }
}
