Shader "Frunze/Courtyard wear"
{
    Properties
    {
        [NoScaleOffset] _Layers ("District ground textures", 2DArray) = "" {}
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-99" }
        Pass
        {
            Name "Ground wear"
            Tags { "LightMode"="UniversalForwardOnly" }
            Cull Off
            ZWrite Off
            ColorMask RGB
            // Modulate the already lit receiver. A value of .5 leaves it unchanged.
            // No grab pass, extra lights, sampled camera depth or shadow map.
            Blend DstColor SrcColor
            HLSLPROGRAM
            #pragma target 3.5
            #pragma multi_compile_instancing
            #pragma vertex WearVertex
            #pragma fragment WearFragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            TEXTURE2D_ARRAY(_Layers);
            SAMPLER(sampler_Layers);
            struct Input
            {
                float3 vertex : POSITION;
                float2 uv : TEXCOORD0;
                half4 color : COLOR;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };
            struct Varying
            {
                float4 positionCS : SV_POSITION;
                float2 plan : TEXCOORD0;
                half2 mask : TEXCOORD1;
                half3 tint : TEXCOORD2;
                half fade : TEXCOORD3;
            };
            Varying WearVertex(Input v)
            {
                UNITY_SETUP_INSTANCE_ID(v);
                Varying o;
                float3 world=TransformObjectToWorld(v.vertex);
                o.plan=world.xz;
                o.positionCS=TransformWorldToHClip(world);
                o.mask=v.uv;
                o.tint=v.color.rgb;
                o.fade=1.-smoothstep(47.,78.,distance(_WorldSpaceCameraPos,world));
                return o;
            }
            half4 WearFragment(Varying i) : SV_Target
            {
                // V encodes edge breakup. Keep the soft contacts under hardware
                // while exposing more scattered aggregate around the footpaths.
                half close=SAMPLE_TEXTURE2D_ARRAY(_Layers,sampler_Layers,i.plan*.459,3).g;
                half soil=SAMPLE_TEXTURE2D_ARRAY(_Layers,sampler_Layers,i.plan*.173,11).g;
                half grain=clamp((close-.475h)*1.31h+(soil-.31h)*1.14h,-.45h,.44h);
                half a=saturate(i.mask.x);
                half edge=smoothstep(.0h,.84h,a+grain*i.mask.y*min(a*3.8h,1.h));
                half3 variation=1.h+grain*.31h*i.mask.y;
                return half4(lerp(half3(.5h,.5h,.5h),i.tint*variation,edge*i.fade),1.h);
            }
            ENDHLSL
        }
    }
}
