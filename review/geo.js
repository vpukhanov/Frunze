// All feedback and public map coordinates use [longitude, latitude].
// Local XY coordinates use the project's tangent plane in metres (tools/geo.py).
const origin = [39.913, 57.578], scale = [59826.91, 111370.19]
// The review and both clients share the compiled survey. Keep a fallback
// for users who open the map with only the offline OSM extract available.
export const boundary = [
  [39.90546,57.57835], [39.91082,57.57398], [39.91717987,57.57629327],
  [39.91896387,57.57475586], [39.91937539,57.57490393],
  [39.92171899,57.57634588], [39.9216252,57.57641328],
  [39.92069,57.57757], [39.91697,57.58211],
  [39.91311808,57.58085169], [39.9122496,57.58161888],
  [39.91073576,57.58112435], [39.91160424,57.58035716]
]
export function useSurvey(world) {
  if(!world?.bounds) return
  const next=world.bounds.map(([lat,lon])=>[lon,lat])
  const error=geometryError('area',next)
  if(error) throw new Error('Неверная граница игровой зоны. '+error)
  boundary.splice(0,boundary.length,...next)
}
export const xy = ([x,y]) => [(x-origin[0])*scale[0], (y-origin[1])*scale[1]]
export const lonLat = ([x,y]) => [x/scale[0]+origin[0], y/scale[1]+origin[1]]
export const round = p => p.map(n=>+n.toFixed(8))
export const valid = p => Array.isArray(p) && p.length===2 && p.every(Number.isFinite) && Math.abs(p[0])<=180 && Math.abs(p[1])<=90
export const equal = (a,b) => a[0]===b[0] && a[1]===b[1]
export const distance = (a,b) => Math.hypot(a[0]-b[0],a[1]-b[1])
export const midpoint = (a,b) => [(a[0]+b[0])/2,(a[1]+b[1])/2]
export const format = p => p[1].toFixed(7)+', '+p[0].toFixed(7)
export const coords = feature => feature.geometry.type==='Point' ? [feature.geometry.coordinates] : feature.geometry.coordinates[0].slice(0,-1)
export const clamp = (n,a,b) => Math.min(b,Math.max(a,n))
export const areaText = area => area>=1e5 ? (area/1e6).toFixed(3).replace('.',',')+' км²' : area.toLocaleString('ru-RU',{maximumFractionDigits:area<10?2:0})+' м²'
// The two snapshots come from the same build. A note can be moved or
// resolved later without changing the playable area shown here.
export function mapGrowth(world) {
  if(!world?.survey || !world?.bounds) return null
  const ring=rows=>rows.map(([lat,lon])=>[lon,lat])
  const original=ring(world.survey),current=ring(world.bounds)
  if(geometryError('area',original) || geometryError('area',current))return null
  const start=Math.abs(signedArea(original.map(xy)))
  const total=Math.abs(signedArea(current.map(xy)))
  const added=total-start
  // The compiled survey is a union. Refuse to shade a removed region as new.
  if(added<.01 || addedArea(original,current)>.1)return null
  const links=Object.entries(world.connections??{}).flatMap(([name,points])=>{
    if(!Array.isArray(points) || !points.every(valid) || geometryError('area',points))return []
    if(addedArea(points,current)>.1 || addedArea(points,original)<.01)return []
    return [{name,points,area:addedArea(points,original)}]
  })
  const sum=rows=>rows.reduce((a,b)=>a+b.area,0)
  const landing=sum(links.filter(link=>link.name==='leskova'))
  const roads=sum(links)-landing
  const marked=added-roads-landing
  return {original,current,start,total,added,links,roads,landing,marked,percent:added/start*100}
}
// A fragment is local to the browser. Keep comments and review IDs out of
// both the URL and the game. Polygon radius selects the aerial camera height.
export function gameFragment(points) {
  if(!points.length || !points.every(valid))return null
  const c=center(points)
  if(!inside(c,boundary) || (points.length>1 && addedArea(points)>.01))return null
  return cameraFragment(c,points)
}
function cameraFragment(c,points) {
  const p=xy(c)
  const radius=points.reduce((r,q)=>Math.max(r,distance(p,xy(q))),0)
  return '#review='+c[1].toFixed(8)+','+c[0].toFixed(8)+','+Math.min(2000,radius).toFixed(1)
}

// For area comments only. A proposed extension must stay distinct from a
// playable location until the whole extension is included in the survey.
export function partialFlyover(points) {
  if(points.length<3 || !points.every(valid))return null
  const area=Math.abs(signedArea(points.map(xy))), outside=addedArea(points)
  if(outside<=.01 || area-outside<=.01)return null
  const c=center(points)
  const visit=target=>({fragment:cameraFragment(target,points),outside,area})
  if(inside(c,points) && inside(c,boundary))return visit(c)

  // The label may be on the unbuilt side of a long or concave polygon.
  // Intersect horizontal spans to find a point well inside both shapes.
  // Use a fixed number of slices even for very large imported outlines.
  function spans(ring,y) {
    const xs=[]
    for(let i=0,j=ring.length-1;i<ring.length;j=i++){
      const [a,b]=ring[j],[u,v]=ring[i]
      if((b>y)!==(v>y))xs.push(a+(u-a)*(y-b)/(v-b))
    }
    return xs.sort((a,b)=>a-b)
  }
  const [,s,,n]=bounds(points),[,south,,north]=bounds(boundary)
  const low=Math.max(s,south), high=Math.min(n,north)
  let target,width=0
  for(let row=0;row<33;row++) {
    const y=low+(row+.5)*(high-low)/33
    const a=spans(points,y), b=spans(boundary,y)
    for(let i=0;i+1<a.length;i+=2)for(let j=0;j+1<b.length;j+=2) {
      const left=Math.max(a[i],b[j]), right=Math.min(a[i+1],b[j+1])
      if(right-left<=width)continue
      const candidate=round([(left+right)/2,y])
      if(inside(candidate,boundary) && inside(candidate,points)){
        width=right-left
        target=candidate
      }
    }
  }
  return target?visit(target):null
}
export function bounds(points) {
  let x=Infinity,y=x,X=-x,Y=-x
  for (const [a,b] of points) {
    x=Math.min(x,a); y=Math.min(y,b); X=Math.max(X,a); Y=Math.max(Y,b)
  }
  return [x,y,X,Y]
}
export function fitMap(points,w,h,cap=6) {
  const [a,b,c,d]=bounds(points.map(xy))
  const full=points===boundary
  const padX=w<600?48:full?125:150
  const padY=h<430?112:full?132:190
  return {mid:[(a+c)/2,(b+d)/2],anchor:[w/2,h/2+Math.min(22,h*.04)],
    k:clamp(Math.min(Math.max(80,w-padX)/(c-a),Math.max(70,h-padY)/(d-b),cap),.135,32)}
}
export function inside([x,y],points) {
  let hit=false, j=points.length-1
  for (let i=0;i<points.length;j=i++) {
    const [a,b]=points[i], [c,d]=points[j]
    if ((b>y)!==(d>y) && x<a+(c-a)*(y-b)/(d-b)) hit=!hit
  }
  return hit
}
export function signedArea(points) {
  let sum=0
  for(let i=0,j=points.length-1;i<points.length;j=i++)
    sum+=points[j][0]*points[i][1]-points[i][0]*points[j][1]
  return sum/2
}
// Find a label point inside a concave footprint, even for L- and U-shaped blocks.
export function center(points,holes=[]) {
  if (points.length===1) return points[0]
  const [x,y,X,Y]=bounds(points)
  const mid=[(x+X)/2,(y+Y)/2]
  if (inside(mid,points) && !holes.some(h=>inside(mid,h))) return mid
  let best=0, target=mid
  for(const r of [.5,.35,.65,.2,.8,.1,.9]) {
    const h=y+r*(Y-y), xs=[]
    for(const ring of [points,...holes]) for(let i=0,j=ring.length-1;i<ring.length;j=i++) {
      const [a,b]=ring[i], [c,d]=ring[j]
      if((b>h)!==(d>h)) xs.push(a+(c-a)*(h-b)/(d-b))
    }
    xs.sort((a,b)=>a-b)
    for(let i=1;i<xs.length;i+=2) {
      const score=(xs[i]-xs[i-1])*(1-Math.abs(.5-r))
      if(score>best){best=score;target=[(xs[i]+xs[i-1])/2,h]}
    }
  }
  return target
}
function orient(a,b,c) {
  const v=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
  return Math.abs(v)<1e-9?0:Math.sign(v)
}
export function geometryError(kind,points) {
  if(!points.every(valid)) return 'Проверьте широту и долготу.'
  if(kind==='pin') return points.length===1?'':'Укажите одну точку для метки.'
  if(points.length<3) return 'Добавьте хотя бы три вершины.'
  if(points.length>10000) return 'Не более 10 000 вершин на контур.'
  const p=points.map(xy), segments=[]
  for(let i=0;i<p.length;i++) {
    const a=p[i], b=p[(i+1)%p.length], c=p[(i+2)%p.length]
    if(equal(a,b)) return 'Раздвиньте совпадающие вершины.'
    if(!orient(a,b,c) && (a[0]-b[0])*(c[0]-b[0])+(a[1]-b[1])*(c[1]-b[1])>0)
      return 'Рёбра контура накладываются друг на друга.'
    segments.push({i,a,b,box:bounds([a,b])})
  }
  segments.sort((a,b)=>a.box[0]-b.box[0])
  for(let i=0;i<segments.length;i++) {
    const {a,b,box,i:index}=segments[i]
    for(let k=i+1;k<segments.length && segments[k].box[0]<=box[2];k++) {
      const {a:c,b:d,box:other,i:j}=segments[k]
      if(box[3]<other[1] || box[1]>other[3] || [1,p.length-1].includes(Math.abs(index-j))) continue
      if(orient(a,b,c)*orient(a,b,d)<=0 && orient(c,d,a)*orient(c,d,b)<=0)
        return 'Рёбра пересекаются. Передвиньте или удалите вершину.'
    }
  }
  return Math.abs(signedArea(p))<.0001?'Слишком маленькая область.':''
}
export function geometry(kind,points) {
  if(kind==='pin') return {type:'Point',coordinates:points[0]}
  const ring=signedArea(points.map(xy))<0 ? points.slice().reverse() : points.slice()
  ring.push(ring[0])
  return {type:'Polygon',coordinates:[ring]}
}
export function altitude({n,step,offset,mm,datum},[x,y]) {
  if(Math.min(x,y)<-offset || Math.max(x,y)>(n-1)*step-offset) return null
  const a=(x+offset)/step, b=(y+offset)/step
  const i=Math.min(n-2,Math.floor(a)), j=Math.min(n-2,Math.floor(b))
  const u=a-i, v=b-j, k=i+j*n
  return datum+.001*((1-Math.max(u,v))*mm[k]+Math.abs(u-v)*mm[k+(u>v?1:n)]+Math.min(u,v)*mm[k+n+1])
}

// Clip against one convex triangle at a time. Signed areas cancel any
// opposite walks along a cutting edge when the subject has several lobes.
function clippedArea(original,walls) {
  let polygon=original
  for(const [i,a] of walls.entries()){
    const b=walls[(i+1)%walls.length]
    const side=p=>(b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])
    const output=[]
    for(const [j,p] of polygon.entries()) {
      const q=polygon[(j+1)%polygon.length],u=side(p),v=side(q)
      if(u>=0) output.push(p)
      if((u>=0)!==(v>=0)) output.push(p.map((x,h)=>x+(q[h]-x)*u/(u-v)))
    }
    polygon=output
  }
  return Math.abs(signedArea(polygon))
}
export function addedArea(points,outline=boundary) {
  if(points.length<3) return 0
  const walls=outline.map(xy), original=points.map(xy)
  // A signed fan handles concave outlines and either winding, including
  // negative wedges outside a re-entrant corner of the playable region.
  let overlap=0
  for(let i=1;i+1<walls.length;i++) {
    const tri=[walls[0],walls[i],walls[i+1]], sign=Math.sign(signedArea(tri))
    if(sign) overlap+=sign*clippedArea(original,sign>0?tri:tri.reverse())
  }
  const area=Math.abs(signedArea(original))
  const result=clamp(area-Math.abs(overlap),0,area)
  return result<1e-7?0:result
}
