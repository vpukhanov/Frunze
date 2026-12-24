Shader "Frunze/Bodywork"
{
    Properties
    {
        [NoScaleOffset] _Horizon ("Sky", 2D) = "white" {}
        [NoScaleOffset] _Views ("Street panorama strips", 2DArray) = "" {}
        [NoScaleOffset] _Signs ("Destination boards", 2D) = "white" {}
        [NoScaleOffset] _Plates ("Plate designs", 2D) = "white" {}
        [NoScaleOffset] _Dials ("Instrument panel", 2D) = "black" {}
        [NoScaleOffset] _Service ("City bus displays", 2D) = "black" {}
        [NoScaleOffset] _Chart ("District map", 2D) = "black" {}
        [NoScaleOffset] _Rear ("Mirror camera", 2D) = "black" {}
        _RearOn ("Live mirror", Float) = 0
        _RearGuide ("Steering, width, lens and overhang", Vector) = (0,.92,1.22,1)
        _Readings ("Engine, gear and destination", Vector) = (0,0,-2,-2)
        _Solar ("Sun vector", Vector) = (-.71,.855,-.49,0)
        _Warmth ("Warmth", Float) = .84
        _Haze ("Aerial perspective", Float) = .00256
        _Detail ("Reflection detail", Float) = 2
        [PerRendererData] _Paint ("Paint and serial", Vector) = (1,1,1,1)
        [PerRendererData] _Gait ("Wheel motion", Vector) = (0,0,0,0)
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
        Cull Off
        ZWrite On
        Pass
        {
            Name "Bodywork"
            Tags { "LightMode"="UniversalForwardOnly" }
            HLSLPROGRAM
            #pragma target 3.5
            #pragma multi_compile_instancing
            #pragma vertex VehicleVertex
            #pragma fragment MotorColor
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #include "VehicleFinish.hlsl"
            ENDHLSL
        }
        Pass
        {
            Name "Body shadow"
            Tags { "LightMode"="ShadowCaster" }
            ColorMask 0
            HLSLPROGRAM
            #pragma target 3.5
            #pragma multi_compile_instancing
            #pragma vertex WheelCaster
            #pragma fragment DistrictDepth
            #include "VehicleFinish.hlsl"
            ENDHLSL
        }
        Pass
        {
            Name "Body depth"
            Tags { "LightMode"="DepthOnly" }
            ColorMask 0
            HLSLPROGRAM
            #pragma target 3.5
            #pragma multi_compile_instancing
            #pragma vertex VehicleVertex
            #pragma fragment DistrictDepth
            #include "VehicleFinish.hlsl"
            ENDHLSL
        }
    }
}
