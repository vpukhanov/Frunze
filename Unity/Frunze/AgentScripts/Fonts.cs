using System;
using System.Linq;
using UnityEditor;
using UnityEngine;
using TMPro;
using UnityEngine.TextCore.LowLevel;

public static class Fonts
{
    const string dir="Assets/Frunze/Fonts/";
    static string Build(string name)
    {
        string path=dir+name+" SDF.asset";
        var existing=AssetDatabase.LoadAssetAtPath<TMP_FontAsset>(path);
        if(existing)
        {
            // Extend existing static atlases in place, preserving all scene references.
            if(!existing.HasCharacter('«') || !existing.HasCharacter('»'))
            {
                existing.atlasPopulationMode=AtlasPopulationMode.Dynamic;
                try
                {
                    if(!existing.TryAddCharacters("«»",out string gaps,true))
                        throw new Exception(name+" missing "+gaps);
                }
                finally { existing.atlasPopulationMode=AtlasPopulationMode.Static; }
                EditorUtility.SetDirty(existing);
                EditorUtility.SetDirty(existing.atlasTexture);
                AssetDatabase.SaveAssets();
            }
            return name+" "+existing.characterTable.Count;
        }
        Font font=AssetDatabase.LoadAssetAtPath<Font>(dir+name+".ttf");
        if(!font) throw new Exception("Missing font "+name);
        var face=TMP_FontAsset.CreateFontAsset(font,80,8,GlyphRenderMode.SDFAA,2048,1024,AtlasPopulationMode.Dynamic,false);
        face.name=name+" SDF";
        var glyphs=String.Concat(Enumerable.Range(32,95).Select(i=>(char)i))
             +String.Concat(Enumerable.Range(1040,64).Select(i=>(char)i))+"Ёё«»°·×–—‘’“”…№©−↑↓←→↗●";
        face.TryAddCharacters(glyphs,out string missing,true);
        face.atlasPopulationMode=AtlasPopulationMode.Static;
        face.material.name=name+" type";
        face.atlasTexture.name=name+" atlas";
        AssetDatabase.CreateAsset(face,path);
        AssetDatabase.AddObjectToAsset(face.atlasTexture,face);
        AssetDatabase.AddObjectToAsset(face.material,face);
        EditorUtility.SetDirty(face);
        EditorUtility.SetDirty(face.material);
        EditorUtility.SetDirty(face.atlasTexture);
        AssetDatabase.SaveAssets();
        AssetDatabase.ImportAsset(path,ImportAssetOptions.ForceSynchronousImport);
        return name+" "+face.characterTable.Count+" missing "+missing;
    }
    public static object Apply()
    {
        return new[]{Build("ManropeBold"),Build("ManropeText"),Build("PlexMono")};
    }
}
