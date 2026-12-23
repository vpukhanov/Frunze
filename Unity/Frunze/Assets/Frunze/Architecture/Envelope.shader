Shader "Frunze/Architecture"
{
    Properties
    {
        [NoScaleOffset] _Layers ("Surface materials", 2DArray) = "" {}
        [NoScaleOffset] _Grain ("Detail normals", 2DArray) = "" {}
        [NoScaleOffset] _Signs ("Shop signs", 2D) = "white" {}
        [NoScaleOffset] _Windows ("Window atlas", 2D) = "white" {}
        [NoScaleOffset] _Branches ("Canopy", 2D) = "white" {}
        [NoScaleOffset] _Field ("Street contact field", 2D) = "white" {}
        [NoScaleOffset] _Elevation ("Elevation", 2D) = "white" {}
        [NoScaleOffset] _Horizon ("Panorama", 2D) = "white" {}
        [NoScaleOffset] _Rooms ("Sheers and blinds", 2D) = "black" {}
        [NoScaleOffset] _Panels ("Local signage", 2D) = "white" {}
        [NoScaleOffset] _Deck ("Roof contact light", 2D) = "white" {}
        [NoScaleOffset] _Views ("Neighbourhood reflections", 2DArray) = "" {}
        _ElevationUV ("Grid scale and bias", Vector) = (.000498008,.5,0,0)
        _Solar ("Light direction", Vector) = (-.71,.855,-.49,0)
        _Warmth ("Warmth", Float) = .84
        _Haze ("Atmospheric extinction", Float) = .00256
        _Detail ("Close detail", Float) = 2
        _DepthOffset ("Road paint slope bias", Float) = 0
        _DepthUnits ("Road paint depth bias", Float) = 0
        [PerRendererData] _Paint ("Tint", Vector) = (1,1,1,1)
        [PerRendererData] _Gait ("Stride", Vector) = (0,0,0,0)
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
        Cull Off
        ZWrite On
        Pass
        {
            Name "Envelope"
            Tags { "LightMode"="UniversalForwardOnly" }
            Offset [_DepthOffset], [_DepthUnits]
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex DistrictVertex
            #pragma fragment ArchitectureColor
            #pragma multi_compile_instancing
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #include "../Rendering/DistrictVertex.hlsl"
            #include "../Rendering/DistrictLit.hlsl"
            #include "Envelope.hlsl"
            ENDHLSL
        }
        UsePass "Frunze/District/ShadowCaster"
        UsePass "Frunze/District/DepthOnly"
    }
}
