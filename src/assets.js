import * as T from 'three'
import {roofIndex} from './roofs.js'
import {survey} from './elevation.js'

// The browser build reads from the same catalog whether bundled offline or served.
const packed = globalThis.FRUNZE_PACK
export const read = async name => {
  if(packed) {
    const s = atob(packed[name]), a = new Uint8Array(s.length)
    for(let i=0;i<s.length;i++) a[i]=s.charCodeAt(i)
    return a.buffer
  }
  const r=await fetch('./assets/'+name)
  if(!r.ok) throw Error(name+' did not load ('+r.status+')')
  return r.arrayBuffer()
}
async function unzip(name) {
  const stream=new Blob([await read(name)]).stream().pipeThrough(new DecompressionStream('gzip'))
  return new Response(stream).arrayBuffer()
}
async function pic(name) {
  const image=new Image()
  const url=URL.createObjectURL(new Blob([await read(name)],{type:'image/'+(name.endsWith('jpg')?'jpeg':name.split('.').pop())}))
  try {image.src=url;await image.decode();return image} finally {URL.revokeObjectURL(url)}
}
function bitmap(img) {
  const c=document.createElement('canvas')
  c.width=img.width;c.height=img.height
  const ctx=c.getContext('2d',{willReadFrequently:true})
  ctx.drawImage(img,0,0)
  return ctx.getImageData(0,0,c.width,c.height).data
}
function texture(image,aniso=4) {
  const t=new T.Texture(image)
  t.anisotropy=aniso
  t.needsUpdate=true
  return t
}
async function layers(normal=false) {
  let names=JSON.parse(new TextDecoder().decode(await read('materials.json')))
  if(normal)names=names.slice(0,8)
  const images=await Promise.all(names.map(n=>pic(n+(normal?'_normal.jpg':'.webp'))))
  const size=images[0].width
  const a=new Uint8Array(size*size*4*names.length)
  images.forEach((im,k)=>a.set(bitmap(im),size*size*4*k))
  const t=new T.DataArrayTexture(a,size,size,names.length)
  t.wrapS=t.wrapT=T.RepeatWrapping
  t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipMapLinearFilter
  t.anisotropy=4;t.generateMipmaps=true;t.needsUpdate=true
  return t
}
export function geometry(position,uv,ink,normal,index) {
  const g=new T.BufferGeometry()
  g.setAttribute('position',new T.BufferAttribute(position,3))
  g.setAttribute('uv',new T.BufferAttribute(uv,2))
  g.setAttribute('ink',new T.BufferAttribute(ink,4,true))
  g.setAttribute('normal',new T.BufferAttribute(normal,3,true))
  g.setIndex(new T.BufferAttribute(index,1))
  g.computeBoundingSphere()
  return g
}
export function meshes(buffer) {
  const view=new DataView(buffer)
  const take=()=>{i+=4;return view.getUint32(i-4,true)}
  const read=(T,n)=>{
    const a=i;i+=n*T.BYTES_PER_ELEMENT
    return a%T.BYTES_PER_ELEMENT===0?new T(buffer,a,n):new T(buffer.slice(a,i))
  }
  let i=0
  const result={}
  while(i<buffer.byteLength) {
    const nameBytes=take(),count=take(),indices=take()
    const name=new TextDecoder().decode(read(Uint8Array,nameBytes))
    result[name]=geometry(read(Float32Array,count*3),read(Float32Array,count*2),read(Uint8Array,count*4),read(Int8Array,count*3),read(Uint32Array,indices))
  }
  return result
}
// Also used by tools/test.mjs to check the exact shipped scene and the
// terrain mask without a WebGL context.
export function physics(world,city,mask,n) {
  const at=(x,y)=>4*(Math.min(n-1,Math.max(0,Math.floor(n*(.5+x/1120))))+n*Math.min(n-1,Math.max(0,Math.floor(n*(.5-y/1120)))))
  const {ground,slope}=survey(world.relief)
  for(const b of world.buildings){
    const geometry=city[b.id]
    if(!geometry)throw Error('Missing building geometry '+b.id)
    geometry.computeBoundingBox()
    b.cap=geometry.boundingBox.max.z
    if(b.near)b.roof=roofIndex(b,geometry)
  }
  const surface=(x,y)=>mask[at(x,y)+2]*.000502
  const heights=(x,y)=>ground(x,y)+surface(x,y)
  const grass=(x,y)=>mask[at(x,y)+1]
  const shade=(x,y)=>mask[at(x,y)]/255
  return {world,city,ground,surface,slope,heights,grass,shade}
}
export async function load() {
  const [rawWorld,cityBuffer,kit,terrainBuffer,navigation,paint,normalMaps,sky,signs,windows,leaves,field] = await Promise.all([
    unzip('world.json.gz'),unzip('city.bin.gz'),unzip('kit.bin.gz'),unzip('land.bin.gz'),unzip('navigation.bin.gz'),layers(),layers(true),
    ...['sky.jpg','signs.png','windows.jpg','branches.webp','field.png'].map(pic)
  ])
  const world=JSON.parse(new TextDecoder().decode(rawWorld))
  const data=physics(world,meshes(cityBuffer),bitmap(field),field.width)
  const {mm,n:dim,step,offset}=world.relief
  const heightTex=new T.DataTexture(Uint8Array.from(mm,v=>Math.max(0,Math.min(255,Math.round(v/160)+133))),dim,dim,T.RedFormat)
  heightTex.magFilter=heightTex.minFilter=T.LinearFilter;heightTex.needsUpdate=true
  const heightUV=new T.Vector2(1/(dim*step),(offset/step+.5)/dim)
  const skyTex=texture(sky,1);skyTex.wrapS=T.RepeatWrapping
  const leafTex=texture(leaves,2)
  return {...data,kit:meshes(kit),land:meshes(terrainBuffer),navigation,
    textures:{paint,normalMaps,heightTex,heightUV,skyTex,signs: texture(signs),windows:texture(windows),leaves:leafTex,field:texture(field,1)}}
}

