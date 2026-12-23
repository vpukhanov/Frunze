import * as T from 'three'
import {vert,frag} from './lighting.js'
import {clamp} from './walker.js'

// Each rig is a single instanced draw with per-limb pivots in metres in Blender's Z-up frame.
const skin=vert.replace('attribute vec4 ink;',`
attribute vec4 ink;
attribute vec2 gait;
vec2 turn(vec2 v,float theta) {
 float c=cos(theta),s=sin(theta);return mat2(c,s,-s,c)*v;
}
`).replace(' #ifdef USE_INSTANCING',`
 float cycle=gait.x,amount=gait.y;
 if(kind>=24&&kind<=31){
  float t=cycle+float(kind%2)*3.14159265;
  float stepAngle=.37*sin(t)*amount;
  if(kind<26){
    p.xz=turn(p.xz-vec2(0,1.39),-stepAngle*.91)+vec2(0,1.39);
    n.xz=turn(n.xz,-stepAngle*.91);
  }else{
    float lift=pow(max(0.,cos(t)),1.54)*amount;
    float knee=.67*lift+.072*amount;
    if(kind>=28){
      if(kind>=30){
        float roll=(knee-stepAngle)*.77;
        p.xz=turn(p.xz-vec2(0,.12),roll)+vec2(0,.12);
        n.xz=turn(n.xz,roll);
      }
      p.xz=turn(p.xz-vec2(0,.51),-knee)+vec2(0,.51);
      n.xz=turn(n.xz,-knee);
    }
    float hip=stepAngle+lift*.24;
    p.xz=turn(p.xz-vec2(0,.904),hip)+vec2(0,.904);
    n.xz=turn(n.xz,hip);
  }
 }
 p.z-=.045*pow(abs(sin(cycle)),2.)*amount;
 p.y+=.014*sin(cycle)*amount;
 #ifdef USE_INSTANCING`)
export function neighbors(scene,uniforms,data,place){
 const root=new T.Group();scene.add(root)
 const mat=new T.ShaderMaterial({vertexShader:skin,fragmentShader:frag,side:T.DoubleSide,uniforms})
 const people=Array.from({length:6},(_,k)=>{
  const g=data.kit['Walker'+k]
  g.setAttribute('gait',new T.InstancedBufferAttribute(new Float32Array(72),2))
  const m=new T.InstancedMesh(g,mat,36);m.frustumCulled=false;root.add(m);return m
 })
 const shade=new T.InstancedMesh(new T.PlaneGeometry(1,1),new T.ShaderMaterial({
   transparent:true,depthWrite:false,
   vertexShader:'varying vec2 q;void main(){q=uv;gl_Position=projectionMatrix*viewMatrix*instanceMatrix*vec4(position,1.);}',
   fragmentShader:'varying vec2 q;void main(){float d=length(q-.5);gl_FragColor=vec4(.045,.043,.04,.52*(1.-smoothstep(.19,.49,d)));}'
 }),256)
 shade.frustumCulled=false;root.add(shade)
 const walks=[],mat4=new T.Matrix4()
 function add(x,y,X,Y,j,phase,idle=false){
   const k=(j*17+1)%6,w=[1.024,.954,1.025,.93,1,.969][k]
   walks.push({x,y,X,Y,k,w,phase,idle,d:Math.hypot(x-X,y-Y),speed:w*(1.18+.13*Math.sin(j*2))})
 }
 data.world.promenades.forEach(([[x,y],[X,Y]],j)=>{
   const d=Math.hypot(x-X,y-Y)
   if(j===10||((d<46&&j%3!==0)&&j>12))return
   if(d<19)return
   add(x,y,X,Y,j,(j*.75487+.336)%1*2)
   if(d>128)add(x,y,X,Y,j+13,(j*.34+.9)%1*2)
 })
 for(const [j,[x,y,a]] of data.world.props['Dyadkovo stop'].concat(data.world.props['Leskova stop']).entries()){
  const x1=x+1.46*Math.cos(a)+.34*Math.sin(a),y1=y+1.46*Math.sin(a)-.34*Math.cos(a)
  add(x1,y1,x1+Math.sin(a),y1-Math.cos(a),j+7,.48,true)
 }
 let clock=0
 return {node:root,update(x,y,dt,enabled){
  root.visible=enabled;if(!enabled)return
  clock+=dt
  let count=0
  for(const p of people)p.count=0
  for(const p of walks){
   const f=p.idle?0:(p.phase+p.speed*clock/p.d)%2,t=f>1?2-f:f
   const a=Math.atan2(p.Y-p.y,p.X-p.x)+(f>1?Math.PI:0)
   const X=p.x+t*(p.X-p.x),Y=p.y+t*(p.Y-p.y)
   if((X-x)**2+(Y-y)**2>145**2)continue
   const mesh=people[p.k],i=mesh.count++
   const step=clamp(Math.min(1-t,t)*p.d,0,1)
   const ground=data.ground(X,Y)
   place(mesh,i,[X,Y,a,p.w,0xffffff,ground+.13])
   mesh.geometry.attributes.gait.setXY(i,(clock*p.speed/p.w+p.phase)*4.636,step)
   const u=uniforms.sun.value
   const width=p.w*.76,depth=p.w*1.54
   const v=Math.atan2(-u.y,-u.x)
   mat4.makeRotationZ(v);mat4.scale(new T.Vector3(depth,width,1));mat4.setPosition(X-u.x*.48,Y-u.y*.48,ground+.136)
   shade.setMatrixAt(count++,mat4)
   mat4.makeScale(.92,.84,1).setPosition(X,Y,ground+.138)
   shade.setMatrixAt(count++,mat4)
  }
  shade.count=count;shade.instanceMatrix.needsUpdate=true
  for(const m of people){
   m.instanceMatrix.needsUpdate=true;m.geometry.attributes.gait.needsUpdate=true
  }
 }}
}

