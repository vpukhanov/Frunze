Shader "Frunze/Avenue Sky"
{
    Properties
    {
        [NoScaleOffset] _Horizon ("Panorama", 2D) = "white" {}
        _Solar ("Light direction", Vector) = (-.71,.855,-.49,0)
        _Warmth ("Warmth", Float) = .84
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" }
        Cull Off ZWrite Off
        Pass
        {
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex SkyVert
            #pragma fragment SkyFrag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
                float4 _Solar;
                float _Warmth;
            CBUFFER_END
            #include "Atmosphere.hlsl"
            struct Interpolator { float4 positionCS : SV_POSITION; float3 direction : TEXCOORD0; };
            Interpolator SkyVert(float4 positionOS : POSITION)
            {
                Interpolator o;
                o.positionCS = TransformObjectToHClip(positionOS.xyz);
                o.direction = positionOS.xzy;
                return o;
            }
            half4 SkyFrag(Interpolator i) : SV_Target
            {
                return half4(FrunzeRadiance(SkyRadiance(normalize(i.direction))),1);
            }
            ENDHLSL
        }
    }
}
