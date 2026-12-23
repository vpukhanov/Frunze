import * as T from 'three'
import {geometry} from './assets.js'
import {inside} from './walker.js'
function batch() {
 const p=[],u=[],n=[],c=[],i=[]
 return {
 quad(a,b,d,e,m,rgb,uv=[0,0,1,0,1,1,0,1],nx=0,ny=0,nz=1) {
   const o=p.length/3
   p.push(...a,...b,...d,...e);u.push(...uv)
   for(let j=0;j<4;j++){n.push(Math.round(nx*127),Math.round(ny*127),Math.round(nz*127));c.push(...rgb,m)}
   i.push(o,o+1,o+2,o,o+2,o+3)
 },
 finish(){return geometry(new Float32Array(p),new Float32Array(u),new Uint8Array(c),new Int8Array(n),new Uint32Array(i))}
 }
}
export function terrain(data) {
 return [data.land.Surfaces,data.land.Markings]
}
// Groundcover is a single instanced draw. Re-use the GPU buffers whenever the
// observer enters a new 5 m cell. The seed is fixed in map space across cells.
export function meadow(data,material) {
 const a=batch()
 for(let n=0;n<3;n++){
  const dir=n*2.0944,u=Math.sin(dir),v=Math.cos(dir)
  const w=[.012,.009,.011][n],h=[.87,1,.64][n]
  a.quad([-u*w,-v*w,0],[u*w,v*w,0],[v*.048+u*.001,-u*.048+v*.001,h],[v*.048,-u*.048,h],17,[255,255,255])
 }
 const max=40*40*52
 const mesh=new T.InstancedMesh(a.finish(),material,max)
 mesh.frustumCulled=false
 mesh.instanceColor=new T.InstancedBufferAttribute(new Float32Array(max*3),3)
 mesh.instanceColor.setUsage(T.DynamicDrawUsage)
 mesh.instanceMatrix.setUsage(T.DynamicDrawUsage)
 const m=mesh.instanceMatrix.array,c=mesh.instanceColor.array
 let oldX=NaN,oldY=NaN
 function update(x,y,active=true) {
  mesh.visible=active
  if(!active)return
  x=Math.round(x/5)*5;y=Math.round(y/5)*5
  if(oldX===x&&oldY===y)return
  oldX=x;oldY=y
  let used=0,seed=0
  const rnd=()=>{seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}
  for(let i=x-20;i<x+20;i++)for(let j=y-20;j<y+20;j++){
   let r=Math.hypot(i-x,j-y)
   if(r>20.5)continue
   const wild=inside(i+.5,j+.5,data.world.coop)
   if(!wild&&data.grass(i+.5,j+.5)<1)continue
   seed=Math.imul(i+7777,65537)^Math.imul(j-1243,319311)
   const shade=data.shade(i+.5,j+.5)
   const cluster=(.5+.22*Math.cos(i*.8+j*.76)+.23*Math.sin(i*2.3-j*.19))
   const woody=shade<.805&&data.grass(i+.5,j+.5)>15
   const density=wild?52:Math.floor(15+37*cluster)
   const extent=(wild?2.7:woody?2.49:1.07)
   for(let g=0;g<density;g++){
    const u=i+rnd(),v=j+rnd()
    if(data.grass(u,v)<1)continue
    const k=rnd(),h=(.044+k*k*.126)*extent*(.832+.29*Math.sin(u*1.22+v*.84)+.23*Math.sin(2.7*v-u*.73))
    const b=rnd(),dir=rnd()*6.28319,s=(.8+.62*rnd())*(wild?1.5:1),dx=Math.cos(dir)*s,dy=Math.sin(dir)*s
    const o=used*16,jj=used*3
    m[o]=dx;m[o+1]=dy;m[o+4]=-dy;m[o+5]=dx;m[o+10]=h
    m[o+12]=u;m[o+13]=v;m[o+14]=data.ground(u,v)+.059;m[o+15]=1
    c[jj]=(wild?74:96)/255+.225*b+.099*cluster
    c[jj+1]=(105+54*b+17*cluster)/255
    c[jj+2]=(36+40*b)/255
    used++
   }
  }
  mesh.count=used
  if(used)for(const attr of [mesh.instanceColor,mesh.instanceMatrix]){
    attr.clearUpdateRanges();attr.addUpdateRange(0,used*attr.itemSize);attr.needsUpdate=true
  }
 }
 return {mesh,update}
}
