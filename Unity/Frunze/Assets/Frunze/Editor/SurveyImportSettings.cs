using System.IO;
using UnityEditor;
using UnityEngine;

namespace Frunze.Editor
{
    // Preserve packed landmark IDs, centimetre offsets and branch cutouts.
    // The district shaders treat the photo atlases as display-space samples
    // and convert to scene-linear only when writing the lit result.
    public sealed class SurveyImportSettings : AssetPostprocessor
    {
        static void OnPostprocessAllAssets(string[] imported,string[] removed,string[] moved,string[] from)
        {
            if(EditorApplication.isPlayingOrWillChangePlaymode)return;
            foreach(string path in imported)
            {
                if(!path.StartsWith("Assets/Frunze/Survey/"))continue;
                foreach(var site in UnityEngine.Object.FindObjectsByType<District>())
                    site.InvalidatePreview();
                break;
            }
        }

        void OnPreprocessAudio()
        {
            if(!assetPath.StartsWith("Assets/Frunze/Survey/Audio/"))return;
            var importer=(AudioImporter)assetImporter;
            var settings=importer.defaultSampleSettings;
            settings.preloadAudioData=true;
            importer.defaultSampleSettings=settings;
        }
        void OnPreprocessTexture()
        {
            if (!assetPath.StartsWith("Assets/Frunze/Survey/")) return;
            string file = Path.GetFileName(assetPath);
            bool sky = file == "sky.jpg";
            bool field = file == "field.png";
            bool data = field || file == "elevation.png";
            var imp = (TextureImporter)assetImporter;
            imp.textureType = TextureImporterType.Default;
            imp.maxTextureSize = 4096;
            imp.npotScale = TextureImporterNPOTScale.None;
            imp.sRGBTexture = file == "plan.png";
            imp.textureCompression = TextureImporterCompression.Uncompressed;
            imp.alphaSource = TextureImporterAlphaSource.FromInput;
            imp.alphaIsTransparency = file == "branches.png";
            imp.mipmapEnabled = !data;
            imp.wrapMode = TextureWrapMode.Clamp;
            if (sky) imp.wrapModeU = TextureWrapMode.Repeat;
            imp.filterMode = data ? FilterMode.Bilinear : FilterMode.Trilinear;
            imp.anisoLevel = data || sky ? 1 : 4;
            imp.isReadable = field;
        }
    }
}
