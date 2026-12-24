// The upper 400 rows form a 2.56:1 binnacle. The lower 112 contain
// 64-pixel-wide digit and gear glyphs for the live odometer display.
import sharp from 'sharp'
import {fileURLToPath} from 'node:url'
import {resolve} from 'node:path'
const path = process.argv[2] ? resolve(process.argv[2]) :
  fileURLToPath(new URL('../Unity/Frunze/Assets/Frunze/Rendering/Resources/Frunze/Dials.png',import.meta.url))
const marks=[]
const ink='#e5f7ff',cool='#8db8cd',warm='#ff5e3e'
function label(x,y,text,size,color=ink,w=600){
 marks.push(`<text x="${x}" y="${y}" font-family="sans-serif" font-weight="${w}" text-anchor="middle" font-size="${size}" fill="${color}">${text}</text>`)
}
function stripe(x,y,w,h,fill,r=0){
 marks.push(`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${fill}"/>`)
}
function dial(cx,left){
 const ticks=left?32:40,shade=left?'#8ab3ba':'#7cacc5'
 marks.push(`<g transform="translate(${cx} 200)">`)
 for(const [r,fill] of [[192,'#16191e'],[188,'#70818b'],[185,'#252d33'],[178,'url(#rim)'],[164,'url(#disk)']]){
  marks.push(`<circle r="${r}" fill="${fill}"/>`)
 }
 for(let t=0;t<=ticks;t++){
  const a=-132+t/ticks*264
  const heavy=!(t%4),red=left&&t>=26
  const len=heavy?28:t%2?11:16
  const size=heavy?5:t%2?2:3
  marks.push(`<rect x="${-size/2}" y="-169" width="${size}" height="${len}" rx="1" fill="${red?warm:heavy?ink:shade}" transform="rotate(${a})"/>`)
  if(heavy){
   const angle=a*Math.PI/180
   label(119*Math.sin(angle),-119*Math.cos(angle)+10,left?t/4:t*5,26,red?warm:ink)
  }
 }
 label(0,72,left?'× 1000':'км/ч',24,cool)
 if(left)label(0,96,'об/мин',18,cool)
 for(let j=0;j<11;j++)stripe(-43+j*8,126,5,12,j===0?warm:j<(left?7:9)?cool:'#37454e',1)
 label(0,157,left?'°C':'F',15,cool)
 marks.push('</g>')
}
stripe(0,0,1024,512,'#0e141a')
dial(214,true)
dial(810,false)
stripe(416,57,192,284,'#303d47',18)
stripe(418,59,188,280,'#0c1924',16)
stripe(432,101,160,3,'#344857')
stripe(432,263,160,3,'#344857')
label(512,90,'ФРУНЗЕ',24,'#84b8d6',700)
label(512,238,'км/ч',28)
label(475,317,'АВТО',22,'#90b1c7')
Array.from('0123456789DRNP').forEach((k,i)=>label(i*64+32,486,k,85,ink,600))
const xml=`<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="512" viewBox="0 0 1024 512">
<defs><radialGradient id="disk"><stop stop-color="#1f2730"/><stop offset=".8" stop-color="#0d1218"/><stop offset="1" stop-color="#1d2c37"/></radialGradient>
<linearGradient id="rim" x2="0" y2="1"><stop stop-color="#90acba"/><stop offset=".5" stop-color="#26313c"/><stop offset=".85" stop-color="#57626a"/><stop offset="1" stop-color="#171e21"/></linearGradient>
</defs>${marks.join('')}</svg>`
await sharp(Buffer.from(xml),{density:144}).resize(1024,512).png({palette:true,colors:192}).toFile(path)

