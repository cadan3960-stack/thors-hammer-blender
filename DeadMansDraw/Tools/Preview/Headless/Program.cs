using System; using System.IO; using System.Linq; using UnityEngine; using DeadMansDraw;
static class Program
{
    public static FileHost host; public const float Dt = 1 / 60f;
    static int Main(string[] a)
    {
        string dir = AppContext.BaseDirectory; while (!Directory.Exists(Path.Combine(dir, "Assets"))) dir = Path.GetDirectoryName(dir); string tmp = Path.Combine(Path.GetTempPath(), "dmd-headless-" + Environment.ProcessId);
        host = new FileHost(Path.Combine(dir, "Assets/DeadMansDraw/Resources"), tmp) { Verbose = a.Contains("-v") }; Host.I = host; string mode = a.Length > 0 ? a[0] : "check"; int seed = a.Length > 1 && int.TryParse(a[1], out int n) ? n : 1; Rng.Seed(seed);
        try { Bootstrap.Boot(); GameManager.I.externalDrive = true; if (mode == "check") return Checks.Run(a.Length > 1 ? a[1] : "all"); if (mode == "play") return new Bot(seed, a.Contains("-main")).Run(); Console.WriteLine("usage: Headless check [levels|talk|screens|frontier] | play <seed> [-main] [-v]"); return 2; } finally { try { Directory.Delete(tmp, true); } catch { } }
    }
    public static void Frames(int n) { for (int i = 0; i < n; i++) { GameManager.I.Step(Dt); Host.Frame(Dt); } }
    public static void Quiet() { UIManager.I.CloseAll(); DialogueManager.I.Abort(); }
    public static void NewGame() { GameManager.I.NewGame(1); Frames(40); Quiet(); }
    public static void NewGameFast() { GameInput.ClearInjected(); GameManager.I.ToTitle(); Frames(20); GameManager.I.NewGame(1); Frames(40); Quiet(); }
}
