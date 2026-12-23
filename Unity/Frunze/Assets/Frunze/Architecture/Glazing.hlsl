// Homes use four lateral faces per station. Shops use a full panorama
// per station. The importer stores rows top-down. Alpha separates the static
// neighbourhood from the current sky. Coordinates are east/north/up.
TEXTURE2D_ARRAY(_Views); SAMPLER(sampler_Views);
TEXTURE2D(_Rooms); SAMPLER(sampler_Rooms);

float3 Neighbourhood(float3 p, float3 n, float3 ray, float distanceToEye)
{
    float3 sky = SkyRadiance(ray);
    float3 floorLight = float3(.17,.19,.165) + .065*FNoise(p.xy*.17);
    float3 farView = lerp(floorLight, sky, smoothstep(-.045,.09,ray.z));
    float reach=_Detail<1.5?54.:170.;
    if (distanceToEye>reach || abs(ray.z)>.87 || _Detail<.5) return farView;

    // Pick the street or the court on the *outside* of this plane.
    float3 origin;
    int index;
    #if defined(FRUNZE_SHOP_WINDOW)
    float2 forward;
    if (p.y< -172.) { origin=float3(47,-242,3.3); index=7; forward=float2(.84339,.53730); }
    else if (p.x<9.) { origin=float3(-22,-13,3.3); index=1; forward=float2(.59622,-.80282); }
    else if (p.x<63.) { origin=float3(57,-1,3.1); index=0; forward=float2(.86603,.5); }
    else if (p.y< -85.) {
        if (n.y>.33) { origin=float3(140,-94,4); index=6; forward=float2(.81815,.57501); }
        else { origin=float3(146,-115,3.4); index=5; forward=float2(1.,0.); }
    }
    else if (n.x>.5) { origin=float3(110,-61,3.4); index=2; forward=float2(1.,0.); }
    else if (n.y>.0) { origin=float3(91,-46,3.3); index=3; forward=float2(0.,1.); }
    else { origin=float3(90,-76,3.4); index=4; forward=float2(0.,-1.); }
    #else
    if (p.y < -100. && p.x>255.) {
        if(n.x>.56 && p.x>304.) { origin=float3(324,-148,9); index=2; }
        else if (n.y>0.) { origin=float3(297,-105,8); index=1; }
        else { origin=float3(249,-133,8); index=0; }
    } else if(p.x<264.) {
        if(n.y>0.) { origin=float3(220,-69,8); index=7; }
        else { origin=float3(249,-133,8); index=0; }
    } else if (p.x>344. && p.y> -35.) {
        origin=float3(357,-7,9); index=6;
    } else if (p.y< -49. && n.y<0.) {
        origin=float3(344,-92,9); index=4;
    } else if(p.y> -31. && n.y>0.) {
        origin=float3(317,22,9); index=5;
    } else { origin=float3(313,-40,7); index=3; }
    #endif
    // Finite-depth parallax, reduced near grazing angles. Stations are
    // shared across many panes without a realtime camera per reflector.
    float3 toWindow=p-origin;
    float fade=(1.-smoothstep(.53*reach,reach,distanceToEye))*(1.-smoothstep(41.,72.,length(toWindow.xy)));
    #if defined(FRUNZE_SHOP_WINDOW)
    float3 d=normalize(ray*29.+float3(toWindow.xy*.61,toWindow.z*.71)*fade);
    // Concentrate angular resolution at eye height. This is the inverse
    // of the offline projection in CaptureReflections.Panorama.
    float radius=max(.0001,length(d.xy));
    float2 q=d.xy/radius;
    float crossBearing=dot(q,float2(forward.y,-forward.x));
    float azimuth=atan2(crossBearing,dot(q,forward));
    float rise=d.z/radius;
    float2 uv=float2(.5+(azimuth+.6*crossBearing)*.15915494,
                     clamp(.5-1.45*rise/(1.+1.35*abs(rise)),.024,.976));
    float lod=clamp(log2(max(.25,distanceToEye*.074)),.055,3.15);
    float4 view=SAMPLE_TEXTURE2D_ARRAY_LOD(_Views,sampler_Views,uv,index,lod);
    float coverage=1.-smoothstep(.394,.586,abs(rise));
    #else
    float3 d=normalize(ray*48.+float3(toWindow.xy*.68,toWindow.z*.88)*fade);
    bool eastWest=abs(d.x)>abs(d.y);
    int face=eastWest?(d.x>0.?1:3):(d.y>0.?0:2);
    float axis=max(abs(d.x),abs(d.y));
    float2 f=float2(eastWest?-d.y*sign(d.x):d.x*sign(d.y),-d.z)/max(.001,axis);
    float lod=clamp(log2(max(.25,distanceToEye*.047)),.33,3.15);
    float2 uv=.5+.5*clamp(f,-.972,.972);
    float4 view=SAMPLE_TEXTURE2D_ARRAY_LOD(_Views,sampler_Views,uv,index*4+face,lod);
    float coverage=1.-smoothstep(.8,1.04,abs(f.y));
    #endif
    float3 light = lerp(float3(.90,.98,1.03),float3(1.07,.934,.81),saturate(_Warmth-.48));
    float3 through = view.rgb*light+(1.-view.a)*sky;
    // One distant green tree in the source view should not cast green
    // across a whole west-facing stack of windows.
    through=lerp(through,gray(through).xxx,.42);
    through+=float3(.052,.056,.064)*(1.-smoothstep(-.23,.38,ray.z));
    return lerp(farView,through,fade*coverage);
}

float3 Interior(float2 xy, float2 cell, float2 slope, float seed, float lod)
{
    // Intersect a ray with the back and four sides of a virtual room.
    float2 start=float2((xy.x-.5)*1.59,(xy.y-.5)*1.5+.13);
    float2 extent=float2(1.71,1.39);
    float2 reach=(extent-sign(slope)*start)/max(abs(slope),.0001);
    float t=min(3.37,min(reach.x,reach.y));
    float2 hit=start+t*slope;
    float side=step(reach.x,min(3.37,reach.y));
    float ceilFloor=step(reach.y,min(3.37,reach.x));
    float ceiling=ceilFloor*step(0.,hit.y);
    float2 wall=float2(lerp(hit.x,t-1.68,side),hit.y);
    float3 paint=lerp(float3(.28,.29,.27),float3(.37,.30,.235),seed);
    float3 room=paint*(.41+.21*side+.23*saturate(1.-t*.28));
    // Door casing, shadowed opening, shelving. A softly lit ceiling
    // stays visible when looking up from the pavement.
    float door=1.-smoothstep(.405,.46,abs(wall.x+seed*1.63-.51));
    room*=1.-door*.68*(1.-smoothstep(.58,.69,wall.y));
    float shelf=step(.72,wall.x)*step(wall.y,.38);
    room*=1.-shelf*(.37+.27*step(.78,frac(wall.y*3.6)));
    room=lerp(room,float3(.113,.093,.068),ceilFloor);
    room=lerp(room,paint*(1.03-.161*t),ceiling);
    float2 drape=xy+slope*.137;
    float2 atlas=(cell+clamp(drape,.012,.988))*.125;
    float4 front=SAMPLE_TEXTURE2D_LOD(_Rooms,sampler_Rooms,atlas,lod);
    float curtainShade=.74+.27*saturate(xy.y)+.08*seed;
    return lerp(room,front.rgb*curtainShade,front.a);
}

float3 Glazing(float3 wp,float3 n,float3 eye,float2 tc,float3 tint,
                float3 light,float3 sunny,float3 sun,float vis,float dist,bool residential)
{
    float2 tangent=float2(-n.y,n.x);
    float facing=saturate(dot(n,eye));
    float2 slope=-float2(dot(eye.xy,tangent),eye.z)/max(.22,facing);
    float2 tile=tc*8.;
    float2 cell=floor(tile);
    float2 xy=saturate((frac(tile)-.018)/.964);
    float variant=cell.x+8.*cell.y;
    float seed=FHash(cell+9.);
    float split=frac(variant*.5)<.25?.58:.427;
    float wide=step(32.,variant);
    float bar=lerp(abs(xy.x-split),min(abs(xy.x-.333),abs(xy.x-.667)),wide);
    float2 end=min(xy,1.-xy);
    float edge=min(min(end.x,end.y)-.033,bar-lerp(.022,.017,wide));
    if(abs(fmod(variant,6.)-1.)<.1)edge=min(edge,abs(xy.y-.774)-.017);
    float aa=clamp(dist*.00052,.002,.085);
    float glass=smoothstep(-aa,aa,edge);
    float gasket=smoothstep(.002-aa,.012+aa,edge);
    float shade=.65+.35*smoothstep(.005,.093,edge);
    float3 frame=lerp(float3(.841,.829,.788),float3(.959,.962,.919),seed);
    if(abs(fmod(variant,17.)-3.)<.1)frame=float3(.542,.404,.297);
    frame*=1.-.22*smoothstep(-.015-aa,-.002+aa,edge);

    float3 inside=tint*.39;
    if(residential){
        float lod=clamp(log2(max(.25,dist*.133)),0.,5.);
        float limit=_Detail<1.5?76.:144.;
        if(dist>limit-18.) {
            float4 blind=SAMPLE_TEXTURE2D_LOD(_Rooms,sampler_Rooms,(cell+.5)*.125,5.);
            inside=lerp(float3(.173,.178,.169),blind.rgb*.904,blind.a);
        }
        if(dist<limit)
            inside=lerp(Interior(xy,cell,slope,seed,lod),inside,smoothstep(limit-18.,limit,dist));
        inside*=.72+.58*seed;
    } else {
        // Large shop panes and the narrow angled returns to the loggias.
        float blinds=FNoise(float2(tc.x*4.,floor(wp.z*.31)));
        inside*=.68+.61*blinds;
        shade=1.;
        glass=gasket=1.;
    }
    float piece=step(split,xy.x);
    if(wide>.5)piece=floor(xy.x*3.);
    float s=FHash(cell+float2(piece*16.,1.312));
    float3 normal=n;
    if(residential){
        normal.xy+=tangent*((s-.5)*.043+sin(xy.y*5.+seed)*.004);
        normal.z+=(seed-.5)*.027+.005*sin(xy.x*5.3);
    }
    normal=normalize(normal);
    float3 reflected=reflect(-eye,normal);
    float3 view=Neighbourhood(wp,n,reflected,dist);
    // Darker panes show reflections most clearly. A slightly green neutral
    // tint and grazing-angle response suggest the second sheet of glass.
    float fres=pow(1.-facing,4.);
    float weight=lerp(.38+.21*s,.84,fres);
    if(!residential)weight=.54+.31*fres;
    float3 transmitted=inside*lerp(.91,1.11,vis)*float3(.916,.951,.971);
    float3 color=lerp(transmitted,view*float3(.896,.952,1.),weight);
    color+=float3(.044,.05,.059);
    color+=sunny*vis*.94*pow(saturate(dot(reflected,sun)),235.);
    if(residential && dist<22. && _Detail>1.5){
        // A little dust gathers along seals. Preserve areas of clean glass.
        float spots=gray(surface(6,xy*float2(.734,.791)+seed))-.28;
        float chalk=saturate(.92*spots+.43*FNoise(wp.xz*13.6+wp.y));
        float dirt=(.023+.129*(1.-smoothstep(.02,.131,edge)))*chalk;
        color=lerp(color,float3(.832,.819,.752)*light,dirt*(1.-smoothstep(9.,22.,dist)));
    }
    color*=shade;
    float3 rubber=light*float3(.163,.164,.15);
    color=lerp(rubber,color,gasket);
    float3 result=lerp(frame*light,color,glass);
    return result*(residential?lerp(.61,1.,saturate(tint.r)):1.);
}
