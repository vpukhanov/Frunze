// Rasterize our SVG symbols into editable uGUI sprite sources.
import {icon} from '../src/icons.js'
import sharp from 'sharp'
import {mkdir,writeFile,readFile} from 'node:fs/promises'
import {resolve,dirname} from 'node:path'
import {fileURLToPath} from 'node:url'
const dir=resolve(dirname(fileURLToPath(import.meta.url)),process.argv[2]||'../Unity/Frunze/Assets/Frunze/Interface/Glyphs')
await mkdir(dir,{recursive:true})
let made=0
async function glyph(key,body,w=96,h=w,view='0 0 24 24') {
 const svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="'+view+'" width="'+w+'" height="'+h+'" fill="none" stroke="white" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'+body.replaceAll('currentColor','white')+'</svg>'
 const output=await sharp(Buffer.from(svg)).png().toBuffer()
 const path=resolve(dir,key+'.png')
 if(output.equals(await readFile(path).catch(()=>Buffer.alloc(0))))return
 await writeFile(path,output)
 made++
}
for (let key of 'previous external camera fly land rise sink skyline map mute volume sliders full exit pin mouse keyboard nav close run bus building sign garage cart tree pizza next'.split(' ')){
 let xml=icon(key).replace(/^<svg[^>]*>/,'').replace(/<\/svg>$/,'')
 if(key==='skyline')xml=xml.replaceAll('#ffc055','#ffc15a')
 await glyph(key,xml,key==='skyline'?192:96)
}
for(let [key,d] of Object.entries({
 car:'M3 11l2-5q.4-1 2-1h10q1.5 0 2 1l2 5m-18 0h18l1 2v5H2v-5l1-2zm2 3h2m10 0h2M4 19v1.5M20 19v1.5M2 9h1m18 0h1',
 brake:'M19 12a7 7 0 1 0-14 0 7 7 0 0 0 14 0M4 5a10.5 10.5 0 0 0 0 14m16-14a10.5 10.5 0 0 1 0 14M12 9v3m0 3h.01',
 horn:'M3 9h4l8-5v16l-8-5H3zM18 9q3 3 0 6m2-9q5 6 0 12',
 arrow:'M3 12h17m-7-7 7 7-7 7',
 back:'M21 12H4l7-7m-7 7 7 7',
 play:'M7 4l13 8-13 8z',
 pause:'M8 5v14m8-14v14',
 help:'M9 9a3 3 0 1 1 4.4 2.7c-.9.5-1.4 1-1.4 2.3m0 3h.01M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0',
 reset:'M3.5 10a8.5 8.5 0 1 1 .9 6.2M3.5 4.5V10H9',
 menu:'M4 6h16M4 12h16M4 18h16',
 walk:'M14 4a1.7 1.7 0 1 1-3.4 0A1.7 1.7 0 0 1 14 4M5 14l1-4 5-2 4 4 4 1m-8-5-1 7 4 2 1 5M10 15l-2 4-3 3',
 jump:'M12 17V4m-6 6 6-6 6 6M4 21h16',
 tick:'M4 12l5 5L20 6',
 altitude:'M2 19h20L15 6l-3.5 6L9 8z',
 route:'M5 17a2.5 2.5 0 1 0 .1 0m2.5 2h9.9a3.5 3.5 0 0 0 0-7h-11a3.5 3.5 0 0 1 0-7h9M19 2.5a2.5 2.5 0 1 0 .1 0',
 eyes:'M2 12s4-7 10-7 10 7 10 7-4 7-10 7-10-7-10-7M15 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
 sun:'M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.4 1.4M17.6 17.6 19 19M5 19l1.4-1.4M17.6 6.4 19 5M16.5 12a4.5 4.5 0 1 1-9 0 4.5 4.5 0 1 1 9 0',
 plus:'M12 5v14M5 12h14', minus:'M5 12h14'
}))await glyph(key,'<path d="'+d+'"/>')
await glyph('disc','<circle cx="12" cy="12" r="11.95" fill="white" stroke="none"/>',512)
await glyph('rim','<circle cx="12" cy="12" r="11.8" stroke-width=".27"/>',512)
await glyph('ring','<circle cx="12" cy="12" r="11.5" stroke-width=".6"/>',176)
for(let [name,r] of [['card',24],['small',14],['chip',8],['pill',39]]){
 await glyph(name,'<rect x="0" y="0" width="80" height="80" rx="'+r+'" fill="white" stroke="none"/>',80,80,'0 0 80 80')
}
await glyph('shade','<defs><linearGradient id="a"><stop stop-color="#fff"/><stop offset=".5" stop-color="#fff" stop-opacity=".83"/><stop offset=".83" stop-color="#fff" stop-opacity=".35"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs><rect width="256" height="8" fill="url(#a)" stroke="none"/>',256,8,'0 0 256 8')
await glyph('edge','<defs><linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#fff"/><stop offset=".41" stop-color="#fff" stop-opacity=".47"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs><rect width="8" height="256" fill="url(#a)" stroke="none"/>',8,256,'0 0 8 256')
console.log('Updated',made,'Frunze symbols')


// Local app and browser icon. One skyline, the yellow stop roof and the avenue.
const emblem = `<defs>
<linearGradient id="bg" x1="0" y1="0" x2=".3" y2="1"><stop stop-color="#304956"/><stop offset="1" stop-color="#0e1b21"/></linearGradient>
<clipPath id="tile"><rect x="1" y="1" width="126" height="126" rx="29"/></clipPath>
</defs>
<g clip-path="url(#tile)" stroke="none">
<rect width="128" height="128" fill="url(#bg)"/>
<circle cx="57" cy="52" r="26" fill="#ffc057"/>
<path fill="#172830" d="M0 49l25-12L51 53v27l7 1 6-4V43l30-22L128 42v86H0z"/>
<path fill="#dae1dc" d="M12 52l15-9v44l-15 5zm34 1L31 45v40l15-4zm23-7 25-17v58L69 80z"/>
<path fill="#a2b3b4" d="m98 31 17 13v50l-17-6z"/>
<path d="M9 89l36-11 9 4-37 17H0zM71 83l46 16 11 12v17h-23L63 84z" fill="#d5e5da"/>
<path d="M54 86h5l-9 42H23zM61 86h1l28 42H74z" fill="#ffbc4b"/>
<g stroke="#1d343d" stroke-width="3">${Array.from({length:5},(_,i)=>'<path d="M74 '+(49+6*i)+'h2m4-1h1m5-1h3M103 '+(45+8*i)+'h2m3 1h1M18 '+(54+6*i)+'h3M35 '+(54+6*i)+'h5"/>').join('')}</g>
<path d="m4 83 33-10 2 4L4 88z" fill="#ffc25a"/>
</g>`
await glyph('Application',emblem,1024,1024,'0 0 128 128')

