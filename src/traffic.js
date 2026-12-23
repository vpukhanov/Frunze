import * as T from 'three'
// Decorative traffic runs independently of input and physics.
export function traffic(scene,material,data,place) {
 const node=new T.Group()
 scene.add(node)
 const types=['Estate','Liftback','SUV','Bus','City','Courier','Saloon','Wagon','Distant car','Distant wagon'],paint=[0xb3baca,0x262d38,0x3b4041,0xbebeb8,0xf1f0e8,0x873c2f,0xeceae2,0x49627a]
 const groups=types.map(type=>{
  const m=new T.InstancedMesh(data.kit[type],material,64)
  m.frustumCulled=false
  node.add(m);return m
 })
 const shadow=new T.InstancedMesh(new T.PlaneGeometry(1,1),new T.ShaderMaterial({
   transparent:true,depthWrite:false,
   vertexShader:'varying vec2 q;void main(){q=uv;gl_Position=projectionMatrix*viewMatrix*instanceMatrix*vec4(position,1.);}',
   fragmentShader:'varying vec2 q;void main(){vec2 v=abs(q-.5);gl_FragColor=vec4(.04,.03,.035,.56*(1.-smoothstep(.26,.5,v.x))*(1.-smoothstep(.21,.5,v.y)));}'
 }),80)
 shadow.frustumCulled=false;node.add(shadow)
 const cars=[]
 for(const route of data.world.routes) {
   const path=new T.CurvePath()
   for(let i=1;i<route.length;i++)path.add(new T.LineCurve(new T.Vector2(...route[i-1]),new T.Vector2(...route[i])))
   const len=path.getLength()
   for(let lane=0;lane<3;lane++)for(let j=0;j<10;j++) {
     const slot=j+cars.length
     const type=lane===0&&j%6===0?3:[1,4,2,0,6,1,7,5,1][(slot+lane)%9]
     cars.push({lane,path,len,s:(j*.1+lane*.041+.011*Math.sin(j*3.13+lane*8))*len,cruise:9.6+lane*1.94,
       speed:10,type,tint:paint[(slot*3+lane*5)%paint.length]})
   }
 }
 const object=new T.Object3D()
 function update(x,y,dt,show,agl=0){
   node.visible=show
   if(!show)return
   let m=0
   groups.forEach(g=>g.count=0)
   for(const c of cars){
    const {path,len,type,lane}=c
    const t=c.s/len,p=path.getPoint(t),q=path.getPoint(Math.min(1,t+.0015))
    const ang=Math.atan2(q.y-p.y,q.x-p.x)
    const offset=(lane-1)*3.41
    const X=p.x-Math.sin(ang)*offset,Y=p.y+Math.cos(ang)*offset
    const dx=x-X,dy=y-Y
    const f=dx*Math.cos(ang)+dy*Math.sin(ang),r=dy*Math.cos(ang)-dx*Math.sin(ang)
    const a=type===3?5.4:2.35
    const tail=cars.find(b=>b.path===path&&b.lane===lane&&b.s>c.s&&b.s-c.s<14)
    const wait=(agl<3.5&&f>0&&Math.abs(r)<2.25&&f<a+8.6)||tail
    c.speed+=Math.min(1,dt*(wait?5:1.2))*((wait?0:c.cruise)-c.speed)
    if(agl<3.5&&f>0&&Math.abs(r)<2.02&&f<a+1.34)c.speed=0
    c.s=(c.s+c.speed*dt)%len
    // A map jump can put the observer directly on an active traffic lane.
    if(agl<3.25&&Math.abs(f)<a+.44&&Math.abs(r)<(type===3?1.61:1.35))continue
    if(dx*dx+dy*dy>(agl>26?520*520:330*330))continue
    const close=dx*dx+dy*dy<74*74||type===3
    const g=groups[close?type:([0,2,5,7].includes(type)?9:8)]
    const z=data.ground(X,Y),slope=data.slope(X,Y,ang)
    place(g,g.count++,[X,Y,ang,1,type===5?0xebede7:c.tint,z+.003,slope])
    object.position.set(X,Y,z+.019);object.rotation.set(slope[0],slope[1],ang,'ZYX');object.scale.set(a*2.42,type===3?3.36:2.73,1)
    object.updateMatrix();shadow.setMatrixAt(m++,object.matrix)
   }
   for(const g of groups){g.instanceMatrix.needsUpdate=true;if(g.instanceColor)g.instanceColor.needsUpdate=true}
   shadow.count=m;shadow.instanceMatrix.needsUpdate=true
 }
 return {node,update}
}

