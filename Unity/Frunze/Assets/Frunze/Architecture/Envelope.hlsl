#ifndef FRUNZE_ENVELOPE
#define FRUNZE_ENVELOPE
#include "Glazing.hlsl"
TEXTURE2D(_Deck); SAMPLER(sampler_Deck);

// Analytic coverage of a periodic joint over a pixel. The integral stays
// stable as the camera moves along a plane at a grazing angle.
float2 JointCoverage(float2 q,float2 thickness,float2 extent)
{
    float2 width=max(.0001,extent);
    float2 a=q+.5*(thickness-width);
    float2 b=a+width;
    float2 integral=(floor(b)-floor(a))*thickness+min(frac(b),thickness)-min(frac(a),thickness);
    return saturate(integral/width);
}

#include "Finishes.hlsl"

// Heights and UVs are in metres. Masonry continues past split faces. Fades
// remove sub-pixel mortar and cap seams long before they start to shimmer.
void Mineral(inout float3 c,inout float3 n,float3 p,float2 uv,uint k,float agl,float detail)
{
    float2 tangent=float2(-n.y,n.x);
    float2 wall=float2(dot(p.xy,tangent),p.z);
    if(abs(n.z)>.6)wall=p.xy;
    float2 roughUV=wall*.229;
    float plaster=gray(surface(4,roughUV))-.5;
    float grit=gray(surface(5,wall*.456))-.44;
    float run=FNoise(wall*float2(4.4,.296));
    float stain=FNoise(wall*float2(.48,.158)+8.5);
    float ribs=saturate((run*.53+stain*.47-.49)*3.1);
    float rain=ribs*(.033+.076*stain);
    float damp=1.-smoothstep(.13,1.12+.62*stain,agl);
    c*=.991+plaster*.57+grit*.29+.109*(stain-.48)-rain;
    c*=1.-damp*(.11+.22*run);
    c=lerp(c,c*float3(.845,.79,.716),damp*ribs);
    float height=0.;
    if((k==6 || k==60) && abs(n.z)<.65) {
        float2 metric=float2(.26,.083);
        float2 brick=wall/metric;
        float2 size=fwidth(brick);
        brick.x+=.5*fmod(abs(floor(brick.y)),2.);
        float hash=FHash(floor(brick));
        float2 d=abs(frac(brick+.5)-.5)*float2(.26,.083);
        float2 footprint=fwidth(wall);
        float pixel=max(footprint.x,footprint.y);
        float keep=1.-smoothstep(.026,.082,pixel);
        float2 joint=JointCoverage(brick,(k==60?.0115:.0093)/metric,size);
        joint.x=lerp(joint.x,.036,smoothstep(.37,.83,size.y));
        float mortar=joint.x+(1.-joint.x)*joint.y;
        float face=smoothstep(.0,.013,min(d.x,d.y));
        c*=1.+(hash-.5)*.13*keep;
        if(k==60) {
            // Recessed charcoal pointing on the buff facing brick. Keep
            // the bed courses readable at eye level and stable in motion.
            float3 jointColour=float3(.154,.146,.143)+grit*.11;
            c*=1.065+.04*(1.-smoothstep(.67,1.2,agl));
            c=lerp(c,jointColour,.91*mortar);
        } else {
            c=lerp(c,c*.363+float3(.236,.231,.226),mortar*.706);
        }
        height=(face*.0026+.0017*(hash-.48))*(1.-smoothstep(.008,.027,pixel));
    } else if(k==23 || k==41){
        float2 panel=(uv-float2(0,.57))/float2(3.07,2.91);
        float gap=seam(panel,.005);
        float apron=seam(panel,.019);
        c*=.94+FHash(floor(panel))*.089;
        c*=1.-gap*.31-apron*(.064+.071*run);
        height=-.013*gap-.005*apron;
    }
    if(k==40 || k==41 || k==42){
        // Flush ceramic facing on Frunze 51. Larger burgundy panels
        // above the angled loggias on Ilyinskaya 30.
        float2 metric=k==40?float2(.565,.379):float2(.079,.148);
        float2 tile=wall/metric;
        float2 width=fwidth(tile);
        float2 lines=JointCoverage(tile,(k==40?.012:.0047)/metric,width);
        float joints=lines.x+(1.-lines.x)*lines.y;
        float nearTile=1.-smoothstep(.23,.81,max(width.x,width.y));
        float diff=FHash(floor(tile))-.5;
        c*=1.+.102*nearTile*diff;
        c=lerp(c,c*.286+float3(.256,.239,.214),joints*.842);
        // Derivatives of a single-pixel joint produce alternating dark
        // specks on grazing faces. Ease out relief ahead of colour.
        float clear=1.-smoothstep(.003,.011,max(width.x*metric.x,width.y*metric.y));
        height+=clear*(.00054*diff-.0019*joints);
    }
    if(detail>.001){
        float3 base=grainNormal(p,4,n,roughUV,.565*detail);
        n=grooves(p,base,height*detail);
    }
}

void RoofFelt(inout float3 c,inout float3 n,float3 p,float2 uv,float detail)
{
    float2 roll=uv*float2(.116,.989);
    roll.x+=.359*floor(roll.y);
    float2 width=fwidth(uv);
    float2 edge=abs(frac(roll+.5)-.5)*float2(8.62,1.011);
    float2 seamMask=1.-smoothstep(.005,.018+width*.63,edge);
    float lap=max(seamMask.x,seamMask.y)*(1.-smoothstep(.056,.22,length(width)));
    float patch=FHash(floor(roll));
    float sand=gray(surface(0,p.xy*.27))-.33;
    float soot=gray(surface(6,p.xy*.13))-.28;
    float stain=FNoise(p.xy*.64)*.46+.54*FNoise(p.xy*.236);
    float wet=smoothstep(.64,.816,stain+.17*sand);
    c=float3(.314,.316,.321)*(.958+.087*patch)+.146*sand+.129*soot;
    c*=1.-.247*lap-.22*wet;
    if(detail>.001)n=grooves(p,grainNormal(p,0,n,p.xy*.27,.44*detail),-.009*lap*detail);
}

half4 ArchitectureColor(Interpolator i) : SV_Target
{
    uint k=i.finish;
    int station=-1;
    if(k>=64u) {
        station=(int)((k-64u)/2u);
        k=(k%2u)==0u?12u:14u;
    }
    float3 p=i.positionWS.xzy;
    float3 diff=_WorldSpaceCameraPos.xzy-p;
    float dist=length(diff);
    float3 eye=diff/max(.001,dist);
    float3 n=normalize(i.normalWS.xzy);
    if(dot(eye,n)<0.)n=-n;
    float3 sun=normalize(_Solar.xzy);
    // Keep self-shadowing stable on the sun-grazing end walls.
    float bias=lerp(.041,.013,saturate(abs(dot(sun,n))*1.8));
    float4 shadow=TransformWorldToShadowCoord(i.positionWS+n.xzy*bias,false);
    Light main=GetMainLight(shadow,i.positionWS,half4(1.,1.,1.,1.),true,false);
    float vis=main.shadowAttenuation;
    float3 c=i.tint;
    float2 uv=i.uv;
    float detail=(1.-smoothstep(18.,68.,dist))*step(1.5,_Detail);
    float alt=p.z-(SAMPLE_TEXTURE2D(_Elevation,sampler_Elevation,p.xy*_ElevationUV.x+_ElevationUV.y).r*255.-133.)*.16;
    float field=SAMPLE_TEXTURE2D(_Field,sampler_Field,p.xy/1120.+.5).r;
    float contact=lerp(.55+.45*field,1.,smoothstep(.035,3.25,alt));
    float roughGloss=.0;
    bool window=k==12 || k==14;
    if(k==5 || k==6 || k==23 || k==36 || k==40 || k==41 || k==42 || k==60) {
        Mineral(c,n,p,uv,k,alt,detail);
        roughGloss=k>=40?.058:.012;
    }else if(k==34 || k==39){
        float ao=1.;
        if(k==39)ao=SAMPLE_TEXTURE2D(_Deck,sampler_Deck,uv).r;
        RoofFelt(c,n,p,k==39?uv*320.:uv,detail);
        // The commercial buildings have pale, reflective membranes.
        // The earlier housing decks use dark bitumen. Keep their tones.
        if(i.tint.b>i.tint.r+.047) c=c*1.35+float3(.28,.282,.263);
        // The long shed on Leskova uses a warmer bituminous covering.
        // A colour ratio survives the contact bake and uses the same felt map.
        if(k==39 && i.tint.r>i.tint.b*1.39 && i.tint.g>i.tint.b*1.06)
            c*=float3(1.188,.959,.878);
        c*=ao;
        roughGloss=.079*ao;
    }else if(k>=44 && k<=59){
        CommercialSurface(c,n,p,uv,k,alt,detail,roughGloss);
    }else if(k==11){
        c=SAMPLE_TEXTURE2D(_Signs,sampler_Signs,uv).rgb;
        roughGloss=.079;
    }else if(!window && dist<220.){
        float2 st=abs(n.z)>.63?p.xy:float2(dot(p.xy,float2(-n.y,n.x)),p.z);
        if(k==7 || k==19 || k==33 || k==13 || k==21 || k==35 || k==37 || k==38 || k==43){
            float metal=gray(surface(6,st*.324))-.28;
            float stripe=FNoise(st*(abs(n.z)>.67?float2(1.68,2.61):float2(9.1,.63)));
            float patina=smoothstep(.485,.816,.46*stripe+.54*FNoise(st*1.21));
            float thin=k==33?.22:k==35?.64:1.;
            c*=1.+thin*(metal*.48-.093*patina);
            c=lerp(c,float3(.489,.302,.194),thin*patina*.136);
            if(k==7 || k==38 || k==43){
                float axis=k==38?st.y*1.66:st.x;
                float rib=sin(axis*54.)*(1.-smoothstep(.021,.112,fwidth(axis)));
                c*=1.+rib*.091;
                if(detail>.001)n=grooves(p,n,.007*detail*rib);
            }
            if(k==37 || k==43){
                float pit=FNoise(st*float2(33.7,8.4));
                float worn=.45*saturate(patina+.69*metal)+.42*pit+.13*stripe;
                float rust=smoothstep(.724,.846,worn+.163*(1.-smoothstep(.2,.72,alt)));
                if(k==43)rust=smoothstep(.642,.781,worn+.019*stripe);
                c=lerp(c,float3(.449,.294,.183),rust*.72);
            }
            if(detail>.001)n=grainNormal(p,6,n,st*.324,thin*.46*detail);
            roughGloss=k==33?.139:.092;
        }else if(k==8){
            c*=.46+1.91*gray(surface(7,uv*float2(1.83,.51)));
        }else if(k!=16){
            c*=.994+.243*(gray(surface(4,st*.41))-.5);
        }
    }
    float lambert=saturate(dot(sun,n));
    float3 sunny=lerp(float3(.935,.994,1.04),float3(1.106,1.014,.90),_Warmth);
    float up=n.z*.5+.5;
    float3 ambient=lerp(float3(.509,.476,.452),float3(.731,.795,.884),up);
    float diffuse=lerp(lambert,sqrt(lambert),smoothstep(.08,.46,lambert));
    // A shaded wall still receives sky from above and a weaker, warmer
    // bounce from the paving. Do not brighten the deep canopy soffits.
    float wallSky=smoothstep(.14,.52,up)*(1.-smoothstep(.71,.97,up));
    float bounceWall=wallSky*(1.-saturate(diffuse*1.47)*vis);
    ambient+=float3(.073,.083,.101)*bounceWall;
    ambient+=float3(.062,.047,.032)*bounceWall*(1.-smoothstep(.48,5.9,alt));
    float3 light=ambient*contact+sunny*(diffuse*.612*vis)*lerp(.74,1.,contact);
    light=NightLevel(p,alt,n,light,contact,vis,sun);
    sunny=EveningSun(sunny);
    if(window) c=Glazing(p,n,eye,uv,c,light,sunny,sun,vis,dist,k==12,station);
    else{
        if(k==45 || k==46 || k==59) {
            // Small opaque rooms are seen through one transparent pane.
            // Soft shop lighting complements the offline contact bake.
            float interior=.546+.194*up+.102*lambert*vis+.094*max(0.,dot(n,float3(.51,.16,-.81)));
            light=interior*float3(1.071,1.015,.939);
            light+=_FrunzeClock.x*float3(.26,.21,.175);
        }
        if(k==44) {
            // The lower half of the plates carries backlit shelf artwork.
            light=uv.y<.5?float3(.685,.643,.618):max(light,float3(.774,.758,.721));
        }
        c*=light;
        if(k==48 || k==49 || k==50 || k==57 || k==58) {
            // Broad reflections of sky and paving in powder-coated sheets.
            // A wide horizon roll-off models rough metal at street height.
            float3 r=reflect(-eye,n);
            float rim=pow(1.-saturate(dot(eye,n)),3.);
            float horizon=smoothstep(-.29,.37,r.z+.057*dot(n.xy,sun.xy));
            float3 b=lerp(float3(.237,.225,.209),float3(.611,.701,.823),horizon);
            b+=sunny*(.376*pow(saturate(dot(sun,r)),4.5)*vis);
            float sheen=k==49?.188:k==58?.065:k==48?.125:.094;
            b*=lerp(float3(1.,1.,1.),float3(.161,.195,.269),_FrunzeNight);
            c=lerp(c,b,(sheen+.148*rim)*contact);
            c+=.094*i.tint*(1.-vis*lambert)*(1.-.82*_FrunzeNight);
        }
        if(k==56)c=max(c,i.tint*(1.02+.22*_FrunzeClock.x));
        if(k==16)c=max(c,i.tint*(.94+.51*_FrunzeClock.x));
        if(k==11)c+=.44*_FrunzeClock.x*i.tint*gray(c);
        if(k==35){
            // Diffuse bounce under entry canopies. The metal sits deep
            // within the frame and gets very little direct sun.
            c+=float3(.065,.069,.072)*(1.-vis);
            c+=float3(.079,.058,.031)*smoothstep(.93,2.86,alt)*(1.-vis);
        }
        if(roughGloss>0.) {
            float3 h=normalize(sun+eye);
            c+=roughGloss*vis*sunny*pow(saturate(dot(n,h)),k==33 || k==49 || k==54 || k==48?86.:26.);
        }
    }
    c+=(c-.33)*lerp(.052,.014,_FrunzeNight);
    float distanceFog=1.-exp(-pow(max(0.,dist*_Haze),1.43));
    float forward=pow(max(dot(-eye,sun),0.),4.);
    float3 fog=lerp(float3(.724,.802,.858),float3(1.,.904,.727),forward*.94);
    c=lerp(c,EveningFog(fog),saturate(distanceFog*(.94+.28*forward)));
    c+=sunny*pow(max(.0,dot(-eye,sun)),12.)*.085*_Warmth;
    return half4(FrunzeRadiance(c),1.);
}
#endif
