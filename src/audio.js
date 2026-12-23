import {read} from './assets.js'
// A low thruster and a moving high-pass layer follow actual acceleration.
// The two layers share one continuous seeded noise source, with no retriggers.
function engine(ctx,master) {
 const noise=ctx.createBufferSource()
 const buffer=ctx.createBuffer(1,Math.round(ctx.sampleRate*3),ctx.sampleRate)
 const a=buffer.getChannelData(0)
 let seed=6779
 for(let i=0;i<a.length;i++){
  seed=(Math.imul(seed,1664525)+1013904223)>>>0
  a[i]=seed/2147483648-1
 }
 noise.buffer=buffer;noise.loop=true
 function band(frequency,resonance) {
   const filter=ctx.createBiquadFilter(),gain=ctx.createGain()
   filter.type='bandpass';filter.Q.value=resonance;filter.frequency.value=frequency
   gain.gain.value=0
   noise.connect(filter).connect(gain).connect(master)
   return {filter,gain:gain.gain}
 }
 const rumble=band(122,.71),wind=band(550,.61)
 const fan=ctx.createOscillator(),level=ctx.createGain()
 fan.type='sine';fan.frequency.value=96;level.gain.value=0
 fan.connect(level).connect(master);noise.start();fan.start()
 return ({flight,agl,dz,speed},pause)=>{
  const t=ctx.currentTime,active=flight!=='off'&&!pause
  const windSpeed=Math.min(1,Math.hypot(dz,speed)/35)
  const thrust=active?.32+.48*windSpeed+.2*Math.max(0,dz/23):0
  rumble.filter.frequency.setTargetAtTime(98+77*thrust,t,.17)
  rumble.gain.setTargetAtTime(.163*thrust,t,.13)
  fan.frequency.setTargetAtTime(97+153*thrust,t,.19)
  level.gain.setTargetAtTime(.0036*thrust,t,.16)
  wind.filter.frequency.setTargetAtTime(432+841*windSpeed,t,.14)
  wind.gain.setTargetAtTime(pause?0:.014*Math.min(1,agl/55)+(active?.044:0)*windSpeed,t,.15)
 }
}
export function soundscape(events) {
 let ctx,master,bed,foot,filter,motor,next=0,last=-1,enabled=false
 async function set(value) {
  if(!value&&!ctx)return false
  if(!ctx){
   ctx=new AudioContext()
   master=ctx.createGain()
   master.gain.value=0
   master.connect(ctx.destination)
   filter=ctx.createBiquadFilter()
   filter.type='lowpass'
   filter.frequency.value=11000
   const background=ctx.createBufferSource()
   background.loop=true
   bed=ctx.createGain();bed.gain.value=.47
   background.connect(filter).connect(bed).connect(master)
   await ctx.resume()
   ;[background.buffer,foot]=await Promise.all(['avenue.wav','foot.wav'].map(async p=>ctx.decodeAudioData(await read(p))))
   background.start();motor=engine(ctx,master)
  }
  if(value)await ctx.resume()
  enabled=value
  master.gain.setTargetAtTime(enabled?1:0,ctx.currentTime,.06)
  return enabled
 }
 events.addEventListener('step',({detail:run})=>{
  if(!enabled||!foot)return
  const src=ctx.createBufferSource(),gain=ctx.createGain()
  src.buffer=foot;src.playbackRate.value=.932+Math.random()*.12+(run?.105:0)
  gain.gain.value=run?.65:.51
  src.connect(gain).connect(master);src.start(0,next+.043,.453);next=(next+1)%6
 })
 function update(state,pause=false){
  if(!enabled||ctx.currentTime-last<.047)return
  last=ctx.currentTime
  const {x,y,agl}=state
  motor(state,pause)
  const d=Math.abs(.841*x+.54*y-93.5)
  const prox=1/(1+Math.hypot(d,agl*1.5)*.019)
  filter.frequency.setTargetAtTime(1700+prox*11600,ctx.currentTime,.33)
  bed.gain.setTargetAtTime((.165+prox*.61)*(pause?.34:1)/(1+agl*.012),ctx.currentTime,.3)
 }
 document.addEventListener('visibilitychange',()=>{
  if(ctx&&enabled){if(document.hidden)ctx.suspend();else ctx.resume()}
 })
 return {set,update}
}
