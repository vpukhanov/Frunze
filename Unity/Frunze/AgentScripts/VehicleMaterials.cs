using System;
using System.IO;
using UnityEditor;
using UnityEngine;

/// <summary>Build-time templates keep the instanced variants available when
/// Unity strips unused shaders on WebGL. Per-session light and environment
/// values are applied to copies. Do not globally disable shader stripping.</summary>
public static class VehicleMaterials
{
    const string Root="Assets/Frunze/Rendering/Resources/Frunze/";
    public static object Apply()
    {
        if(EditorApplication.isPlaying)throw new InvalidOperationException("Use Edit mode");
        int created=0;
        foreach(var key in new[]{"Bodywork","Cabin","Contact"})
        {
            string path=Root+key+" template.mat";
            var shader=AssetDatabase.LoadAssetAtPath<Shader>(Root+key+".shader");
            if(!shader || ShaderUtil.ShaderHasError(shader))throw new InvalidDataException("Vehicle shader "+key);
            var m=AssetDatabase.LoadAssetAtPath<Material>(path);
            if(!m)
            {
                m=new Material(shader);
                AssetDatabase.CreateAsset(m,path);
                created++;
            }
            if(m.shader!=shader || !m.enableInstancing)
            {
                m.shader=shader;
                m.enableInstancing=true;
                EditorUtility.SetDirty(m);
            }
        }
        AssetDatabase.SaveAssets();
        foreach(var key in new[]{"Bodywork","Cabin","Contact"})
        {
            var m=Resources.Load<Material>("Frunze/"+key+" template");
            if(!m || !m.enableInstancing)throw new InvalidDataException("Instancing missing on "+key);
        }
        return new {created,instanced=3};
    }
}
