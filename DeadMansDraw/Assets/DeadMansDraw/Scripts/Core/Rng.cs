using System;
using UnityEngine;
namespace DeadMansDraw
{
    /// <summary>Single random source so automated playtests can be seeded and replayed.</summary>
    public static class Rng
    {
        static System.Random r = new System.Random();
        public static void Seed(int s) { r = new System.Random(s); }
        public static float Value { get { return (float)r.NextDouble(); } }
        public static float Range(float a, float b) { return a + (b - a) * (float)r.NextDouble(); }
        public static int Range(int a, int bExclusive) { return bExclusive <= a ? a : r.Next(a, bExclusive); }
        public static bool Chance(float p) { return r.NextDouble() < p; }
        public static T Pick<T>(T[] a) { return a[r.Next(a.Length)]; }
        public static int Sign { get { return r.Next(2) == 0 ? -1 : 1; } }
    }
}
