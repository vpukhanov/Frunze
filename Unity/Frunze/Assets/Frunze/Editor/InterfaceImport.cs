using System.IO;
using UnityEditor;
using UnityEngine;

namespace Frunze.Editor
{
    public sealed class InterfaceImport : AssetPostprocessor
    {
        void OnPreprocessTexture()
        {
            if(!assetPath.StartsWith("Assets/Frunze/Interface/Glyphs/"))return;
            var imp=(TextureImporter)assetImporter;
            imp.textureType=TextureImporterType.Sprite;
            imp.spriteImportMode=SpriteImportMode.Single;
            imp.alphaIsTransparency=true;
            imp.sRGBTexture=true;
            imp.mipmapEnabled=false;
            imp.npotScale=TextureImporterNPOTScale.None;
            imp.wrapMode=TextureWrapMode.Clamp;
            imp.textureCompression=TextureImporterCompression.Uncompressed;
            imp.filterMode=FilterMode.Bilinear;
            imp.spritePixelsPerUnit=100;
            string key=Path.GetFileNameWithoutExtension(assetPath);
            float border=key=="card"?26:key=="small"?16:key=="chip"?10:key=="pill"?39:0;
            imp.spriteBorder=Vector4.one*border;
            var settings=new TextureImporterSettings();
            imp.ReadTextureSettings(settings);
            settings.spriteMeshType=SpriteMeshType.FullRect;
            imp.SetTextureSettings(settings);
        }
    }
}
