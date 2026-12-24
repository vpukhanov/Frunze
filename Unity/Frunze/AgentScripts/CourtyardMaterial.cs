// Optional editor builder. Creates only the yard's own material if missing.
// Reuse the district array so gravel picks up the same sub-centimetre grain.
using System;
using System.Linq;
using UnityEditor;
using UnityEditor.Rendering;
using UnityEngine;

public static class CourtyardMaterial
{
    const string Area="Assets/Frunze/Courtyards/";
    const string Path=Area+"Resources/FrunzeCourtyardWear.mat";

    public static object Apply()
    {
        if(Application.isPlaying)throw new InvalidOperationException("Run in Edit mode");
        var shader=AssetDatabase.LoadAssetAtPath<Shader>(Area+"CourtyardWear.shader");
        if(!shader || ShaderUtil.ShaderHasError(shader))throw new Exception("Ground wear shader failed to import");
        var layers=AssetDatabase.LoadAssetAtPath<Texture2DArray>("Assets/Frunze/Survey/Albedo.frlayers");
        if(!layers || layers.depth<12)throw new Exception("Missing district texture layers");
        var mat=AssetDatabase.LoadAssetAtPath<Material>(Path);
        bool created=!mat;
        if(created)
        {
            mat=new Material(shader){name="FrunzeCourtyardWear"};
            AssetDatabase.CreateAsset(mat,Path);
        }
        if(mat.shader!=shader || !mat.enableInstancing || mat.GetTexture("_Layers")!=layers)
        {
            mat.shader=shader;
            mat.enableInstancing=true;
            mat.SetTexture("_Layers",layers);
            EditorUtility.SetDirty(mat);
            AssetDatabase.SaveAssetIfDirty(mat);
        }
        return new{created,asset=Path};
    }

    public static object Shaders()
    {
        var shader=AssetDatabase.LoadAssetAtPath<Shader>(Area+"CourtyardWear.shader");
        var pass=ShaderUtil.GetShaderData(shader).GetSubshader(0).GetPass(0);
        int count=0,samplers=0;
        foreach(var keywords in new[]{Array.Empty<string>(),new[]{"INSTANCING_ON"}})
        {
            void Compile(ShaderCompilerPlatform api,BuildTarget target,ShaderType stage)
            {
                var info=pass.CompileVariant(stage,keywords,api,target);
                if(!info.Success || info.ShaderData.Length==0)
                    throw new Exception(api+" "+stage+" "+string.Join(" ",info.Messages.Select(m=>m.message)));
                samplers=Math.Max(samplers,info.TextureBindings.Length);
                count++;
            }
            Compile(ShaderCompilerPlatform.GLES3x,BuildTarget.WebGL,ShaderType.Vertex);
            Compile(ShaderCompilerPlatform.Metal,BuildTarget.StandaloneOSX,ShaderType.Vertex);
            Compile(ShaderCompilerPlatform.Metal,BuildTarget.StandaloneOSX,ShaderType.Fragment);
        }
        if(samplers>1)throw new Exception("Unexpected texture bindings");
        return new{count,samplers};
    }
}
