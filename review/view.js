import {xy,lonLat,round,clamp,fitMap,midpoint,distance,boundary,format} from './geo.js'
import {drawBase,Tiles} from './cartography.js'

const el=id=>document.getElementById(id)
const canvas=el('overlay')
export class View {
  base=el('base').getContext('2d',{alpha:false})
  top=canvas.getContext('2d')
  tiles=new Tiles()
  needBase=true
  fitted=true
  k=1
  origin=[0,0]
  w=0
  h=0
  pointers=new Map()
  layers={}

  constructor(atlas,callbacks) {
    this.atlas=atlas
    this.cb=callbacks
    for(const box of document.querySelectorAll('[data-layer]')) {
      this.layers[box.dataset.layer]=box.checked
      box.onchange=()=>this.layer(box.dataset.layer,box.checked)
    }
    el('plus').onclick=()=>this.zoom(1.55)
    el('minus').onclick=()=>this.zoom(1/1.55)
    el('fit').onclick=()=>this.fit()
    this.mount()
    this.resize()
    this.observer=new ResizeObserver(()=>this.resize())
    this.observer.observe(canvas)
  }
  layer(name,on) {
    this.layers[name]=on
    document.querySelector('[data-layer="'+name+'"]').checked=on
    if(name==='online') {
      document.querySelector('[data-layer="labels"]').disabled=on
      this.tiles.clear()
    }
    if(name==='boundary') el('areaInfo').hidden=!on
    this.refresh(true)
  }
  // All rendering and pointer events share this single invertible projection.
  screen=([x,y])=>[(x-this.origin[0])*this.k+this.w/2,(this.origin[1]-y)*this.k+this.h/2]
  toLocal=([x,y])=>[this.origin[0]+(x-this.w/2)/this.k,this.origin[1]-(y-this.h/2)/this.k]
  project=p=>this.screen(xy(p))
  point=p=>round(lonLat(this.toLocal(p)))
  get middle(){return [this.w/2,this.h/2+Math.min(22,this.h*.04)]}
  setCamera(local,anchor,k) {
    this.fitted=false
    this.k=clamp(k,.135,32)
    this.origin=[clamp(local[0]-(anchor[0]-this.w/2)/this.k,-2e5,2e5),
      clamp(local[1]+(anchor[1]-this.h/2)/this.k,-2e5,2e5)]
    this.refresh(true)
  }
  zoom(factor,anchor=this.middle) {this.setCamera(this.toLocal(anchor),anchor,this.k*factor)}
  pan(x,y){this.setCamera(this.toLocal([this.middle[0]+x,this.middle[1]+y]),this.middle,this.k)}
  fit(points=boundary,cap=6) {
    const {mid,anchor,k}=fitMap(points,this.w,this.h,cap)
    this.setCamera(mid,anchor,k)
    this.fitted=points===boundary
  }
  go(point,k=this.k){this.setCamera(xy(point),this.middle,k)}
  reveal(point) {
    const [x,y]=this.project(point)
    if(x<38 || x>this.w-65 || y<110 || y>this.h-56) this.go(point)
  }
  resize() {
    const w=canvas.clientWidth,h=canvas.clientHeight
    const ratio=Math.min(3,window.devicePixelRatio||1)
    if(!w || !h || w===this.w && h===this.h && this.ratio===ratio) return
    this.w=w;this.h=h;this.ratio=ratio
    for(const ctx of [this.base,this.top]) {
      ctx.canvas.width=Math.round(w*ratio);ctx.canvas.height=Math.round(h*ratio)
      ctx.setTransform(ratio,0,0,ratio,0,0)
    }
    if(this.fitted) this.fit()
    else this.refresh(true)
  }
  refresh(base=false) {
    if(base) this.needBase=true
    if(!this.frame) this.frame=requestAnimationFrame(()=>{
      this.frame=0
      if(this.needBase) {
        drawBase(this.base,this,this.atlas,this.layers)
        if(this.layers.online) this.tiles.draw(this.base,this,()=>this.refresh(true),()=>{
          this.layer('online',false)
          this.cb.message('Нет доступа к онлайн-карте. Открыта местная карта.')
        })
        this.needBase=false
        const n=85/this.k,exp=10**Math.floor(Math.log10(n))
        const metres=exp*([5,2,1].find(a=>a*exp<=n)||1)
        el('scale').textContent=metres+' м'
        el('scale').style.width=metres*this.k+'px'
        const [x,y]=this.origin, [a,b,c,d]=this.atlas.extent
        el('notice').hidden=this.layers.online || x>=a && x<=c && y>=b && y<=d
        el('notice').textContent='За границей района · Откройте «Слои» и включите карту из интернета'
        this.readout()
      }
      this.top.clearRect(0,0,this.w,this.h)
      this.cb.paint(this.top,this)
    })
  }
  readout(p=[this.w/2,this.h/2]) {el('position').textContent=format(this.point(p))}
  mount() {
    const pixel=e=>{const b=canvas.getBoundingClientRect();return [e.clientX-b.left,e.clientY-b.top]}
    const pointers=this.pointers
    let drag=null,pinch=null
    canvas.onpointerdown=e=>{
      if(e.button!==0 || pointers.size>=2) return
      const p=pixel(e)
      pointers.set(e.pointerId,p)
      canvas.setPointerCapture(e.pointerId)
      if(pointers.size===2) {
        if(drag?.target && drag.moved) this.cb.drop(drag.target)
        const [a,b]=pointers.values()
        pinch={k:this.k,start:Math.max(distance(a,b),1),local:this.toLocal(midpoint(a,b))}
        drag=null
      } else {
        drag={start:p,local:this.toLocal(p),target:this.cb.handle(p,e.pointerType==='touch'),moved:false}
      }
    }
    canvas.onpointermove=e=>{
      const p=pixel(e)
      if(!pointers.has(e.pointerId)) {
        if(!pointers.size && e.pointerType!=='touch') {
          this.readout(p)
          this.cb.hover(p)
        }
        return
      }
      pointers.set(e.pointerId,p)
      if(pinch && pointers.size===2) {
        const [a,b]=pointers.values()
        this.setCamera(pinch.local,midpoint(a,b),pinch.k*distance(a,b)/pinch.start)
      } else if(drag) {
        if(!drag.moved && distance(p,drag.start)<(e.pointerType==='touch'?6:3)) return
        drag.moved=true
        canvas.style.cursor='grabbing'
        if(drag.target) this.cb.drag(drag.target,p,drag.start)
        else this.setCamera(drag.local,p,this.k)
        this.readout(p)
        this.cb.hover(null)
      }
    }
    const up=e=>{
      const p=pixel(e)
      if(!pointers.delete(e.pointerId)) return
      pinch=null
      const action=drag
      drag=null
      if(action?.target && action.moved) this.cb.drop(action.target)
      if(action && !action.moved && e.type==='pointerup') this.cb.tap(p,action.target,e.pointerType==='touch')
      this.cb.hover(e.pointerType==='mouse'?p:null)
    }
    canvas.onpointerup=canvas.onpointercancel=canvas.onlostpointercapture=up
    canvas.onpointerleave=()=>{this.cb.hover(null);this.readout()}
    canvas.addEventListener('wheel',e=>{
      e.preventDefault()
      if(pointers.size) return
      const p=pixel(e)
      const d=e.deltaY*(e.deltaMode?16:1)
      this.zoom(Math.exp(-clamp(d*(e.ctrlKey ? .012 : .0035),-.65,.65)),p)
      this.cb.hover(null)
    },{passive:false})
    canvas.onkeydown=e=>{
      const d={ArrowLeft:[-60,0],ArrowRight:[60,0],ArrowUp:[0,-60],ArrowDown:[0,60]}[e.key]
      if(d){e.preventDefault();this.pan(...d);this.keyboard=true;this.refresh()}
      else if(e.key==='Enter' && this.keyboard){e.preventDefault();e.stopPropagation();this.cb.tap(this.middle,this.cb.handle(this.middle),false)}
    }
    canvas.onblur=()=>{this.keyboard=false;this.refresh()}
  }
}
