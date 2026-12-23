#ifndef FRUNZE_VEHICLE_FINISH
#define FRUNZE_VEHICLE_FINISH
#include "../../DistrictVertex.hlsl"
#include "../../Atmosphere.hlsl"

TEXTURE2D_ARRAY(_Views); SAMPLER(sampler_Views);
TEXTURE2D(_Plates); SAMPLER(sampler_Plates);

Interpolator VehicleVertex(Vertex input)
{
    UNITY_SETUP_INSTANCE_ID(input);
    Interpolator o;
    float3 p=input.positionOS.xyz, n=input.normalOS;
    uint k=(uint)(input.ink.a*255.0+.5);
    float4 paint=UNITY_ACCESS_INSTANCED_PROP(Residents,_Paint);
    float4 motor=UNITY_ACCESS_INSTANCED_PROP(Residents,_Gait);
    o.tint=input.ink.rgb;
    o.uv=input.uv;
    if(k==72) o.tint*=paint.rgb;
    if(k>=75 && k<=77 && motor.z>.001)
    {
        // UV = signed hub, Y = rolling radius. Use the same pose in all passes.
        float3 hub=float3(input.uv.x,motor.z,input.uv.y);
        float3 off=p-hub;
        off.xy=Swing(off.xy,motor.x);
        n.xy=Swing(n.xy,motor.x);
        if(hub.x>0)
        {
            off.xz=Swing(off.xz,-motor.y);
            n.xz=Swing(n.xz,-motor.y);
        }
        p=hub+off;
    }
    if(k==78 && motor.w>.875){k=80;o.tint=float3(1.37,.146,.077);}
    if(k==79 && motor.w<-.7){k=80;o.tint=float3(1.27,1.23,1.117);}
    if(k==80 && motor.w==0)o.tint*=.64;
    if(k==81)
    {
        float serial=floor(paint.w+.5);
        float2 cell=float2(fmod(serial,8.),floor(fmod(serial,128.)*.125));
        o.uv=(cell+float2(.012,.022)+input.uv*float2(.976,.956))*float2(.125,.0625);
    }
    o.finish=k;
    o.positionWS=TransformObjectToWorld(p);
    o.normalWS=TransformObjectToWorldNormal(n);
    o.positionCS=TransformWorldToHClip(o.positionWS);
    return o;
}

Interpolator WheelCaster(Vertex i)
{
    Interpolator o=VehicleVertex(i);
    float3 n=dot(o.normalWS,_LightDirection)<0?-o.normalWS:o.normalWS;
    o.positionCS=ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(o.positionWS,n,_LightDirection)));
    return o;
}

// Street panoramas come from offline captures of the same Unity scene.
// Blend two horizon strips along the avenue to avoid hard reflection cuts.
float4 HorizonBand(float3 ray,float2 forward,float station,float lod)
{
    float r=max(.0001,length(ray.xy));
    float2 q=ray.xy/r;
    float angle=dot(q,float2(forward.y,-forward.x));
    float u=.5+(atan2(angle,dot(q,forward))+.6*angle)*.15915494;
    float rise=ray.z/r;
    float v=clamp(.5-1.45*rise/(1.+1.35*abs(rise)),.023,.977);
    return SAMPLE_TEXTURE2D_ARRAY_LOD(_Views,sampler_Views,float2(u,v),station,lod);
}
float3 VehicleEnvironment(float3 ray,float3 world,float lod)
{
    float3 sky=SkyRadiance(ray);
    float ground=1.-smoothstep(-.29,.035,ray.z);
    float3 reflected=lerp(sky,float3(.252,.263,.256),ground);
    float coverage=1.-smoothstep(.295,.449,abs(ray.z));
    if(coverage>.001 && _Detail>.4)
    {
        float4 a=HorizonBand(ray,float2(.86603,.5),0.,lod);
        float4 b=HorizonBand(ray,float2(.59622,-.80282),1.,lod);
        float4 view=lerp(b,a,smoothstep(-65.,127.,world.x+.54*world.y));
        float3 through=view.rgb*lerp(float3(.88,.97,1.05),float3(1.04,.934,.815),saturate(_Warmth-.48))+
                       reflected*(1.-view.a);
        reflected=lerp(reflected,through,coverage*.958);
    }
    return reflected;
}

half4 MotorColor(Interpolator input) : SV_Target
{
    uint k=input.finish;
    float3 pos=input.positionWS;
    float3 delta=(_WorldSpaceCameraPos-pos).xzy;
    float dist=max(length(delta),.001);
    float3 v=delta/dist;
    float3 n=normalize(input.normalWS.xzy);
    if(dot(n,v)<0)n=-n;
    float3 sun=normalize(_Solar.xzy);
    float3 r=reflect(-v,n);
    float cosV=saturate(dot(n,v));
    float rim=pow(1.-cosV,4.);
    float3 daylight=lerp(float3(.91,.966,1.054),float3(1.127,1.013,.863),_Warmth);
    float3 c=input.tint;
    float alpha=1.;
    #if defined(MOTOR_WINDOW)
        float3 env=VehicleEnvironment(r,pos.xzy,.51);
        float blue=smoothstep(.33,.603,c.b);
        c=env*float3(.81,.874,.954)*(.62+.294*rim)+.078*c;
        alpha=saturate(.741-.236*blue+.391*rim);
        c+=daylight*.835*pow(saturate(dot(r,sun)),147.);
    #else
        float4 uv=TransformWorldToShadowCoord(pos,false);
        Light light=GetMainLight(uv,pos,half4(1,1,1,1),true,false);
        float visibility=light.shadowAttenuation;
        float3 soft=lerp(float3(.341,.353,.366),float3(.724,.773,.83),n.z*.5+.5);
        float bright=visibility*sqrt(saturate(dot(n,sun)));
        float3 lighting=soft+.451*daylight*bright;
        if(k==81)
        {
            c=SAMPLE_TEXTURE2D(_Plates,sampler_Plates,input.uv).rgb;
            c*=.31+.69*lighting;
        }
        else if(k==80)c*=1.085;
        else if(k==75)c*=lighting*.833;
        else
        {
            float shine=0.,gloss=0.,lod=1.88;
            if(k==72)         {gloss=.166+rim*.559;shine=.788;lod=1.02;}
            else if(k==74 || k==76){gloss=.359+rim*.3;shine=.875;}
            else if(k==82 || k==79){gloss=.243+rim*.241;shine=.935;lod=.829;}
            else if(k==84)   {gloss=.879;shine=.428;lod=.46;}
            else if(k==78 || k==85){gloss=.094+rim*.178;shine=.394;}
            else if(k==73 || k==77){shine=.095;}
            c*=lighting;
            if(gloss>0.)
            {
                float3 env=VehicleEnvironment(r,pos.xzy,lod);
                c=lerp(c,env,gloss);
                if(k==72)
                {
                    c+=env*float3(.073,.087,.109)*(.69+.31*visibility);
                    c+=daylight*.068*pow(saturate(dot(r,sun)),8.)*visibility;
                }
            }
            if(shine>0.)
            {
                float peak=saturate(dot(r,sun));
                c+=shine*daylight*visibility*(.342*pow(peak,24.)+1.213*pow(peak,175.));
            }
        }
    #endif
    float haze=1.-exp(-pow(max(.0,dist*_Haze),1.43));
    c=lerp((c-.29)*1.051+.29,float3(.738,.806,.849),haze);
    return half4(FrunzeRadiance(c),alpha);
}
#endif
