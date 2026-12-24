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
                float3 d=normalize(i.direction);
                float3 c=SkyRadiance(d);
                UNITY_BRANCH if(_FrunzeNight>.74 && d.z>.09)
                {
                    // Sparse, fixed stars on a tangent plane above the district.
                    float2 p=d.xy/(d.z+.61)*89.;
                    float2 id=floor(p);
                    float3 q=frac(id.xyx*float3(.1031,.103,.0973));
                    q+=dot(q,q.yzx+33.33);
                    float3 h=frac((q.xxy+q.yxx)*q.zyx);
                    float2 delta=frac(p)-(.21+.58*h.yz);
                    float width=clamp(.57*length(fwidth(p)),.033,.134);
                    float star=(1.-smoothstep(0.,width,length(delta)))*smoothstep(.936,.999,h.x);
                    float clarity=(1.-smoothstep(.132,.296,c.b))*smoothstep(.12,.42,d.z);
                    c+=float3(.736,.801,.914)*star*clarity*smoothstep(.74,1.,_FrunzeNight);
                }
                return half4(FrunzeRadiance(c),1);
            }
            ENDHLSL
        }
    }
}
