// Only inside isolated Playwright contexts. Never change system volume or game defaults.
module.exports=async function quiet(context){
  await context.addInitScript(()=>{
    const silence=element=>{if(element instanceof HTMLMediaElement)element.muted=true}
    addEventListener('play',e=>silence(e.target),true)
    addEventListener('volumechange',e=>{if(!e.target.muted)silence(e.target)},true)
    const C=globalThis.AudioNode
    if(!C)return
    const connect=C.prototype.connect,disconnect=C.prototype.disconnect
    const gains=new WeakMap()
    const target=node=>{
      if(!(node instanceof AudioDestinationNode))return node
      if(!gains.has(node)){
        const m=node.context.createGain()
        m.gain.value=0
        connect.call(m,node)
        gains.set(node,m)
      }
      return gains.get(node)
    }
    C.prototype.connect=function(to,...ports){
      const replacement=target(to)
      const answer=connect.call(this,replacement,...ports)
      return replacement===to?answer:to
    }
    C.prototype.disconnect=function(...args){
      if(args.length)args[0]=target(args[0])
      return disconnect.apply(this,args)
    }
    Object.defineProperty(globalThis,'frunzeQuiet',{value:true})
  })
}
