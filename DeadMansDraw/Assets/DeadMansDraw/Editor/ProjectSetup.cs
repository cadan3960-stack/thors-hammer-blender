using System.IO;
using UnityEditor;
using UnityEngine;
namespace DeadMansDraw.EditorTools
{
    /// <summary>Checks the settings the game relies on when the project opens, and builds the Windows player.
    /// Menu: Dead Man's Draw. Command line: -executeMethod DeadMansDraw.EditorTools.ProjectSetup.BuildWindows</summary>
    [InitializeOnLoad]
    public static class ProjectSetup
    {
        const string Scene = "Assets/DeadMansDraw/Scenes/Main.unity";
        static ProjectSetup() { EditorApplication.delayCall += Apply; }

        [MenuItem("Dead Man's Draw/Check project settings")]
        public static void Apply()
        {
            // The lighting shader works in gamma space; in linear space the picture comes out washed.
            if (PlayerSettings.colorSpace != ColorSpace.Gamma) PlayerSettings.colorSpace = ColorSpace.Gamma;
            if (PlayerSettings.productName != "Dead Man's Draw") PlayerSettings.productName = "Dead Man's Draw";
            EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(Scene, true) };
        }

        [MenuItem("Dead Man's Draw/Build for Windows")]
        public static void BuildWindows()
        {
            Apply(); Directory.CreateDirectory("Builds/Windows");
            var report = BuildPipeline.BuildPlayer(new[] { Scene }, "Builds/Windows/DeadMansDraw.exe", BuildTarget.StandaloneWindows64, BuildOptions.None);
            bool ok = report.summary.result == UnityEditor.Build.Reporting.BuildResult.Succeeded;
            Debug.Log(ok ? "Built Builds/Windows/DeadMansDraw.exe" : "The build failed: " + report.summary.totalErrors + " errors, see the Console.");
            if (Application.isBatchMode) EditorApplication.Exit(ok ? 0 : 1);
        }
    }
}
