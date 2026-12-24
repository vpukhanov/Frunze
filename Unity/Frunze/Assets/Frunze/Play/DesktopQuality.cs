using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Frunze
{
    // The editor and Web player share the world but keep their own render assets.
    internal sealed class DesktopQuality
    {
        internal static bool Mac=>Application.platform==RuntimePlatform.OSXPlayer;
        internal static string HighLabel=>Mac?"Full quality":"Detailed";

        internal static float ViewRange(bool fine,bool air)
            =>(fine?(Mac?1.45f:1.11f):.8f)*(air?1.29f:1);

        int width,height;
        bool full;
        UniversalRenderPipelineAsset pipeline;

        #if UNITY_STANDALONE_OSX
        readonly VolumeProfile profile;
        readonly ScreenSpaceAmbientOcclusionVolumeOverride contact;
        #endif

        internal DesktopQuality(Transform parent)
        {
            #if UNITY_STANDALONE_OSX
            // Frunze's opaque shaders write DepthOnly. Reconstruct normals
            // from that depth and shade the finished surfaces before glass.
            var holder=new GameObject("Street contact shadows");
            holder.transform.SetParent(parent,false);
            var lighting=holder.AddComponent<Volume>();
            lighting.isGlobal=true;
            lighting.priority=50;
            profile=ScriptableObject.CreateInstance<VolumeProfile>();
            lighting.sharedProfile=profile;
            contact=profile.Add<ScreenSpaceAmbientOcclusionVolumeOverride>(true);
            contact.mode=ScreenSpaceAmbientOcclusionMode.SSAO;
            contact.quality=ScreenSpaceAmbientOcclusionQuality.Custom;
            contact.afterOpaque=true;
            contact.depthSource=ScreenSpaceAmbientOcclusionDepthSource.Depth;
            contact.normalQuality=ScreenSpaceAmbientOcclusionNormalQuality.High;
            contact.sampleCount=ScreenSpaceAmbientOcclusionSampleCount.High;
            contact.blurQuality=ScreenSpaceAmbientOcclusionBlurQuality.High;
            contact.method=ScreenSpaceAmbientOcclusionNoiseMethod.BlueNoise;
            contact.downsample=false;
            contact.radius=.30f;
            contact.falloffDistance=100;
            #endif
        }

        internal void Release()
        {
            #if UNITY_STANDALONE_OSX
            Object.Destroy(profile);
            Object.Destroy(contact);
            #endif
        }

        // Retina already supplies device pixels. Supersample small windows,
        // keeping at least native resolution even on a large external display.
        internal static float Scale(int w,int h)
            =>Mathf.Clamp(Mathf.Sqrt(6500000f/Mathf.Max(1f,(float)w*h)),1f,1.5f);

        internal void Select(bool detailed)
        {
            full=detailed;
            #if UNITY_STANDALONE_OSX
            contact.intensity=full?.30f:0;
            #endif
            pipeline=GraphicsSettings.currentRenderPipeline as UniversalRenderPipelineAsset;
            if(!pipeline)return;
            pipeline.msaaSampleCount=full?4:1;
            pipeline.mainLightShadowmapResolution=full && SystemInfo.maxTextureSize>=8192 ? 8192:4096;
            pipeline.shadowDistance=full?260:150;
            QualitySettings.anisotropicFiltering=full?AnisotropicFiltering.ForceEnable:AnisotropicFiltering.Enable;
            Texture.SetGlobalAnisotropicFilteringLimits(full?8:1,16);
            width=-1;
            Resize();
        }

        internal void Resize()
        {
            int w=Screen.width,h=Screen.height;
            if((w==width && h==height) || w<1 || h<1 || !pipeline)return;
            width=w;height=h;
            pipeline.renderScale=full?Scale(w,h):1f;
        }
    }
}
