"""Sync the Blender and map sources into a portable Unity 6 project.

Run after a Blender bake. This script never modifies a Unity scene, a .meta file,
or a Package Manager file. The Unity importers preserve mesh names across bakes.
Run from any folder. Use --output for a dry run in a scratch directory.
"""
import argparse, gzip, io, json, math, struct, subprocess, wave
from pathlib import Path

import fleet
import numpy as np
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[1]
src = root / "assets"
cli = argparse.ArgumentParser(description=__doc__)
cli.add_argument("--output", type=Path, default=root / "Unity/Frunze/Assets/Frunze/Survey")
cli.add_argument("--keep-audio", action="store_true", help="Update only the map, mesh and visual assets in an existing survey")
options = cli.parse_args()
dst = options.output.resolve()
dst.mkdir(parents=True, exist_ok=True)
w = json.loads(gzip.decompress((src / "world.json.gz").read_bytes()))
changes = []

def emit(name, data):
    path = dst / name
    if path.exists() and data == path.read_bytes():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    # Never expose half-written import files to a running Unity Editor.
    tmp = path.with_name("." + path.name + ".new")
    tmp.write_bytes(data)
    tmp.replace(path)
    changes.append(name)

def png(i):
    b = io.BytesIO()
    i.save(b, format="PNG", compress_level=3)
    return b.getvalue()

def pack(data):
    return gzip.compress(data, compresslevel=4, mtime=0)

def mesh_packets():
    for group, filename in (("city","Architecture"), ("kit","Street"), ("land","Ground")):
        # Gzip mtime is not a scene change. Keep the contents deterministic.
        data = gzip.decompress((src / (group + ".bin.gz")).read_bytes())
        if group == 'kit':
            data += gzip.decompress((src/'coachwork.bin.gz').read_bytes())
        emit(filename+".frmesh", pack(data))
    emit("Footpaths.bytes", pack(fleet.footpaths(root,w,vehicles)))

def number_plates():
    """Fictional plate variations with a local region suffix and no photo pixels."""
    font=root/"Unity/Frunze/Assets/Frunze/Fonts/ManropeBold.ttf"
    atlas=Image.new("RGB",(8*256,16*64),"#e6e5df")
    alphabet="АВЕКМНОРСТУХ"
    rng=np.random.default_rng(768)
    for i in range(128):
        image=Image.new('RGB',(512,128),'#e6e5df')
        d=ImageDraw.Draw(image)
        d.rounded_rectangle((5,7,507,121),radius=7,width=5,outline='#202224')
        d.line((375,8,375,120),fill='#202224',width=4)
        def letter(x,y,text,h):
            d.text((x,y),text,font=ImageFont.truetype(str(font),h),anchor="mm",fill='#18191b',stroke_width=1)
        for x in (40,284,341):letter(x,74,alphabet[rng.integers(0,len(alphabet))],65)
        for j,c in enumerate(f'{(i*293+107)%999+1:03d}'):letter(99+59*j,63,c,91)
        letter(441,47,'76',69)
        letter(416,97,'RUS',25)
        for j,c in enumerate(('#ffffff','#34528e','#a93532')):
            d.rectangle((451,85+j*8,489,93+j*8),fill=c)
        atlas.paste(image.resize((256,64),Image.Resampling.LANCZOS),((i%8)*256,(15-i//8)*64))
    emit("Resources/Frunze/Plates.png",png(atlas))


def field_textures():
    for f in ("windows.jpg", "sky.jpg", "signs.png"):
        emit(f, (src/f).read_bytes())
    emit("field.png", png(fleet.remove_contacts(Image.open(src/"field.png").convert("RGBA"),original)))
    emit("branches.png", png(Image.open(src/"branches.webp").convert("RGBA")))
    g = w["relief"]
    heights = np.asarray(g["mm"]).reshape(g["n"], g["n"])
    # A low precision copy for the ground contact pass only. Locomotion uses
    # the original signed millimetre array and triangle splits below.
    height = np.clip(np.rint(heights / 160 + 133), 0, 255).astype('uint8')
    emit("elevation.png", png(Image.fromarray(np.flipud(height))))
    surface_ids = json.loads((src / "materials.json").read_text())
    for channel, ids in [("Albedo", surface_ids), ("Normals", surface_ids[:8])]:
        stream = io.BytesIO()
        stream.write(struct.pack("<II", 1, len(ids)))
        for name in ids:
            if channel == "Albedo":
                data = png(Image.open(src/(name+".webp")).convert("RGB"))
            else:
                data = (src/(name + "_normal.jpg")).read_bytes()
            stream.write(struct.pack("<I", len(data)))
            stream.write(data)
        emit(channel+".frlayers", stream.getvalue())

def plan():
    image = Image.new("RGB", (4096,4096), "#273335")
    scale = image.width/1280
    def pt(x,y):
        return (round((640+x)*scale),round((640-y)*scale))
    def path(points):
        return [pt(*p) for p in points]
    d = ImageDraw.Draw(image, "RGBA")
    for name, ink in (("forest","#324941"),("water","#3e6879"),("parking","#404a4e")):
        for region in w[name]:
            d.polygon(path(region[0]),ink)
    for x,y,h,_,_ in w["trees"]:
        r = h*.32
        d.ellipse([pt(x-r,y+r),pt(x+r,y-r)], fill="#66845f54")
    for casing in (True,False):
        for width,points,_ in w["roads"]:
            ink = "#bdc4bd" if width>=10 else "#97a29f" if width>5 else "#687575" if width>3 else "#495857"
            d.line(path(points), fill="#162426" if casing else ink, width=max(1,round((width+(1.55 if casing else 0))*scale)), joint="curve")
    for region in w["garagePlots"]:
        d.polygon(path(region[0]),"#726c61",outline="#9a8b77")
    for b in w["buildings"]:
        d.polygon(path(b["outline"]), "#879291", outline="#bdc4bd", width=2)
        for hole in b['holes']:
            d.polygon(path(hole), "#273335",outline="#bdc4bd")
    keep = Image.new("L",image.size,98)
    ImageDraw.Draw(keep).polygon(path(w["area"]),255)
    image = Image.composite(image,Image.new("RGB",image.size,"#0c151a"),keep)
    d = ImageDraw.Draw(image)
    for (x,y),(X,Y) in zip(w["area"],w["area"][1:]+w["area"][:1]):
        length = math.hypot(X-x,Y-y)
        for i in range(0,math.ceil(length),12):
            d.line([pt(x+(X-x)*s/length,y+(Y-y)*s/length) for s in (i,min(length,i+7))],fill="#ffc469",width=6)
    emit("plan.png", png(image.resize((2048,2048),Image.Resampling.LANCZOS)))

def v2(p):
    return {"x":p[0],"y":p[1]}

def line(p):
    return {"p":[v2(v) for v in p]}

def departures():
    # Stored separately from feedback. The player only draws these routes.
    source = root / "tools/drive/exits.txt"
    if not source.exists():
        return []
    directions = []
    for line in source.read_text(encoding='ascii').splitlines():
        idx, model, x, y, angle, axle, step, tx, ty, end, orders = line.split()
        if int(idx) != len(directions) or not orders.isdigit() or len(orders) > 1024:
            raise ValueError('Invalid parking plan ' + idx)
        directions.append(dict(model=model, origin=v2([float(x),float(y)]),
                               target=v2([float(tx),float(ty)]), angle=float(angle),
                               end=float(end), axle=float(axle), step=float(step), orders=orders))
    return directions


def survey():
    from leskova_stop import crossings
    # Shared definitions keep landmarks and street camera comparisons in sync.
    data = json.loads(subprocess.check_output(["node","--input-type=module","-e",
        """import {landmarks} from './src/walker.js';
        import {referenceViews} from './src/reference.js';
        const views = referenceViews("""+json.dumps(dict(origin=w['origin'],scale=w['scale']))+""");
        console.log(JSON.stringify({landmarks,views}));"""],cwd=root))
    data.update(dict(
        lat=w['origin'][0], lon=w['origin'][1], scale=v2(w['scale']),
        relief=w['relief'], bounds=line(w["area"]), coop=line(w['coop']),
        routes=[line(p) for p in w["routes"]], crossings=[line(p) for p in crossings()],
        walks=[line(p) for p in w["promenades"]],
        roads=[dict(line(p),label=name,width=width) for width,p,name in w['roads'] if name],
        buildings=[dict(id=b['id'],title=(b['name'] or ' '.join([b['street'],b['address']]).strip() or b['kind']),
                    near=b['near'],levels=b['levels'],baseHeight=b['base'],walkDeck=b.get('walkDeck',0),
                    outline=line(b['outline']),
                    holes=[line(h) for h in b['holes']]) for b in w['buildings']],
        solids=[dict(line(p),height=limit if isinstance(limit,(int,float)) else 0,
                    building=int(limit[1:]) if isinstance(limit,str) else 0) for p,limit in zip(w['solids'],w['limits'])],
        channels=[line(p) for p in w.get('channels',[])],
        walls=[line(p) for p in w['walls']]))
    groups = []
    def instance(x,y,angle,s,tint):
        if not isinstance(s,list):
            s = [s,s,s]
        return dict(x=x,y=y,yaw=round(-math.degrees(angle),5),scale=dict(x=s[0],y=s[2],z=s[1]),tint=int(tint,16))
    for name,rows in w["props"].items():
        groups.append(dict(key=name,items=[instance(*row) for row in rows]))
    foliage = ['f7eed6','e5f2ee','cdd8db','fbe7cc','becdac','f3dfad','edf4e4','c2d19e']
    for k in sorted(set(t[3] for t in w["trees"])):
        rows = [instance(x,y,a,h*.1,foliage[math.floor(a*213+.5)%len(foliage)]) for x,y,h,kind,a in w["trees"] if kind==k]
        groups.append(dict(key="Tree"+str(k),items=rows))
    data['groups'] = groups
    data['departures'] = departures()
    emit("District.bytes",pack(json.dumps(data,ensure_ascii=False,separators=(',',':')).encode('utf8')))

def sounds():
    emit("Audio/Avenue.wav", (src/"avenue.wav").read_bytes())
    with wave.open(str(src/"foot.wav")) as f:
        rate = f.getframerate()
        steps = np.frombuffer(f.readframes(f.getnframes()),'<i2').astype(float)
    def wav(name,data):
        b=io.BytesIO()
        with wave.open(b,'wb') as out:
            out.setparams((1,2,rate,len(data),'NONE','NONE'))
            out.writeframes(np.int16(np.clip(data,-32767,32767)).tobytes())
        emit('Audio/'+name+'.wav',b.getvalue())
    for j in range(6):
        cut=steps[round(rate*(j+.043)):round(rate*(j+.496))].copy()
        cut[:90]*=np.linspace(0,1,90)
        cut[-740:]*=np.linspace(1,0,740)
        wav('Pavement'+str(j+1),cut)
    # Synthesize a seamless turbine bed, and a separate wind band for airspeed.
    rng = np.random.default_rng(1804)
    t = np.arange(rate*5)/rate
    f = np.fft.rfftfreq(t.size,1/rate)
    def noise(f0,sigma):
        band = np.exp(-.5*((f-f0)/sigma)**2)*np.minimum(f/58,1)**2
        a = np.fft.irfft(np.fft.rfft(rng.standard_normal(t.size))*band)
        return a/a.std()
    wav('Turbine',2200*noise(110,56)+650*noise(470,210)+460*np.sin(2*np.pi*98*t)+148*np.sin(2*np.pi*196*t))
    wav('Wind',2090*noise(640,312)+850*noise(1750,680))
    # A quiet set of original cues for buttons, route marking and arrival.
    def chime(name, notes, duration, gain):
        seconds = np.arange(round(rate*duration))/rate
        signal = np.zeros_like(seconds)
        for i, freq in enumerate(notes):
            u = np.maximum(seconds-i*.085,0)
            env = (1-np.exp(-u*510))*np.exp(-u*14)
            signal += (np.sin(2*np.pi*u*freq)+.16*np.sin(2*np.pi*u*freq*2))*env
        signal[-220:] *= np.linspace(1,0,220)
        wav(name,gain*signal)
    chime('Mark',[659.26,987.77], .44, 6700)
    chime('Arrival',[392,493.88,587.33], .64, 7100)
    chime('Start',[369.99,554.37],.43,4300)
    u = np.arange(round(rate*.075))/rate
    wav('Click',(1-np.exp(-u*930))*np.exp(-u*119)*
        (8300*np.sin(2*np.pi*u*(1010-4900*u))+rng.normal(0,2140,u.size)))
    u = np.arange(round(rate*.39))/rate
    wav('Ignition',(1-np.exp(-u*85))*np.exp(-u*9)*
        (6900*np.sin(2*np.pi*u*(78+210*u))+noise(370,120)[:u.size]*3300))

    # The four-stroke reference runs at 1500 rpm. Whole cycles and a narrow
    # periodic phase variation make the loop continuous at any playback speed.
    phase=2*np.pi*(50*t+.028*np.sin(2*np.pi*2.6*t)+.012*np.sin(2*np.pi*7.4*t))
    induction=noise(281,131)
    valve=noise(1340,679)
    rumble=sum(level*np.sin(phase*n+.41*n*n) for n,level in
               enumerate((0,.52,.84,.42,.19,.32,.11,.16,.148,.076,.04,.13,.056,.04,.02,.049)))
    wav('Engine',4950*np.tanh(.87*rumble)+
        (1180*induction+371*valve)*(.93+.33*np.cos(phase))+
        412*noise(90,31)+225*noise(874,153))
    # Low pressure hiss and road noise can move independently of the gearbox.
    wav('Road',2250*noise(154,87)+1430*noise(590,306)+821*noise(1917,870))
    def horn(name,freqs,length):
        t1=t[:round(rate*(length+.256))]
        result=np.zeros_like(t1)
        for i,freq in enumerate(freqs):
            u=np.maximum(0,t1-.012*i)
            dt=np.maximum(0,u-length)
            env=(1-np.exp(-u*111))*np.exp(-dt*33)
            phase=2*np.pi*freq*(u-.00043*(1-np.exp(-103*u))-.137*dt**2)
            a=sum(np.sin(n*phase+.911*n*i)/n**.86 for n in range(1,10))
            result+=env*(np.tanh(1.8*a)+.21*np.sin(phase*3+.258))
        wav(name,7870*result+noisy_tail[:len(t1)]*env)
    noisy_tail=422*noise(738,460)
    horn('Horn',(397.4,502.1),.26)
    horn('BusHorn',(197.4,251.7),.419)

    # A latch, door seal, low body resonance and a short window rattle.
    u=t[:round(rate*.61)]
    def hit(start,decay,base,sweep=0):
        w=np.maximum(u-start,0)
        return (1-np.exp(-2000*w))*np.exp(-decay*w)*np.sin((base+sweep*w)*w*2*np.pi)
    def air(start,decay,hiss,spread):
        w=np.maximum(u-start,0)
        return (1-np.exp(-2300*w))*np.exp(-decay*w)*noise(hiss,spread)[:len(u)]
    wav('Door',6730*hit(.028,83,384)-3270*hit(.049,118,625)+
        3290*air(.036,71,2901,780)+15340*hit(.134,23,103,-117)+
        7400*hit(.145,41,214,-257)+6270*air(.137,47,610,350)+
        2720*air(.163,72,3310,1534)+2920*hit(.191,73,410))
    wav('Bump',13440*hit(.009,21,88,-89)+5310*hit(.038,36,174)+
        3720*air(.006,31,528,417)+1800*air(.067,23,1608,922))
    wav('Pressure',3200*air(.017,7,1570,661)+2100*air(.029,9,3743,1433)+
        1705*hit(.015,36,193)+1868*hit(.053,59,82))

if __name__ == '__main__':
    vehicles,original=fleet.prepare(w)
    mesh_packets()
    survey()
    plan()
    number_plates()
    field_textures()
    if not options.keep_audio:
        sounds()
    print("Synced", len(changes), "assets at", dst)
    print("Source counts",len(w['buildings']),"buildings,",len(w['trees']),"trees,",sum(map(len,w['props'].values())),"street objects")
