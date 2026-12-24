#ifndef FRUNZE_VEHICLE_FINISH
#define FRUNZE_VEHICLE_FINISH
#include "../../DistrictVertex.hlsl"
#include "../../Atmosphere.hlsl"
#include "../../StreetLighting.hlsl"

TEXTURE2D_ARRAY(_Views); SAMPLER(sampler_Views);
#ifndef MOTOR_WINDOW
    #include "Dashboard.hlsl"
#endif
TEXTURE2D(_Service); SAMPLER(sampler_Service);
TEXTURE2D(_Signs); SAMPLER(sampler_Signs);
TEXTURE2D(_Plates); SAMPLER(sampler_Plates);

Interpolator VehicleVertex(Vertex input)
{
    UNITY_SETUP_INSTANCE_ID(input);
    Interpolator o;
    float3 p=input.positionOS.xyz, n=input.normalOS;
    // The GLES translator can merge a conditional uint tag with a float
    // varying using bit casts. Drivers that flush denormals then turn a
    // mirror or reversing screen into layer zero. Convert only on output.
    float k=floor(input.ink.a*255.0+.5);
    float4 paint=UNITY_ACCESS_INSTANCED_PROP(Residents,_Paint);
    float4 motor=UNITY_ACCESS_INSTANCED_PROP(Residents,_Gait);
    o.tint=input.ink.rgb;
    o.uv=input.uv;
    if(k==13)o.uv=float2(p.x+.51*p.z,p.y);
    if(k==72) o.tint*=paint.rgb;
    if(k==86||k==87)
    {
        // The bus uses one rolling axle mesh. Steer each side about its
        // individual kingpin before applying the common roll transform.
        float hub=sign(p.z)*1.17;
        p.z-=hub;
        p.xz=Swing(p.xz,-motor.y);
        n.xz=Swing(n.xz,-motor.y);
        p.z+=hub;
    }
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
    // The parked fleet and moving cars share meshes. Only a running
    // vehicle has drive, brake or reverse state in its motor vector.
    if(_FrunzeClock.x>.001 && abs(motor.w)>.1) {
        if(k==85){k=80;o.tint=lerp(o.tint,float3(.894,.053,.018),_FrunzeClock.x);}
        if(k==82 && p.x>.8 && o.tint.r>.57 && o.tint.g>.56) {
            k=80;o.tint=lerp(o.tint,float3(1.32,1.359,1.38),_FrunzeClock.x);
        }
    }
    if(k==78 && motor.w>.875){k=80;o.tint=float3(1.37,.146,.077);}
    if(k==79 && motor.w<-.7){k=80;o.tint=float3(1.27,1.23,1.117);}
    if(k==80 && motor.w==0)o.tint*=.64-.482*_FrunzeClock.x;
    if(k==88 || k==91)
    {
        // Rotate the complete steering wheel around its inclined shaft.
        float3 hub=k==91?float3(4.489,1.282,.636):float3(input.uv.x,input.uv.y,.394);
        float3 shaft=normalize(k==91?float3(.645,-.764,0):float3(.963,-.271,0));
        float s,c;
        sincos(-motor.y*(k==91?9.8:7.85),s,c);
        float3 q=p-hub;
        p=hub+q*c+cross(shaft,q)*s+shaft*(dot(shaft,q)*(1.-c));
        n=n*c+cross(shaft,n)*s+shaft*(dot(shaft,n)*(1.-c));
    }
    #ifndef MOTOR_WINDOW
    if(paint.w>=128. && _RearOn>.5)
    {
        if(k==84)
        {
            // Wings use the lateral edges of the rear feed. Reverse the
            // horizontal coordinate once to retain the driver's handedness.
            float side=sign(p.z);
            float2 view=input.uv-.5;
            if(abs(p.z)<.45) o.uv=float2(.5,.561)+view*float2(-.543,.542);
            else if(abs(p.z)<1.32) o.uv=float2(.5+side*.228,.514)+view*float2(-.35,.461);
            else if(p.y<2.032) o.uv=float2(.5+side*.31,.276)+view*float2(-.259,.299);
            else o.uv=float2(.5+side*.187,.514)+view*float2(-.154,.934);
            k=93;
        }
        if(k==92 && _RearOn>1.5) k=94;
    }
    #endif
    if(k==89)o.tint.x=frac(paint.w)*1000.;
    // Destinations occupy two strips of 128 pixels. The internal stop
    // display uses two shorter strips. UVs are authored for the upper row.
    if(k==95)o.uv.y-=.25*motor.x;
    if(k==96)o.uv.y-=.125*motor.w;
    if(k==99)o.uv=float2(p.z,p.y+.868*p.x);
    if(k==101 && paint.w<0)k=105;
    if(k==102 || k==103)
    {
        // Prefix 49 and the stable registration index survive transfers
        // between the timetable, manual driving and a parked vehicle.
        float column=clamp(floor((input.uv.x*1024.-784.)/24.),0.,4.);
        float serial=fmod(floor(paint.w+.0001),128.);
        float digit=column<1.?4.:column<2.?9.:fmod(floor(serial/(column<3.?100.:column<4.?10.:1.)),10.);
        o.uv.x+=(digit-column)*(24./1024.);
    }
    if(k==92)
    {
        // Screen-relative, heading-up GPS. Keep the map UV in full precision.
        o.tint.xy=input.uv;
        float2 f=normalize(TransformObjectToWorldDir(float3(1,0,0)).xz);
        float2 delta=float2(224.,120.)*(input.uv-float2(.5,.38));
        float2 centre=TransformObjectToWorld(float3(0,0,0)).xz;
        o.uv=.5+(centre+delta.y*f+delta.x*float2(f.y,-f.x))/1280.;
    }
    if((k==14 || k==83) && paint.w<0)k=90;
    if(k==81)
    {
        float serial=floor(paint.w+.5);
        float2 cell=float2(fmod(serial,8.),floor(fmod(serial,128.)*.125));
        o.uv=(cell+float2(.012,.022)+input.uv*float2(.976,.956))*float2(.125,.0625);
    }
    o.finish=(uint)k;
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
// Eight horizon strips along the avenue and four off-street views. The
// strip angles and station order match CaptureReflections.Vehicles.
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
    float3 reflected=lerp(sky,float3(.252,.263,.256)*(1.-.773*_FrunzeNight),ground);
    float coverage=1.-smoothstep(.295,.449,abs(ray.z));
    if(coverage>.001 && _Detail>.4)
    {
        const float2 axis=float2(.84151,.54024);
        float index=clamp(world.y/80.+3.,.0,6.9999);
        float i=floor(index);
        float4 a=HorizonBand(ray,axis,i,lod);
        float4 b=HorizonBand(ray,axis,i+1.,lod);
        float4 view=lerp(a,b,smoothstep(.116,.884,index-i));
        float lateral=world.x+.641*world.y-128.1;
        float yard=smoothstep(27.,82.,abs(lateral));
        if(yard>.001)
        {
            float bank=lateral<0.?8.:10.;
            float weight=lateral<0.?smoothstep(-191.,-53.,world.y):smoothstep(-65.,87.,world.y);
            float4 low=HorizonBand(ray,axis,bank,lod+.2);
            float4 high=HorizonBand(ray,axis,bank+1.,lod+.2);
            view=lerp(view,lerp(low,high,weight),yard);
        }
        view.rgb*=lerp(float3(1.,1.,1.),float3(.19,.234,.302),_FrunzeNight);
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
    daylight=EveningSun(daylight);
    float3 c=input.tint;
    float alpha=1.;
    #if defined(MOTOR_WINDOW)
        if(k==105)return half4(0,0,0,0);
        if(k==101)
        {
            // Each outward-facing film applies to its own side only.
            // Seeing the far face through two windows would double the type.
            float4 print=SAMPLE_TEXTURE2D(_Service,sampler_Service,input.uv);
            print.a*=step(0.,dot(input.normalWS,_WorldSpaceCameraPos-pos));
            float3 sky=VehicleEnvironment(r,pos.xzy,1.1);
            float3 vinyl=lerp(print.rgb*(.672+.226*saturate(dot(n,sun))),sky,.072+.24*rim);
            vinyl=lerp(vinyl,vinyl*(.4+StreetIrradiance(pos.xz,1.37,n)*.44),_FrunzeNight);
            return half4(FrunzeRadiance(vinyl),print.a);
        }
        if(k==90)
            return half4(FrunzeRadiance(float3(.335,.44,.49)),.016+.055*rim);
        float3 env=VehicleEnvironment(r,pos.xzy,.51);
        float blue=smoothstep(.33,.603,c.b);
        c=env*float3(.81,.874,.954)*(.62+.294*rim)+.078*c;
        alpha=saturate(.741-.236*blue+.391*rim);
        if(k==14)
        {
            // Cooler tinted saloon glass and a clearer front windscreen.
            float transmission=smoothstep(.34,.69,input.tint.b);
            alpha=saturate(.631-.286*transmission+.305*rim);
            c=env*float3(.64,.799,.866)*(.865+.139*rim)+.048*input.tint;
            float2 edge=min(input.uv,1.-input.uv);
            float margin=min(edge.x,edge.y);
            c*=.34+.66*smoothstep(.009,.035,margin);
            alpha=lerp(.96,alpha,smoothstep(.003,.017,margin));
        }
        c+=daylight*.835*pow(saturate(dot(r,sun)),147.);
    #else
        float4 uv=TransformWorldToShadowCoord(pos,false);
        Light light=GetMainLight(uv,pos,half4(1,1,1,1),true,false);
        float visibility=light.shadowAttenuation;
        float3 soft=lerp(float3(.341,.353,.366),float3(.724,.773,.83),n.z*.5+.5);
        float bright=visibility*sqrt(saturate(dot(n,sun)));
        float3 lighting=soft+.451*daylight*bright;
        lighting=NightLevel(pos.xzy,1.2,n,lighting,1.,visibility,sun);
        if(k==93)c=MirrorImage(input.uv);
        else if(k==94)c=RearDisplay(input.uv);
        else if(k==89)c=Cluster(input.uv,input.tint.x);
        else if(k==92)c=RoadDisplay(input.uv,input.tint.xy);
        else if((k>=95 && k<=98) || k==100)
        {
            float3 board=SAMPLE_TEXTURE2D(_Service,sampler_Service,input.uv).rgb;
            if(k==98)c=board*(.29+.71*lighting);
            else
            {
                float glow=smoothstep(.13,.42,max(board.r,board.g));
                c=board*(.47+1.32*glow)+.017*lighting;
            }
        }
        else if(k==102 || k==103 || k==104)
        {
            float mask=smoothstep(.106,.78,SAMPLE_TEXTURE2D(_Service,sampler_Service,input.uv).r);
            if(k==102)c=lerp(float3(.11,.134,.143),float3(.89,.898,.861),mask);
            else c=lerp(float3(.958,.758,.121),float3(.171,.194,.215),mask);
            c*=lighting;
        }
        else if(k==99)
        {
            float2 p=input.uv*float2(26,24);
            p.x+=.45*sin(p.y*1.083);
            float2 d=abs(frac(p)-.5);
            float print=1.-smoothstep(.185,.286,d.x+d.y);
            float close=1.-smoothstep(1.6,6.5,dist);
            float weave=.5+.5*sin(32.*p.x+23.*p.y);
            c=lerp(c,c*float3(1.92,1.51,1.34),print*close);
            c*=lighting*(.89+.07*weave*close);
        }
        else if(k==11)
        {
            c=SAMPLE_TEXTURE2D(_Signs,sampler_Signs,input.uv).rgb;
            c*=.705+.365*lighting;
        }
        else if(k==81)
        {
            c=SAMPLE_TEXTURE2D(_Plates,sampler_Plates,input.uv).rgb;
            c*=.31+.69*lighting;
        }
        else if(k==80||k==16)c*=1.085+.37*_FrunzeClock.x;
        else if(k==75)c*=lighting*.833;
        else
        {
            float shine=0.,gloss=0.,lod=1.88;
            if(k==13)
            {
                float2 panel=input.uv;
                float streak=.5+.5*sin(panel.x*51.+sin(panel.x*23.));
                float dust=1.-smoothstep(.29,1.04,panel.y+.05*streak);
                c=lerp(c,float3(.425,.358,.249),dust*(.252+.064*streak));
                c*=.979+.067*smoothstep(.16,.65,panel.y);
                gloss=.116+rim*.441;shine=.612;lod=1.43;
            }
            else if(k==86)c*=.895;
            else if(k==87){gloss=.24+rim*.174;shine=.74;lod=1.55;}
            else if(k==72)         {gloss=.166+rim*.559;shine=.788;lod=1.02;}
            else if(k==74 || k==76){gloss=.359+rim*.3;shine=.875;}
            else if(k==82 || k==79){gloss=.243+rim*.241;shine=.935;lod=.829;}
            else if(k==84)   {gloss=.879;shine=.428;lod=.46;}
            else if(k==78 || k==85){gloss=.094+rim*.178;shine=.394;}
            else if(k==73 || k==77){shine=.095;}
            else if(k==88 || k==91){shine=.21;c*=1.18;}
            c*=lighting;
            if(gloss>0.)
            {
                float3 env=VehicleEnvironment(r,pos.xzy,lod);
                c=lerp(c,env,gloss);
                if(k==72||k==13)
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
    c=lerp(c+(c-.29)*lerp(.051,.009,_FrunzeNight),EveningFog(float3(.738,.806,.849)),haze);
    return half4(FrunzeRadiance(c),alpha);
}
#endif
