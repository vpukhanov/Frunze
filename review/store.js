import {coords,equal,geometry,geometryError,valid,xy} from './geo.js'

export const uid=()=>crypto.randomUUID()
export const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b)
export class Conflict extends Error {}
export const fields={status:{open:'Open',in_progress:'In progress',resolved:'Resolved'},
                     kind:{pin:'Pin',area:'Area',extension:'Extension'}}
export const prompt='Read review/data/feedback.geojson in the Frunze project. Review open and in-progress notes, starting with high priority. Incorporate extensions into the playable map, including terrain, models, collision and routes. Verify the expanded boundary in the game and review map.'
const api='/api/feedback'
async function response(res) {
  if(!res.ok) {
    let error
    try{error=(await res.json()).error}catch{}
    throw new Error(error||'The local server returned an error ('+res.status+').')
  }
  const collection=await res.json(),tag=res.headers.get('ETag'),mode=res.headers.get('X-Review-Mode')
  if(collection.type!=='FeatureCollection' || !tag || !mode) throw new Error('Unexpected review server response.')
  return {collection,tag,mode}
}

export class ReviewStore {
  tag=null
  collection={type:'FeatureCollection',features:[]}
  busy=false
  sequence=0
  problem=''
  get features(){return this.collection.features}
  find(id){return this.features.find(f=>f.id===id)}
  constructor(changed,status) {
    this.changed=changed
    this.status=status
    if('BroadcastChannel' in window) {
      this.channel=new BroadcastChannel('frunze-review')
      this.channel.onmessage=()=>this.pull()
    }
    document.addEventListener('visibilitychange',()=>{if(!document.hidden)this.pull()})
    setInterval(()=>{if(!document.hidden)this.pull()},3500)
  }
  show(problem='') {
    this.problem=problem
    this.status(this.busy?'saving':problem?'error':'saved')
  }
  receive(value) {
    if(this.mode && this.mode!==value.mode) throw new Error('The server mode changed. Reload before editing.')
    Object.assign(this,value)
    this.changed()
  }
  async pull() {
    if(this.busy) return
    const tick=++this.sequence
    try {
      const res=await fetch(api,{headers:this.tag?{'If-None-Match':this.tag}:{}})
      const value=res.status===304?null:await response(res)
      if(tick!==this.sequence) return
      if(value) this.receive(value)
      this.show()
    } catch(err) {
      if(tick===this.sequence) this.show(err.message)
    }
  }
  // Only replay a mutation against a fresh revision if its own inputs still match.
  async write(apply) {
    if(this.busy) throw new Error('Wait for the current save.')
    this.sequence++
    this.busy=true
    this.status('saving')
    try {
      for(let attempt=0;attempt<3;attempt++) {
        if(!this.tag || this.problem) this.receive(await response(await fetch(api)))
        const features=apply(this.features)
        const res=await fetch(api,{method:'PUT',headers:{'Content-Type':'application/geo+json','If-Match':this.tag},
          body:JSON.stringify({...this.collection,features})})
        if(res.status===412) {
          this.receive(await response(await fetch(api)))
          continue
        }
        this.receive(await response(res))
        this.channel?.postMessage(this.tag)
        this.problem=''
        return
      }
      throw new Error('Reviews are changing quickly. Try saving again.')
    } catch(err) {
      if(err instanceof TypeError) this.problem=err.message
      throw err
    } finally {
      this.busy=false
      this.show(this.problem)
    }
  }
  change(original,next) {
    return this.write(features=>{
      const item=this.find((original||next).id)
      if(!same(item,original||undefined)) throw new Conflict('This review changed in another tab or on disk.')
      if(!original) return [...features,next]
      return next?features.map(f=>f===item?next:f):features.filter(f=>f!==item)
    })
  }
  addAll(added) {
    return this.write(features=>{
      const ids=new Set(features.map(f=>f.id))
      if(added.some(f=>ids.has(f.id))) throw new Error('The review list changed. Select the file again.')
      return [...features,...added]
    })
  }
}

export function importFeatures(data,existing) {
  const incoming=data?.type==='Feature'?[data]:data?.type==='FeatureCollection'?data.features:null
  if(!Array.isArray(incoming) || incoming.length>5000) throw new Error('Choose a GeoJSON Feature or FeatureCollection with up to 5,000 reviews.')
  const ids=new Set(existing.map(f=>f.id)), added=[]
  let duplicates=0
  const now=new Date().toISOString()
  for(const [i,f] of incoming.entries()) {
    const error=msg=>{throw new Error('Feature '+(i+1)+' · '+msg)}
    if(f?.type!=='Feature') error('Invalid feature.')
    const g=f.geometry, p=f.properties||{}
    if(!['Point','Polygon'].includes(g?.type)) error('Only Point and Polygon are supported.')
    const kind=p.kind??(g.type==='Point'?'pin':'area')
    if(!Object.hasOwn(fields.kind,kind) || (kind==='pin')!==(g.type==='Point')) error('Review kind and geometry must agree.')
    if(kind!=='pin') {
      const ring=g.coordinates?.[0]
      if(g.coordinates?.length!==1 || !Array.isArray(ring) || ring.length<4 || !valid(ring[0]) || !valid(ring.at(-1)) || !equal(ring[0],ring.at(-1)))
        error('Use one closed outer ring with no holes.')
    }
    const points=coords(f)
    const problem=geometryError(kind,points)
    if(problem) error(problem)
    if(points.some(pt=>xy(pt).some(n=>Math.abs(n)>200000))) error('Outside the Frunze region. Check longitude, latitude order.')
    const id=f.id==null?uid():String(f.id)
    if(!/^[A-Za-z0-9_.:-]{1,128}$/.test(id)) error('Use a simple letter or number ID.')
    if(ids.has(id)){duplicates++;continue}
    ids.add(id)
    const comment=p.comment??p.description??p.name??''
    const status=p.status??'open',priority=p.priority??'normal'
    if(typeof comment!=='string'||comment.length>10000) error('Invalid comment.')
    if(!Object.hasOwn(fields.status,status)||!['normal','high'].includes(priority)) error('Invalid status or priority.')
    const createdAt=p.createdAt??now,updatedAt=p.updatedAt??createdAt
    if([createdAt,updatedAt].some(s=>typeof s!=='string'||!Number.isFinite(Date.parse(s)))) error('Invalid timestamp.')
    added.push({type:'Feature',id,geometry:geometry(kind,points),properties:{...p,kind,comment,status,priority,createdAt,updatedAt}})
  }
  return {added,duplicates}
}

