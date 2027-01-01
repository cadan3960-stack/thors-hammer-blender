using UnityEditor;
using UnityEngine;
namespace DeadMansDraw.EditorTools
{
    /// <summary>Imports everything in Resources/Art as crisp, uncompressed pixel art. Atlas pages are up to 4096 pixels wide, above Unity's default limit.</summary>
    public class ArtImport : AssetPostprocessor
    {
        void OnPreprocessTexture()
        {
            if (!assetPath.Replace('\\', '/').Contains("DeadMansDraw/Resources/Art/")) return; var t = (TextureImporter)assetImporter;
            t.textureType = TextureImporterType.Default; t.npotScale = TextureImporterNPOTScale.None; t.mipmapEnabled = false; t.filterMode = FilterMode.Point; t.textureCompression = TextureImporterCompression.Uncompressed; t.maxTextureSize = 4096; t.alphaIsTransparency = true; t.isReadable = false; t.anisoLevel = 0;
        }
    }
}
