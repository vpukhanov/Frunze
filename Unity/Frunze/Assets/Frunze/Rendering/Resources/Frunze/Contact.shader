Shader "Frunze/Vehicle contact"
{
    Properties
    {
        [PerRendererData] _Paint ("Extent and axles", Vector) = (1,1,.6,.82)
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-15" }
        Cull Off
        ZWrite Off
        Offset -1,-1
        Blend DstColor Zero
        Pass
        {
            Tags { "LightMode"="UniversalForwardOnly" }
            HLSLPROGRAM
            #pragma target 3.5
            #pragma multi_compile_instancing
            #pragma vertex VehicleGround
            #pragma fragment Shade
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            UNITY_INSTANCING_BUFFER_START(Footprint)
                UNITY_DEFINE_INSTANCED_PROP(float4,_Paint)
            UNITY_INSTANCING_BUFFER_END(Footprint)
            struct V { float3 pos:POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct F { float4 pos:SV_POSITION; float2 st:TEXCOORD0; float4 dims:TEXCOORD1; };
            F VehicleGround(V i)
            {
                UNITY_SETUP_INSTANCE_ID(i);
                F o;
                o.st=i.pos.xz;
                o.pos=TransformObjectToHClip(i.pos);
                o.dims=UNITY_ACCESS_INSTANCED_PROP(Footprint,_Paint);
                return o;
            }
            half4 Shade(F i):SV_Target
            {
                float2 d=abs(i.st)*i.dims.xy;
                float2 q=d-i.dims.xy*.732;
                float edge=length(max(q,0.))+min(max(q.x,q.y),0.);
                float shade=1.-smoothstep(-.25,.66,edge);
                float2 hub=(d-i.dims.zw)*float2(2.9,4.1);
                float wheel=1.-smoothstep(.028,1.39,dot(hub,hub));
                float value=(1.-.55*shade)*(1.-.69*wheel);
                return half4(value,value,value,1.);
            }
            ENDHLSL
        }
    }
}
