// Local tangent frame. Both the GPU terrain mesh and the player sample the
// same southwest-to-northeast diagonal. Values are relative to grid.datum.
export function survey({n,step,offset,mm}) {
 const z=Int16Array.from(mm)
 function ground(x,y){
  const a=Math.min(n-1.00001,Math.max(0,(x+offset)/step)),b=Math.min(n-1.00001,Math.max(0,(y+offset)/step))
  const i=Math.floor(a),j=Math.floor(b),u=a-i,v=b-j,k=i+j*n
  return .001*((1-Math.max(u,v))*z[k]+Math.abs(u-v)*z[k+(u>v?1:n)]+Math.min(u,v)*z[k+n+1])
 }
 function slope(x,y,angle) {
  const a=Math.cos(angle),b=Math.sin(angle)
  const pitch=(ground(x+a,y+b)-ground(x-a,y-b))*.5
  const roll=(ground(x-b,y+a)-ground(x+b,y-a))*.5
  return [Math.atan(roll),-Math.atan(pitch)]
 }
 return {ground,slope}
}
