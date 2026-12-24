// March the exact two triangles in every terrain cell for two-metre contours.
import {inside} from './walker.js'
export function contours(grid){
 const {mm,n,step,offset,datum}=grid
 const strokes=new Map()
 function tri(x,y,h,X,Y,H,u,v,w) {
  const low=Math.min(h,H,w),high=Math.max(h,H,w)
  for(let z=Math.ceil(low/2)*2;z<high;z+=2){
   const line=[]
   function edge(a,b,c,d,e,f){
    if((c<=z)===(f<=z))return
    const t=(z-c)/(f-c)
    line.push([a+(d-a)*t,-b-(e-b)*t])
   }
   edge(x,y,h,X,Y,H);edge(X,Y,H,u,v,w);edge(u,v,w,x,y,h)
   if(line.length!==2)continue
   if(!strokes.has(z))strokes.set(z,[])
   strokes.get(z).push(line)
  }
 }
 for(let r=0;r<n-1;r++)for(let c=0;c<n-1;c++){
  const x=c*step-offset,y=r*step-offset,i=r*n+c
  if(Math.max(Math.abs(x),Math.abs(y))>550)continue
  const a=mm[i]/1000+datum,b=mm[i+1]/1000+datum,d=mm[i+n]/1000+datum,e=mm[i+n+1]/1000+datum
  tri(x,y,a,x+step,y,b,x+step,y+step,e)
  tri(x,y,a,x+step,y+step,e,x,y+step,d)
 }
 return strokes
}
export function relief(world) {
 const lines=contours(world.relief)
 const range=world.area.reduce((m,[x,y])=>Math.max(m,Math.abs(x),Math.abs(y)),0)
 return (ctx,s,avoid=[])=>{
  ctx.save()
  ctx.beginPath()
  for(const [x,y] of world.area)ctx.lineTo(x*s,-y*s)
  ctx.closePath();ctx.clip()
  const labels=[]
  for(const [height,series] of lines){
   ctx.beginPath()
   let label=null,nearest=Infinity
   for(const [a,b] of series){
    ctx.moveTo(a[0]*s,a[1]*s);ctx.lineTo(b[0]*s,b[1]*s)
    if(Math.abs(a[0])>range||Math.abs(a[1])>range)continue
    const d=Math.hypot((a[0]-15)*.45,a[1]-18)
    if(d>=nearest||labels.some(([x,y])=>Math.hypot((a[0]-x)*.55,a[1]-y)*s<26))continue
    if(avoid.some(p=>Math.hypot((a[0]-p.x)*.66,a[1]+p.y)*s<24))continue
    if(![-1,1].every(i=>[-1,1].every(j=>inside(a[0]+i*21/s,-a[1]+j*10/s,world.area))))continue
    nearest=d;label=a
   }
   ctx.lineWidth=2.35;ctx.strokeStyle='#081b208a';ctx.stroke()
   ctx.lineWidth=1.25;ctx.strokeStyle='#9eede5';ctx.stroke()
   if(label)labels.push([...label,height])
  }
  ctx.font='500 10px Plex,monospace';ctx.textAlign='center';ctx.textBaseline='middle'
  for(const [x,y,z] of labels){
   ctx.fillStyle='#102829';ctx.beginPath();ctx.roundRect(x*s-19,y*s-8,38,16,4);ctx.fill()
   ctx.fillStyle='#baf5ee';ctx.fillText(z+' м',x*s,y*s)
  }
  ctx.restore()
 }
}
