Shader "Frunze/Storefront"
{
    Properties
    {
        [NoScaleOffset] _Layers ("Surface materials", 2DArray) = "" {}
        [NoScaleOffset] _Horizon ("Panorama", 2D) = "white" {}
        [NoScaleOffset] _Views ("Neighbourhood reflections", 2DArray) = "" {}
        _Solar ("Light direction", Vector) = (-.71,.855,-.49,0)
        _Warmth ("Warmth", Float) = .84
        _Haze ("Atmospheric extinction", Float) = .00256
        _Detail ("Close detail", Float) = 2
        [PerRendererData] _Paint ("Tint", Vector) = (1,1,1,1)
        [PerRendererData] _Gait ("Stride", Vector) = (0,0,0,0)
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-15" }
        Pass
        {
            Name "Street glass"
            Tags { "LightMode"="UniversalForwardOnly" }
            // Each exterior aperture has just one outward-facing pane.
            // Everything else, including the glazing beads, writes depth.
            Cull Back
            ZTest LEqual
            ZWrite Off
            Blend SrcAlpha OneMinusSrcAlpha, One OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex DistrictVertex
            #pragma fragment PaneColor
            #pragma multi_compile_instancing
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #include "../Rendering/DistrictVertex.hlsl"
            #include "../Rendering/DistrictLit.hlsl"
            #define FRUNZE_SHOP_WINDOW
            #include "Glazing.hlsl"

            half4 PaneColor(Interpolator i) : SV_Target
            {
                float3 p=i.positionWS.xzy;
                float3 toEye=_WorldSpaceCameraPos.xzy-p;
                float dist=length(toEye);
                float3 eye=toEye/max(.001,dist);
                float3 n=normalize(i.normalWS.xzy);
                float2 t=float2(-n.y,n.x);
                float2 q=i.uv;
                float2 edge=min(q,1.-q);
                float seam=min(edge.x,edge.y);
                float3 tint=i.tint;
                int material=(int)i.finish;
                int station=-1;
                if(material>=64) {
                    station=(material-64)/3;
                    material=51+(material-64)%3;
                }
                float dark=step(51.5,(float)material);
                float frosted=step(52.5,(float)material);
                float2 coord=float2(dot(p.xy,t),p.z);
                // Millimetres of edge roll and slight bow vary by sheet.
                float lip=1.-smoothstep(.0,.063,seam);
                float2 bend=(q-.5)*(.008+.017*lip);
                n=normalize(n+float3(t*(bend.x+(tint.g-.82)*.052),bend.y+(tint.b-.826)*.089));
                float facing=saturate(dot(n,eye));
                float3 ray=reflect(-eye,n);
                float3 view=Neighbourhood(p,station,ray,dist);
                float reflectance=.212+.205*dark+.214*(tint.r-.67)+.582*pow(1.-facing,4.6);
                float3 sun=normalize(_Solar.xzy);
                float4 shadow=TransformWorldToShadowCoord(i.positionWS+n.xzy*.024,false);
                Light main=GetMainLight(shadow,i.positionWS,half4(1.,1.,1.,1.),true,false);
                float vis=main.shadowAttenuation;
                float3 solar=lerp(float3(.93,.991,1.05),float3(1.14,1.029,.91),_Warmth);
                solar=EveningSun(solar);
                float highlight=pow(saturate(dot(ray,sun)),386.);
                view*=float3(.851,.945,1.02)+.14*(tint-.826);
                view+=float3(.031,.043,.045)+solar*vis*highlight;
                view*=1.+.159*dark;
                float film=.021+.097*lip;
                if (_Detail>1.5 && dist<21.) {
                    float drops=gray(surface(6,coord*.686+tint.gb))-.28;
                    float rain=FNoise(coord*float2(21.5,.87)+3.21*tint.r);
                    float dust=(.042+.129*lip+.12*(1.-smoothstep(.03,.18,q.y)))*saturate(.57+drops+rain-.58);
                    film+=dust*(1.-smoothstep(10.,21.,dist));
                }
                view=lerp(view,float3(.64,.638,.61)*(.62+.32*vis),film);
                view=lerp(view,lerp(gray(view).xxx,float3(.37,.46,.51),.47),frosted*.79);
                float fog=1.-exp(-pow(max(0.,dist*_Haze),1.43));
                view=lerp(view,EveningFog(float3(.724,.802,.858)),saturate(.94*fog));
                float a=saturate(reflectance+.057*lip+film*.58+frosted*.32);
                return half4(FrunzeRadiance(view),a);
            }
            ENDHLSL
        }
    }
}
