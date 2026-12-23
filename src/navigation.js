// A* over a connected, cost-weighted metre grid. Each edge has been checked
// against the pedestrian radius at bake time. The fine check here also keeps
// smoothing and the first segment from cutting corners through scenery.
export const distance=(a,b)=>Math.hypot(b.x-a.x,b.y-a.y)
export function pathfinder(buffer,collision){
 const [w,h,left,bottom]=new Int32Array(buffer,0,4),n=w*h
 const cost=new Uint8Array(buffer,16,n),links=new Uint8Array(buffer,16+n,n)
 const steps=[1,w,w+1,w-1,-1,-w,-w-1,1-w]
 const score=new Int32Array(n),prev=new Int32Array(n),where=new Int32Array(n)
 const rank=new Int32Array(n),heap=new Int32Array(n+1)
 const point=i=>({x:left+i%w,y:bottom+Math.floor(i/w)})
 const index=(x,y)=>(Math.round(y)-bottom)*w+Math.round(x)-left
 let count=0
 function enqueue(i){
   let k=where[i]||++count
   while(k>1&&rank[heap[k>>1]]>rank[i]){
     where[heap[k]=heap[k>>1]]=k;k>>=1
   }
   heap[k]=i;where[i]=k
 }
 function pop(){
   const first=heap[1],last=heap[count--]
   let k=1
   while(k*2<=count){
     let next=k*2
     if(next<count&&rank[heap[next+1]]<rank[heap[next]])next++
     if(rank[heap[next]]>=rank[last])break
     where[heap[k]=heap[next]]=k;k=next
   }
   heap[k]=last;where[last]=k;where[first]=-1
   return first
 }
 function clear(a,b,pad=.03,maxCost=Infinity){
  const d=distance(a,b)
  if(d<.001)return true
  const parts=Math.ceil(d/.22)
  let total=0
  for(let t=1;t<=parts;t++){
   const x=a.x+(b.x-a.x)*t/parts,y=a.y+(b.y-a.y)*t/parts
   if(!collision.test(x,y,pad))return false
   if(maxCost!==Infinity){
    total+=(cost[index(x,y)]||19)*d/parts
    if(total>maxCost)return false
   }
  }
  return true
 }
 function nearest(p,r=60,visible=false){
  const x=Math.round(p.x)-left,y=Math.round(p.y)-bottom
  let best=Infinity,result=-1
  function consider(i,j){
    if(i<0||j<0||i>=w||j>=h)return
    const id=j*w+i
    if(!cost[id])return
    const v=point(id),dist=distance(p,v)
    if(dist<best&&(!visible||clear(p,v,-.001))){best=dist;result=id}
  }
  for(let d=0;d<=r&&d<best+1;d++){
    for(let i=x-d;i<=x+d;i++){consider(i,y-d);if(d)consider(i,y+d)}
    for(let j=y-d+1;j<y+d;j++){consider(x-d,j);consider(x+d,j)}
  }
  return result
 }
 function pin(p){
   const i=nearest(p)
   return i===-1?null:point(i)
 }
 function path(from,to){
  const start=nearest(from,9,true),end=nearest(to)
  if(start<0||end<0)return null
  const tx=end%w,ty=Math.floor(end/w)
  where.fill(0);count=0
  score[start]=0;rank[start]=0;prev[start]=-1;enqueue(start)
  while(count){
   const k=pop()
   if(k===end)break
   const edges=links[k]
   for(let t=0;t<8;t++)if(edges&(1<<t)){
     const i=k+steps[t]
     if(where[i]<0||!cost[i])continue
     const candidate=score[k]+(cost[i]+cost[k])*((t&2)?7:5)
     if(where[i]&&candidate>=score[i])continue
     score[i]=candidate;prev[i]=k
     const dx=Math.abs(i%w-tx),dy=Math.abs(Math.floor(i/w)-ty)
     // Octile lower bound uses the cost of the best surface, a footpath.
     rank[i]=candidate+100*Math.max(dx,dy)+40*Math.min(dx,dy)
     enqueue(i)
   }
  }
  if(where[end]!==-1)return null
  const trace=[]
  for(let i=end;i>=0;i=prev[i])trace.push(i)
  trace.reverse()
  const points=[{x:from.x,y:from.y}]
  if(distance(points[0],point(start))>.005)points.push(point(start))
  let k=0
  while(k<trace.length-1){
   const a=point(trace[k])
   let j=Math.min(trace.length-1,k+21)
   for(;j>k+1;j--){
    const budget=(score[trace[j]]-score[trace[k]])*.108+3
    if(clear(a,point(trace[j]),.054,budget))break
   }
   points.push(point(trace[j]))
   k=j
  }
  return points
 }
 return {pin,path,clear,flight:airRoutes(collision)}
}

// A visibility graph around the inside turns of the active survey. A straight
// jetpack heading from the southern blocks into the park can leave the district.
function airRoutes(collision){
 const border=collision.border.map(([x,y])=>({x,y}))
 const n=border.length,corners=[]
 const cross=(a,b,c)=>(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x)
 const zero={x:0,y:0}
 const sign=Math.sign(border.reduce((sum,p,i)=>sum+cross(zero,p,border[(i+1)%n]),0))
 function visible(a,b){
  const x=b.x-a.x,y=b.y-a.y,h=x*x+y*y||1
  for(let i=0,j=n-1;i<n;j=i++){
   const p=border[j],q=border[i]
   if(cross(a,b,p)*cross(a,b,q)<0&&cross(p,q,a)*cross(p,q,b)<0)return false
   const dx=q.x-a.x,dy=q.y-a.y,t=Math.min(1,Math.max(0,(dx*x+dy*y)/h))
   if((dx-t*x)**2+(dy-t*y)**2<.337**2)return false
  }
  return true
 }
 for(let i=0;i<n;i++){
  const a=border[(i+n-1)%n],b=border[i],c=border[(i+1)%n]
  if(sign*cross(a,b,c)>=0)continue
  const dx=(b.x-a.x)/distance(a,b)+(c.x-b.x)/distance(b,c)
  const dy=(b.y-a.y)/distance(a,b)+(c.y-b.y)/distance(b,c)
  const scale=sign*4.5/Math.hypot(dx,dy)
  const p={x:b.x-dy*scale,y:b.y+dx*scale}
  if(collision.inside(p.x,p.y)&&visible(p,p))corners.push(p)
 }
 return (from,to)=>{
  if(visible(from,to))return [from,to]
  const nodes=[from,to,...corners],cost=nodes.map(()=>Infinity),prev=[],done=[]
  cost[0]=0
  for(;;){
   let j=-1,best=Infinity
   for(let i=0;i<nodes.length;i++)if(!done[i]&&cost[i]<best){best=cost[i];j=i}
   if(j<0)return null
   if(j===1)break
   done[j]=true
   for(let i=1;i<nodes.length;i++){
    if(done[i])continue
    const d=best+distance(nodes[j],nodes[i])
    if(d<cost[i]&&visible(nodes[j],nodes[i])){cost[i]=d;prev[i]=j}
   }
  }
  const result=[to]
  for(let i=prev[1];i!==0;i=prev[i])result.push(nodes[i])
  return [...result,from].reverse()
 }
}
// Return a short list beginning at the player. Trim travelled sections. Only
// repeat a grid search after a detour or a change between ground and flight.
export function itinerary(finder){
 let line=null,last=null,airborne=false,destination=null,checked=null
 function follow(s,target){
   const flying=s.flight!=='off'||s.agl>2.5
   const reset=destination!==target||airborne!==flying
   if(reset)last=checked=line=null
   airborne=flying;destination=target
   const direct=!flying&&distance(s,target)<1
   if(flying)line=finder.flight(s,target)
   else if(!direct){
    if(line){
     // Keep the original segment start until we can see past a bend. Mark
     // progress before recomputing so crossing a vertex never loses the route.
     while(line.length>2&&distance(s,line[1])<2.1&&finder.clear(s,line[2],.006)){
       line.shift();checked=null
     }
     const a=line[0],b=line[1]||target
     const vx=b.x-a.x,vy=b.y-a.y
     const t=Math.max(0,Math.min(1,((s.x-a.x)*vx+(s.y-a.y)*vy)/(vx*vx+vy*vy||1)))
     const off=Math.hypot(a.x+t*vx-s.x,a.y+t*vy-s.y)>3.6
     if(!checked||distance(s,checked)>.58||off){
       if(off||!finder.clear(s,b,-.002))last=line=null
       checked={x:s.x,y:s.y}
     }
    }
    if(!line&&(!last||distance(s,last)>.45)){
     line=finder.path(s,target)
     last=checked={x:s.x,y:s.y}
    }
   }
   const points=[{x:s.x,y:s.y},...(direct||!line||line.length===1?[target]:line.slice(1))]
   let length=0
   for(let i=1;i<points.length;i++)length+=distance(points[i-1],points[i])
   const next=points.find(v=>distance(s,v)>.6)||target
   return {points,length,next,mode:flying?'Flight':line||direct?'Walk':'Fly to pin'}
 }
 return {follow}
}


// A destination beyond the mini-map is marked at the point where the actual
// route first leaves the circle. A straight line to it may point into a wall.
export function rimPoint(route,radius) {
 const [start,...rest]=route.points
 let u=start
 for(const v of rest){
  if(distance(start,v)>radius){
   const x=u.x-start.x,y=u.y-start.y,dx=v.x-u.x,dy=v.y-u.y
   const a=dx*dx+dy*dy,b=x*dx+y*dy,d=b*b-a*(x*x+y*y-radius*radius)
   const t=(Math.sqrt(Math.max(0,d))-b)/a
   return {x:u.x+t*dx,y:u.y+t*dy}
  }
  u=v
 }
 return u
}
