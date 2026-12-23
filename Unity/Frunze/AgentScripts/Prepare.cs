// Reapply the original lighting preset through Unity's public Editor APIs.
// Invoke inside the Unity project with "unity command script run --file
// AgentScripts/Prepare.cs --entry Prepare.Apply".
using System;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine.SceneManagement;

public static class Prepare
{
    static Color Hex(string value) { if(!ColorUtility.TryParseHtmlString("#"+value,out var result)) throw new ArgumentException(value); return result; }
    static T Override<T>(VolumeProfile profile) where T : VolumeComponent
    {
        if(!profile.TryGet<T>(out var value)) {
            value=profile.Add<T>(true);
            value.name=typeof(T).Name;
            AssetDatabase.AddObjectToAsset(value,profile);
        }
        value.active=true;
        EditorUtility.SetDirty(value);
        return value;
    }

    static void Quality(UniversalRenderPipelineAsset pipe,bool desktop)
    {
        if(!pipe) throw new Exception("Missing URP asset");
        pipe.supportsHDR = true;
        var settings = new SerializedObject(pipe);
        settings.FindProperty("m_ShadowDistance").floatValue = desktop ? 196 : 104;
        settings.FindProperty("m_MainLightShadowmapResolution").intValue = desktop ? 4096 : 2048;
        settings.FindProperty("m_ShadowCascadeCount").intValue = desktop ? 4 : 2;
        settings.FindProperty("m_Cascade4Split").vector3Value = new Vector3(.093f,.246f,.504f);
        settings.FindProperty("m_Cascade2Split").floatValue = .248f;
        settings.FindProperty("m_CascadeBorder").floatValue = .12f;
        settings.FindProperty("m_ShadowDepthBias").floatValue = .65f;
        settings.FindProperty("m_ShadowNormalBias").floatValue = .65f;
        settings.FindProperty("m_SoftShadowsSupported").boolValue = true;
        settings.ApplyModifiedProperties();
        EditorUtility.SetDirty(pipe);
    }

    public static object Apply()
    {
        const string scenePath = "Assets/Scenes/Frunze.unity";
        const string art = "Assets/Frunze/Rendering/";
        var scene = SceneManager.GetActiveScene();
        if(scene.path=="Assets/Scenes/SampleScene.unity" && !System.IO.File.Exists(scenePath)) {
            if(!EditorSceneManager.SaveScene(scene,scenePath)) throw new Exception("Could not save the first scene");
            scene=SceneManager.GetActiveScene();
        }
        if(scene.path!=scenePath) throw new InvalidOperationException("Open the Frunze scene first.");
        var cam=Camera.main;
        var camData=cam.GetUniversalAdditionalCameraData();
        var sun=UnityEngine.Object.FindObjectsByType<Light>().Single(o=>o.type==LightType.Directional);
        var vol=UnityEngine.Object.FindObjectsByType<Volume>().Single(o=>o.isGlobal);
        int tier=Array.IndexOf(QualitySettings.names,"PC");
        QualitySettings.SetQualityLevel(tier,true);
        Quality(UniversalRenderPipeline.asset,true);
        Quality(AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>("Assets/Settings/Mobile_RPAsset.asset"),false);
        camData.renderPostProcessing=true;
        camData.renderShadows = true;
        camData.volumeLayerMask=1;
        camData.antialiasing=AntialiasingMode.SubpixelMorphologicalAntiAliasing;
        camData.antialiasingQuality=AntialiasingQuality.High;
        cam.allowHDR=true;
        cam.nearClipPlane=.067f;
        cam.farClipPlane=1430;
        cam.fieldOfView=68;
        cam.clearFlags=CameraClearFlags.Skybox;
        cam.transform.SetPositionAndRotation(new Vector3(159.9f, .75f, -18.2f),Quaternion.Euler(-6,351,0));
        sun.color=Hex("FFF1D9");
        sun.intensity=1.22f;
        sun.useColorTemperature=false;
        sun.shadows=LightShadows.Soft;
        sun.shadowStrength=.92f;
        sun.transform.rotation=Quaternion.LookRotation(new Vector3(.71f,-.855f,.49f));
        RenderSettings.sun=sun;
        RenderSettings.ambientMode=AmbientMode.Trilight;
        RenderSettings.ambientSkyColor=Hex("B3CADA");
        RenderSettings.ambientEquatorColor=Hex("948F85");
        RenderSettings.ambientGroundColor=Hex("665347");
        RenderSettings.fog=false;
        var sky=AssetDatabase.LoadAssetAtPath<Material>(art+"Yaroslavl Sky.mat");
        if(!sky){
            var shader=Shader.Find("Skybox/Panoramic");
            if(!shader) throw new Exception("Sky shader unavailable");
            sky=new Material(shader);
            AssetDatabase.CreateAsset(sky,art+"Yaroslavl Sky.mat");
        }
        if(sky.shader.name=="Skybox/Panoramic"){
            sky.SetTexture("_MainTex", AssetDatabase.LoadAssetAtPath<Texture2D>(art+"Horizon.jpg"));
            sky.SetFloat("_Exposure",1.04f);
            sky.SetFloat("_Rotation",113);
            EditorUtility.SetDirty(sky);
        }
        RenderSettings.skybox=sky;
        var profile=AssetDatabase.LoadAssetAtPath<VolumeProfile>(art+"Avenue Light.asset");
        if(!profile) {
            profile=ScriptableObject.CreateInstance<VolumeProfile>();
            profile.name="Avenue Light";
            AssetDatabase.CreateAsset(profile,art+"Avenue Light.asset");
        }
        vol.sharedProfile=profile;vol.priority=5;vol.isGlobal=true;vol.enabled=true;vol.weight=1;
        var bloom=Override<Bloom>(profile);
        bloom.intensity.Override(.26f); bloom.threshold.Override(1.12f); bloom.scatter.Override(.53f);
        Override<Tonemapping>(profile).mode.Override(TonemappingMode.ACES);
        var vignette=Override<Vignette>(profile);
        vignette.intensity.Override(.208f); vignette.smoothness.Override(.417f);
        var grade=Override<ColorAdjustments>(profile);
        grade.saturation.Override(5); grade.contrast.Override(3); grade.postExposure.Override(.08f);
        EditorUtility.SetDirty(profile);
        EditorUtility.SetDirty(vol);
        EditorUtility.SetDirty(camData);
        EditorSceneManager.MarkSceneDirty(scene);
        PlayerSettings.companyName="Frunze";
        PlayerSettings.productName="Frunze";
        PlayerSettings.defaultInterfaceOrientation=UIOrientation.AutoRotation;
        PlayerSettings.allowedAutorotateToLandscapeLeft=true;
        PlayerSettings.allowedAutorotateToLandscapeRight=true;
        PlayerSettings.allowedAutorotateToPortrait=false;
        PlayerSettings.allowedAutorotateToPortraitUpsideDown=false;
        PlayerSettings.defaultScreenWidth=1440;
        PlayerSettings.defaultScreenHeight=900;
        PlayerSettings.fullScreenMode=FullScreenMode.Windowed;
        PlayerSettings.resizableWindow=true;
        PlayerSettings.runInBackground=true;
        EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(scenePath,true)};
        AssetDatabase.SaveAssets();
        EditorSceneManager.SaveScene(scene);
        return new {scene.path, post=camData.renderPostProcessing, sky=RenderSettings.skybox.name, effects=profile.components.Count, renderer=GraphicsSettings.currentRenderPipeline.name, quality=QualitySettings.names[QualitySettings.GetQualityLevel()]};
    }
}
