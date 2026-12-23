// Index the original Blender triangles in 4 m cells. Their projected spans
// include both faces of an awning and the tops of terraces and parapets.
export function roofIndex(b,geometry){
 const verts=geometry.getAttribute('position').array,indices=geometry.index.array
 const bins=new Map()
 // Some shops stand on a high plinth. The entrance steps and landing
 // are indexed as ground solids, independent of overhead clearance.
 const deck=b.base+Math.max(2.2,(b.walkDeck||0)+.055)
 let x0=Infinity,y0=Infinity,x1=-Infinity,y1=-Infinity,area=0,level=0
 for(let i=0;i<indices.length;i+=3){
  const a=indices[i]*3,c=indices[i+1]*3,d=indices[i+2]*3
  const x=verts[a],y=verts[a+1],z=verts[a+2]
  const X=verts[c],Y=verts[c+1],Z=verts[c+2],P=verts[d],Q=verts[d+1],R=verts[d+2]
  const u=X-x,v=Y-y,p=P-x,q=Q-y,det=u*q-v*p
  if(Math.abs(det)<.007||Math.max(z,Z,R)<deck)continue
  if(Math.abs(det)>area){
   level=(z+Z+R)/3;area=Math.abs(det)
  }
  const t={x,y,z,u,v,p,q,det,A:Z-z,B:R-z}
  x0=Math.min(x0,x,X,P);x1=Math.max(x1,x,X,P)
  y0=Math.min(y0,y,Y,Q);y1=Math.max(y1,y,Y,Q)
  for(let col=Math.floor(Math.min(x,X,P)/4);col<=Math.max(x,X,P)/4;col++)
   for(let row=Math.floor(Math.min(y,Y,Q)/4);row<=Math.max(y,Y,Q)/4;row++){
    const key=col*4096+row
    if(!bins.has(key))bins.set(key,[])
    bins.get(key).push(t)
   }
 }
 const fallback=Math.max(b.base+2.5,level)
 function span(X,Y){
   let high=-Infinity,low=Infinity
   for(const t of bins.get(Math.floor(X/4)*4096+Math.floor(Y/4))||[]){
    const x=X-t.x,y=Y-t.y
    const f=(x*t.q-y*t.p)/t.det,g=(t.u*y-t.v*x)/t.det
    if(f>=-.00001&&g>=-.00001&&f+g<=1.00001){
     const z=t.z+f*t.A+g*t.B
     high=Math.max(high,z);low=Math.min(low,z)
    }
   }
   return high===-Infinity?null:{high,low}
 }
 function roof(X,Y) {
   const hit=span(X,Y)
   return hit&&hit.high>deck?hit.high:fallback
 }
 roof.span=span
 if(area>0)roof.bounds={x0,y0,x1,y1}
 return roof
}
