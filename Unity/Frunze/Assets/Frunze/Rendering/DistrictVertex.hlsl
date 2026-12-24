#ifndef FRUNZE_VERTEX_INCLUDED
#define FRUNZE_VERTEX_INCLUDED
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

CBUFFER_START(UnityPerMaterial)
    float4 _Solar;
    float4 _ElevationUV;
    float _Warmth;
    float _Haze;
    float _Detail;
    float _DepthOffset;
    float _DepthUnits;
CBUFFER_END

TEXTURE2D(_Branches); SAMPLER(sampler_Branches);
float3 _LightDirection;
UNITY_INSTANCING_BUFFER_START(Residents)
    UNITY_DEFINE_INSTANCED_PROP(float4, _Paint)
    UNITY_DEFINE_INSTANCED_PROP(float4, _Gait)
UNITY_INSTANCING_BUFFER_END(Residents)

struct Vertex
{
    float4 positionOS : POSITION;
    float3 normalOS   : NORMAL;
    float2 uv         : TEXCOORD0;
    float4 ink        : COLOR;
    UNITY_VERTEX_INPUT_INSTANCE_ID
};

struct Interpolator
{
    float4 positionCS : SV_POSITION;
    float3 positionWS : TEXCOORD0;
    float3 normalWS   : TEXCOORD1;
    float2 uv         : TEXCOORD2;
    half3 tint        : TEXCOORD3;
    nointerpolation uint finish : TEXCOORD4;
};

float2 Swing(float2 v, float a)
{
    float s, c;
    sincos(a,s,c);
    return float2(v.x*c-v.y*s,v.x*s+v.y*c);
}

// Six Blender residents have their own proportions and share joint heights
// in model space. Keep their feet level over the stance phase.
void Stride(inout float3 p, inout float3 n, uint k, float2 gait)
{
    if (k >= 24 && k <= 31)
    {
        float phase = gait.x + (k%2)*PI;
        float swing = .37*sin(phase)*gait.y;
        if (k<26)
        {
            p.xy = Swing(p.xy-float2(0,1.39),-swing*.91) + float2(0,1.39);
            n.xy = Swing(n.xy,-swing*.91);
        }
        else
        {
            float lift = pow(max(0.,cos(phase)),1.54)*gait.y;
            float knee = .67*lift+.072*gait.y;
            if (k>=28)
            {
                if (k>=30)
                {
                    float roll = (knee-swing)*.77;
                    p.xy = Swing(p.xy-float2(0,.12),roll)+float2(0,.12);
                    n.xy = Swing(n.xy,roll);
                }
                p.xy = Swing(p.xy-float2(0,.51),-knee)+float2(0,.51);
                n.xy = Swing(n.xy,-knee);
            }
            float hip = swing+lift*.24;
            p.xy = Swing(p.xy-float2(0,.904),hip)+float2(0,.904);
            n.xy = Swing(n.xy,hip);
        }
    }
    float t = sin(gait.x);
    p.y -= .045*t*t*gait.y;
    p.z += .014*t*gait.y;
}

Interpolator DistrictVertex(Vertex input)
{
    UNITY_SETUP_INSTANCE_ID(input);
    Interpolator o;
    float3 p = input.positionOS.xyz, n = input.normalOS;
    uint k = (uint)(input.ink.a*255.0+.5);
    o.uv = input.uv;
    o.finish = k;
    o.tint = input.ink.rgb;
    float4 paint = UNITY_ACCESS_INSTANCED_PROP(Residents,_Paint);
    float2 gait = UNITY_ACCESS_INSTANCED_PROP(Residents,_Gait).xy;
    if (k==21 || k==10 || k==22 || k==17) o.tint *= paint.rgb;
    // Only the district colour pass owns signal lenses. Architecture uses
    // these same bytes for reflection stations (see GlassAssignments).
    #if defined(FRUNZE_SIGNAL_LENSES)
    if (k>=96 && k<=100)
    {
        float on = k==96 ? paint.x : k==97 ? paint.y : k==98 ? paint.z :
                   k==99 ? 1.0-paint.w : paint.w;
        o.tint = lerp(float3(.116,.128,.134)+o.tint*.058, saturate(o.tint*1.15), on);
        o.finish = on>.5 ? 16u : 0u;
    }
    #endif
    if (gait.y>.0001) Stride(p,n,k,gait);
    float3 pos = TransformObjectToWorld(p);
    if (k==10)
        pos.xz += .029*sin(_Time.y*1.31+pos.y*.92+pos.x*.564+pos.z*.72)*saturate(p.y*.18);
    if (k==17)
        pos.x += sin(pos.x*2.3+pos.z*3.1+_Time.y*2.)*.024*o.uv.y;
    float3 normal = TransformObjectToWorldNormal(n);
    o.positionWS = pos;
    o.normalWS = normal;
    o.positionCS = TransformWorldToHClip(pos);
    return o;
}

Interpolator DistrictCaster(Vertex input)
{
    Interpolator o = DistrictVertex(input);
    float3 norm = dot(o.normalWS,_LightDirection)<0 ? -o.normalWS : o.normalWS;
    o.positionCS = ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(o.positionWS,norm,_LightDirection)));
    return o;
}

half4 DistrictDepth(Interpolator i) : SV_Target
{
    if (i.finish==10)
        clip(SAMPLE_TEXTURE2D(_Branches,sampler_Branches,i.uv).a-.46);
    return 0;
}
#endif
