// Finish codes come from the Blender mesh color alpha byte. xy are east
// and north in metres. z is height relative to the district datum.
#ifndef FRUNZE_DISTRICT_LIT_INCLUDED
#define FRUNZE_DISTRICT_LIT_INCLUDED
#include "Atmosphere.hlsl"
#include "StreetLighting.hlsl"
TEXTURE2D_ARRAY(_Layers); SAMPLER(sampler_Layers);
TEXTURE2D_ARRAY(_Grain); SAMPLER(sampler_Grain);
TEXTURE2D(_Field); SAMPLER(sampler_Field);
TEXTURE2D(_Elevation); SAMPLER(sampler_Elevation);
TEXTURE2D(_Signs); SAMPLER(sampler_Signs);
TEXTURE2D(_Windows); SAMPLER(sampler_Windows);

float FHash(float2 p) {
    float3 p3=frac(p.xyx*float3(.1031,.103,.0973));
    p3+=dot(p3,p3.yzx+33.33);
    return frac((p3.x+p3.y)*p3.z);
}
float FNoise(float2 v) {
    float2 p=floor(v);float2 f=frac(v);f=f*f*(3.-2.*f);
    return lerp(lerp(FHash(p),FHash(p+float2(1,0)),f.x),lerp(FHash(p+float2(0,1)),FHash(p+1.),f.x),f.y);
}
float3 surface(int k,float2 uv) {return SAMPLE_TEXTURE2D_ARRAY(_Layers,sampler_Layers,uv,k).rgb;}
// Recover surface tangents from UV derivatives. The layer images start at the
// top row, so the OpenGL green channel points opposite the texture array V axis.
float3 grainNormal(float3 wp,int layer,float3 n,float2 uv,float strength){
    float2 mapXY=SAMPLE_TEXTURE2D_ARRAY(_Grain,sampler_Grain,uv,layer).rg*2.-1.;
    mapXY.y=-mapXY.y;
    float3 ax=ddx(wp),ay=ddy(wp);
    float2 ux=ddx(uv),uy=ddy(uv);
    float hand=sign(ux.x*uy.y-ux.y*uy.x);
    float3 T=(ax*uy.y-ay*ux.y)*hand,B=(ay*ux.x-ax*uy.x)*hand;
    T*=rsqrt(max(1.0e-18,dot(T,T)));
    B*=rsqrt(max(1.0e-18,dot(B,B)));
    return normalize(n+strength*(T*mapXY.x+B*mapXY.y));
}
float3 grooves(float3 wp,float3 n,float height) {
    float3 dx=ddx(wp),dy=ddy(wp),a=cross(dy,n),b=cross(n,dx);
    float d=dot(dx,a);
    float3 grad=a*ddx(height)+b*ddy(height);
    return normalize(n-grad*sign(d)/max(.0000001,abs(d)));
}
float gray(float3 c) {return dot(c,float3(.299,.587,.114));}
float seam(float2 uv,float span) {
    float2 r=abs(frac(uv+.5)-.5);
    float2 a=1.-smoothstep(float2(0.,0.),float2(span,span)+fwidth(uv),r);
    return max(a.x,a.y)*clamp(2.-length(fwidth(uv))*3.,0.,1.);
}
float3 bounce(float3 wp,float3 eye,float3 n) {
    float3 r=reflect(-eye,n);
    float3 b=SkyRadiance(r);
    float tree=clamp(FNoise(float2(atan2(r.y,r.x)*18.,wp.z*.52))*.36-.125,0.,.2);
    return lerp((float3(.155,.184,.172)+.086*FNoise(wp.xy*.21))*(1.-.735*_FrunzeNight),b,smoothstep(tree-.12,tree+.11,r.z));
}
#include "ResidentSurface.hlsl"
half4 DistrictColor(Interpolator i) : SV_Target {
    float3 wp = i.positionWS.xzy;
    float3 wn = normalize(i.normalWS.xzy);
    float3 tint = i.tint;
    float2 tc = i.uv;
    uint kind = i.finish;
    float4 shadowUV = TransformWorldToShadowCoord(i.positionWS,false);
    Light key = GetMainLight(shadowUV, i.positionWS, half4(1,1,1,1), true, false);
    float3 sun = normalize(_Solar.xzy);
    float3 diff=_WorldSpaceCameraPos.xzy-wp;
    float dist=length(diff);
    float3 eye=diff/max(.001,dist);
    float3 n=wn;
    if(dot(n,eye)<0.)n=-n;
    float3 c=tint;
    float2 st=wp.xy;
    float4 fieldInfo=SAMPLE_TEXTURE2D(_Field,sampler_Field,st/1120.+.5);
    // The survey field ends at ±560 m. Outside that square, the last
    // texel must not drag a road shadow or tyre mark out to the horizon.
    float radial=max(abs(st.x),abs(st.y));
    fieldInfo=lerp(fieldInfo,float4(1.,1.,.55,1.),smoothstep(552.,559.5,radial));
    float localZ=wp.z-(SAMPLE_TEXTURE2D(_Elevation,sampler_Elevation,wp.xy*_ElevationUV.x+_ElevationUV.y).r*255.-133.)*.16;
    float occlude=lerp(1.,fieldInfo.r,1.-smoothstep(.04,4.5,localZ));
    float shine=0.,reflection=0.;
    float emission=0.;
    float3 litWindows=0.;
    float bump=(1.-smoothstep(17.,64.,dist))*step(1.5,_Detail);
    if(kind==10){
        float4 leaf=SAMPLE_TEXTURE2D(_Branches,sampler_Branches,tc);
        if(leaf.a<.41)discard;
        c*=leaf.rgb*float3(.885,.98,.96);
        occlude*=.76+.24*smoothstep(.24,4.8,localZ);
    }else if(kind==1){
        float2 p=st*.11;
        float grain=gray(surface(0,p))-.32;
        float micro=gray(surface(9,st*.27))-.19;
        float base=.362+grain*.46+micro*.46+.082*(FNoise(st*.085)-.5)+.064*(FNoise(st*.32)-.5);
        float roadOffset=dot(st,float2(.8412,.5407))-92.;
        float track=frac((abs(roadOffset)-6.3)/3.48);
        float wear=smoothstep(.08,.25,abs(track-.5))*smoothstep(5.,7.,abs(roadOffset))*(1.-smoothstep(16.,19.,abs(roadOffset)));
        c=(base-.045*wear)*float3(.988,.993,1.01);
        // The parcel centre forecourt is laid in running bond, with a
        // single band of headers separating the pavers from the gravel.
        // Axes follow the angled frontage, not the grid of the avenue.
        if(st.y>392. && st.x>221. && st.x<270.){
            float2 delta=st-float2(262.7,421.47);
            float2 block=float2(dot(delta,float2(-.882948,-.469472)),
                                dot(delta,float2(.469472,-.882948)));
            if(block.x> -.43 && block.x<30.24 && block.y> -8.65 && block.y< -1.33){
                float rim=min(min(block.x+.41,30.2-block.x),block.y+8.62);
                float face=rim<.24?1.:0.;
                float2 courses=lerp(block,block.yx,face)/float2(.24,.12);
                float2 footprint=fwidth(courses);
                float close=1.-smoothstep(.36,1.24,max(footprint.x,footprint.y));
                courses.x+=.5*frac(.5*floor(courses.y))*2.;
                float2 offset=abs(frac(courses+.5)-.5);
                float2 lines=1.-smoothstep(float2(.0,.0),float2(.027,.052)+.52*footprint,offset);
                float joint=max(lines.x,lines.y)*close;
                float shift=(FHash(floor(courses))-.49)*close;
                float dirt=FNoise(st*.75);
                float edge=1.-smoothstep(.04,.78,rim+.38*dirt);
                c=(.618+.096*shift-.097*joint-.063*face-.064*edge
                   +.34*grain+.21*micro+.078*(dirt-.5))*float3(1.05,1.008,.965);
                if(bump>.001)n=grooves(wp,n,(shift*.0028-.0036*joint)*bump*close);
            }
        }
        // The 51 к4 forecourt is dusty and worn through to the hard surface.
        // Local x follows the wall. Positive y runs past the posts into the yard.
        // Keep the surveyed grade under the parked vehicles. See shops_evidence.md.
        float2 gritDx=ddx(st)*.205,gritDy=ddy(st)*.205;
        UNITY_BRANCH if(st.x>40. && st.x<81. && st.y> -31. && st.y<22.){
            float2 offset=st-float2(55.747,-12.351);
            float2 apron=float2(dot(offset,float2(-.500818,.865552)),
                                dot(offset,float2(.865552,.500818)));
            float2 edge=min(apron+float2(2.8,1.8),float2(26.25,22.4)-apron);
            // Broken asphalt and gravel on the cleared strip south of the pump.
            float2 yard=min(apron+float2(16.1,6.3),float2(2.65,16.8)-apron);
            float worn=min(yard.x,yard.y);
            float rim=max(min(edge.x,edge.y),worn);
            UNITY_BRANCH if(rim>0.){
                float patchiness=FNoise(st*.328);
                float stones=FNoise(st*1.523);
                float dusty=smoothstep(.72,6.64,apron.y+2.84*(patchiness-.5));
                float feather=rim+min(rim,1.)*(1.52*(patchiness-.5)+.52*(stones-.5));
                float apronWear=.355+.575*dusty;
                float cleared=smoothstep(.15,3.22,worn)*(1.-smoothstep(-1.35,1.86,apron.x));
                float edgeStone=smoothstep(6.77,11.62,apron.y+3.42*(patchiness-.5));
                float grit=.726+.256*(patchiness-.5)-.213*edgeStone;
                float mask=smoothstep(0.,3.26,feather)*lerp(apronWear,grit,cleared);
                float3 gravel=SAMPLE_TEXTURE2D_ARRAY_GRAD(_Layers,sampler_Layers,st*.205,3,gritDx,gritDy).rgb;
                gravel=gravel*float3(.883,1.030,1.236)+.094;
                gravel*=.824+.198*patchiness+.134*stones;
                gravel+=.137*grain+.121*micro;
                float2 blot=(apron-float2(7.15,13.39))*float2(.545,.817);
                float wearSpot=1.-smoothstep(.38,2.72,dot(blot,blot)+1.95*(stones-.5));
                float arc=length(apron-float2(6.82,5.57))+.118*(stones-.5);
                float tread=1.-smoothstep(.073,.324,abs(abs(arc-8.11)-.817));
                float wheel=tread*smoothstep(8.,10.,apron.y)*(1.-smoothstep(13.,38.,dist));
                gravel*=1.-(.191*wheel+.334*wearSpot)*(.39+.87*patchiness);
                c=lerp(c,gravel,mask);
            }
        }
        // Oxidised paving, grass in the joints and soil washed into the old lot.
        if(fieldInfo.a<.245){
            float2 s=st-float2(465.5,-179.25);
            float2 uv=float2(dot(s,float2(.627,.779)),dot(s,float2(-.779,.627)));
            float stain=FNoise(uv*.179)*.55+FNoise(st*.72)*.32+FNoise(st*3.7)*.13;
            float broken=frac((uv.y+FNoise(st*.48)*.17)/2.54+.11);
            float jointGrowth=1.-smoothstep(.004,.059,abs(broken-.5));
            float weeds=smoothstep(.57,.83,stain+jointGrowth*.275+.18*micro);
            float soil=smoothstep(.31,.72,stain+grain*.35);
            c*=.69+.36*FNoise(st*.34)+.18*FNoise(st*2.7);
            c=lerp(c,c*float3(1.07,.958,.851),soil);
            c=lerp(c,float3(.214,.257,.112)*(.7+grain*.65+stain*.63),weeds);
        }
        shine=.038;
        if(bump>.001)n=grainNormal(wp,0,n,p,.45*bump);
    }else if(kind==2){
        float2 s=float2(.84*st.x+.54*st.y,.84*st.y-.54*st.x);
        float slab=gray(surface(1,s/3.65));
        float grain=gray(surface(0,st/4.6));
        float age=gray(surface(5,st/5.9));
        c=float3(.998,.968,.921)*(.127+slab*.61+grain*.32+age*.152+FNoise(st*.176)*.083);
        float joint=seam(s/float2(1.52,1.21),.009);
        if(s.x>121.7&&s.x<131.5&&s.y> -111.&&s.y< -75.){
            joint=seam(s/float2(.30,.30),.017);
            c*=float3(1.073,1.013,.912)*(.949+FHash(floor(s/.30))*.083);
        }
        // Continuous, weathered concrete on the long Leskova apron.
        // The expansion joints run across the path. Keep the kerb and
        // the narrow return to the flower shop in the walking surface.
        if(st.y>312. && st.x< -35. && st.y<379.){
            float2 q=st-float2(-69.263,346.941);
            float2 bay=float2(dot(q,float2(-.54059,.84129)),dot(q,float2(.84129,.54059)));
            if(bay.x> -26.6 && bay.x<23.4 && bay.y> -8.23 && bay.y<3.58){
                float mottled=.36*FNoise(q*.21)+.4*FNoise(q*1.16)+.24*FNoise(q*5.7);
                float aggregate=.226+grain*.39+age*.221+mottled*.135;
                float border=1.-smoothstep(.14,.46,bay.y+7.76+.11*mottled);
                float wash=FNoise(q*.364)*.46+FNoise(q*.091)*.54;
                float band=floor((bay.x+.6)/4.18);
                float grout=abs(frac((bay.x+.6)/4.18)-.5);
                joint=(1.-smoothstep(.0,.005+fwidth(grout)*.54,grout))*(1.-smoothstep(7.,30.,dist));
                c=aggregate*lerp(float3(.96,.94,.903),float3(1.054,1.008,.939),wash);
                c*=.955+.085*FHash(float2(band,0))-.112*border;
                float dirt=1.-smoothstep(.35,.89,length(q-float2(-.74,3.33))+.24*mottled);
                c=lerp(c,float3(.276,.233,.151)*(.8+mottled*.45),dirt);
            }
        }
        c*=1.-joint*.134;
        if(bump>.001)n=grooves(wp,grainNormal(wp,1,n,s/3.65,.53*bump),-.0045*joint*bump);
    }else if(kind==3){
        float broad=FNoise(st*.062);
        float grass=FNoise(st*.256)*.46+FNoise(st*.58)*.15+broad*.59;
        float dry=smoothstep(.32,.88,grass);
        float3 g=surface(2,st/3.9)*.56+surface(10,st/7.3)*.44;
        float b=gray(g)*1.106+(gray(surface(8,st*.34))-.176)*.32;
        c=b*lerp(float3(.563,.784,.315),float3(.924,.92,.456),dry);
        float dirt=(1.-smoothstep(.0,.082,fieldInfo.g))*(.79-FNoise(st*1.55)*.656);
        c=lerp(c,surface(3,st*.27)*.815,dirt);
        c*=.905+FNoise(st*.534)*.175;
        c*=.961+.029*FNoise(st*5.1)+.123*(FNoise(st*1.18)-.5);
        // The four far-field masks share a 24 m overlap. Use local
        // coordinates at a fixed mip so a tile seam cannot change the LOD.
        float2 high=step(float2(0.,0.),st);
        float2 uvFar=(st-(high*1000.-500.))/1024.+.5;
        float3 outer=SAMPLE_TEXTURE2D_ARRAY_LOD(_Layers,sampler_Layers,uvFar,
                         12.+high.x+2.*high.y,0).rgb;
        float deep=smoothstep(.8,1.,min(outer.r,min(outer.g,outer.b)));
        float shade=.45+.06*(broad-.5);
        c=lerp(c,float3(.545,.533,.516),smoothstep(.13,.87,outer.g));
        c=lerp(c,float3(.963,.982,1.)*shade,smoothstep(.17,.83,outer.r));
        c*=1.-outer.b*.386;
        c=lerp(c,float3(.235,.375,.386),deep);
        if(bump>.001)n=grainNormal(wp,2,n,st/3.9,.43*bump);
    }else if(kind==4){
        float lightSand=FNoise(st*.215)*.14+FNoise(st*.67)*.09;
        float ruts=1.-fieldInfo.a;
        c=lerp(surface(3,st*.205)*float3(.904,.986,1.12),surface(11,st*.353)*1.14,.24)*(.90+lightSand);
        c*=1.-ruts*(.119+.285*FNoise(st*.494));
        float grit=FNoise(st*1.181)*.57+FNoise(st*2.958)*.43;
        c*=.93+.225*grit;
        c+=smoothstep(.54,.84,grit)*float3(.095,.096,.104);
        c+=float3(.034,.037,.04)*FNoise(st*3.1);
        if(bump>.001)n=grainNormal(wp,3,n,st*.205,.64*bump);
    }else if(kind==5||kind==6||kind==23||kind==19){
        float grain=gray(surface(4,tc*.295))-.5;
        float rough=gray(surface(5,tc*.196))-.44;
        c*=.989+grain*.41+rough*.18;
        if(bump>.001)n=grainNormal(wp,4,n,tc*.295,.364*bump);
        if(kind==6){
            float2 brick=tc*float2(3.86,12.2);
            brick.x+=.5*(frac(floor(brick.y)*.5)*2.);
            float r=FHash(floor(brick));
            c*=1.+(r-.5)*.137*(1.-smoothstep(7.,51.,dist));
            float mortar=seam(brick,.078);
            c=lerp(c,c*.61+.12,mortar*.92);
            if(bump>.001)n=grooves(wp,n,-mortar*.0045*bump);
        }
        if(kind==23){
            float2 panel=(tc-float2(.0,.57))/float2(3.07,2.91);
            c*=.949+FHash(floor(panel))*.059;
            float gap=seam(panel,.017);
            c*=1.-gap*.36;
            if(bump>.001)n=grooves(wp,n,-gap*.021*bump);
        }
        if(abs(n.z)<.4)c*=1.-.17*(1.-smoothstep(.16,1.32,localZ))*(.35+FNoise(st*.92));
    }else if(kind==7||kind==22){
        float3 metal=surface(6,tc*.37);
        c*=.754+gray(metal)*.96+.042*sin(tc.x*54.);
        if(kind==22){
            float run=FNoise(float2((wp.x+wp.y)*21.,wp.z*1.37));
            float strip=smoothstep(.43,.885,run*.45+.55*FNoise(wp.xy*1.3+wp.z*.43));
            float edge=(1.-smoothstep(.15,.8,localZ))*.75+strip*.32;
            c=lerp(c,float3(.371,.221,.154),clamp(edge,0.,.62));
            c*=.974+.115*(run-.5);
        }
        shine=.065;
        if(bump>.001)n=grainNormal(wp,6,n,tc*.37,.59*bump);
    }else if(kind==101){
        // A single face carries a full elevation. Filter window edges by
        // their pixel footprint and converge to mean glass coverage at range.
        float2 cell=abs(frac(tc)-.5);
        float2 spread=clamp(fwidth(tc)*.54,.012,.49);
        float2 pane=1.-smoothstep(float2(.268,.273)-spread,float2(.268,.273)+spread,cell);
        float glitter=FHash(floor(tc)+floor(st*.011));
        float3 glass=float3(.216,.256,.286)+glitter*.159;
        float cover=pane.x*pane.y;
        float farWindow=smoothstep(.22,.88,max(spread.x,spread.y)*2.);
        c=lerp(c,lerp(glass,float3(.313,.356,.394),farWindow),lerp(cover,.293,farWindow));
        if(_FrunzeClock.x>.001){
            float lit=lerp(cover*Occupied(glitter),.293*_FrunzeClock.x*_FrunzeClock.z,farWindow);
            litWindows=DomesticLight(glitter)*lit*.679;
        }
        c*=.88+.12*smoothstep(.0,2.2,localZ);
    }else if(kind==8||kind==15){
        float bark=gray(surface(7,tc*float2(1.83,.51)));
        if(kind==15){
            c*=.693+.963*bark;
            c*=1.-.64*smoothstep(.69,.78,FNoise(tc*float2(8.,31.))+.12*FNoise(tc*62.));
            c*=1.-.23*FNoise(tc*float2(17.,157.));
            c*=.56+.44*smoothstep(.53,2.5,localZ+FNoise(tc*2.));
        }else c*=.46+1.91*bark;
        if(bump>.001)n=grainNormal(wp,7,n,tc*float2(1.83,.51),.82*bump);
    }else if(kind==9){
        c*=.64+.82*gray(surface(5,tc*.2));
    }else if(kind==11){
        c=SAMPLE_TEXTURE2D(_Signs,sampler_Signs,tc).rgb;
    }else if(kind==12){
        c=SAMPLE_TEXTURE2D(_Windows,sampler_Windows,tc).rgb;
        float2 frame=frac(tc*8.);
        float ao=smoothstep(.01,.135,min(min(frame.x,frame.y),min(1.-frame.x,1.-frame.y)));
        c*=.78+.22*ao;
        shine=.13;reflection=(1.-smoothstep(.43,.72,gray(c)))*.362;
        if(_FrunzeClock.x>.001){
            float chosen=FHash(floor(tc*8.)+33.74);
            float pane=1.-smoothstep(.38,.786,gray(c));
            litWindows=DomesticLight(chosen)*Occupied(chosen)*pane*ao*(.481+gray(c)*1.22);
        }
    }else if(kind==13||kind==21){
        shine=.44;reflection=.145;
    }else if(kind==14){
        shine=.4;reflection=.55;
        c=c*.93+.039;
        float yard=.5+.5*sin(tc.x*4.4+FNoise(floor(st*.1))*2.);
        c+=float3(.045,.062,.058)*yard*(1.-smoothstep(.5,2.7,tc.y));
    }else if(kind==16){
        emission=.74;
    }else if(kind==17){
        c*=.73+.39*tc.y;
    }else if(kind==32){
        float ripple=sin(wp.x*2.9+wp.y*1.19+_Time.y*1.3)*.5+.5;
        c*=.92+.12*ripple;
        n=normalize(n+float3((FNoise(st*float2(2.1,4.92)+_Time.y*.25)-.5)*.157,(ripple-.5)*.082,0.));
        // A narrow, shaded channel reflects more canopy than open sky.
        float canopy=smoothstep(.21,.83,FNoise(st*.19)+.19*FNoise(st*.83+_Time.y*.047));
        c=lerp(c,float3(.092,.145,.099),.66*canopy);
        shine=.22;reflection=.34-.16*canopy;
    }else if(kind>=64 && kind<=71){
        ResidentSurface(kind,tc,eye,sun,wp,key.shadowAttenuation,dist,c,n,shine,reflection);
    }else if(kind==20){
        float chip=gray(surface(0,st*.46));
        c*=.72+.47*chip;
        if(st.x> -104. && st.x< -17. && st.y>239. && st.y<326.){
            // Fine wear runs along the tyres through the Leskova zebras.
            float across=dot(st,float2(.84129,.54059));
            float rut=abs(frac((across+.35)/1.73)-.5);
            float worn=.43*FNoise(st*.77)+.35*FNoise(st*4.95)+.22*FNoise(st*21.);
            float bare=smoothstep(.399,.787,worn+.122*(1.-smoothstep(.05,.32,rut)));
            float road=.352+(gray(surface(0,st*.11))-.32)*.47;
            c=lerp(c,float3(.99,.99,1.01)*road,.16+bare*.78);
        }
    }
    float lambert=dot(sun,n);
    float diffuse=max(0.,lambert);
    if(kind==10)diffuse=.59+.34*lambert;
    if(kind==17)diffuse=.6;
    float vis=key.shadowAttenuation;
    float up=n.z*.5+.5;
    float3 skylight=lerp(float3(.445,.416,.4),float3(.629,.694,.797),up);
    if(kind==10)skylight=float3(.515,.59,.565);
    float3 sunny=lerp(float3(.935,.994,1.04),float3(1.116,1.014,.857),_Warmth);
    float3 light=skylight*occlude+sunny*(sqrt(diffuse)*.592*vis)*lerp(.76,1.,occlude);
    if(kind==10)light+=float3(.17,.13,.022)*pow(max(0.,dot(-eye,sun)),3.)*vis;
    light=NightLevel(wp,localZ,n,light,occlude,vis,sun);
    sunny=EveningSun(sunny);
    if(kind==11)light+=.21*_FrunzeClock.x;
    c*=lerp(light,float3(1.02,1.02,1.02),emission);
    if(kind==16)c*=1.+.69*_FrunzeClock.x;
    if(shine>0.){
            float fres=pow(1.-clamp(dot(n,eye),0.,1.),3.);
            if(reflection>0.)c=lerp(c,bounce(wp,eye,n)*float3(.81,.864,.949),reflection*(.55+fres*.73));
            c+=shine*sunny*vis*pow(max(0.,dot(n,normalize(sun+eye))),kind==1?16.:68.);
    }
    c+=litWindows;
    c+=(c-.33)*lerp(.075,.018,_FrunzeNight);
    float distanceFog=1.-exp(-pow(max(0.,dist*_Haze),1.43));
    float forward=pow(max(dot(-eye,sun),0.),4.);
    float3 fog=lerp(float3(.724,.802,.858),float3(1.,.904,.727),forward*.94);
    c=lerp(c,EveningFog(fog),clamp(distanceFog*(.94+.28*forward),0.,1.));
    c+=sunny*pow(max(.0,dot(-eye,sun)),12.)*.085*_Warmth;
    UNITY_BRANCH if(radial>810.)c=lerp(c,SkyRadiance(-eye),smoothstep(810.,961.,radial));
    return half4(FrunzeRadiance(c),1.);
}
#endif
