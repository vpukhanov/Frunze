// Bake a metre grid once from the same geometry as the walker.
// A cell contains a travel cost or 0 if it cannot be reached from the start.
import {readFileSync,writeFileSync} from 'node:fs'
import {gunzipSync,gzipSync} from 'node:zlib'
import {collisions,landmarks} from '../src/walker.js'
const pipe=process.argv.includes('--pipe')
const world=JSON.parse(pipe?readFileSync(0,'utf8'):gunzipSync(readFileSync('assets/world.json.gz')))
const {test}=collisions(world)
const X=world.area.map(p=>p[0]),Y=world.area.map(p=>p[1])
const left=Math.floor(Math.min(...X))-3, bottom=Math.floor(Math.min(...Y))-3
const w=Math.ceil(Math.max(...X))-left+4,h=Math.ceil(Math.max(...Y))-bottom+4
const cells=new Uint8Array(w*h).fill(16)
function paint(a,b,c,cost){
  const x0=Math.max(0,Math.ceil(Math.min(a[0],b[0],c[0])-left))
  const x1=Math.min(w-1,Math.floor(Math.max(a[0],b[0],c[0])-left))
  const y0=Math.max(0,Math.ceil(Math.min(a[1],b[1],c[1])-bottom))
  const y1=Math.min(h-1,Math.floor(Math.max(a[1],b[1],c[1])-bottom))
  const u=b[0]-a[0],v=b[1]-a[1],p=c[0]-a[0],q=c[1]-a[1],det=u*q-p*v
  if(Math.abs(det)<1e-9)return
  for(let row=y0;row<=y1;row++){
   const y=row+bottom-a[1]
   for(let col=x0;col<=x1;col++){
     const x=col+left-a[0], f=(x*q-y*p)/det, g=(u*y-v*x)/det
     if(f>=0&&g>=0&&f+g<=1)cells[row*w+col]=cost
   }
  }
}
for(const [layer,cost] of [[1,18],[2,10],[3,12],[4,13]]){
 for(const [pts,idx] of world.surface[layer])
  for(let i=0;i<idx.length;i+=3)paint(pts[idx[i]],pts[idx[i+1]],pts[idx[i+2]],cost)
}
function stroke(a,b,r,cost,only){
 const d=Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])*2)
 for(let t=0;t<=d;t++){
  const X=a[0]+(b[0]-a[0])*t/d-left,Y=a[1]+(b[1]-a[1])*t/d-bottom
  for(let y=Math.max(0,Math.ceil(Y-r));y<=Math.min(h-1,Y+r);y++)
   for(let x=Math.max(0,Math.ceil(X-r));x<=Math.min(w-1,X+r);x++){
     const k=y*w+x
     if((!only||cells[k]===only)&&(x-X)**2+(y-Y)**2<=r*r)cells[k]=cost
   }
 }
}
// The deck spans a cutout in the ground mesh and carries the concrete walk.
if(world.bridge)stroke(...world.bridge,1.28,10)
// Strongly prefer the zebra crossings on the divided avenue.
for(const [width,pts,n] of world.roads)if(width>=7.4)
 for(let i=1;i<pts.length;i++)stroke(pts[i-1],pts[i],width*.5+.8,105,18)
for(const [a,b,width] of world.paint)if(width>.33)stroke(a,b,1.35,10)
let total=0
for(let i=0;i<cells.length;i++){
 if(!test(i%w+left,Math.floor(i/w)+bottom,.19))cells[i]=0
 else total++
}
// Validate intermediate points to stop a 1 m edge cutting through thin rails or poles.
// The four forward bits and four reverse bits are shared with navigation.js.
const links=new Uint8Array(w*h)
const offsets=[1,w,w+1,w-1,-1,-w,-w-1,1-w]
for(let k=0;k<cells.length;k++){
 if(!cells[k])continue
 const x=k%w+left,y=Math.floor(k/w)+bottom
 for(let t=0;t<4;t++){
   const end=k+offsets[t]
   if(!cells[end]||(t>=2&&(!cells[k+w]||!cells[end-w])))continue
   const a=t===1?0:t===3?-1:1,b=t===0?0:1
   if(!test(x+a*.5,y+b*.5,.064))continue
   if(t>=2&&(!test(x+a*.25,y+b*.25,.047)||!test(x+a*.75,y+b*.75,.047)))continue
   links[k]|=1<<t;links[end]|=16<<t
 }
}
const start=landmarks[0]
const q=new Int32Array(w*h),reachable=new Uint8Array(w*h)
let n=0
function queue(i){
 if(!cells[i]||reachable[i])return
 reachable[i]=cells[i];q[n++]=i
}
queue((Math.round(start.y)-bottom)*w+Math.round(start.x)-left)
for(let i=0;i<n;i++){
 const k=q[i];for(let t=0;t<8;t++)if(links[k]&(1<<t))queue(k+offsets[t])
}
if(n<total*.85)throw Error('Walkable area unexpectedly disconnected. Check walls and start position.')
const head=new Int32Array([w,h,left,bottom])
writeFileSync(pipe?1:'assets/navigation.bin.gz',gzipSync(Buffer.concat([Buffer.from(head.buffer),reachable,links]),{level:9}))
if(!pipe)console.log(n.toLocaleString('en')+' of '+total.toLocaleString('en')+' open grid points are connected to the bus stop ('+(100*n/total).toFixed(2)+'%).')
