import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import {boundary,xy,lonLat,round,inside,geometry,geometryError,signedArea,altitude,addedArea,center,gameFragment,partialFlyover,mapGrowth} from './geo.js'
import {makeAtlas,places,panorama} from './atlas.js'
import {importFeatures} from './store.js'

const read=file=>JSON.parse(gunzipSync(readFileSync(new URL('../'+file,import.meta.url))))
const world=read('assets/world.json.gz')
const osm=read('tools/map.osm.json.gz')
const offline=structuredClone(boundary)
const atlas=makeAtlas(osm,world)
assert.deepEqual(offline,boundary,'Update the OSM-only fallback after changing playable coverage')
const near=(a,b,tolerance=1e-5)=>assert(Math.abs(a-b)<tolerance,a+' ≠ '+b)
const area=Math.abs(signedArea(boundary.map(xy)))
near(area,482004.82,1)
const change=mapGrowth(world)
near(change.total,area)
near(change.start,428482.83,.5)
near(change.added,53522.00,.5)
near(change.percent,12.4911,.01)
assert.deepEqual(change.links.map(l=>l.name),['yaroslavskaya','leskova'])
near(change.roads,5801.06,.25)
near(change.marked,37120.97,.5)
near(change.landing,10600,.25)
const north=lonLat([-69.263,346.941])
assert(inside(north,boundary) && inside(north,world.connections.leskova))
assert(!inside(north,change.original))
for(const apron of [[-71,381],[-27,335],[-34,347]]){
  assert(inside(lonLat(apron),boundary) && inside(lonLat(apron),world.connections.leskova))
}
near(addedArea(world.connections.leskova),0,.1)
assert.equal(mapGrowth({...world,connections:null}).roads,0)
assert.equal(mapGrowth({survey:world.bounds,bounds:world.bounds}),null)
assert.equal(mapGrowth({bounds:world.bounds}),null)
assert.equal(mapGrowth({survey:world.survey,bounds:world.bounds.map(([y,x])=>[y,x+.001])}),null)
const extension=world.extensions.dunayka,connector=world.connections.yaroslavskaya
const previous=[...boundary.slice(0,2),...extension.slice(0,3),...change.original.slice(-2)]
near(addedArea(previous),0,.1)
near(addedArea(connector),0,.1)
near(addedArea(connector,previous),5801.06,.25)
for(const p of [[360.924,-352.353],[377.771,-341.183],[485,-218],[280.839,-225.836]]){
  assert(!inside(lonLat(p),previous))
  assert(inside(lonLat(p),boundary))
}
near(addedArea(extension),0)
assert.match(gameFragment(extension),/^#review=57\.57\d{6},39\.9\d{7},\d{3}\.\d$/)
assert.equal(gameFragment([[39.91951,57.57658]]),'#review=57.57658000,39.91951000,0.0')
assert.equal(gameFragment([[39.925,57.574]]),null)
assert.equal(gameFragment([...extension.slice(0,3),[39.925,57.579]]),null)
assert.equal(partialFlyover(extension),null)
assert.equal(partialFlyover([[39.925,57.574]]),null)
assert.equal(partialFlyover([[520,230],[560,100],[610,220]].map(lonLat)),null)
for(const [vertices,central] of [
  [[[100,210],[320,210],[320,440],[100,440]],true],
  [[[160,320],[590,320],[590,445],[160,445]],false]
]){
  const ring=vertices.map(lonLat), copy=structuredClone(ring)
  assert.equal(inside(center(ring),boundary),central)
  assert.equal(gameFragment(ring),null,'An extension still needs full coverage')
  const preview=partialFlyover(ring)
  assert.deepEqual(ring,copy)
  assert(preview.outside>0 && preview.outside<preview.area)
  assert.match(preview.fragment,/^#review=\d+\.\d{8},\d+\.\d{8},\d+\.\d$/)
  const [lat,lon,radius]=preview.fragment.slice(8).split(',').map(Number)
  assert(inside([lon,lat],boundary) && inside([lon,lat],ring))
  assert(radius>0 && radius<=2000)
  assert.equal(partialFlyover(ring.reverse()).fragment,preview.fragment)
}
near(addedArea(extension.slice().reverse()),0)
near(addedArea([boundary[0],boundary[1],...change.original.slice(-2)]),0,.1)
const notch=[[223,-245],[236,-245],[236,-230],[223,-230]].map(lonLat)
near(addedArea(notch),195)
const crossing=extension.concat([extension[0]])
near(addedArea(crossing),0)
assert(inside(lonLat([390,-158]),boundary))
near(addedArea(boundary),0)
assert.deepEqual(world.bounds,boundary.map(([x,y])=>[y,x]))
assert(inside([39.913,57.578],boundary))
for(const [i,point] of boundary.entries()) {
  assert.deepEqual(lonLat(xy(point)),point)
  const h=altitude(world.relief,xy(point))
  near(h,[100.54,95.67,94.63,90.64,91.86,94.45,93.73,89.54,98.16,99.80,100.47,100.14,99.35][i],.01)
}
assert.equal(altitude(world.relief,[0,5000]),null)
const square=[[-600,-600],[600,-600],[600,600],[-600,600]].map(lonLat)
near(addedArea(square),1200*1200-area)
near(addedArea(square.slice().reverse()),1200*1200-area)
assert.equal(geometryError('extension',square),'')
assert.match(geometryError('area',[square[0],square[2],square[1],square[3]]),/пересекаются/)
assert.match(geometryError('area',[square[0],square[1],square[1]]),/вершин|накладываются/)
assert.match(geometryError('pin',[[180,91]]),/Проверьте/)
assert.match(geometryError('pin',[[NaN,57]]),/Проверьте/)
const polygon=geometry('area',boundary.slice().reverse())
assert.deepEqual(polygon.coordinates[0],[...boundary,boundary[0]])
assert.equal(places(atlas,'Frunze 47')[0].id,94511643)
assert.equal(places(atlas,'Фрунзе 47')[0].id,94511643)
assert.equal(places(atlas,'94511643')[0].id,94511643)
assert.equal(places(atlas,'Lenta')[0].id,481261831)
assert.equal(places(atlas,'Frunze 51 k3')[0].id,95867668)
assert.equal(places(atlas,'Frunze Avenue 53')[0].id,95867660)
assert.equal(places(atlas,'Ilyinskaya Street 30')[0].id,94511642)
assert.equal(places(atlas,'Frunze 47').length,1)
assert.equal(atlas.buildings.filter(b=>b.model).length,world.buildings.length)
assert.equal(atlas.buildings.filter(b=>panorama(b.id)).length,17)
for(const b of atlas.buildings.filter(b=>b.model)) {
  const path=b.path.map(p=>round(lonLat(p)))
  assert.equal(geometryError('area',path),'','Check OSM way '+b.id)
  assert(inside(center(path),path),'Need interior point '+b.id)
  assert.equal(atlas.at(b.pos)?.id,b.id)
}
const f={type:'Feature',geometry:polygon,id:'a'}
assert.equal(importFeatures(f,[]).added[0].properties.kind,'area')
assert.equal(importFeatures(f,[f]).duplicates,1)
assert.throws(()=>importFeatures({...f,properties:{kind:'pin'}},[]))
assert.throws(()=>importFeatures({...f,geometry:{type:'Point',coordinates:[57,39]}},[]))
assert.throws(()=>importFeatures({...f,geometry:{type:'Polygon',coordinates:[boundary]}},[]))
console.log('Verified boundary, elevation, extensions, coordinate order, search, '+world.buildings.length+' model footprints, panoramas and GeoJSON imports.')


// The comparison selector and its source frames must cover every enhanced
// model. These tests use public game geometry only.
await import('../tools/architecture/review/views.js')
const {listSites,within,intersects,reviewGroup}=await import('./buildings.js')
const sites=listSites(atlas)
const anchorFile=new URL('../Unity/Frunze/Assets/Frunze/Architecture/Anchors.csv',import.meta.url)
const ids=readFileSync(anchorFile,'utf8').trim().split('\n').slice(1).map(line=>Number(line.split(',')[0]))
const {platformSites}=await import('./sites.js')
for (const [id] of platformSites) {
  assert(world.buildings.some(model=>model.id===id),id)
  assert(!ids.includes(id),id)
  ids.push(id)
}
assert.deepEqual(sites.map(s=>s.id).sort(),ids.sort())
const [first,second,third]=sites
const requested=second.views.at(-1)
const queue=reviewGroup([
  {feature:{properties:{}},sites:[third,second]},
  {feature:{properties:{sourceWayId:second.id,comparison:requested}},sites:[first,second]},
  {feature:{properties:{sourceWayId:first.id,comparison:'unknown'}},sites:[first]}
])
assert.deepEqual(queue.map(s=>s.id),[third.id,second.id,first.id])
assert.deepEqual(queue.map(s=>s.camera),[undefined,requested,undefined])
assert(!second.camera)
const angles=new Set()
for(const site of sites) {
  assert.equal(geometryError('area',site.outline),'',site.name)
  assert.deepEqual(within(sites,site.outline).map(s=>s.id),[site.id],site.name)
  assert.equal(within(sites,[site.point])[0]?.id,site.id)
  assert.deepEqual(site.shots.map(s=>s.id),site.views)
  for(const shot of site.shots)angles.add(shot.id)
}
assert.equal(angles.size,globalThis.frunzeViews.length)
assert.deepEqual(new Set(Object.keys(globalThis.frunzeReferences)),angles)
for(const {shots} of sites)for(const shot of shots){
  const {reference,url,id}=shot
  assert(reference.trim().length>3,id)
  const parsed=new URL(url)
  assert.equal(parsed.protocol,'https:',id)
  assert.equal(parsed.username+parsed.password,'',id)
  assert(!/[?&](token|key|email|session|uid|utm_\w*)=/i.test(url),id)
  if(reference==='Aerial map'){
    const [x,y]=parsed.searchParams.get('center').split(',').map(Number)
    assert(x>39.89&&x<39.94&&y>57.57&&y<57.59,id)
  }
  if(/панорама/i.test(reference))assert.match(url,/panorama/,id)
}
const cameraFile=new URL('../Unity/Frunze/Assets/Frunze/Play/BuildingView.cs',import.meta.url)
const stops=[...readFileSync(cameraFile,'utf8').matchAll(/new\(Group\.\w+,"([a-z0-9]+)",/g)].map(m=>m[1])
assert.deepEqual([...stops].sort(),[...angles].sort())
const rows=readFileSync(new URL('../tools/architecture/review/poses.csv',import.meta.url),'utf8').trim().split(/\r?\n/).slice(1).map(s=>s.split(','))
assert.deepEqual(rows.map(r=>r[0]),stops,'Every player stop has a matching Blender view')
const marks=[...readFileSync(cameraFile,'utf8').matchAll(/new\(Group\.\w+,"([a-z0-9]+)","[^"]*","[^"]*",([-+.f\d,]+)\)/g)]
assert.equal(marks.length,stops.length)
for(const [i,[key,x,y,h,heading,pitch,fov]] of rows.entries()){
  const [east,north,yaw,tilt,lift=0,viewAngle=62]=marks[i][2].replaceAll('f','').split(',').map(Number)
  assert.deepEqual([+x,+y,+heading,+pitch,+fov],[east,north,yaw,tilt,viewAngle],key)
  assert(+fov>=15 && +fov<=88,key)
  assert(inside(lonLat([east,north]),boundary),key+' must be in the walkable district')
  // Unity adds the measured kerb (one byte at 0.502 mm per step).
  const kerb=+h-(altitude(world.relief,[east,north])-world.relief.datum+1.67+lift)
  assert(kerb>-.0002&&kerb<.1282,key+' pavement height')
  assert(Math.abs(kerb/.000502-Math.round(kerb/.000502))<.17,key+' pavement precision')
}
for(const angle of angles)for(const stage of ['before','after']){
  const path='../tools/architecture/review/'+angle+'-'+stage+'.jpg'
  assert.equal(readFileSync(new URL(path,import.meta.url)).readUInt16BE(),0xffd8)
}
const courtBox={outline:[[0,0],[4,0],[4,4],[0,4]],holes:[[[1,1],[1,3],[3,3],[3,1]]]}
assert(!intersects([[1.5,1.5],[1.6,2.4],[2.1,1.7]],courtBox))
assert(!intersects([[7,0],[9,0],[9,2]],courtBox))
assert(intersects([[-1,2],[5,2],[5,2.1],[-1,2.1]],courtBox))
assert(intersects([[-1,3],[.05,3],[.05,4],[-2,4]],courtBox))
console.log(sites.length+' model outlines and '+angles.size+' pairs verified, including partial intersections and holes.')
