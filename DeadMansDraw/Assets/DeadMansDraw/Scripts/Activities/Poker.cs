using System;
using System.Collections.Generic;
using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Five-card draw rules, separate from presentation so they can be tested.</summary>
    public static class PokerRules
    {
        public static readonly string[] Names = { "High card", "A pair", "Two pair", "Three of a kind", "Straight", "Flush", "Full house", "Four of a kind", "Straight flush" };
        /// <summary>Card = rank(2..14)*4+suit. Higher score wins; category is score >> 20.</summary>
        public static int Score(int[] h)
        {
            var r = new int[5]; var cnt = new int[15]; bool flush = true; for (int i = 0; i < 5; i++) { r[i] = h[i] >> 2; cnt[r[i]]++; if ((h[i] & 3) != (h[0] & 3)) flush = false; }
            Array.Sort(r, (a, b) => cnt[a] != cnt[b] ? cnt[b] - cnt[a] : b - a); bool straight = cnt[r[0]] == 1 && r[0] - r[4] == 4; int top = r[0]; if (!straight && cnt[r[0]] == 1 && r[0] == 14 && r[1] == 5 && r[4] == 2) { straight = true; top = 5; }
            int c = straight && flush ? 8 : cnt[r[0]] == 4 ? 7 : cnt[r[0]] == 3 && cnt[r[3]] == 2 ? 6 : flush ? 5 : straight ? 4 : cnt[r[0]] == 3 ? 3 : cnt[r[0]] == 2 && cnt[r[2]] == 2 ? 2 : cnt[r[0]] == 2 ? 1 : 0; if (straight) return c << 20 | top; int s = c; foreach (var x in r) s = s << 4 | x; return s;
        }
        public static List<int> Discards(int[] h)
        {
            var d = new List<int>(); int cat = Score(h) >> 20; if (cat >= 4) return d; var cnt = new int[15]; var su = new int[4]; foreach (var c in h) { cnt[c >> 2]++; su[c & 3]++; } for (int s = 0; s < 4; s++) if (su[s] == 4 && cat < 1) { for (int i = 0; i < 5; i++) if ((h[i] & 3) != s) d.Add(i); return d; } for (int i = 0; i < 5; i++) if (cnt[h[i] >> 2] == 1) d.Add(i); if (cat == 0) { int hi = 0; for (int i = 1; i < 5; i++) if (h[i] > h[hi]) hi = i; d.Remove(hi); } while (d.Count > 3) d.RemoveAt(d.Count - 1); return d;
        }
    }
    public class PokerTable
    {
        public class Seat { public string name, sprite; public int[] hand = new int[5]; public bool folded; public int put, stack; public string say = ""; public float nerve; } public enum Phase { Ante, First, Respond, Draw, Second, Respond2, Show }
        public readonly Seat[] seats; public Phase phase = Phase.Ante; public int pot, stake, toCall; public string msg = ""; readonly List<int> deck = new List<int>(); int dk; public bool[] held = new bool[5]; public int winner = -1, won; public Func<int> money; public Action<int> pay; bool raised;
        public PokerTable(int s) { stake = s; seats = new[] { new Seat { name = "You", sprite = "rook" }, new Seat { name = "Dutch", sprite = "townsman2", nerve = .3f, stack = s * 60 }, new Seat { name = "Mrs. Vane", sprite = "townswoman", nerve = .12f, stack = s * 60 }, new Seat { name = "Old Pell", sprite = "trapper", nerve = .5f, stack = s * 60 } }; msg = "Ante is $" + s + "."; }
        void Put(int i, int n) { seats[i].put += n; pot += n; if (i == 0) pay(-n); else seats[i].stack -= n; }
        public bool Deal() { if (money() < stake) { msg = "You can't cover the ante."; return false; } deck.Clear(); for (int i = 8; i < 60; i++) deck.Add(i); for (int i = deck.Count - 1; i > 0; i--) { int j = Rng.Range(0, i + 1); int t = deck[i]; deck[i] = deck[j]; deck[j] = t; } dk = 0; pot = 0; winner = -1; for (int i = 0; i < 4; i++) { var s = seats[i]; s.folded = false; s.put = 0; s.say = ""; if (i > 0 && s.stack < stake * 6) s.stack = stake * 60; for (int c = 0; c < 5; c++) s.hand[c] = deck[dk++]; Array.Sort(s.hand, (a, b) => b - a); Put(i, stake); } held = new bool[5]; phase = Phase.First; toCall = 0; raised = false; msg = "Your bet."; return true; }
        float Strength(Seat s) { int sc = PokerRules.Score(s.hand), c = sc >> 20; return c == 0 ? .05f + (s.hand[0] >> 2) * .01f : c == 1 ? .34f + ((sc >> 16) & 15) * .016f : c == 2 ? .68f : c == 3 ? .8f : .95f; }
        int Bet { get { return phase == Phase.Second || phase == Phase.Respond2 ? stake * 4 : stake * 2; } } public int BetSize { get { return Bet; } }
        bool second { get { return phase == Phase.Second || phase == Phase.Respond2; } }
        public void Act_(int a) // 0 check/call, 1 bet/raise, 2 fold
        {
            if (phase == Phase.Respond || phase == Phase.Respond2) { if (a == 2) { seats[0].folded = true; msg = "You fold."; } else { if (money() < toCall) { msg = "You can't cover it."; return; } Put(0, toCall); } Next(); return; }
            if (phase != Phase.First && phase != Phase.Second) return; if (a == 2) { seats[0].folded = true; msg = "You fold."; Bots(0); Next(); return; }
            if (a == 1) { if (money() < Bet) { msg = "You can't cover the bet."; return; } Put(0, Bet); Bots(Bet); if (toCall > 0) { phase = second ? Phase.Respond2 : Phase.Respond; return; } Next(); } else { Bots(0); if (toCall > 0) { phase = second ? Phase.Respond2 : Phase.Respond; return; } Next(); }
        }
        void Bots(int bet)
        {
            toCall = 0; int cur = bet; int who = 0; for (int i = 1; i < 4; i++) { var s = seats[i]; if (s.folded) continue; float k = Strength(s) + Rng.Range(-.12f, .12f); bool bluff = Rng.Chance(s.nerve * .22f); if (cur == 0) { if (k > .62f || bluff) { cur = Bet; who = i; Put(i, cur); s.say = "Bets $" + cur; } else s.say = "Checks"; } else if (who == 0 && !raised && (k > .8f || bluff && k > .3f)) { raised = true; Put(i, cur + Bet); who = i; toCall = Bet; cur += Bet; s.say = "Raises $" + Bet; } else if (k > .36f - s.nerve * .2f) { Put(i, cur); s.say = "Calls"; } else { s.folded = true; s.say = "Folds"; } }
            if (who > 0) { toCall = bet == 0 ? cur : toCall; for (int i = 1; i < who; i++) { var s = seats[i]; if (s.folded) continue; int need = cur - (bet == 0 ? 0 : bet); if (Strength(s) > .38f - s.nerve * .15f) { Put(i, need); s.say = "Calls"; } else { s.folded = true; s.say = "Folds"; } } msg = seats[who].name + (bet == 0 ? " bets. " : " raises. ") + "$" + toCall + " to stay."; } if (seats[0].folded) toCall = 0;
        }
        int Live() { int n = 0; foreach (var s in seats) if (!s.folded) n++; return n; }
        void Next() { toCall = 0; raised = false; if (Live() == 1 || seats[0].folded) { Show(); return; } if (phase == Phase.First || phase == Phase.Respond) { phase = Phase.Draw; msg = "Choose cards to throw away."; held = new bool[5]; } else Show(); }
        public void Draw() { int n = 0; for (int i = 0; i < 5; i++) if (held[i]) { seats[0].hand[i] = deck[dk++]; n++; } Array.Sort(seats[0].hand, (a, b) => b - a); for (int i = 1; i < 4; i++) { var s = seats[i]; if (s.folded) continue; var d = PokerRules.Discards(s.hand); foreach (var c in d) s.hand[c] = deck[dk++]; Array.Sort(s.hand, (a, b) => b - a); s.say = d.Count == 0 ? "Stands pat" : "Draws " + d.Count; } held = new bool[5]; phase = Phase.Second; msg = n == 0 ? "You stand pat. Your bet." : "Your bet."; }
        void Show() { int best = -1, bi = 0; for (int i = 0; i < 4; i++) if (!seats[i].folded) { int s = PokerRules.Score(seats[i].hand); if (s > best) { best = s; bi = i; } } winner = bi; won = pot; if (bi == 0) { pay(pot); msg = "You take $" + pot + " with " + PokerRules.Names[best >> 20].ToLower() + "."; } else { seats[bi].stack += pot; msg = seats[bi].name + " takes $" + pot + (Live() > 1 ? " with " + PokerRules.Names[best >> 20].ToLower() : "") + "."; } phase = Phase.Show; }
    }
}
