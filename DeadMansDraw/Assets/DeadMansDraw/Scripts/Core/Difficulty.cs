namespace DeadMansDraw
{
    /// <summary>One game, two levels of challenge: gentle on a touch screen, tough with a keyboard, mouse or controller. Every number that differs is here.</summary>
    public static class Difficulty
    {
        public static bool Touch { get { return GameInput.UsingTouch; } }
        /// <summary>Damage the player takes, and deals to enemies.</summary>
        public static float Taken { get { return Touch ? .5f : 1.25f; } } public static float Dealt { get { return Touch ? 1.4f : .92f; } }
        /// <summary>How long enemies take to react, aim and fire again, and how wide their shots go.</summary>
        public static float EnemyTime { get { return Touch ? 1.5f : .82f; } } public static float EnemySpread { get { return Touch ? 1.6f : .85f; } }
        /// <summary>Resting brings health back to this share, this many points a second.</summary>
        public static float RestTo { get { return Touch ? 1 : .3f; } } public static float RestRate { get { return Touch ? 6 : 2; } }
        /// <summary>Duels: the rival's reaction is scaled and delayed, his accuracy scaled, and the speed of the player's rising sight scaled.</summary>
        public static float RivalScale { get { return Touch ? 1.5f : .92f; } } public static float RivalDelay { get { return Touch ? .45f : 0; } } public static float RivalAccuracy { get { return Touch ? .6f : 1; } } public static float SightSpeed { get { return Touch ? 1 : 1.1f; } }
        /// <summary>On a touch screen the gun fires by itself at enemies ahead, and one tap wins the draw: an early tap is no foul and the shot goes off on target.</summary>
        public static bool AutoFire { get { return Touch; } } public static bool AutoDuel { get { return Touch; } }
    }
}
