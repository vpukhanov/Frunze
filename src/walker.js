// Map space uses metres. Geographic conversion belongs to the site description, not the player.
export const landmarks=[
 {name:'Frunze Avenue',label:'Dyadkovskaya stop',x:159.9,y:-18.2,heading:351,pitch:6,icon:'bus'},
 {name:'Residential courtyard',label:'Frunze 49, building 2',x:179,y:159,heading:105,pitch:10,icon:'building'},
 {name:'Leskova Street',label:'North junction',x:-35,y:263,heading:72,pitch:10,icon:'sign'},
 {name:'Sudostroitel garages',label:'Garage lanes',x:-210,y:-74,heading:58,pitch:1,icon:'garage'},
 {name:'Lenta',label:'Shopping centre',x:106,y:-205,heading:237,pitch:4,icon:'cart'},
 {name:'Birch grove',label:'South footpath',x:-89,y:-347,heading:35,pitch:1,icon:'tree'},
 {name:'PizzaFabrika',label:'Frunze 56В',x:120,y:-63,heading:271,pitch:4,icon:'pizza'},
 {name:'Ilyinskaya Street',label:'Eastern courtyards',x:301,y:-65,heading:332,pitch:6,icon:'building'},
 {name:'Dunayka bridge',label:'Woodland crossing',x:379,y:-153.94,heading:111,pitch:-5,icon:'tree'},
 {name:'Yaroslavskaya Street',label:'ShinKo tyre shop',x:462,y:-234.5,heading:321,pitch:6,icon:'garage'}
]
export const clamp=(v,a,b)=>Math.max(a,Math.min(b,v))
export const rad=deg=>deg*Math.PI/180
export const degrees=r=>((r*180/Math.PI)%360+360)%360
const R=.34
export function inside(x,y,loop) {
 let flag=false
 for(let i=0,j=loop.length-1;i<loop.length;j=i++){
  const [ax,ay]=loop[i],[bx,by]=loop[j]
  if((ay>y)!=(by>y)&&x<(bx-ax)*(y-ay)/(by-ay)+ax)flag=!flag
 }
 return flag
}
function segment(x,y,a,b) {
 const vx=b[0]-a[0],vy=b[1]-a[1],dx=x-a[0],dy=y-a[1]
 const f=clamp((dx*vx+dy*vy)/(vx*vx+vy*vy||1),0,1)
 const X=dx-f*vx,Y=dy-f*vy
 return [X,Y,Math.sqrt(X*X+Y*Y)]
}
export function collisions(world,ground=()=>0){
 const blocks=new Map((world.buildings||[]).map(b=>['b'+b.id,b]))
 const cells=new Map(),overhangs=new Map()
 // Extra geometry above open pavement has no footprint in the routing grid.
 // Index it separately so a walker can still pass under a canopy.
 for(const f of blocks.values())if(f.roof?.bounds){
   const {x0,x1,y0,y1}=f.roof.bounds
   for(let i=Math.floor(x0/10);i<=x1/10;i++)for(let j=Math.floor(y0/10);j<=y1/10;j++){
    const k=i*4096+j
    if(!overhangs.has(k))overhangs.set(k,[])
    overhangs.get(k).push(f)
   }
 }
 function clearance(x,y,feet){
  let bottom=-Infinity,top=Infinity,blocked=false
  const group=overhangs.get(Math.floor(x/10)*4096+Math.floor(y/10))
  if(group)for(const f of group){
   const v=f.roof.span(x,y)
   if(!v)continue
   if(feet>=v.high-.29)bottom=Math.max(bottom,v.high)
   else if(v.low>=feet+1.755)top=Math.min(top,v.low)
   else if(feet>ground(x,y)+.38)blocked=true
  }
  return {bottom,top,blocked}
 }
 const store=(poly,open=false,radius=0,boundary=false,limit=2.15,river=false)=>{
  const xs=poly.map(q=>q[0]),ys=poly.map(q=>q[1]),pad=R+radius+.5
  const x0=Math.min(...xs)-pad,x1=Math.max(...xs)+pad,y0=Math.min(...ys)-pad,y1=Math.max(...ys)+pad
  const building=blocks.get(limit)
  const rec={poly,open,radius,boundary,river,x0,x1,y0,y1,building,limit}
  for(let i=Math.floor(x0/10);i<=x1/10;i++)for(let j=Math.floor(y0/10);j<=y1/10;j++){
    const k=i*4096+j
    if(!cells.has(k))cells.set(k,[])
    cells.get(k).push(rec)
  }
 }
 for(let j=0;j<world.area.length;j++)store([world.area[j],world.area[(j+1)%world.area.length]],true,0,true)
 for(const [i,shape] of world.solids.entries())store(shape,false,0,false,world.limits?.[i]??2.3)
 for(const shape of world.channels||[])store(shape,false,0,false,0,true)
 for(const shape of world.walls)store(shape,true,.06)
 for(const [x,y,h] of world.trees)if(h>2.9)store([[x,y]],false,.019*h,false,h)
 const clutter={'Signal':.19,'Crossing':.08,'Stop sign':.11,'Bin':.24,'Flag':.09,'Parking':.08,'Dumpster':.72,'Lot light':.15}
 for(const k in clutter)for(const [x,y] of world.props[k]||[])store([[x,y]],false,clutter[k],false,({'Signal':7.14,'Flag':8.75,'Lot light':10.7,'Bin':.84,'Dumpster':1.58})[k]||3.25)
 const nearby=(x,y)=>cells.get(Math.floor(x/10)*4096+Math.floor(y/10))||[]
 function ceiling(b,x,y){
   if(b.boundary)return Infinity
   const f=b.building
   if(f)return f.roof?f.roof(x,y):(f.cap??(f.base||0)+f.levels*3+1)
   return ground(x,y)+(typeof b.limit==='number'?b.limit:3)
 }
 function overWater(x,y){
   for(const b of nearby(x,y))if(b.river){
     if(inside(x,y,b.poly))return true
     for(let i=0;i<b.poly.length;i++)
       if(segment(x,y,b.poly[i],b.poly[(i+1)%b.poly.length])[2]<R-.003)return true
   }
   return false
 }
 function bearing(x,y){
   let top=-Infinity
   for(const b of nearby(x,y)){
     if(b.boundary||b.river||x<b.x0||x>b.x1||y<b.y0||y>b.y1)continue
     const p=b.poly
     let near=!b.open&&p.length>2&&inside(x,y,p)
     for(let j=0;!near&&j<p.length-(b.open?1:0);j++)
      near=segment(x,y,p[j],p[(j+1)%p.length])[2]<R+b.radius-.003
     if(near)top=Math.max(top,ceiling(b,x,y))
   }
   return top
 }
 function test(x,y,pad=0,feet=-Infinity,flying=false){
   if(!inside(x,y,world.area))return false
   if(feet!==-Infinity&&clearance(x,y,feet).blocked)return false
   for(const b of nearby(x,y)){
     if(x<b.x0||x>b.x1||y<b.y0||y>b.y1)continue
     if(b.river?flying:feet!==-Infinity&&feet>=ceiling(b,x,y)-.025)continue
     const p=b.poly
     if(!b.open&&p.length>2&&inside(x,y,p))return false
     for(let i=0;i<p.length-(b.open?1:0);i++)
       if(segment(x,y,p[i],p[(i+1)%p.length])[2]<R+b.radius+pad)return false
   }
   return true
 }
 function safe(x,y,reach=12){
   if(test(x,y,.2))return {x,y}
   for(let r=.5;r<reach;r+=.5)for(let j=0;j<24;j++){
    const X=x+Math.cos(j*Math.PI/12)*r,Y=y+Math.sin(j*Math.PI/12)*r
    if(test(X,Y,.2))return {x:X,y:Y}
   }
   return null
 }
 function move(x,y,dx,dy,feet=-Infinity,flying=false) {
  let edge=false
  const steps=1+Math.floor(Math.hypot(dx,dy)/.155)
  for(let s=0;s<steps;s++){
   const X=x,Y=y
   x+=dx/steps;y+=dy/steps
   for(let z=0;z<4;z++){
    let hit=false
    for(const b of nearby(x,y)){
      if(x<b.x0||x>b.x1||y<b.y0||y>b.y1)continue
      if(b.river?flying:feet!==-Infinity&&feet>=ceiling(b,x,y)-.025)continue
      const p=b.poly,r=R+b.radius
      for(let i=0;i<p.length-(b.open?1:0);i++){
       const [nx,ny,d]=segment(x,y,p[i],p[(i+1)%p.length])
       if(d<r&&d>.000001){
        hit=true;edge||=b.boundary
        const f=(r-d+.0005)/d
        x+=nx*f;y+=ny*f
       }
      }
    }
    if(!hit)break
   }
   if(!test(x,y,-.002,feet,flying)){x=X;y=Y}
  }
  return {x,y,edge}
 }
 return {test,safe,move,bearing,clearance,overWater,border:world.area,inside:(x,y)=>inside(x,y,world.area)}
}
export function walker(data,options,events){
 const collision=collisions(data.world,data.ground)
 const state={x:0,y:0,yaw:0,pitch:0,z:1.67,speed:0,total:0,flight:'off',agl:0,boost:false,dz:0}
 let vx=0,vy=0,phase=0,dz=0,feet=0,air=false,rise=null
 function mode(value){
  if(value===state.flight)return
  state.flight=value
  events.dispatchEvent(new CustomEvent('flight',{detail:value}))
 }
 function toggleJet(){
  if(state.flight==='off'){
    mode('hover');rise=feet+3.75;air=true;dz=Math.max(0,dz)
  }else if(state.flight==='landing'){
    mode('hover');dz=0;rise=null
  }else{
    rise=null;mode('landing')
  }
 }
 function teleport(point){
  const valid=collision.safe(point.x,point.y)
  if(!valid)return false
  Object.assign(state,valid,{speed:0,yaw:point.heading==null?state.yaw:rad(point.heading),pitch:rad(point.pitch||0),agl:0,dz:0,boost:false})
  feet=data.heights(state.x,state.y)
  const lift=clamp(Number(point.agl)||0,0,195)
  if(lift>0&&collision.test(state.x,state.y,0,feet+lift)){
    feet+=lift;state.agl=lift
  }
  state.z=feet+1.67
  vx=vy=phase=dz=0;air=state.agl>0;rise=null
  mode(air?'hover':'off')
  events.dispatchEvent(new CustomEvent('travel',{detail:point}))
  return true
 }
 function look(x,y){
  state.yaw+=x
  state.pitch=clamp(state.pitch-y,-1.561,1.561)
 }
 function update(dt,keys,joy) {
  if(dt<=0)return
  look((keys.has('ArrowRight')-keys.has('ArrowLeft'))*dt*1.72,(keys.has('PageDown')-keys.has('PageUp'))*dt*1.12)
  const u=keys.has('KeyD')-keys.has('KeyA')+joy.x
  const v=(keys.has('KeyW')||keys.has('ArrowUp'))-(keys.has('KeyS')||keys.has('ArrowDown'))+joy.y
  const len=Math.max(1,Math.hypot(u,v))
  const run=keys.has('ShiftLeft')||keys.has('ShiftRight')||!!joy.run
  const flying=state.flight!=='off'
  const speed=(flying?(run?34:9.5):(run?5.95:2.12))/len
  const s=Math.sin(state.yaw),c=Math.cos(state.yaw)
  const k=1-Math.exp(-dt*(flying?8:15))
  vx+=((s*v+c*u)*speed-vx)*k
  vy+=((c*v-s*u)*speed-vy)*k
  const p=collision.move(state.x,state.y,vx*dt,vy*dt,feet+(!air&&!flying?.249:.039),flying)
  const dist=Math.hypot(state.x-p.x,state.y-p.y)
  if(p.edge)events.dispatchEvent(new Event('edge'))
  state.speed=dist/dt
  state.x=p.x;state.y=p.y;state.total+=dist
  const ground=data.heights(p.x,p.y)
  const span=collision.clearance(p.x,p.y,feet)
  const floor=Math.max(ground,collision.bearing(p.x,p.y),span.bottom)
  const headroom=Math.max(floor,span.top-1.84)
  const before=phase
  if(flying){
    const lift=Number(keys.has('KeyE')||keys.has('Space')||!!joy.rise)-Number(keys.has('KeyQ')||keys.has('KeyC')||!!joy.sink)
    if(lift){rise=null;if(state.flight==='landing'&&lift>0)mode('hover')}
    if(rise!==null&&feet>rise-.06)rise=null
    const target=state.flight==='landing'?-clamp((feet-floor)*1.8+.95,.9,run?27:13)
      :rise!==null?clamp((rise-feet)*3.9,0,8):lift*(run?23:7.6)
    dz+=(target-dz)*(1-Math.exp(-dt*10.4))
    feet+=dz*dt
    if(feet>headroom){feet=headroom;dz=0;rise=null}
    if(feet>ground+195){feet=ground+195;dz=0}
    if(feet<floor+.04&&dz<=0&&rise===null){
      feet=floor;dz=0
      if(collision.overWater(p.x,p.y)){
        mode('hover')
      }else if(state.flight==='landing'||lift<0){
        mode('off');air=false;vx*=.2;vy*=.2
      }
    }
    feet=Math.max(floor,feet)
  }else{
   if(feet-floor>1.2&&!air){
    // Automatically arrest a fall if the player walks off a roof.
    mode('hover');dz=0;air=true;rise=null
   }else if(air||dz>0){
    dz-=9.81*dt;feet+=dz*dt
    if(feet>headroom){feet=headroom;dz=0}
    if(feet<=floor){dz=0;feet=floor;air=false}
   }else if(floor>feet)feet=floor
   else feet+=(floor-feet)*(1-Math.exp(-dt*15.5))
   if(!air){
    phase+=dist/(run?1.47:.89)
    if(Math.floor(before)!==Math.floor(phase))events.dispatchEvent(new CustomEvent('step',{detail:run}))
   }else if(dz<0&&feet-floor>1.8){mode('hover');dz=0;rise=null}
  }
  const bob=!air&&!flying&&options.bob?Math.min(state.speed,4)*.008*Math.sin(phase*Math.PI*2):0
  state.z=1.67+feet+bob
  state.agl=Math.max(0,feet-ground);state.boost=run;state.dz=dz
 }
 function jump(){if(!air&&state.flight==='off'){dz=3.37;air=true}}
 return {state,collision,teleport,update,look,jump,toggleJet}
}
