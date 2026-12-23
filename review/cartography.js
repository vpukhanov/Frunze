import {xy,lonLat,clamp,distance,center,midpoint} from './geo.js'

export function trace(ctx,points,closed=true) {
  ctx.beginPath()
  for(const [x,y] of points) ctx.lineTo(x,y)
  if(closed) ctx.closePath()
}
export function dot(ctx,[x,y],r,fill,stroke,width=1) {
  ctx.beginPath()
  ctx.arc(x,y,r,0,Math.PI*2)
  ctx.fillStyle=fill
  ctx.fill()
  if(stroke) {ctx.strokeStyle=stroke;ctx.lineWidth=width;ctx.stroke()}
}
function road(t,k) {
  const type=t.highway
  if(type==='secondary') return [3.6*(+t.lanes||3),6,'#ffe2a0','#e9c578']
  if(type==='tertiary') return [8,5,'#fff4cc','#e5d4a4']
  if(['residential','unclassified'].includes(type)) return [7,4.8,'#ffffff','#d3d4cf']
  if(['service','track'].includes(type)) return [t.service==='parking_aisle'?3:4,2.4,'#fff','#d9dbd5']
  if(['path','steps','footway'].includes(type)) return [1.6,1.15,k>1?'#fff':'#fffefd','#d7dbd4']
}

function land({t}) {
  if(t.natural==='wood') return '#bbdfb4'
  if(t.natural==='water') return '#9bd4ef'
  if(t.landuse==='residential') return '#e7eedf'
  if(t.landuse==='construction') return '#f0e8dd'
  if(t.landuse==='garages') return '#e9e8e5'
  if(t.landuse==='grass') return '#cee7c1'
  if(t.amenity==='school'||t.amenity==='kindergarten') return '#f8efd5'
  if(t.amenity==='parking') return '#e4e5e4'
  if(t.leisure==='playground') return '#e0e8c9'
  if(t.leisure) return '#c6e6cf'
}
function layer({t}) {
  return t.landuse?0:t.natural?1:t.leisure?3:2
}

function drawVectors(ctx,view,atlas,labels) {
  const {w,h,k,screen,toLocal}=view
  const [left,top]=toLocal([-160,-160]), [right,bottom]=toLocal([w+160,h+160])
  const visible=({box:b})=>b[0]<right && b[2]>left && b[1]<top && b[3]>bottom
  const ways=atlas.ways.filter(visible), buildings=atlas.buildings.filter(visible).reverse()
  const [x,y]=screen([0,0])
  ctx.fillStyle='#f3f2ed'
  ctx.fillRect(0,0,w,h)
  ctx.save()
  ctx.translate(x,y)
  ctx.scale(k,-k)
  ctx.lineJoin='round'
  ctx.lineCap='round'
  const stroke=(color,width)=>{ctx.strokeStyle=color;ctx.lineWidth=width;ctx.stroke()}
  const fill=color=>{ctx.fillStyle=color;ctx.fill('evenodd')}
  for(const way of ways.filter(w=>w.closed && !w.building && land(w)).sort((a,b)=>layer(a)-layer(b))) {
    trace(ctx,way.path)
    fill(land(way))
    if(way.t.leisure || way.t.amenity) stroke('#68775b30',1/k)
    if(way.t.natural==='wood') {
      // A sparse, repeated woodland texture, independent of individual surveyed trees.
      ctx.save()
      ctx.clip()
      const spacing=clamp(32/k,7,120)
      const [a,b,c,d]=way.box
      ctx.beginPath()
      for(let j=Math.floor(Math.max(b,bottom)/spacing);j<Math.min(d,top)/spacing;j++)
        for(let i=Math.floor(Math.max(a,left)/spacing);i<Math.min(c,right)/spacing;i++){
          const u=(i+.5+.28*Math.sin(i*173+j*91))*spacing, v=(j+.5+.26*Math.cos(j*53-i*171))*spacing
          const s=1.8/k
          ctx.moveTo(u-s,v-s);ctx.lineTo(u,v+s);ctx.lineTo(u+s,v-s)
          ctx.moveTo(u+s*1.5,v);ctx.lineTo(u+s*2.2,v+s*1.4);ctx.lineTo(u+s*2.9,v)
        }
      stroke('#91be8c85',1/k)
      ctx.restore()
    }
  }
  const roads=[]
  for(const way of ways) {
    const {t,path}=way
    if(t.waterway){trace(ctx,path,false);stroke('#8dcee9',Math.max(2/k,3))}
    if(t.barrier && k>.85){trace(ctx,path,false);stroke('#a5afa2',Math.max(.72/k,.22))}
    if(t.highway && road(t,k)) roads.push({...way,style:road(t,k)})
  }
  roads.sort((a,b)=>a.style[1]-b.style[1])
  for(const casing of [true,false]) for(const {path,style:[m,min,color,edge]} of roads) {
    trace(ctx,path,false)
    stroke(casing?edge:color,Math.max(m,min/k)+(casing?Math.min(1.6,1.5/k):0))
  }
  if(k>=1.65) {
    ctx.setLineDash([3,4])
    for(const {path,t} of roads) if(t.highway==='secondary'){
      trace(ctx,path,false);stroke('#fffdf7',.35)
    }
    ctx.setLineDash([])
  }
  for(const b of buildings) {
    if(k*k*b.size<3) continue
    const commercial=['retail','commercial','office'].includes(b.t.building)
    const construction=b.t.building==='construction'
    trace(ctx,b.path)
    for(const hole of b.model?.holes||[]) {
      ctx.moveTo(...hole[0])
      for(const [u,v] of hole) ctx.lineTo(u,v)
      ctx.closePath()
    }
    if(b.size>110) {
      ctx.shadowOffsetX=.75
      ctx.shadowOffsetY=Math.min(4,2*k)
      ctx.shadowColor='#706d6340'
    }
    fill(construction?'#e6dbcc':commercial?'#e5d1b7':b.size<110?'#d7d5cf':'#d3cfc8')
    ctx.shadowColor='transparent'
    if(construction) ctx.setLineDash([3/k,2/k])
    stroke(commercial?'#c2ab8d':b.size<110?'#bfbbb3':'#b4b1ab',Math.min(1.6,Math.max(.9/k,.16)))
    if(construction) ctx.setLineDash([])
  }
  if(k>1.3) for(const {pos,t} of atlas.points) {
    if(t.natural==='tree') dot(ctx,pos,1.8,'#acd499','#83b77b',.55/k)
    if(t.highway==='crossing') dot(ctx,pos,1.1,'#fff','#b9afa0',.6/k)
  }
  ctx.restore()
  if(labels) drawLabels(ctx,view,roads,ways,buildings,atlas.points)
}

function drawLabels(ctx,{w,h,k,screen},roads,ways,buildings,points) {
  ctx.save()
  ctx.textAlign='center'
  ctx.textBaseline='middle'
  ctx.lineJoin='round'
  const placed=[]
  function label(text,[x,y],size,color,angle=0,weight=500,halo='rgba(255,255,255,.95)',padding=4,icon='') {
    if(x<0 || y<0 || x>w || y>h) return false
    ctx.font=weight+' '+size+'px -apple-system, BlinkMacSystemFont, Arial, sans-serif'
    const width=ctx.measureText(text).width+(icon?19:0)
    const a=(Math.abs(width*Math.cos(angle))+Math.abs(size*Math.sin(angle)))/2+padding
    const b=(Math.abs(width*Math.sin(angle))+Math.abs(size*Math.cos(angle)))/2+padding
    if(placed.some(([u,v,r,s])=>Math.abs(u-x)<r+a && Math.abs(v-y)<s+b)) return false
    placed.push([x,y,a,b])
    ctx.save()
    ctx.translate(x,y)
    ctx.rotate(angle)
    if(icon){
      const ix=-(width-15)/2
      dot(ctx,[ix,0],8.2,color,'white',1.4)
      ctx.save()
      ctx.fillStyle='white'
      ctx.font='bold 11px Arial'
      ctx.fillText(icon,ix,.5)
      ctx.restore()
      ctx.translate(10,0)
    }
    if(halo){ctx.strokeStyle=halo;ctx.lineWidth=3;ctx.strokeText(text,0,0)}
    ctx.fillStyle=color
    ctx.fillText(text,0,0)
    ctx.restore()
    return true
  }
  // First label the longest visible portions of each street.
  const sections=[]
  for(const road of roads) if(road.t.name) {
    const path=road.path.map(screen)
    for(let i=0;i<path.length-1;i++){
      const a=path[i]
      for(let j=i+1;j<path.length;j++) {
        const b=path[j], length=distance(a,b)
        if(length===0) continue
        if(path.slice(i+1,j).some(p=>Math.abs((p[1]-a[1])*(b[0]-a[0])-(p[0]-a[0])*(b[1]-a[1]))/length>6)) break
        if(length<road.t.name.length*4.8) continue
        let angle=Math.atan2(b[1]-a[1],b[0]-a[0])
        if(Math.abs(angle)>Math.PI/2) angle+=Math.PI
        let pos=midpoint(a,b)
        if(length>Math.min(w,h)*.48) {
          const t=clamp(((w/2-a[0])*(b[0]-a[0])+(h/2-a[1])*(b[1]-a[1]))/(length*length),.08,.92)
          pos=[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t]
        }
        sections.push({name:road.t.name,pos,angle,length,main:road.t.highway==='secondary'})
      }
    }
  }
  const names=[]
  for(const s of sections.sort((a,b)=>Number(b.main)-Number(a.main)||b.length-a.length)){
    if(names.some(n=>s.name===n.name && distance(n.pos,s.pos)<540)) continue
    if(label(s.name,s.pos,s.main?13:11.5,s.main?'#805b2b':'#59616a',s.angle,550)) names.push(s)
  }
  if(k>.28) for(const {t,path,closed} of ways) if(closed && t.name && ['school','kindergarten','garages'].includes(t.amenity||t.landuse))
    label(t.name,screen(center(path)),12,t.amenity?'#87673e':'#646771',0,600,'#ffffffdc',5,t.amenity?'•':'')
  const shops=buildings.filter(b=>b.name && b.size>175 && b.name.length<26 && b.model?.kind!=='school')
  for(const {pos,name} of shops) if(k>.35) label(name,screen(pos),k<.48?10.5:12,'#8e608c',0,600,'#ffffffee',4,'•')
  if(k>.32) for(const b of buildings) {
    if(!b.number || k*k*b.size<70) continue
    label(b.number,screen(b.pos),clamp(9.4+1.5*k,10,12.5),'#646567',0,500,'#ffffff92',2)
  }
  if(k>.48) for(const {pos,t} of points) {
    if(t.highway==='bus_stop') {
      const [x,y]=screen(pos)
      dot(ctx,[x,y],6.5,'#5289c4','white',1.45)
      ctx.fillStyle='white';ctx.fillRect(x-3,y-3.4,6,6.8)
      ctx.fillStyle='#5289c4';ctx.fillRect(x-2,y-2.4,4,3.3)
    } else if(t.name && k>1.5 && t.name.length<38) {
      const health=['pharmacy','doctors'].includes(t.amenity)
      label(t.name,screen(pos),11.5,health?'#c65867':'#826097',0,600,'#fff',4,health?'+':'•')
    }
  }
  if(k>1) for(const way of ways) if(way.t.amenity==='parking' && way.closed)
    label('',screen(center(way.path)),11,'#648cbd',0,600,'white',4,'P')
  ctx.restore()
}

export function drawBase(ctx,view,atlas,layers) {
  drawVectors(ctx,view,atlas,layers.labels)
  const {w,h,screen,k}=view
  const [a,b,c,d]=atlas.extent
  const [x,y]=screen([a,d]),[X,Y]=screen([c,b])
  if(x<=0 && y<=0 && X>=w && Y>=h) return
  // Ways which intersect the OSM extract may continue beyond it. Fade into a
  // survey grid so the edge of complete coverage is visible at every zoom.
  ctx.save()
  ctx.beginPath();ctx.rect(0,0,w,h);ctx.rect(x,y,X-x,Y-y);ctx.clip('evenodd')
  ctx.fillStyle='rgba(236,238,236,.38)'
  ctx.fillRect(0,0,w,h)
  const s=clamp(100*k,42,150)
  ctx.beginPath()
  for(let i=x%s;i<w;i+=s){ctx.moveTo(i,0);ctx.lineTo(i,h)}
  for(let i=y%s;i<h;i+=s){ctx.moveTo(0,i);ctx.lineTo(w,i)}
  ctx.strokeStyle='#65727113';ctx.lineWidth=1;ctx.stroke()
  ctx.restore()
}

// Only fetch visible tiles after a deliberate switch to the online basemap.
// Reuse the browser HTTP cache, and keep the local vectors behind pending tiles.
export class Tiles {
  images=new Map()
  clear() {
    clearTimeout(this.timer)
    this.images.clear()
  }
  draw(ctx,view,refresh,fail) {
    const {w,h,k,screen,toLocal}=view
    const [west,north]=lonLat(toLocal([0,0])), [east,south]=lonLat(toLocal([w,h]))
    const z=clamp(Math.round(Math.log2(59826.91*360*k/256)),12,19)
    const n=2**z
    const tx=x=>Math.floor((x/360+.5)*n)
    const ty=y=>Math.floor((1-Math.asinh(Math.tan(y*Math.PI/180))/Math.PI)*n/2)
    const px=(x,y)=>screen(xy([x/n*360-180,Math.atan(Math.sinh(Math.PI*(1-2*y/n)))*180/Math.PI])).map(Math.round)
    const visible=new Set(),missing=[]
    for(let i=tx(west);i<=tx(east);i++) for(let j=ty(north);j<=ty(south);j++) {
      const id=z+'/'+i+'/'+j
      visible.add(id)
      const image=this.images.get(id)
      if(!image) missing.push(id)
      else if(image.naturalWidth) {
        const [x,y]=px(i,j), [X,Y]=px(i+1,j+1)
        ctx.drawImage(image,x,y,X-x,Y-y)
      }
    }
    for(const key of this.images.keys()) if(!visible.has(key)) this.images.delete(key)
    clearTimeout(this.timer)
    this.timer=setTimeout(()=>{
      for(const id of missing) {
        const im=new Image()
        im.referrerPolicy='strict-origin-when-cross-origin'
        im.onload=()=>{if(this.images.get(id)===im) refresh()}
        im.onerror=()=>{if(this.images.get(id)===im) fail()}
        this.images.set(id,im)
        im.src='https://tile.openstreetmap.org/'+id+'.png'
      }
    },180)
  }
}

