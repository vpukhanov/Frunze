import {build} from 'esbuild'
import {readFile,readdir,writeFile} from 'node:fs/promises'
import {createServer} from 'node:http'
import path from 'node:path'
const root=process.cwd()
const assets=path.resolve(root,'assets')
const file=(p,enc='utf8')=>readFile(path.join(root,p),enc)
const serve=process.argv.includes('--serve')
async function pack() {
 // Reuse the Unity game’s Russian street and panorama names without changing
 // the stable English identifiers used by the geometry and navigation tools.
 const strings=await file('Unity/Frunze/AgentScripts/Frunze.tsv')
 const places=Object.fromEntries(strings.trim().split(/\r?\n/).slice(1)
   .map(row=>row.split('\t')).filter(([key])=>/^(place|pano|stop|address)\./.test(key))
   .map(([,english,russian])=>[english,russian]))
 const bundle=await build({define:{__FRUNZE_PLACES__:JSON.stringify(places)},entryPoints:['src/main.js'],bundle:true,minify:!serve,write:false,format:'iife',target:'es2022',nodePaths:[process.env.FR_MODULES||path.resolve(root,'node_modules')]})
 const payload={}
 let styles=await file('src/style.css')
 if(!serve)for(const f of await readdir(assets)) {
  if(f.startsWith('.'))continue
  const content=await file('assets/'+f,'base64')
  if(f.endsWith('.woff2'))styles=styles.replace('./assets/'+f,'data:font/woff2;base64,'+content)
  else payload[f]=content
 }
 const script=bundle.outputFiles[0].text.replace(/<\/script/gi,'<\\/script')
 let template=await file('src/template.html')
 if(!serve){
   const notices=await Promise.all(['three','manrope','plex'].map(n=>file('licenses/'+n+'.txt')))
   const credit="Map © OpenStreetMap contributors • ODbL • https://openstreetmap.org/copyright. Elevation adapted from Ho and Hengl, GEDTM30 v1.2.0 • CC BY 4.0 • https://doi.org/10.5281/zenodo.18887460 • https://creativecommons.org/licenses/by/4.0/. Poly Haven textures and sky • CC0 • https://polyhaven.com"
   template=template.replace('</body>',()=>'<script id="third-party-notices" type="text/plain">'+[credit,...notices].join('\n\n').replace(/<\/script/gi,'<\\/script')+'</script></body>')
 }
 return template.replace('/*CSS*/',()=>styles).replace('/*CODE*/',()=> (serve?'':'window.FRUNZE_PACK='+JSON.stringify(payload)+';')+script)
}
if(!serve) {
 const html=await pack()
 await writeFile('../Walk Frunze.html',html)
 console.log('Offline HTML • '+(Buffer.byteLength(html)/1e6).toFixed(1)+' MB')
} else createServer(async(req,res)=>{
 try{
  const url=new URL(req.url,'http://localhost')
  const p=decodeURIComponent(url.pathname)
  if(p=='/'||p=='/index.html'||p=='/offline'){
    res.setHeader('Content-type','text/html; charset=utf-8')
    res.end(p=='/offline'?await file('../Walk Frunze.html'):await pack())
  }else if(/^\/assets\/[\w.-]+$/.test(p)){
    res.setHeader('Cache-Control','public,max-age=60')
    res.end(await file(p.slice(1),null))
  }else{res.statusCode=404;res.end()}
 }catch(e){console.error(e);res.statusCode=500;res.end(String(e))}
}).listen(48376,'127.0.0.1',()=>console.log('http://127.0.0.1:48376'))
