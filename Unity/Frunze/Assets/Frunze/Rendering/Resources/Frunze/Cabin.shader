Shader "Frunze/Cabin"
{
    Properties
    {
        [NoScaleOffset] _Horizon ("Sky", 2D) = "white" {}
        [NoScaleOffset] _Service ("City bus displays", 2D) = "black" {}
        [NoScaleOffset] _Views ("Street panorama strips", 2DArray) = "" {}
        [NoScaleOffset] _Plates ("Plate designs", 2D) = "white" {}
        _Solar ("Sun vector", Vector) = (-.71,.855,-.49,0)
        _Warmth ("Warmth", Float) = .84
        _Haze ("Aerial perspective", Float) = .00256
        _Detail ("Reflection detail", Float) = 2
        [PerRendererData] _Paint ("Paint and serial", Vector) = (1,1,1,1)
        [PerRendererData] _Gait ("Wheel motion", Vector) = (0,0,0,0)
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent+5" }
        Cull Off
        ZWrite Off
        Blend SrcAlpha OneMinusSrcAlpha
        Pass
        {
            Name "Cabin"
            Tags { "LightMode"="UniversalForwardOnly" }
            HLSLPROGRAM
            #pragma target 3.5
            #pragma multi_compile_instancing
            #pragma vertex VehicleVertex
            #pragma fragment MotorColor
            #define MOTOR_WINDOW 1
            #include "VehicleFinish.hlsl"
            ENDHLSL
        }
    }
}
