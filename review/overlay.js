import {boundary,coords,midpoint,distance,inside,clamp,center} from './geo.js'
import {trace,dot} from './cartography.js'

const colors={pin:'#e54e31',area:'#e17610',extension:'#008873',resolved:'#73778a'}
const line='#5848ed'
const extensionKey=document.getElementById('proposalKey')
export const drawing=state=>state.mode==='area'||state.mode==='extension'
export const current=state=>state.draft?.points || state.drawing
export function visible(feature,layers,state) {
  if(state.compare)return false
  const p=feature.properties
  if(state.draft?.id===feature.id) return false
  if(p.status==='resolved' && !layers.resolved) return false
  return p.kind==='extension'?layers.extensions:layers.reviews
}
function stroke(ctx,path,color,width,fill,dash=[],closed=true) {
  trace(ctx,path,closed)
  if(fill){ctx.fillStyle=fill;ctx.fill()}
  ctx.strokeStyle=color
  ctx.lineWidth=width
  ctx.setLineDash(dash)
  ctx.stroke()
  ctx.setLineDash([])
}
function mark(ctx,[x,y],color,selected,props={}) {
  ctx.save()
  ctx.translate(x,y)
  if(selected)dot(ctx,[0,0],12,color+'24',color,1.4)
  ctx.beginPath()
  ctx.moveTo(0,0)
  ctx.bezierCurveTo(3,-5,13,-12,13,-21)
  ctx.bezierCurveTo(13,-39,-13,-39,-13,-21)
  ctx.bezierCurveTo(-13,-12,-3,-5,0,0)
  ctx.closePath()
  ctx.shadowColor='#22213840';ctx.shadowBlur=5;ctx.shadowOffsetY=2
  ctx.fillStyle=color;ctx.fill()
  ctx.shadowColor='transparent'
  ctx.lineWidth=2;ctx.strokeStyle='white';ctx.stroke()
  if(props.status==='resolved') stroke(ctx,[[-5,-21],[-1.5,-17],[5,-25]],'#fff',2.5,null,[],false)
  else if(props.priority==='high') {
    stroke(ctx,[[0,-27],[0,-20]],'#fff',3,null,[],false)
    dot(ctx,[0,-15],1.65,'#fff')
  } else dot(ctx,[0,-21],5,'#fff')
  if(props.status==='in_progress') dot(ctx,[10,-31],4,'#ffd25a','white',1.6)
  ctx.restore()
}
function region(ctx,path,kind,color,edit=false,preview=false) {
  if(path.length<2) return
  const dash=kind==='extension'?[9,5]:[]
  if(!preview) stroke(ctx,path,'#ffffffd6',edit?5.5:4,null,dash)
  stroke(ctx,path,color,edit?3:2.4,color+'28',dash,!preview)
  if(preview && path.length>=3)
    stroke(ctx,[path.at(-1),path[0]],color,1.7,null,[4,5],false)
  if(kind==='extension') {
    ctx.save()
    trace(ctx,path);ctx.clip()
    ctx.beginPath()
    const w=ctx.canvas.width,h=ctx.canvas.height
    for(let i=0;i<w+h;i+=10){ctx.moveTo(i,0);ctx.lineTo(i-h,h)}
    ctx.strokeStyle=color+'4a';ctx.lineWidth=1.1;ctx.stroke()
    ctx.restore()
  }
}
function handles(ctx,path,color,active,open=false) {
  if(!open) for(let i=0;i<path.length;i++){
    const a=path[i],b=path[(i+1)%path.length]
    if(distance(a,b)<44) continue
    const [x,y]=midpoint(a,b)
    dot(ctx,[x,y],6.5,'#fff',color,1.35)
    stroke(ctx,[[x-3,y],[x+3,y]],color,1.5,null,[],false)
    stroke(ctx,[[x,y-3],[x,y+3]],color,1.5,null,[],false)
  }
  path.forEach((p,i)=>{
    const on=active===i
    if(on)dot(ctx,p,11,color+'33')
    if(open && !i && path.length>=3)dot(ctx,p,12,color+'21',color,1)
    dot(ctx,p,on?6.5:5.5,on?color:'white',on?'white':color,2.4)
  })
}

export function paint(ctx,view,state,features) {
  const {atlas,project,screen,k,layers,w,h}=view
  ctx.save()
  ctx.lineJoin=ctx.lineCap='round'
  if(layers.models) {
    for(const [ring] of atlas.world.garagePlots) stroke(ctx,ring.map(screen),'#007fa9ab',.8,'#09aada20')
    for(const b of atlas.world.buildings) {
      stroke(ctx,b.outline.map(screen),'#007fa9',1.6,'#09aada20')
      for(const hole of b.holes) stroke(ctx,hole.map(screen),'#007fa9',1.2)
    }
  }
  if(layers.props && k>=1.6) for(const p of atlas.props){
    const pos=screen(p.pos)
    if(pos[0]<-6 || pos[0]>w+6 || pos[1]<-6 || pos[1]>h+6) continue
    dot(ctx,pos,clamp(k*.65,2.4,5),'#177499','#fff',1)
  }
  if(layers.boundary) {
    const path=boundary.map(project)
    if(state.compare){
      const old=state.growth.original.map(project)
      // Both paths share a projection. Clip the difference to the current
      // outline so even sub-pixel rounding at a shared edge stays inside.
      ctx.save()
      trace(ctx,path)
      ctx.clip()
      ctx.moveTo(...old[0])
      for(const p of old.slice(1))ctx.lineTo(...p)
      ctx.closePath()
      ctx.fillStyle='#00927a65'
      ctx.fill('evenodd')
      for(const link of state.growth.links){
        const north=link.name==='leskova'
        stroke(ctx,link.points.map(project),north?'#205698':'#a0580c',1.6,north?'#89bfffe0':'#febe5fe0')
      }
      ctx.restore()
      stroke(ctx,old,'#fffffff0',4.5)
      stroke(ctx,old,'#414860',2.4,null,[7,6])
    }
    stroke(ctx,path,'#ffffffdc',5.5)
    stroke(ctx,path,line,3,'#5e52f313')
    for(const p of path) dot(ctx,p,4.5,'#fff',line,2.4)
  }
  for(const item of [state.hover?.b,state.inspection?.b]) if(item)
    stroke(ctx,item.path.map(screen),'#4435ce',2,'#483ad837')
  if(state.inspection) {
    const pos=project(state.inspection.point)
    dot(ctx,pos,13,'#5342e929')
    dot(ctx,pos,6,line,'white',2.5)
  }
  const list=features.filter(f=>visible(f,layers,state))
  extensionKey.hidden=!list.some(f=>f.properties.kind==='extension') && state.draft?.kind!=='extension'
  for(const f of list) if(f.properties.kind!=='pin'){
    const p=f.properties
    const color=colors[p.status==='resolved'?'resolved':p.kind]
    region(ctx,coords(f).map(project),p.kind,color,state.hover?.feature===f)
    if(p.priority==='high' || p.status!=='open') {
      const [x,y]=project(center(coords(f)))
      dot(ctx,[x,y],10,color,'white',1.7)
      ctx.fillStyle='white';ctx.font='bold 13px Arial';ctx.textAlign='center'
      ctx.fillText(p.status==='resolved'?'✓':p.priority==='high'?'!':'…',x,y+4)
    }
  }
  for(const f of list) if(f.properties.kind==='pin'){
    const p=f.properties
    mark(ctx,project(f.geometry.coordinates),colors[p.status==='resolved'?'resolved':'pin'],state.hover?.feature===f,p)
  }
  const d=state.draft
  if(d){
    const path=d.points.map(project)
    if(d.kind==='pin') mark(ctx,path[0],colors.pin,true,d.props)
    else {region(ctx,path,d.kind,colors[d.kind],true);handles(ctx,path,colors[d.kind],d.active)}
  } else if(drawing(state)) {
    const path=state.drawing.map(project),pointer=state.hover?.cursor
    const points=pointer?[...path,pointer]:path
    region(ctx,points,state.mode,colors[state.mode],true,true)
    if(pointer)dot(ctx,pointer,state.hover.snap?7:4,colors[state.mode],'white',2)
    handles(ctx,path,colors[state.mode],-1,true)
  } else if(state.mode==='pin' && state.hover?.cursor){
    ctx.globalAlpha=.76
    mark(ctx,state.hover.cursor,colors.pin)
  }
  if(view.keyboard) {
    const [x,y]=view.middle
    dot(ctx,[x,y],7,'#fff8',line,2)
    dot(ctx,[x,y],2,line)
  }
  ctx.restore()
}


const pinHit=(p,q,touch)=>distance(p,[q[0],q[1]-20])<=(touch?22:15)||distance(p,q)<=(touch?14:7)
export function handleAt(p,view,state,touch) {
  const path=current(state).map(view.project)
  if(!path.length) return
  if(state.draft?.kind==='pin')
    return pinHit(p,path[0],touch)?{index:0,origin:path[0]}:null
  const r=touch?17:10
  let best=null
  for(let i=0;i<path.length;i++) {
    const d=distance(path[i],p)
    if(d<=r && (!best || d<best.d)) best={index:i,origin:path[i],d}
  }
  if(!best && state.draft) for(let i=0;i<path.length;i++) {
    const a=path[i],b=path[(i+1)%path.length]
    const mid=midpoint(a,b)
    if(distance(a,b)>=44 && distance(p,mid)<=r) return {index:i+1,origin:mid,insert:true}
  }
  return best
}
export function featureAt(p,view,state,features,touch) {
  let region
  for(let i=features.length-1;i>=0;i--){
    const f=features[i]
    if(!visible(f,view.layers,state)) continue
    if(f.properties.kind==='pin'){
      if(pinHit(p,view.project(f.geometry.coordinates),touch)) return f
    } else if(!region && inside(view.point(p),coords(f))) region=f
  }
  return region
}
export function snap(p,view,state,disable=false) {
  if(!disable && view.layers.boundary && (state.draft?.kind||state.mode)==='extension') {
    const path=boundary.map(view.project)
    for(let i=0;i<path.length;i++) if(distance(path[i],p)<=12) return {point:boundary[i],snap:true}
    for(let i=0;i<path.length;i++) {
      const [x,y]=path[i],[X,Y]=path[(i+1)%path.length]
      const u=clamp(((p[0]-x)*(X-x)+(p[1]-y)*(Y-y))/((X-x)**2+(Y-y)**2),0,1)
      const target=[x+u*(X-x),y+u*(Y-y)]
      if(distance(target,p)<=7) return {point:view.point(target),snap:true}
    }
  }
  return {point:view.point(p)}
}
