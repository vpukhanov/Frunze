import * as T from 'three'
import {vert,frag,shadowFrag,skyVert,skyFrag} from './lighting.js'
import {terrain,meadow} from './terrain.js'
import {traffic} from './traffic.js'
import {neighbors} from './neighbors.js'

const origin=new T.Vector3(),orientation=new T.Quaternion(),axis=new T.Vector3(0,0,1),size=new T.Vector3()
const tmp=new T.Matrix4(),color=new T.Color(),rotation=new T.Euler()
function instance(mesh,j,[x,y,a,s,tint,z=0,slope]) {
  origin.set(x,y,z)
  if(slope)orientation.setFromEuler(rotation.set(slope[0],slope[1],a,'ZYX'))
  else orientation.setFromAxisAngle(axis,a)
  if(Array.isArray(s))size.fromArray(s);else size.setScalar(s)
  mesh.setMatrixAt(j,tmp.compose(origin,orientation,size))
  const num=typeof tint==='number'?tint:parseInt(tint,16)
  mesh.setColorAt(j,color.setRGB((num>>16)/255,((num>>8)&255)/255,(num&255)/255))
}
function nearObjects(scene,material,data) {
 const all=[]
 function group(name,items,max=460,min=0) {
  const mesh=new T.InstancedMesh(data.kit[name],material,items.length)
  mesh.name=name;mesh.frustumCulled=false
  mesh.instanceMatrix.setUsage(T.DynamicDrawUsage)
  scene.add(mesh)
  const bin=items.map(item=>({item,d:0}))
  all.push((x,y,q,view)=>{
   const hi=(typeof max==='function'?max(q):max)*view
   const lo=(typeof min==='function'?min(q):min)*view
   let n=0
   for(const b of bin){
    const a=b.item,dx=x-a[0],dy=y-a[1]
    b.d=dx*dx+dy*dy
   }
   if(name.startsWith('Tree')||name.startsWith('Grove'))bin.sort((a,b)=>a.d-b.d)
   for(const b of bin)if(b.d<hi*hi&&b.d>=lo*lo)instance(mesh,n++,b.item)
   mesh.count=n;mesh.visible=!!n
   if(!n)return
   mesh.instanceMatrix.needsUpdate=true;mesh.instanceColor.needsUpdate=true
  })
 }
 const p={...data.world.props},farBays=[]
 const cars=['Wagon','Saloon','Crossover','Courier','Compact','City','SUV','Estate','Liftback']
 const farCars=[],farWagons=[]
 const carRange=q=>[32,68,102][q]
 for(const [name,items] of Object.entries(p)){
  const isCar=cars.includes(name)
  const max=(name==='Rosebay'||name==='Bent grass')?84:name.startsWith('Dunayka plants ')?104:isCar?carRange:name.startsWith('Garage')?159:name.includes('light')?465:265
  const follows=isCar||['Manhole','Drain','Fence','Bondarny gate','Rail','Hoard','Cross rail','Park fence','Yard railing','Lane sheet','Blue works fence','Works store','Stacked slabs','Stacked shutters'].includes(name)||name.startsWith('Garage')
  const rows=items.map(([x,y,a,s,tint])=>[x,y,a,s,tint,data.ground(x,y)+(name.startsWith('Garage')?0:Math.max(0,data.surface(x,y)-.06)),follows?data.slope(x,y,a):null])
  group(name,rows,max)
  if(name.startsWith('Garage')){
   const d=parseInt(name.slice(6),10)/60
   for(const [x,y,a,s,tint,z,slope] of rows)farBays.push([x,y,a,[1,d,1],tint,z,slope])
  }else if(isCar){
   const tall=['Wagon','Crossover','Courier','SUV','Estate'].includes(name)
   for(const [x,y,a,s,tint,z,slope] of rows)(tall?farWagons:farCars).push([x,y,a,[['City','Compact'].includes(name)?.86*s:s,s,name==='Courier'?1.22*s:s],tint,z,slope])
  }
 }
 group('Distant bay',farBays,695,159)
 group('Distant car',farCars,365,carRange)
 group('Distant wagon',farWagons,365,carRange)
 const foliage=[0xf7eed6,0xe5f2ee,0xcdd8db,0xfbe7cc,0xbecdac,0xf3dfad,0xedf4e4,0xc2d19e]
 for(let i=0;data.kit['Tree'+i]&&data.kit['Grove'+i];i++){
  const items=data.world.trees.filter(t=>t[3]===i).map(([x,y,h,_,a])=>[x,y,a,h*.1,foliage[Math.round(a*213)%foliage.length],data.ground(x,y)+.055])
  const high=q=>[30,64,90][q]
  group('Tree'+i,items,high)
  group('Grove'+i,items,i===4?189:501,high)
 }
 return (x,y,q,airborne)=>all.forEach(fn=>fn(x,y,q,[.77,1,1.16][q]*(airborne?1.34:1)))
}
function lightMap(px,range) {
 const target=new T.WebGLRenderTarget(px,px,{minFilter:T.NearestFilter,magFilter:T.NearestFilter,depthBuffer:true})
 target.depthTexture=new T.DepthTexture(px,px,T.UnsignedIntType)
 target.depthTexture.minFilter=target.depthTexture.magFilter=T.NearestFilter
 const cam=new T.OrthographicCamera(-range,range,range,-range,1,870)
 cam.up.set(0,0,1)
 const m=new T.Matrix4()
 return {target,cam,m,range}
}
export function district(canvas,data,options) {
 const renderer=new T.WebGLRenderer({canvas,alpha:false,antialias:true,powerPreference:'high-performance'})
 renderer.setClearColor(0xc8d7e5);renderer.autoClear=true
 const camera=new T.PerspectiveCamera(options.fov,1,.085,1400)
 camera.up.set(0,0,1)
 const scene=new T.Scene()
 const caps=renderer.capabilities
 const near=lightMap(Math.min(caps.maxTextureSize,2048),48)
 const far=lightMap(Math.min(caps.maxTextureSize,3072),224)
 const sun=new T.Vector3(-.71,-.49,.855).normalize()
 const uniform={sun,time:0,warmth:.83,haze:.00255,shadows:2,nearMat:near.m,farMat:far.m,
    nearDepth:near.target.depthTexture,farDepth:far.target.depthTexture,shadowPixel:new T.Vector2(1/near.target.width,1/far.target.width),...data.textures}
 const uniforms=Object.fromEntries(Object.entries(uniform).map(([k,value])=>[k,{value}]))
 const material = new T.ShaderMaterial({vertexShader:vert,fragmentShader:frag,uniforms,side:T.DoubleSide})
 const depth = new T.ShaderMaterial({vertexShader:vert,fragmentShader:shadowFrag,uniforms:{leaves:uniforms.leaves,time:{value:0}},side:T.DoubleSide,colorWrite:false})
 const sky=new T.Mesh(new T.SphereGeometry(5,40,20),new T.ShaderMaterial({uniforms,vertexShader:skyVert,fragmentShader:skyFrag,side:T.BackSide,depthWrite:false}))
 sky.frustumCulled=false;sky.renderOrder=12
 scene.add(sky)
 const structures=[]
 if(data.kit.Wires)scene.add(new T.Mesh(data.kit.Wires,material))
 for(const [k,geo] of Object.entries(data.city)){
   const m=new T.Mesh(geo,material);m.name=k;m.renderOrder=1;structures.push(m);scene.add(m)
 }
 const [base,markings]=terrain(data)
 const ground=new T.Mesh(base,material), paint=new T.Mesh(markings,material.clone())
 paint.material.uniforms=uniforms
 paint.material.polygonOffset=true;paint.material.polygonOffsetFactor=-1;paint.material.polygonOffsetUnits=-2
 ground.renderOrder=-2;paint.renderOrder=-1
 scene.add(ground,paint)
 for(const [key,mesh] of Object.entries(data.kit)){
  if(key.startsWith('District beyond '))scene.add(new T.Mesh(mesh,material))
 }
 const updateProps=nearObjects(scene,material,data)
 const herbs=meadow(data,material);herbs.mesh.renderOrder=3
 scene.add(herbs.mesh)
 const moving=traffic(scene,material,data,instance)
 const locals=neighbors(scene,uniforms,data,instance)
 let previousAir=false,nearX=-10000,nearY=-10000,farX=-10000,farY=-10000,prev=-10,viewScale=1
 const look=new T.Vector3(),pt=new T.Vector3()
 const shade=(light,x,y)=>{
  const {cam,m,target}=light
  cam.position.copy(sun).multiplyScalar(421).add(pt.set(x,y,5))
  cam.lookAt(pt);cam.updateMatrixWorld()
  m.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse)
  renderer.setRenderTarget(target)
  renderer.render(scene,cam)
  renderer.setRenderTarget(null)
 }
 function resize() {
   const w=window.innerWidth,h=window.innerHeight
   const scale=Math.min(devicePixelRatio,[.88,1.35,2][options.quality],Math.sqrt([980000,2200000,3900000][options.quality]/(w*h)))*viewScale
   renderer.setPixelRatio(scale);renderer.setSize(w,h,false)
   camera.aspect=w/h;camera.fov=options.fov
   camera.updateProjectionMatrix()
 }
 function updateLights(x,y,z) {
  const airborne=z-data.ground(x,y)>30
  if(previousAir!==airborne){previousAir=airborne;prev=-1}
  const q=options.quality
  const farUpdate=Math.hypot(farX-x,farY-y)>64||q!==prev
  const nearUpdate=Math.hypot(nearX-x,nearY-y)>14||q!==prev
  if(!nearUpdate&&!farUpdate)return
  prev=q
  if(nearUpdate){
    updateProps(x,y,q,airborne)
    for(const o of structures){
      const b=o.geometry.boundingSphere
      o.visible=Math.hypot(x-b.center.x,y-b.center.y)<(airborne?760:[355,520,680][q])+b.radius
    }
  }
  const a=options.sky
  sun.set(...[[.74,-.46,.68],[-.71,-.49,.855],[-.83,.16,.47]][a]).normalize()
  uniforms.warmth.value=[.68,.84,1.34][a]
  uniforms.haze.value=[.0032,.00256,.00332][a]
  uniforms.shadows.value=q===0?1:2
  scene.overrideMaterial=depth
  sky.visible=ground.visible=paint.visible=herbs.mesh.visible=moving.node.visible=locals.node.visible=false
  if(nearUpdate){shade(near,x,y);nearX=x;nearY=y}
  if(farUpdate){shade(far,x,y);farX=x;farY=y}
  sky.visible=ground.visible=paint.visible=moving.node.visible=true
  scene.overrideMaterial=null
 }
 let ambientTime=0
 function draw(state,dt,freeze=false) {
  const {x,y,z,yaw,pitch}=state,q=options.quality
  if(!freeze)ambientTime+=dt
  uniforms.time.value=ambientTime
  camera.position.set(x,y,z)
  const cp=Math.cos(pitch)
  camera.lookAt(look.set(x+Math.sin(yaw)*cp,y+Math.cos(yaw)*cp,z+Math.sin(pitch)))
  updateLights(x,y,z)
  herbs.update(x,y,q>0&&!previousAir)
  moving.update(x,y,freeze?0:dt,options.traffic,state.agl)
  locals.update(x,y,freeze?0:dt,options.people)
  renderer.render(scene,camera)
 }
 resize()
 return {draw,resize,renderer,scene,camera,sun,traffic:moving,refresh:()=>{prev=-1;resize()},
   setScale(n){viewScale=n;resize()}}
}

