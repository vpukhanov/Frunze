// Offline integration tests using the shipped geometry, mask and routing graph.
// Run from the source root with npm test. No network or browser is required.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import sharp from 'sharp'
import {physics,meshes} from '../src/assets.js'
import {walker,landmarks,inside} from '../src/walker.js'
import {pathfinder,itinerary,distance,rimPoint} from '../src/navigation.js'
import {contours} from '../src/relief.js'
import {placeIndex} from '../src/places.js'

const file=f=>readFileSync('assets/'+f)
const binary=name=>{
 const data=gunzipSync(file(name+'.bin.gz'))
 return data.buffer.slice(data.byteOffset,data.byteOffset+data.length)
}
const world=JSON.parse(gunzipSync(file('world.json.gz')))
const city=meshes(binary('city')),kit=meshes(binary('kit')),land=meshes(binary('land'))
const {data:mask,info}=await sharp(file('field.png')).ensureAlpha().raw().toBuffer({resolveWithObject:true})
assert.equal(info.width,info.height);assert.equal(info.channels,4)
const data=physics(world,city,mask,info.width)
const {ground,heights}=data
const {datum}=world.relief
const close=(a,b,error=.00001)=>assert.ok(Math.abs(a-b)<=error,`${a} not within ${error} of ${b}`)
const original=[[57.57835,39.90546],[57.57398,39.91082],[57.57757,39.92069],[57.58211,39.91697]]
assert.deepEqual(original,world.survey)
const annex=world.extensions['dunayka']
assert.deepEqual(annex,[[39.91741488,57.57637875],[39.91912498,57.57491068],[39.9216252,57.57641328],[39.92069,57.57757]])
const road=world.connections.yaroslavskaya
assert.deepEqual(road.slice(4),annex.slice(0,3).reverse())
assert.deepEqual(road.slice(0,4),[[39.91717987,57.57629327],[39.91896387,57.57475586],[39.91937539,57.57490393],[39.92171899,57.57634588]])
const platform=world.connections.leskova
assert.deepEqual(platform,[[39.91160424,57.58035716],[39.91311808,57.58085169],[39.9122496,57.58161888],[39.91073576,57.58112435]])
const wanted=[...original.slice(0,2),...road.slice(0,5).map(([x,y])=>[y,x]),...original.slice(2),
 ...[1,2,3,0].map(i=>platform[i].slice().reverse())]
assert.deepEqual(wanted,world.bounds)
assert.equal(world.limits.length,world.solids.length)
const elevations=[100.544,95.675,94.629,90.638,91.855,94.453,93.734,89.536,98.162,99.804,100.474,100.143,99.351]
let area=0
for(const [i,[x,y]] of world.area.entries()){
 const [X,Y]=world.area[(i+1)%world.area.length];area+=.5*(x*Y-y*X)
 close(world.origin[0]+y/world.scale[1],wanted[i][0],1e-8)
 close(world.origin[1]+x/world.scale[0],wanted[i][1],1e-8)
 close(datum+ground(x,y),elevations[i],.007)
}
close(area,482005.04,.01)
assert.equal(world.props.Signal.length,6)
const [stopX,stopY]=world.props['Leskova stop'][1]
close(stopX,-69.263,.005)
close(stopY,346.941,.005)
assert.ok(world.stage.length===world.river.length && world.stage.length>300)
for(const [i,z] of world.stage.entries()){
 const [a,,,b]=world.river[i]
 assert.ok(z<Math.min(ground(...a),ground(...b))-.48)
 if(i)assert.ok(z<=world.stage[i-1])
}
const [first,last]=world.bridge
const bridgeLength=Math.hypot(last[0]-first[0],last[1]-first[1])
close(bridgeLength,9.923,.005)
assert.ok(Math.abs(ground(...first)-ground(...last))<.19)
assert.equal(Object.keys(city).length,world.buildings.length)
assert.ok(world.buildings.length>=140)
for(const key of Object.keys(world.props))assert.ok(kit[key],'Missing prop '+key)
for(const k of new Set(world.trees.map(t=>t[3])))assert.ok(kit['Tree'+k]&&kit['Grove'+k],'Missing tree LOD '+k)
for(const [name,bag] of Object.entries({city,kit,land})){
 let triangles=0
 for(const [id,g] of Object.entries(bag)){
   const n=g.attributes.position.count
   for(const attr of Object.values(g.attributes)){
     assert.equal(attr.count,n,id)
     if(attr.array instanceof Float32Array)assert.ok(attr.array.every(Number.isFinite),id+' invalid coordinates')
   }
   assert.ok(n&&g.index.count%3===0&&g.index.array.every(i=>i<n),id+' invalid triangles')
   assert.ok(Number.isFinite(g.boundingSphere.radius)&&g.boundingSphere.radius>0,id)
   triangles+=g.index.count/3
 }
 console.log(name,Object.keys(bag).length,'meshes,',triangles,'triangles')
}
// Verify the entire triangulated ground, including inner triangle points.
// Evaluating only the corners would miss a road bridging a change in slope.
const offsets={1:0,2:.128,3:.072,4:.069,9:.082,20:.007,32:.019}
let worst=0,count=0
for(const g of Object.values(land)){
 const {position:{array:p},ink:{array:ink}}=g.attributes,ix=g.index.array
 for(let i=0;i<ix.length;i+=3){
  const tag=ink[4*ix[i]+3]
  if(tag===5)continue // vertical kerb wall
  // Mesh below the terrain at the stream cut. Check both water and banks
  // against independent profile bounds, retaining the full ground test elsewhere.
  if((tag===9 && ink[4*ix[i]]!==163)||(tag===32 && ink[4*ix[i]]===50)){
    for(let j=i;j<i+3;j++){
      const k=ix[j]*3
      const diff=p[k+2]-ground(p[k],p[k+1])
      assert.ok(diff<=.0722 && diff>=-3.9)
      if(tag===32)assert.ok(diff<-.38)
    }
    continue
  }
  let x=0,y=0,z=0
  for(let j=i;j<i+3;j++){
   const k=ix[j]*3
   x+=p[k];y+=p[k+1];z+=p[k+2]
  }
  const diff=z/3-ground(x/3,y/3)
  const error=tag===19?Math.min(Math.abs(diff-.085),Math.abs(diff-.141)):Math.abs(diff-offsets[tag])
  worst=Math.max(worst,error);count++
 }
}
console.log(count,'surface triangles, largest sampling error',worst.toFixed(7),'m')
assert.ok(worst<.0001)
const lines=contours(world.relief)
assert.ok(lines.size>5)
for(const [height,strokes] of lines)for(const stroke of strokes)for(const [x,v] of stroke)close(ground(x,-v)+datum,height)
console.log('Boundary, elevations and contour lines agree')
const bus=new EventTarget(),player=walker(data,{bob:false},bus),s=player.state,c=player.collision
const events=[]
for(const name of ['flight','travel','edge','step'])bus.addEventListener(name,e=>events.push([e.type,e.detail]))
function tick(sec,...codes){
 const keys=new Set(codes)
 for(let i=0;i<Math.round(sec*60);i++)player.update(1/60,keys,{x:0,y:0})
}
const names=placeIndex(world)
for(const loc of landmarks){
 const {x,y,name}=loc
 assert.ok(c.test(x,y,.2),name+' too close to obstacle')
 assert.equal(names.street(x,y),name)
 assert.ok(player.teleport(loc));close(s.x,x);close(s.y,y);close(s.z,heights(x,y)+1.67)
}
for(const [x,y,X,Y] of [[137,-70,189,-36],[-70,251,-28,279]]){
 const end=c.move(x,y,X-x,Y-y)
 close(end.x,X);close(end.y,Y)
}
assert.ok(!player.teleport({x:1050,y:1050}))
// The old southern edge has no collision, even above the trees. A full
// crossing on the deck is possible and adjacent water cannot be walked on.
const mid=first.map((v,i)=>(v+last[i])/2)
const bridgeYaw=Math.atan2(last[0]-first[0],last[1]-first[1])*180/Math.PI
assert.ok(c.test(...mid,.3))
assert.ok(c.inside(...mid))
assert.ok(!inside(...mid,[world.area[0],world.area[1],...world.area.slice(-2)]))
assert.ok(!c.inside(223,-240))
for(let i=0;i<=40;i++){
 const p=first.map((v,j)=>v+(last[j]-v)*i/40)
 assert.ok(!c.overWater(...p))
 close(heights(...p),ground(...p)+.128,.001)
}
assert.ok(c.overWater(395,-149)&&!c.test(395,-149))
assert.ok(!c.test(395,-149,0,0,false)&&c.test(395,-149,0,0,true))
assert.ok(player.teleport({x:first[0],y:first[1],heading:bridgeYaw}))
tick(2,'KeyW','ShiftLeft')
assert.ok(s.x>last[0]&&s.flight==='off')
assert.ok(player.teleport({x:379,y:-153.94,heading:90,agl:20}))
tick(.61,'KeyW','ShiftLeft')
assert.ok(s.x>394&&s.flight==='hover')
const seam=c.move(335,-106,0,-40,80,true)
assert.ok(seam.y< -145&&!seam.edge)
console.log('Dunayka deck, banks, river profile and old boundary passed')
const nav=binary('navigation'),[w,h,left,bottom]=new Int32Array(nav,0,4)
assert.equal(nav.byteLength,16+2*w*h)
const costs=new Uint8Array(nav,16,w*h)
let connected=0
for(let i=0;i<costs.length;i++)if(costs[i]){
 connected++
 assert.ok(c.test(left+i%w,bottom+Math.floor(i/w),.189))
}
assert.ok(connected>320000)
console.log(connected,'clear grid points connected to the bus stop')
const finder=pathfinder(nav,c)
const pin=finder.pin({x:7,y:-262})
assert.ok(pin&&c.test(pin.x,pin.y))
let pairs=0,distanceTested=0
for(const a of landmarks)for(const b of landmarks){
 if(a===b)continue
 const to=finder.pin(b)
 const route=finder.path(a,to)
 assert.ok(route?.length>1,`No path ${a.name} to ${b.name}`)
 close(distance(a,route[0]),0);close(distance(to,route.at(-1)),0)
 for(let i=1;i<route.length;i++){
   const u=route[i-1],v=route[i]
   const end=c.move(u.x,u.y,v.x-u.x,v.y-u.y)
   close(distance(v,end),0,.002)
   distanceTested+=distance(u,v)
 }
 pairs++
}
console.log(pairs,'walkable route directions,',Math.round(distanceTested),'m of collision checks')
const airGuide=itinerary(finder)
let turns=0
for(const start of landmarks)for(const end of landmarks){
 if(end===start)continue
 const route=airGuide.follow({...start,flight:'hover',agl:75},finder.pin(end))
 assert.equal(route.mode,'Flight')
 if(route.points.length>2)turns++
 for(let i=1;i<route.points.length;i++){
  const a=route.points[i-1],b=route.points[i]
  const actual=c.move(a.x,a.y,b.x-a.x,b.y-a.y,75,true)
  assert.ok(!actual.edge && distance(actual,b)<.003,start.name+' to '+end.name+' flight')
 }
}
assert.ok(turns>=2)
console.log(turns,'flight routes bend around the new district corner')
const guide=itinerary(finder),goal=finder.pin(landmarks[4])
player.teleport(landmarks[0]);tick(1,'KeyW')
assert.ok(s.speed>2&&s.speed<2.13)
assert.ok(events.some(([name])=>name==='step'))
tick(.7,'KeyW','ShiftLeft');assert.ok(s.speed>5.85&&s.speed<6)
tick(.6);player.jump();tick(.29);assert.ok(s.agl>.4);tick(.65);close(s.agl,0,.01)
assert.equal(guide.follow(s,goal).mode,'Walk')
player.toggleJet();tick(1.8);assert.equal(s.flight,'hover');assert.ok(s.agl>3.5&&s.agl<4.5)
assert.equal(guide.follow(s,goal).mode,'Flight')
player.toggleJet();tick(.1);assert.equal(s.flight,'landing')
player.toggleJet();tick(.1);assert.equal(s.flight,'hover')
tick(12,'KeyE','ShiftRight');close(s.agl,195,.001)
tick(1,'KeyW','ShiftLeft');assert.ok(s.speed>33.8&&s.speed<34.1)
tick(34,'KeyW','ShiftLeft')
assert.ok(c.inside(s.x,s.y)&&events.some(([type])=>type==='edge'))
assert.ok(player.teleport(landmarks[4]))
player.toggleJet();tick(1.55,'Space','ShiftLeft');tick(3,'KeyW','ShiftLeft');tick(1.3)
const market=world.buildings.find(b=>b.id===481261831)
assert.ok(inside(s.x,s.y,market.outline))
player.toggleJet();tick(4)
assert.equal(s.flight,'off');assert.ok(s.agl>7);close(s.z,market.roof(s.x,s.y)+1.67,.001)
const before={...s};tick(1,'KeyW');assert.ok(distance(before,s)>1)
player.toggleJet();tick(1.4,'KeyE');tick(3,'KeyQ','ShiftLeft');assert.equal(s.flight,'off')
player.teleport(landmarks[0]);assert.equal(s.flight,'off')
console.log('Walking, sprinting, jumping, routing, hover, boost, edge, rooftop and descent passed')
// At the Lenta threshold the concrete step is a separate, low collider.
// Walk under the awning, try to rise, back out and cross the same edge from above.
const apron={x:36.773+4*.843,y:-249.3245+4*.538,heading:237.5}
assert.ok(player.teleport(apron));tick(1.39,'KeyW');tick(.65)
const awning=market.roof.span(s.x,s.y)
assert.ok(awning&&awning.high<market.base+7&&awning.low>market.base+3)
close(s.z,1.67+c.bearing(s.x,s.y),.01)
player.toggleJet();tick(1.9,'KeyE')
close(s.z,awning.low-.17,.01)
tick(1.45,'KeyS');tick(1.5,'KeyE');tick(.8)
assert.ok(s.z>awning.high+2)
tick(1.45,'KeyW');tick(.9);player.toggleJet();tick(3)
close(s.z,1.67+market.roof(s.x,s.y),.01)
assert.equal(s.flight,'off');assert.ok(s.agl<7.1&&s.agl>5.5)
// A ten-storey wing joins a twelve-storey wing at Frunze 53.
const split=world.buildings.find(b=>b.id===95867660)
close(split.roof(304,-140)-split.roof(276,-112),5.81,.025)
console.log('Walk under the awning, head clearance, upper landing and split roof passed')
const rim=rimPoint({points:[{x:0,y:0},{x:3,y:0},{x:3,y:8},{x:1,y:1}]},5)
close(rim.x,3);close(rim.y,4)
for(const [i,j] of [[3,1],[5,2],[6,7],[0,4],[8,9]]){
 const start=landmarks[i],goal=finder.pin(landmarks[j])
 const gps=itinerary(finder),follow=p=>gps.follow({...p,flight:'off',agl:0},goal)
 const route=finder.path(start,goal)
 let previous=Infinity
 for(let k=1;k<route.length;k++){
  const a=route[k-1],b=route[k],steps=Math.ceil(distance(a,b)*2)
  for(let m=1;m<=steps;m++){
   const p={x:a.x+(b.x-a.x)*m/steps,y:a.y+(b.y-a.y)*m/steps}
   const active=follow(p)
   assert.equal(active.mode,'Walk')
   assert.ok(active.length<=previous+5)
   previous=active.length
  }
 }
 close(previous,0)
 assert.equal(follow(landmarks[(i+3)%landmarks.length]).mode,'Walk')
}
console.log('Navigation follows turns and recalculates after leaving the path')
const {referenceViews}=await import('../src/reference.js')
for(const p of referenceViews(world)){
 assert.ok(p.url.startsWith('https://'))
 assert.ok(player.teleport(p));assert.ok(distance(s,p)<1.75)
 close(s.agl,p.agl)
 assert.equal(s.flight,p.agl?'hover':'off')
}
console.log('All comparison viewpoints can be visited from inside the polygon')
