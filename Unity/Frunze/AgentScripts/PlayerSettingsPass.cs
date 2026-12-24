using UnityEngine;
using UnityEditor;
using UnityEditor.Build;
using UnityEngine.Rendering.Universal;
using System;
using System.Linq;

public static class PlayerSettingsPass
{
    public static object Apply()
    {
        if(EditorApplication.isPlaying)throw new InvalidOperationException("Use Edit mode");
        var pc=AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>("Assets/Settings/PC_RPAsset.asset");
        var mobile=AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>("Assets/Settings/Mobile_RPAsset.asset");
        pc.msaaSampleCount=4;
        mobile.msaaSampleCount=1;
        mobile.renderScale=.91f;
        EditorUtility.SetDirty(pc);EditorUtility.SetDirty(mobile);
        var icon=AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Frunze/Interface/Glyphs/Application.png");
        if(!icon)throw new Exception("Missing Frunze app icon");
        var sizes=PlayerSettings.GetIconSizes(NamedBuildTarget.Unknown,IconKind.Application);
        PlayerSettings.SetIcons(NamedBuildTarget.Unknown,Enumerable.Repeat(icon,Math.Max(1,sizes.Length)).ToArray(),IconKind.Application);
        PlayerSettings.SetApplicationIdentifier(NamedBuildTarget.Standalone,"local.frunze.explorer");
        PlayerSettings.productName="Frunze";
        PlayerSettings.companyName="Frunze";
        // Keep the release number tracked in ProjectSettings.asset.
        PlayerSettings.SplashScreen.show=false;
        PlayerSettings.WebGL.template="PROJECT:Frunze";
        PlayerSettings.WebGL.compressionFormat=WebGLCompressionFormat.Gzip;
        PlayerSettings.WebGL.decompressionFallback=false;
        PlayerSettings.WebGL.dataCaching=false;
        PlayerSettings.WebGL.initialMemorySize=384;
        PlayerSettings.WebGL.maximumMemorySize=2048;
        AssetDatabase.SaveAssets();
        return new {version=PlayerSettings.bundleVersion,web=PlayerSettings.WebGL.template,icon=icon.name,slots=sizes.Length,
            desktop=pc.msaaSampleCount,mobile=mobile.renderScale,id=PlayerSettings.GetApplicationIdentifier(NamedBuildTarget.Standalone),
            cloud=Application.cloudProjectId};
    }
}
