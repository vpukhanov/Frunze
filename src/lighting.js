// The material layer is stored in the alpha byte of the Blender finish attribute.
// Shading is done in display-referred space, including the tone-mapped Poly Haven sky.
export const vert = /*glsl*/`
attribute vec4 ink;
varying vec3 wp,wn,tint;
varying vec2 tc;
flat varying int kind;
uniform float time;
void main() {
 vec3 p=position, n=normal;
 tc=uv;kind=int(ink.w*255.+.5); tint=ink.rgb;
 #ifdef USE_INSTANCING
 p=(instanceMatrix*vec4(p,1.)).xyz;
 n=mat3(instanceMatrix)*n;
 #endif
 #ifdef USE_INSTANCING_COLOR
 if (kind==21 || kind==10 || kind==22 || kind==17) tint*=instanceColor;
 #endif
 wp=(modelMatrix*vec4(p,1.)).xyz;
 wn=normalize(mat3(modelMatrix)*n);
 if(kind==10) {
   wp.xy+=.029*sin(time*1.31+wp.z*.92+wp.x*.564+wp.y*.72)*clamp(position.z*.18,0.,1.);
 }
 if(kind==17)wp.x+=sin(wp.x*2.3+wp.y*3.1+time*2.)*.024*tc.y;
 gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.);
}`
export const shadowFrag=/*glsl*/`
uniform sampler2D leaves;
varying vec2 tc;
flat varying int kind;
void main(){
 if(kind==10 && texture2D(leaves,tc).a<.535)discard;
 gl_FragColor=vec4(1.);
}`
const atmosphere=/*glsl*/`
uniform sampler2D skyTex;
uniform vec3 sun;
uniform float warmth, haze;
vec3 skyAt(vec3 d) {
 float u=.607+(atan(d.x,d.y)-atan(sun.x,sun.y))*.15915494;
 float v=.5+asin(clamp(d.z,-.94,.99999))*.31830989+smoothstep(.0,.21,d.z)*(.258-asin(sun.z)*.31831);
 // atan wraps by exactly a turn at south. Keep the sky mip stable across that seam.
 vec3 sky=textureLod(skyTex,vec2(u,v),.32).rgb;
 float toward=max(0.,dot(d,sun));
 vec3 low=mix(vec3(.77,.825,.862),vec3(1.,.894,.727),pow(toward,5.)*warmth);
 sky=mix(low,sky*mix(vec3(.876,1.005,1.043),vec3(1.13,.938,.778),smoothstep(1.,1.4,warmth)),smoothstep(-.025,.247,d.z));
 sky+=vec3(1.,.79,.54)*(.19*pow(toward,18.)+.29*pow(toward,78.)+.29*pow(toward,570.))*warmth;
 return sky;
}
`
export const skyVert=/*glsl*/`
varying vec3 direction;
void main(){
 direction=position;
 vec4 v=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);
 gl_Position=v.xyww;
}`
export const skyFrag=atmosphere+/*glsl*/`
varying vec3 direction;
void main(){ gl_FragColor=vec4(skyAt(normalize(direction)),1.); }
`
export const frag=atmosphere+/*glsl*/`
uniform highp sampler2DArray paint,normalMaps;
uniform sampler2D signs,leaves,windows,field,farDepth,nearDepth,heightTex;
uniform vec2 heightUV;
uniform mat4 nearMat,farMat;
uniform vec2 shadowPixel;
uniform float shadows,time;
varying vec3 wp,wn,tint;
varying vec2 tc;
flat varying int kind;
float hash(vec2 p) {
 vec3 p3=fract(vec3(p.xyx)*vec3(.1031,.103,.0973));
 p3+=dot(p3,p3.yzx+33.33);
 return fract((p3.x+p3.y)*p3.z);
}
float noise(vec2 v) {
 vec2 p=floor(v);vec2 f=fract(v);f=f*f*(3.-2.*f);
 return mix(mix(hash(p),hash(p+vec2(1,0)),f.x),mix(hash(p+vec2(0,1)),hash(p+1.),f.x),f.y);
}
float readMap(sampler2D tex,vec3 p,float px,float bias) {
 float z=p.z-bias;
 vec2 q=p.xy/px-.5;
 vec2 f=fract(q);
 vec2 a=(floor(q)+.5)*px;
 float x=step(z,texture2D(tex,a).r);
 float y=step(z,texture2D(tex,a+vec2(px,0.)).r);
 float u=step(z,texture2D(tex,a+vec2(0.,px)).r);
 float v=step(z,texture2D(tex,a+px).r);
 return mix(mix(x,y,f.x),mix(u,v,f.x),f.y);
}
float visibility(vec3 n,float diffuse,float dist) {
 if(shadows<.5||dist>305.)return 1.;
 vec4 pt=vec4(wp+n*(.025+.021*(1.-diffuse)),1.);
 vec3 p=(nearMat*pt).xyz*.5+.5;
 float blend=smoothstep(.406,.489,max(abs(p.x-.5),abs(p.y-.5)));
 float v=0.;
 if(blend<1.){
   float bias=.000068+.000083*(1.-diffuse);
   v=readMap(nearDepth,p,shadowPixel.x,bias);
   if (shadows>1.5 && dist<42.) {
    float off=shadowPixel.x*.92;
    v=(v*1.4+readMap(nearDepth,p+vec3(off,off*.4,0),shadowPixel.x,bias)
      +readMap(nearDepth,p+vec3(-off*.75,off*.59,0),shadowPixel.x,bias)
      +readMap(nearDepth,p+vec3(-off*.18,-off,0),shadowPixel.x,bias))/4.4;
   }
 }
 if(blend>.0){
   vec3 farP=(farMat*vec4(wp+n*.115,1.)).xyz*.5+.5;
   float strength=1.-smoothstep(.44,.499,max(abs(farP.x-.5),abs(farP.y-.5)));
   float f=readMap(farDepth,farP,shadowPixel.y,.00022);
   v=mix(v,mix(1.,f,strength),blend);
 }
 return v;
}
vec3 surface(int k,vec2 uv) {return texture(paint,vec3(uv,float(k))).rgb;}
// Recover surface tangents from UV derivatives. The layer images start at the
// top row, so the OpenGL green channel points opposite the texture array V axis.
vec3 grainNormal(int layer,vec3 n,vec2 uv,float strength){
 vec2 mapXY=texture(normalMaps,vec3(uv,float(layer))).rg*2.-1.;
 mapXY.y=-mapXY.y;
 vec3 ax=dFdx(wp),ay=dFdy(wp);
 vec2 ux=dFdx(uv),uy=dFdy(uv);
 float hand=sign(ux.x*uy.y-ux.y*uy.x);
 vec3 T=(ax*uy.y-ay*ux.y)*hand,B=(ay*ux.x-ax*uy.x)*hand;
 T*=inversesqrt(max(1.e-18,dot(T,T)));
 B*=inversesqrt(max(1.e-18,dot(B,B)));
 return normalize(n+strength*(T*mapXY.x+B*mapXY.y));
}
vec3 grooves(vec3 n,float height) {
 vec3 dx=dFdx(wp),dy=dFdy(wp),a=cross(dy,n),b=cross(n,dx);
 float d=dot(dx,a);
 vec3 grad=a*dFdx(height)+b*dFdy(height);
 return normalize(n-grad*sign(d)/max(.0000001,abs(d)));
}
float gray(vec3 c) {return dot(c,vec3(.299,.587,.114));}
float seam(vec2 uv,float span) {
 vec2 r=abs(fract(uv+.5)-.5);
 vec2 a=1.-smoothstep(vec2(0.),vec2(span)+fwidth(uv),r);
 return max(a.x,a.y)*clamp(2.-length(fwidth(uv))*3.,0.,1.);
}
vec3 bounce(vec3 eye,vec3 n) {
 vec3 r=reflect(-eye,n);
 vec3 b=skyAt(r);
 float tree=clamp(noise(vec2(atan(r.y,r.x)*18.,wp.z*.52))*.36-.125,0.,.2);
 return mix(vec3(.155,.184,.172)+.086*noise(wp.xy*.21),b,smoothstep(tree-.12,tree+.11,r.z));
}
void main(){
 vec3 diff=cameraPosition-wp;
 float dist=length(diff);
 vec3 eye=diff/max(.001,dist);
 vec3 n=gl_FrontFacing?wn:-wn;
 if(dot(n,eye)<0.)n=-n;
 vec3 c=tint;
 vec2 st=wp.xy;
 vec4 fieldInfo=texture2D(field,st/1120.+.5);
 // The survey field ends at ±560 m. Outside that square, the last
 // texel must not drag a road shadow or tyre mark out to the horizon.
 float radial=max(abs(st.x),abs(st.y));
 fieldInfo=mix(fieldInfo,vec4(1.,1.,.55,1.),smoothstep(552.,559.5,radial));
 float localZ=wp.z-(texture2D(heightTex,wp.xy*heightUV.x+heightUV.y).r*255.-133.)*.16;
 float occlude=mix(1.,fieldInfo.r,1.-smoothstep(.04,4.5,localZ));
 float shine=0.,reflection=0.;
 float direct=0.,self=0.;
 vec3 normalN=n;
 float bump=(1.-smoothstep(17.,64.,dist))*step(1.5,shadows);
 if(kind==10){
  vec4 leaf=texture2D(leaves,tc);
  if(leaf.a<.41)discard;
  c*=leaf.rgb*vec3(.885,.98,.96);
  direct=.40;
  occlude*=.76+.24*smoothstep(.24,4.8,localZ);
 }else if(kind==1){
  vec2 p=st*.11;
  float grain=gray(surface(0,p))-.32;
  float micro=gray(surface(9,st*.27))-.19;
  float base=.362+grain*.46+micro*.46+.082*(noise(st*.085)-.5)+.064*(noise(st*.32)-.5);
  float cross=dot(st,vec2(.8412,.5407))-92.;
  float track=fract((abs(cross)-6.3)/3.48);
  float wear=smoothstep(.08,.25,abs(track-.5))*smoothstep(5.,7.,abs(cross))*(1.-smoothstep(16.,19.,abs(cross)));
  c=(base-.045*wear)*vec3(.988,.993,1.01);
  // The parcel centre forecourt is laid in running bond, with a
  // single band of headers separating the pavers from the gravel.
  // The local axes follow the angled shopfront.
  if(st.y>392. && st.x>221. && st.x<270.){
      vec2 delta=st-vec2(262.7,421.47);
      vec2 block=vec2(dot(delta,vec2(-.882948,-.469472)),
                          dot(delta,vec2(.469472,-.882948)));
      if(block.x> -.43 && block.x<30.24 && block.y> -8.65 && block.y< -1.33){
          float rim=min(min(block.x+.41,30.2-block.x),block.y+8.62);
          float face=rim<.24?1.:0.;
          vec2 courses=mix(block,block.yx,face)/vec2(.24,.12);
          vec2 footprint=fwidth(courses);
          float close=1.-smoothstep(.36,1.24,max(footprint.x,footprint.y));
          courses.x+=.5*fract(.5*floor(courses.y))*2.;
          vec2 offset=abs(fract(courses+.5)-.5);
          vec2 lines=1.-smoothstep(vec2(.0,.0),vec2(.027,.052)+.52*footprint,offset);
          float joint=max(lines.x,lines.y)*close;
          float shift=(hash(floor(courses))-.49)*close;
          float dirt=noise(st*.75);
          float edge=1.-smoothstep(.04,.78,rim+.38*dirt);
          c=(.618+.096*shift-.097*joint-.063*face-.064*edge
             +.34*grain+.21*micro+.078*(dirt-.5))*vec3(1.05,1.008,.965);
          if(bump>.001)n=grooves(n,(shift*.0028-.0036*joint)*bump*close);
      }
  }
  // The 51 к4 forecourt is dusty and worn through to the hard surface.
  // Local x follows the wall. Positive y runs past the posts into the yard.
  // Keep the surveyed grade under the parked vehicles. See tools/architecture/shops_evidence.md.
  vec2 gritDx=dFdx(st)*.205,gritDy=dFdy(st)*.205;
  if(st.x>40. && st.x<81. && st.y> -31. && st.y<22.){
      vec2 offset=st-vec2(55.747,-12.351);
      vec2 apron=vec2(dot(offset,vec2(-.500818,.865552)),
                          dot(offset,vec2(.865552,.500818)));
      vec2 edge=min(apron+vec2(2.8,1.8),vec2(26.25,22.4)-apron);
      // Broken asphalt and gravel on the cleared strip south of the pump.
      vec2 yard=min(apron+vec2(16.1,6.3),vec2(2.65,16.8)-apron);
      float worn=min(yard.x,yard.y);
      float rim=max(min(edge.x,edge.y),worn);
      if(rim>0.){
          float patchiness=noise(st*.328);
          float stones=noise(st*1.523);
          float dusty=smoothstep(.72,6.64,apron.y+2.84*(patchiness-.5));
          float feather=rim+min(rim,1.)*(1.52*(patchiness-.5)+.52*(stones-.5));
          float apronWear=.355+.575*dusty;
          float cleared=smoothstep(.15,3.22,worn)*(1.-smoothstep(-1.35,1.86,apron.x));
          float edgeStone=smoothstep(6.77,11.62,apron.y+3.42*(patchiness-.5));
          float grit=.726+.256*(patchiness-.5)-.213*edgeStone;
          float mask=smoothstep(0.,3.26,feather)*mix(apronWear,grit,cleared);
          vec3 gravel=textureGrad(paint,vec3(st*.205,3.),gritDx,gritDy).rgb;
          gravel=gravel*vec3(.883,1.030,1.236)+.094;
          gravel*=.824+.198*patchiness+.134*stones;
          gravel+=.137*grain+.121*micro;
          vec2 blot=(apron-vec2(7.15,13.39))*vec2(.545,.817);
          float wearSpot=1.-smoothstep(.38,2.72,dot(blot,blot)+1.95*(stones-.5));
          float arc=length(apron-vec2(6.82,5.57))+.118*(stones-.5);
          float tread=1.-smoothstep(.073,.324,abs(abs(arc-8.11)-.817));
          float wheel=tread*smoothstep(8.,10.,apron.y)*(1.-smoothstep(13.,38.,dist));
          gravel*=1.-(.191*wheel+.334*wearSpot)*(.39+.87*patchiness);
          c=mix(c,gravel,mask);
      }
  }
  // Oxidised paving, grass in the joints and soil washed into the old lot.
  if(fieldInfo.a<.245){
      vec2 s=st-vec2(465.5,-179.25);
      vec2 uv=vec2(dot(s,vec2(.627,.779)),dot(s,vec2(-.779,.627)));
      float stain=noise(uv*.179)*.55+noise(st*.72)*.32+noise(st*3.7)*.13;
      float broken=fract((uv.y+noise(st*.48)*.17)/2.54+.11);
      float jointGrowth=1.-smoothstep(.004,.059,abs(broken-.5));
      float weeds=smoothstep(.57,.83,stain+jointGrowth*.275+.18*micro);
      float soil=smoothstep(.31,.72,stain+grain*.35);
      c*=.69+.36*noise(st*.34)+.18*noise(st*2.7);
      c=mix(c,c*vec3(1.07,.958,.851),soil);
      c=mix(c,vec3(.214,.257,.112)*(.7+grain*.65+stain*.63),weeds);
  }
  shine=.038;
  if(bump>.001)n=grainNormal(0,n,p,.45*bump);
 }else if(kind==2){
  vec2 s=vec2(.84*st.x+.54*st.y,.84*st.y-.54*st.x);
  float slab=gray(surface(1,s/3.65));
  float grain=gray(surface(0,st/4.6));
  float age=gray(surface(5,st/5.9));
  c=vec3(.998,.968,.921)*(.127+slab*.61+grain*.32+age*.152+noise(st*.176)*.083);
  float joint=seam(s/vec2(1.52,1.21),.009);
  if(s.x>121.7&&s.x<131.5&&s.y> -111.&&s.y< -75.){
   joint=seam(s/vec2(.30,.30),.017);
   c*=vec3(1.073,1.013,.912)*(.949+hash(floor(s/.30))*.083);
  }
  c*=1.-joint*.134;
  if(bump>.001)n=grooves(grainNormal(1,n,s/3.65,.53*bump),-.0045*joint*bump);
 }else if(kind==3){
  float broad=noise(st*.062);
  float grass=noise(st*.256)*.46+noise(st*.58)*.15+broad*.59;
  float dry=smoothstep(.32,.88,grass);
  vec3 g=surface(2,st/3.9)*.56+surface(10,st/7.3)*.44;
  float b=gray(g)*1.106+(gray(surface(8,st*.34))-.176)*.32;
  c=b*mix(vec3(.563,.784,.315),vec3(.924,.92,.456),dry);
  float dirt=(1.-smoothstep(.0,.082,fieldInfo.g))*(.79-noise(st*1.55)*.656);
  c=mix(c,surface(3,st*.27)*.815,dirt);
  c*=.905+noise(st*.534)*.175;
  c*=.961+.029*noise(st*5.1)+.123*(noise(st*1.18)-.5);
     // The four far-field masks share a 24 m overlap. Use local
     // coordinates at a fixed mip so a tile seam cannot change the LOD.
     vec2 high=step(vec2(0.,0.),st);
     vec2 uvFar=(st-(high*1000.-500.))/1024.+.5;
     vec3 outer=textureLod(paint,vec3(uvFar,12.+high.x+2.*high.y),0.).rgb;
     float deep=smoothstep(.8,1.,min(outer.r,min(outer.g,outer.b)));
     float shade=.45+.06*(broad-.5);
     c=mix(c,vec3(.545,.533,.516),smoothstep(.13,.87,outer.g));
     c=mix(c,vec3(.963,.982,1.)*shade,smoothstep(.17,.83,outer.r));
     c*=1.-outer.b*.386;
     c=mix(c,vec3(.235,.375,.386),deep);
  if(bump>.001)n=grainNormal(2,n,st/3.9,.43*bump);
 }else if(kind==4){
  float lightSand=noise(st*.215)*.14+noise(st*.67)*.09;
  float ruts=1.-fieldInfo.a;
  c=mix(surface(3,st*.205)*vec3(.904,.986,1.12),surface(11,st*.353)*1.14,.24)*(.90+lightSand);
  c*=1.-ruts*(.119+.285*noise(st*.494));
  float grit=noise(st*1.181)*.57+noise(st*2.958)*.43;
  c*=.93+.225*grit;
  c+=smoothstep(.54,.84,grit)*vec3(.095,.096,.104);
  c+=vec3(.034,.037,.04)*noise(st*3.1);
  if(bump>.001)n=grainNormal(3,n,st*.205,.64*bump);
 }else if(kind==5||kind==6||kind==23||kind==19){
  float grain=gray(surface(4,tc*.295))-.5;
  float rough=gray(surface(5,tc*.196))-.44;
  c*=.989+grain*.41+rough*.18;
  if(bump>.001)n=grainNormal(4,n,tc*.295,.364*bump);
  if(kind==6){
   vec2 brick=tc*vec2(3.86,12.2);
   brick.x+=.5*mod(floor(brick.y),2.);
   float r=hash(floor(brick));
   c*=1.+(r-.5)*.137*(1.-smoothstep(7.,51.,dist));
   float mortar=seam(brick,.078);
   c=mix(c,c*.61+.12,mortar*.92);
   if(bump>.001)n=grooves(n,-mortar*.0045*bump);
  }
  if(kind==23){
   vec2 panel=(tc-vec2(.0,.57))/vec2(3.07,2.91);
   c*=.949+hash(floor(panel))*.059;
   float gap=seam(panel,.017);
   c*=1.-gap*.36;
   if(bump>.001)n=grooves(n,-gap*.021*bump);
  }
  if(abs(n.z)<.4)c*=1.-.17*(1.-smoothstep(.16,1.32,localZ))*(.35+noise(st*.92));
 }else if(kind==7||kind==22){
  vec3 metal=surface(6,tc*.37);
  c*=.754+gray(metal)*.96+.042*sin(tc.x*54.);
  if(kind==22){
   float run=noise(vec2((wp.x+wp.y)*21.,wp.z*1.37));
   float strip=smoothstep(.43,.885,run*.45+.55*noise(wp.xy*1.3+wp.z*.43));
   float edge=(1.-smoothstep(.15,.8,localZ))*.75+strip*.32;
   c=mix(c,vec3(.371,.221,.154),clamp(edge,0.,.62));
   c*=.974+.115*(run-.5);
  }
  shine=.065;
  if(bump>.001)n=grainNormal(6,n,tc*.37,.59*bump);
 }else if(kind==101){
     // A single face carries a full elevation. Filter window edges by
     // their pixel footprint and converge to mean glass coverage at range.
     vec2 cell=abs(fract(tc)-.5);
     vec2 spread=clamp(fwidth(tc)*.54,vec2(.012),vec2(.49));
     vec2 pane=1.-smoothstep(vec2(.268,.273)-spread,vec2(.268,.273)+spread,cell);
     float glitter=hash(floor(tc)+floor(st*.011));
     vec3 glass=vec3(.216,.256,.286)+glitter*.159;
     float cover=pane.x*pane.y;
     float farWindow=smoothstep(.22,.88,max(spread.x,spread.y)*2.);
     c=mix(c,mix(glass,vec3(.313,.356,.394),farWindow),mix(cover,.293,farWindow));
     c*=.88+.12*smoothstep(.0,2.2,localZ);
 }else if(kind==8||kind==15){
  float bark=gray(surface(7,tc*vec2(1.83,.51)));
  if(kind==15){
   c*=.693+.963*bark;
   c*=1.-.64*smoothstep(.69,.78,noise(tc*vec2(8.,31.))+.12*noise(tc*62.));
   c*=1.-.23*noise(tc*vec2(17.,157.));
   c*=.56+.44*smoothstep(.53,2.5,localZ+noise(tc*2.));
  }else c*=.46+1.91*bark;
  if(bump>.001)n=grainNormal(7,n,tc*vec2(1.83,.51),.82*bump);
 }else if(kind==9){
  c*=.64+.82*gray(surface(5,tc*.2));
 }else if(kind==11){
  c=texture2D(signs,tc).rgb;
 }else if(kind==12){
  c=texture2D(windows,tc).rgb;
  vec2 frame=fract(tc*8.);
  float ao=smoothstep(.01,.135,min(min(frame.x,frame.y),min(1.-frame.x,1.-frame.y)));
  c*=.78+.22*ao;
  shine=.13;reflection=(1.-smoothstep(.43,.72,gray(c)))*.362;
 }else if(kind==13||kind==21){
  shine=.44;reflection=.145;
 }else if(kind==14){
  shine=.4;reflection=.55;
  c=c*.93+.039;
  float yard=.5+.5*sin(tc.x*4.4+noise(floor(st*.1))*2.);
  c+=vec3(.045,.062,.058)*yard*(1.-smoothstep(.5,2.7,tc.y));
 }else if(kind>=96 && kind<=100){
  if(kind==98 || kind==99) self=.74;
  else c*=.09;
 }else if(kind==16){
  self=.74;
 }else if(kind==17){
  c*=.73+.39*tc.y;direct=.36;
 }else if(kind==32){
  float ripple=sin(wp.x*2.9+wp.y*1.19+time*1.3)*.5+.5;
  c*=.92+.12*ripple;
  n=normalize(n+vec3((noise(st*vec2(2.1,4.92)+time*.25)-.5)*.157,(ripple-.5)*.082,0.));
  // A narrow, shaded channel reflects more canopy than open sky.
        float canopy=smoothstep(.21,.83,noise(st*.19)+.19*noise(st*.83+time*.047));
        c=mix(c,vec3(.092,.145,.099),.66*canopy);
        shine=.22;reflection=.34-.16*canopy;
 }else if(kind==20){
  float chip=gray(surface(0,st*.46));
  c*=.72+.47*chip;
 }
 float lambert=dot(sun,n);
 float diffuse=max(0.,lambert);
 if(kind==10)diffuse=.59+.34*lambert;
 if(kind==17)diffuse=.6;
 float vis=visibility(normalN,diffuse,dist);
 float up=n.z*.5+.5;
 vec3 skylight=mix(vec3(.445,.416,.4),vec3(.629,.694,.797),up);
 if(kind==10)skylight=vec3(.515,.59,.565);
 vec3 sunny=mix(vec3(.935,.994,1.04),vec3(1.116,1.014,.857),warmth);
 vec3 light=skylight*occlude+sunny*(sqrt(diffuse)*.592*vis)*mix(.76,1.,occlude);
 if(kind==10)light+=vec3(.17,.13,.022)*pow(max(0.,dot(-eye,sun)),3.)*vis;
 c*=mix(light,vec3(1.02),self);
 if(shine>0.){
   float fres=pow(1.-clamp(dot(n,eye),0.,1.),3.);
   if(reflection>0.)c=mix(c,bounce(eye,n)*vec3(.81,.864,.949),reflection*(.55+fres*.73));
   c+=shine*sunny*vis*pow(max(0.,dot(n,normalize(sun+eye))),kind==1?16.:68.);
 }
 c=(c-.33)*1.075+.33;
 float distanceFog=1.-exp(-pow(dist*haze,1.43));
 float forward=pow(max(dot(-eye,sun),0.),4.);
 vec3 fog=mix(vec3(.724,.802,.858),vec3(1.,.904,.727),forward*.94);
 c=mix(c,fog,clamp(distanceFog*(.94+.28*forward),0.,1.));
 c+=sunny*pow(max(.0,dot(-eye,sun)),12.)*.085*warmth;
 if(radial>810.)c=mix(c,skyAt(-eye),smoothstep(810.,961.,radial));
 gl_FragColor=vec4(c,1.);
}`

