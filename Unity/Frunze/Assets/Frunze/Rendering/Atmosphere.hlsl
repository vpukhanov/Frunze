// Shared sky and the environment visible in glass.
// Direction components match the district survey (east, north, up).
#ifndef FRUNZE_ATMOSPHERE_INCLUDED
#define FRUNZE_ATMOSPHERE_INCLUDED
TEXTURE2D(_Horizon); SAMPLER(sampler_Horizon);
// Session globals shared by the sky, buildings, people, road and vehicles.
// Clock components are lamp power, twilight, occupied fraction and night².
float _FrunzeNight;
float4 _FrunzeClock;
float4 _FrunzeMoon;
float3 FrunzeHorizon()
{
    return float3(.201,.245,.343)+_FrunzeClock.y*float3(.34,.158,.069);
}

float3 EveningFog(float3 daylight)
{
    return lerp(daylight,FrunzeHorizon(),_FrunzeNight);
}

float3 EveningSun(float3 daylight)
{
    return lerp(daylight,float3(.198,.247,.367),_FrunzeNight);
}

float3 Sunset(float3 d,float3 cloud,float facing)
{
    float h=saturate(d.z);
    float dusk=_FrunzeClock.y;
    float3 zenith=float3(.052,.097,.198)+dusk*float3(.098,.116,.205);
    float3 air=lerp(FrunzeHorizon(),zenith,smoothstep(.0,.68,pow(h,.68)));
    float warm=exp(-h*7.1)*(.096+.904*pow(facing,6.));
    air+=dusk*warm*float3(.978,.474,.118);
    // Preserve the panorama's real cloud shapes and their silver linings.
    float density=saturate((dot(cloud,float3(.35,.54,.11))-.364)*1.51);
    float band=smoothstep(.022,.292,h);
    air+=density*band*(float3(.076,.077,.098)+
        dusk*float3(.774,.357,.204)*(.238+pow(facing,3.)));
    float moon=smoothstep(.67,.983,_FrunzeNight);
    float toMoon=saturate(dot(d,_FrunzeMoon.xzy));
    float disk=smoothstep(.999959,.999982,toMoon);
    float halo=.136*pow(toMoon,72.)+.35*pow(toMoon,1230.);
    air+=moon*float3(.767,.861,.962)*(1.-density*.817)*(halo+1.52*disk);
    return air;
}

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
    UNITY_BRANCH if(_FrunzeNight>.0001)
    {
        sky=lerp(sky,Sunset(d,sky,toward),_FrunzeNight);
    }
    return sky;
}

half3 FrunzeRadiance(float3 color)
{
    // The art atlases carry display-encoded samples and tint bytes. Shape
    // a little headroom for the sun and glass before the URP colour grade.
    float3 c = max(0,color);
    // Ease deep shadows into the camera response under moonlight.
    c=lerp(c,sqrt(c*(.36+.64*c)),.39*_FrunzeNight);
    return pow(c,2.07) * (.94 + .24*smoothstep(.68,1.3,c));
}
#endif
