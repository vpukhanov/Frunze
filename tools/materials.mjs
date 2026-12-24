import sharp from 'sharp'
import {readFile,writeFile} from 'node:fs/promises'
const names=['asphalt_02','concrete_pavement','leafy_grass','gravelly_sand','grey_plaster_02','concrete_floor_02','rusty_painted_metal','bark_willow','sparse_grass','worn_asphalt','grass_ground','brown_mud_leaves_01']
const base = process.argv[2] || 'references'
for (const n of names) {
  if(names.indexOf(n)<8)await sharp(base+'/'+n+'_nor_gl.jpg').resize(512).jpeg({quality:90,chromaSubsampling:'4:4:4'}).toFile('assets/'+n+'_normal.jpg')
  await sharp(base+'/'+n+'_Diffuse.jpg').resize(768).webp({quality:88}).toFile('assets/'+n+'.webp')
}
await sharp(base+'/kloofendal_48d_partly_cloudy_puresky.jpg').resize(4096).jpeg({quality:92}).toFile('assets/sky.jpg')
await writeFile('assets/materials.json',JSON.stringify(names.concat(['outskirts0','outskirts1','outskirts2','outskirts3'])))

