// Shared sky and the environment visible in glass.
// Direction components match the district survey (east, north, up).
#ifndef FRUNZE_ATMOSPHERE_INCLUDED
#define FRUNZE_ATMOSPHERE_INCLUDED
TEXTURE2D(_Horizon); SAMPLER(sampler_Horizon);

float3 SkyRadiance(float3 d)
{
    float3 sun = normalize(_Solar.xzy);
    float u = .607 + (atan2(d.x,d.y)-atan2(sun.x,sun.y))*.15915494;
    float v = .5 + asin(clamp(d.z,-.94,.99999))*.31830989
            + smoothstep(.0,.21,d.z)*(.258-asin(sun.z)*.31831);
    float3 sky = SAMPLE_TEXTURE2D_LOD(_Horizon,sampler_Horizon,float2(u,v),.32).rgb;
    float toward = saturate(dot(d,sun));
    float3 low = lerp(float3(.77,.825,.862),float3(1.,.894,.727),pow(toward,5.)*_Warmth);
    float3 temperature = lerp(float3(.876,1.005,1.043),float3(1.13,.938,.778),smoothstep(1.,1.4,_Warmth));
    sky = lerp(low,sky*temperature,smoothstep(-.025,.247,d.z));
    sky += float3(1.,.79,.54)*(.19*pow(toward,18.)+.29*pow(toward,78.)+.29*pow(toward,570.))*_Warmth;
    return sky;
}

half3 FrunzeRadiance(float3 color)
{
    // The art atlases carry display-encoded samples and tint bytes. Shape
    // a little headroom for the sun and glass before the URP colour grade.
    float3 c = max(0,color);
    return pow(c,2.07) * (.94 + .24*smoothstep(.68,1.3,c));
}
#endif
