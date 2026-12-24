Shader "Frunze/Street lamp glass"
{
    SubShader
    {
        Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent+15"}
        Pass
        {
            Name "Lenses"
            Tags { "LightMode"="UniversalForwardOnly" }
            ZWrite Off
            ZTest LEqual
            Cull Off
            Blend One One
            HLSLPROGRAM
            #pragma vertex LampVertex
            #pragma fragment Lens
            #pragma target 3.5
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            float4 _FrunzeClock;
            struct Input { float3 anchorWS:POSITION; half4 color:COLOR; float2 corner:TEXCOORD0; float4 aim:TEXCOORD1; };
            struct View { float4 pos:SV_POSITION; half3 color:COLOR; float2 uv:TEXCOORD0; float range:TEXCOORD1; };
            View LampVertex(Input i)
            {
                View o;
                float3 d=_WorldSpaceCameraPos-i.anchorWS;
                o.range=length(d);
                float reach=1.-smoothstep(170.,300.,o.range);
                // Keep the filament legible in the distance. Depth test the
                // entire soft image so a bus, branches or roof can hide it.
                bool moving=i.aim.z>.0;
                if(moving)reach*=1.-smoothstep(88.,151.,o.range);
                float3 p=TransformWorldToView(i.anchorWS+d*(.071/max(.1,o.range)));
                p.xy+=i.corner*(1.18+.0048*o.range);
                if(moving)p.xy+=i.corner*((i.aim.z-1.)*1.18);
                o.pos=mul(UNITY_MATRIX_P,float4(p,1.));
                o.color=i.color.rgb*_FrunzeClock.x*reach*(.48+.52*smoothstep(-.18,.12,d.y*-1./max(o.range,.1)));
                if(moving)o.color=i.color.rgb*_FrunzeClock.x*reach*smoothstep(.31,.942,dot(d.xz,i.aim.xy)/max(.1,o.range));
                o.uv=i.corner;
                return o;
            }
            half4 Lens(View i):SV_Target
            {
                float r2=dot(i.uv,i.uv);
                float spread=saturate(i.range*.012);
                float glow=exp2(-r2*10.1)*.14+exp2(-r2*4.)*.028;
                float core=exp2(-(i.uv.x*i.uv.x*.70+i.uv.y*i.uv.y)*lerp(240.,74.,spread));
                half3 c=i.color*(i.color*(2.3*core)+glow);
                return half4(c,0);
            }
            ENDHLSL
        }
    }
}
