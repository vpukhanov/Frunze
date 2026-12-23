// Rest coordinates come from ResidentMesh. They stay attached during the
// two-weight skin and when the resident turns. All distances are in metres.
#ifndef FRUNZE_RESIDENT_SURFACE
#define FRUNZE_RESIDENT_SURFACE

void ResidentSurface(uint material, float2 uv, float3 eye, float3 key, float3 p,
                     float vis, float dist, inout float3 c, inout float3 n,
                     inout float shine, inout float reflectance)
{
    float grazing=1.-saturate(dot(n,eye));
    float face=pow(grazing,3.);
    float3 h=normalize(key+eye);
    float sun=vis*saturate(dot(n,key));
    float size=max(fwidth(uv.x),fwidth(uv.y));
    float nearby=1.-smoothstep(.004,.015,size);
    float close=1.-smoothstep(.0012,.0043,size);

    if(material==64 || material==71)
    {
        // Warm scatter through soft tissue, subtle mottling, and a broad,
        // colourless lobe across the brow and cheeks. Cool the occluded side.
        float tex=FNoise(uv*float2(161.,143.));
        float pore=FNoise(uv*764.)-.5;
        float mottled=(tex-.5)*nearby;
        c*=1.+.054*mottled+.059*pore*close;
        c+=float3(.016,-.017,-.011)*mottled;
        float wrap=saturate((dot(n,key)+.37)*.73)-saturate(dot(n,key));
        c+=float3(.093,.038,.025)*vis*wrap;
        c+=float3(.055,.042,.034)*pow(saturate(dot(n,h)),17.)*vis;
        c+=float3(.083,.052,.034)*face;
        if(material==71){
            float shortHair=FNoise((uv+tex*.00073)*float2(1139.,564.));
            c*=.83+.34*shortHair;
            c+=float3(.042,.035,.03)*(shortHair-.35)*close;
        }
    }
    else if(material==65)
    {
        float u=uv.x+.0025*sin(uv.y*57.+uv.x*26.);
        float lock=FNoise(float2(u*151.,uv.y*15.));
        float strand=FNoise(float2(u*1072.+.85*lock,uv.y*71.));
        float band=lerp(.5,lock,nearby)+.46*(strand-.5)*close;
        c*=.72+.53*band;
        // A broad anisotropic highlight across several locks.
        float sheen=pow(saturate(dot(n,h)),7.)*(.52+.48*lock);
        c+=float3(.146,.132,.117)*(sheen*vis+.59*face+.18*band);
    }
    else if(material==69)
    {
        // The iris is parameterised on the opening of the lids, clipped
        // by their real silhouette. UVs are in iris radii for this patch.
        float radius=length(uv);
        float edge=max(.033,.48*fwidth(radius));
        float ring=smoothstep(.61,.86,radius)*(1.-smoothstep(.8,1.,radius));
        float ray=FNoise(float2(atan2(uv.y,uv.x)*13.,radius*4.));
        float3 iris=c*(.7+.42*ray+.25*ring);
        iris=lerp(float3(.071,.062,.051),iris,smoothstep(.44-edge,.44+edge,radius));
        iris=lerp(iris,float3(.105,.082,.076),smoothstep(.83,.99,radius));
        c=lerp(iris,float3(.775,.741,.687),smoothstep(1.-edge,1.+edge,radius));
        c*=.99-.23*smoothstep(.17,1.,uv.y)-.19*smoothstep(1.35,2.85,abs(uv.x));
        c+=.92*(1.-smoothstep(.04,.162+edge,length(uv-float2(-.28,.39))));
        shine=.125;
    }
    else if(material==70)
    {
        shine=.28;
        reflectance=.53;
    }
    else if(material==68)
    {
        float grain=FNoise(uv*237.);
        c*=1.+.145*(grain-.5)*nearby;
        c+=float3(.047,.04,.038)*face;
        shine=.065;
    }
    else
    {
        // Diagonal seams in jeans and irregular folds around the cuffs,
        // waist, elbow and knee. Suppress weave detail below a pixel.
        bool jeans=material==67;
        float coarse=FNoise(uv*float2(28.,21.))-.5;
        float rough=FNoise(uv*float2(170.,115.))-.5;
        float yarn=FNoise(uv*float2(629.,413.))-.5;
        float grain=sin((uv.x+uv.y*(jeans?.67:.16))*2590.)*sin(uv.y*1787.);
        float y=uv.y;
        float stress=jeans?max(1.-smoothstep(.018,.16,abs(y-.49)),1.-smoothstep(.02,.105,abs(y-.17))):
            max(1.-smoothstep(.035,.174,abs(y-1.05)),1.-smoothstep(.02,.092,abs(y-1.359)));
        float fold=sin(y*145.+uv.x*27.+3.16*coarse+FNoise(uv*9.6)*4.6);
        float ridge=sin(y*67.-uv.x*38.+2.4*coarse);
        float roll=(fold*.66+ridge*.34)*(.18+.82*stress);
        float variation=roll*.073+coarse*.068+rough*.088*nearby+(.126*yarn+.052*grain)*close;
        c*=1.+variation;
        if(jeans)c+=float3(.041,.047,.055)*(stress+.4)*(.55+coarse+rough*.39);
        c+=float3(.085,.092,.1)*face*(.42+.58*vis)+sun*.018;
        if(nearby>.01)n=grooves(p,n,(roll*.00086+coarse*.00064+rough*.000123)*nearby);
        shine=jeans?.007:.024;
    }
}
#endif
