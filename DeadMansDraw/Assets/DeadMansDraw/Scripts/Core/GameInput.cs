using UnityEngine;
namespace DeadMansDraw
{
    public enum Act { Left, Right, Up, Down, Jump, Crouch, Dodge, Fire, Aim, Reload, Interact, NextWeapon, PrevWeapon, Throw, Use, Draw, Horse, Inventory, Map, Journal, Pause, Accept, Back, Run, TabL, TabR, Sight }

    /// <summary>Maps devices to actions. Reads keyboard, mouse and XInput-style pads through the built-in Input Manager.
    /// "Inject" lets touch overlays and automated playtests press actions without a device.</summary>
    public static class GameInput
    {
        static readonly KeyCode[] keys = new KeyCode[27], defaults = {
            KeyCode.A, KeyCode.D, KeyCode.W, KeyCode.S, KeyCode.Space, KeyCode.S, KeyCode.LeftShift, KeyCode.Mouse0, KeyCode.Mouse1, KeyCode.R, KeyCode.E, KeyCode.Q, KeyCode.Z,
            KeyCode.G, KeyCode.F, KeyCode.X, KeyCode.H, KeyCode.I, KeyCode.M, KeyCode.J, KeyCode.Escape, KeyCode.Return, KeyCode.Backspace, KeyCode.LeftControl, KeyCode.Q, KeyCode.E, KeyCode.V };
        static readonly KeyCode[] alt = {
            KeyCode.LeftArrow, KeyCode.RightArrow, KeyCode.UpArrow, KeyCode.DownArrow, KeyCode.None, KeyCode.DownArrow, KeyCode.None, KeyCode.K, KeyCode.L, KeyCode.None, KeyCode.None, KeyCode.None, KeyCode.None,
            KeyCode.None, KeyCode.None, KeyCode.None, KeyCode.None, KeyCode.Tab, KeyCode.None, KeyCode.None, KeyCode.P, KeyCode.Space, KeyCode.Escape, KeyCode.None, KeyCode.None, KeyCode.None, KeyCode.None };
        // A0 B1 X2 Y3 LB4 RB5 Back6 Start7 LS8 RS9
        static readonly int[] pad = { -1, -1, -1, -1, 0, -1, 1, -1, -1, 2, 3, 5, -1, -1, -1, -1, 8, -1, 6, -1, 7, 0, 1, -1, 4, 5, 9 };
        static readonly bool[] held = new bool[27], prev = new bool[27], inj = new bool[27];
        static readonly float[] repeat = new float[27];
        public static int Count { get { return keys.Length; } } public static bool UsingPad, UsingInjectedAim; public static Vector2 InjectedAim;
        public static Vector2 Stick, RStick, MouseScreen; static Vector2 lastMouse; public static float MouseIdle = 99;

        public static void Inject(Act a, bool down) { inj[(int)a] = down; }
        public static void ClearInjected() { for (int i = 0; i < inj.Length; i++) inj[i] = false; UsingInjectedAim = false; }
        public static KeyCode Key(Act a) { return keys[(int)a]; }
        public static void Rebind(Act a, KeyCode k) { keys[(int)a] = k; }
        public static void ResetBindings() { defaults.CopyTo(keys, 0); }
        public static void LoadBindings(int[] k) { ResetBindings(); if (k != null && k.Length <= keys.Length) for (int i = 0; i < k.Length; i++) keys[i] = (KeyCode)k[i]; }
        public static int[] DumpBindings() { var o = new int[keys.Length]; for (int i = 0; i < o.Length; i++) o[i] = (int)keys[i]; return o; }

        static float Axis(string n) { try { return Input.GetAxisRaw(n); } catch { return 0; } }
        public static void Poll(float dt)
        {
            bool padOn = SettingsManager.S.gamepad; bool anyPad = false, anyKey = false;
            Stick = padOn ? new Vector2(Axis("PadX"), Axis("PadY")) : Vector2.zero; RStick = padOn ? new Vector2(Axis("PadRX"), Axis("PadRY")) : Vector2.zero;
            var dpad = padOn ? new Vector2(Axis("PadDX"), Axis("PadDY")) : Vector2.zero; float lt = padOn ? Axis("PadLT") : 0, rt = padOn ? Axis("PadRT") : 0;
            if (Stick.magnitude < .25f) Stick = Vector2.zero; if (RStick.magnitude < .3f) RStick = Vector2.zero;
            for (int i = 0; i < held.Length; i++)
            {
                prev[i] = held[i];
                bool k = (keys[i] != KeyCode.None && Input.GetKey(keys[i])) || (alt[i] != KeyCode.None && Input.GetKey(alt[i]));
                bool p = padOn && pad[i] >= 0 && Input.GetKey(KeyCode.JoystickButton0 + pad[i]);
                switch ((Act)i)
                {
                    case Act.Left: p |= Stick.x < -.4f || dpad.x < -.5f; break;
                    case Act.Right: p |= Stick.x > .4f || dpad.x > .5f; break;
                    case Act.Up: p |= Stick.y > .5f || dpad.y > .5f; break;
                    case Act.Down: p |= Stick.y < -.5f || dpad.y < -.5f; break;
                    case Act.Crouch: p |= Stick.y < -.6f; break;
                    case Act.Fire: p |= rt > .4f; break;
                    case Act.Aim: p |= lt > .4f; break;
                    case Act.Use: p |= dpad.y > .5f; break;
                    case Act.Throw: p |= padOn && Input.GetKey(KeyCode.JoystickButton4); break;
                    case Act.NextWeapon: k |= Input.mouseScrollDelta.y < -.1f; break;
                    case Act.PrevWeapon: k |= Input.mouseScrollDelta.y > .1f; break;
                }
                held[i] = k || p || inj[i]; anyPad |= p; anyKey |= k;
                repeat[i] = held[i] ? repeat[i] + dt : 0;
            }
            MouseScreen = Input.mousePosition; MouseIdle += dt;
            if ((MouseScreen - lastMouse).sqrMagnitude > 4) { anyKey = true; MouseIdle = 0; lastMouse = MouseScreen; }
            if (anyPad) UsingPad = true; else if (anyKey) UsingPad = false;
        }
        public static bool Held(Act a) { return held[(int)a]; }
        public static bool Down(Act a) { return held[(int)a] && !prev[(int)a]; }
        public static bool Up(Act a) { return !held[(int)a] && prev[(int)a]; }
        /// <summary>Press or auto-repeat, for menus.</summary>
        public static bool Repeat(Act a) { if (Down(a)) return true; float r = repeat[(int)a]; if (r > .42f) { repeat[(int)a] = .34f; return true; } return false; }
        public static void Consume(Act a) { prev[(int)a] = true; }
        public static float MoveX { get { float s = Mathf.Abs(Stick.x) > .25f ? Stick.x : 0; return Mathf.Clamp(s + (Held(Act.Right) && s == 0 ? 1 : 0) - (Held(Act.Left) && s == 0 ? 1 : 0), -1, 1); } }
        static readonly string[] padNames = { "", "", "", "", "A", "Stick down", "B", "RT", "LT", "X", "Y", "RB", "", "LB", "D-pad up", "", "LS click", "", "Back", "", "Start", "A", "B", "", "LB", "RB", "RS click" };
        /// <summary>Set by a touch overlay, so hints name its buttons.</summary>
        public static bool UsingTouch; static readonly string[] touchNames = { "Left", "Right", "Up", "Down", "Jump", "Down", "Roll", "Fire", "Fire", "Load", "Use", "Gun", "Gun", "Throw", "Heal", "Draw", "Horse", "Bag", "Map", "Journal", "Menu", "Tap", "Back", "Run", "<", ">", "Eye" };
        public static string Label(Act a) { if (UsingTouch) return touchNames[(int)a]; if (UsingPad && padNames[(int)a] != "") return padNames[(int)a]; return KeyName(keys[(int)a]); }
        public static string KeyName(KeyCode k)
        {
            switch (k)
            {
                case KeyCode.Mouse0: return "LMB"; case KeyCode.Mouse1: return "RMB"; case KeyCode.Mouse2: return "MMB"; case KeyCode.LeftShift: return "Shift"; case KeyCode.LeftControl: return "Ctrl"; case KeyCode.Return: return "Enter"; case KeyCode.Escape: return "Esc";
                case KeyCode.Backspace: return "Bksp"; case KeyCode.LeftArrow: return "Left"; case KeyCode.RightArrow: return "Right"; case KeyCode.UpArrow: return "Up"; case KeyCode.DownArrow: return "Down"; case KeyCode.None: return "-";
            }
            var s = k.ToString(); return s.StartsWith("Alpha") ? s.Substring(5) : s;
        }
    }
}
