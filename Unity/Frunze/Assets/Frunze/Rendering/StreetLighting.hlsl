#ifndef FRUNZE_STREET_LIGHTING
#define FRUNZE_STREET_LIGHTING
// Coordinates throughout the survey shaders are east, north and height.
// The field is fitted to the lights at run time, independent of the camera.
TEXTURE2D(_FrunzePools); SAMPLER(sampler_FrunzePools);
TEXTURE2D(_FrunzeEntries); SAMPLER(sampler_FrunzeEntries);
TEXTURE2D(_FrunzeBeams); SAMPLER(sampler_FrunzeBeams);
float4 _FrunzeBeamWindow;
float3 VehicleLight(float2 p,float height,float3 n)
{
    float2 tile=(p-_FrunzeBeamWindow.xy)*_FrunzeBeamWindow.z;
    if(_FrunzeBeamWindow.w<.5 || height>3.5 || min(tile.x,tile.y)<.01 || max(tile.x,tile.y)>.99)return 0;
    float3 v=SAMPLE_TEXTURE2D_LOD(_FrunzeBeams,sampler_FrunzeBeams,tile,0).rgb;
    float edge=1.-smoothstep(.421,.491,max(abs(tile.x-.5),abs(tile.y-.5)));
    float3 projection=v.r*float3(1.37,1.41,1.388)+v.g*float3(.998,.159,.058);
    float direction=.64+.444*max(n.z,0.);
    projection*=direction*(1.-smoothstep(.52,1.651,height));
    float3 bus=v.b*float3(.584,.535,.41)*smoothstep(.15,.79,height);
    return (projection+bus)*edge;
}

float3 FixtureLight(float2 p,float height,float3 normal)
{
    if(height>8. || max(abs(p.x),abs(p.y))>510.)return 0;
    float4 entry=SAMPLE_TEXTURE2D_LOD(_FrunzeEntries,sampler_FrunzeEntries,p/1024.+.5,0);
    if(entry.w<.001)return 0;
    float z=entry.b*8.-height;
    float3 delta=float3((entry.rg-.5)*18.,z);
    float distance2=dot(delta,delta);
    float side=dot(normal,delta)*rsqrt(.0625+distance2);
    float wrap=.347+.891*sqrt(saturate(side+.069));
    float strength=entry.a*wrap*(1.-smoothstep(.2,1.45,-z));
    float falloff=1.04+.48/(1.+distance2*.608);
    return float3(1.153,.929,.611)*strength*falloff;
}

float3 StreetIrradiance(float2 p,float height,float3 normal)
{
    if(_FrunzeClock.x<.0001 || height>13. || max(abs(p.x),abs(p.y))>575.)return 0;
    float4 sampleData=SAMPLE_TEXTURE2D_LOD(_FrunzePools,sampler_FrunzePools,p/1152.+.5,0);
    float2 dx=sampleData.ba*2.-1.;
    float3 L=float3(dx,sqrt(saturate(1.-dot(dx,dx))));
    float wall=saturate(dot(L,normal));
    float wrap=.23+.85*sqrt(wall);
    float2 power=sampleData.rg*1.65;
    float3 lamp=power.x*float3(1.22,.884,.557)+power.y*float3(.939,1.053,1.121);
    // The light diminishes above the fittings. Keep ceilings in shade.
    float roof=1.-smoothstep(4.,12.6,height);
    return (lamp*(wrap*roof*1.18)+FixtureLight(p,height,normal)+VehicleLight(p,height,normal))*_FrunzeClock.x;
}

float3 NightLevel(float3 p,float height,float3 n,float3 day,float contact,float visibility,float3 sun)
{
    if(_FrunzeNight<.0001)return day;
    float moon=visibility*sqrt(saturate(dot(n,sun)));
    float3 ambient=lerp(float3(.191,.218,.277),float3(.316,.411,.556),n.z*.5+.5);
    ambient+=moon*float3(.096,.137,.163);
    float3 level=lerp(day,ambient*contact,_FrunzeNight);
    level+=StreetIrradiance(p.xy,height,n)*lerp(.58,1.,contact);
    return level;
}

float3 DomesticLight(float seed)
{
    float warm=frac(seed*37.492);
    float cool=smoothstep(.68,.98,warm);
    float3 lamp=lerp(float3(1.12,.735,.419),float3(1.048,.908,.704),warm);
    return lerp(lamp,float3(.766,.901,1.047),cool)*(.74+.52*frac(seed*13.544));
}

// A small fade interval gives each apartment its own time to light up.
float Occupied(float seed)
{
    return (1.-smoothstep(_FrunzeClock.z-.018,_FrunzeClock.z+.018,seed))*_FrunzeClock.x;
}
#endif
