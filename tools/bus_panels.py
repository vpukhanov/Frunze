"""Original matrix destinations for Frunze's simulated segment of line 49.

Run with the project's Python after editing the layout. No system fonts or
photographs are used. Coordinates in the Blender UV helpers are top-down.
"""
from pathlib import Path
from PIL import Image, ImageDraw

# Seven scan lines per character. Each hex pair encodes a row of five LEDs.
FONT = {
    'А':'0E11111F111111', 'Б':'1F10101E11111E', 'В':'1E11111E11111E',
    'Г':'1F101010101010', 'Д':'07090909091F11', 'Е':'1F10101E10101F',
    'З':'0E11010601110E', 'И':'11111315191111', 'Й':'0A041113151911',
    'К':'11121418141211', 'Л':'07090909090911', 'М':'111B1515111111',
    'Н':'1111111F111111', 'О':'0E11111111110E', 'П':'1F111111111111',
    'Р':'1E11111E101010', 'С':'0E11101010110E', 'Т':'1F040404040404',
    'У':'1111110F01010E', 'Ф':'041F1515151F04', 'Х':'11110A040A1111',
    'Ц':'12121212121F01', 'Ч':'1111110F010101', 'Ь':'1010101E11111E',
    'Я':'0F11110F050911', '1':'040C040404040E', '4':'02060A121F0202',
    '5':'1F10101E01011E', '9':'0E11110F01010E', '.':'00000000000C0C',
    ' ':'00000000000000', '-':'0000001F000000',
    '0':'0E11131519110E', '2':'0E11010204081F', '3':'1F02040601110E',
    '6':'0608101E11110E', '7':'1F010204080808', '8':'0E11110E11110E',
    ':':'00040400040400', '~':'00000815020000', 'Ж':'1515150E151515',
    'Ы':'11111119151519', 'Ъ':'1808080E09090E',
}

INK=(16,21,24)
WHITE=(208,236,255)
GOLD=(255,178,65)
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'Unity/Frunze/Assets/Frunze/Rendering/Resources/Frunze/Line49.png'

def cells(text):
    for i,ch in enumerate(text):
        for y,row in enumerate(bytes.fromhex(FONT[ch])):
            for x in range(5):
                if (row>>(4-x))&1:yield i*6+x,y

def grid(img,x,y,step,cols,rows,letters,ink):
    d=ImageDraw.Draw(img)
    mask=set()
    for left,top,text,scale in letters:
        for col,row in cells(text):
            for i in range(scale):
                for j in range(scale):mask.add((left+col*scale+i,top+row*scale+j))
    assert mask and min(a for a,b in mask)>=0 and min(b for a,b in mask)>=0
    assert max(a for a,b in mask)<cols and max(b for a,b in mask)<rows
    for i in range(cols):
        for j in range(rows):
            on=(i,j) in mask
            x0=x+i*step
            y0=y+j*step
            if on:
                d.rectangle((x0,y0,x0+step-1,y0+step-1),fill=tuple(c*3//5 for c in ink))
            d.ellipse((x0,y0,x0+step-1,y0+step-1),fill=ink if on else (27,32,35))
            if on:d.ellipse((x0+1,y0+1,x0+step-3,y0+step-3),fill=(255,251,217) if ink==GOLD else (255,255,255))

def livery(img):
    # A hand-lettered, two-colour wordmark based on the large Я and the
    # sloping baseline seen on local vehicles. No operator artwork is embedded.
    scale=4
    mark=Image.new('RGBA',(248*scale,122*scale),(0,0,0,0))
    pen=ImageDraw.Draw(mark)
    strokes=[
        ([(113,69),(138,15),(110,15),(95,19),(87,26),(86,36),(90,43),(99,48),(125,48)],16),
        ([(109,49),(77,74),(61,77)],15),
    ]
    shapes=[
        [[(0,26),(3,9),(9,3),(15,3),(20,9),(22,26)],[(3,16),(20,16)]],
        [[(1,3),(13,3),(19,6),(19,11),(15,14),(1,14),(15,14),(20,17),(20,22),(16,26),(1,26),(1,3)]],
        [[(0,3),(22,3)],[(11,3),(11,26)]],
        [[(10,2),(16,3),(20,7),(21,16),(19,22),(15,26),(8,26),(3,22),(1,16),(2,8),(6,3),(10,2)]],
        [[(20,3),(1,3),(1,26),(15,26),(20,23),(20,16),(15,13),(1,13)]],
        [[(0,3),(10,18),(13,18)],[(22,3),(10,24),(3,27)]],
        [[(20,6),(15,3),(9,3),(3,7),(1,16),(3,23),(10,26),(16,26),(20,23)]],
    ]
    word=[]
    for j,glyph in enumerate(shapes):
        for path in glyph:
            word.append(([(21+30*j+x-.13*y,84+y-.085*(30*j+x)) for x,y in path],6))
    def draw(paths,extra,color):
        for chain,width in paths:
            r=(width+extra)*scale/2
            p=[(int(x*scale),int(y*scale)) for x,y in chain]
            pen.line(p,fill=color,width=int(2*r),joint='curve')
            for x,y in p:
                pen.ellipse((x-r,y-r,x+r,y+r),fill=color)
    outline='#f9f4d8'
    draw(strokes,5,outline)
    draw(strokes,0,'#e87631')
    draw([([(121,51),(144,14),(151,15),(148,28),(132,58)],4)],4,outline)
    draw([([(121,51),(144,14),(151,15),(148,28),(132,58)],4)],0,'#203960')
    draw(word,4,outline)
    draw(word,0,'#18365b')
    img.paste(mark.resize((248,122),Image.Resampling.LANCZOS),(2,258))

def render():
    img=Image.new('RGBA',(1024,512),INK+(255,))
    for i,(first,second) in enumerate((('15-Й МИКРОРАЙОН','ЧЕРЕЗ ЦЕНТР'),('УЛ. ЯРОСЛАВСКАЯ','ПР-Т ФРУНЗЕ'))):
        grid(img,92,8+128*i,7,120,16,[(1,1,'49',2),(74-len(first)*3,0,first,1),(74-len(second)*3,9,second,1)],WHITE)
    for i,text in enumerate(('УЛ. ЛЕСКОВА','ДЯДЬКОВСКАЯ')):
        grid(img,272,261+64*i,7,68,7,[(34-len(text)*3,0,text,1)],GOLD)
    grid(img,80,392,8,24,14,[(1,0,'49',2)],WHITE)
    # Three public-transport pictograms, laid out on 120px circles.
    d=ImageDraw.Draw(img)
    ice=(237,245,246)
    for x in (444,580,716):
        d.ellipse((x-58,390,x+58,506),fill='#12508c',outline=ice,width=4)
    d.ellipse((425,405,441,421),fill=ice)
    d.arc((409,432,460,483),3,287,fill=ice,width=7)
    d.line([(433,422),(437,449),(459,449),(470,469),(477,466)],fill=ice,width=8,joint='curve')
    d.line((435,433,453,433),fill=ice,width=6)
    d.ellipse((570,407,588,425),fill=ice)
    d.rounded_rectangle((560,429,598,461),radius=6,fill=ice)
    d.rounded_rectangle((567,445,591,490),radius=4,fill=ice)
    d.line((579,464,579,492),fill='#12508c',width=3)
    d.line((564,441,564,461),fill='#12508c',width=2)
    d.line((594,441,594,461),fill='#12508c',width=2)
    d.line([(672,424),(684,424),(694,455),(734,455),(748,435)],fill=ice,width=5)
    d.pieslice((695,407,749,461),270,360,fill=ice)
    d.pieslice((687,418,747,459),0,180,fill=ice)
    for x in (694,734):
        d.line((x,456,x,470),fill=ice,width=5)
        d.ellipse((x-9,466,x+9,484),outline=ice,width=5)
    # A small, reusable row of fixed-pitch yellow LEDs for arrival boards.
    # Keep this sequence and texture spacing in sync with PlatformDisplay.cs.
    letters=' 0123456789:~-М.УЯРОСЛАВКДЬПЗТИЕГЖНФЫБХЦЧЪЙ'
    for i,ch in enumerate(letters):
        if ch==' ':continue
        grid(img,786+24*(i%10),260+32*(i//10),4,5,7,[(0,0,ch,1)],GOLD)
    livery(img)
    # A separate row of solid figures is used for painted fleet numbers.
    for i in range(10):
        for x,y in cells(str(i)):
            a,b=785+24*i+4*x,449+4*y
            d.rectangle((a,b,a+3,b+3),fill='white')
    for x,y in cells('МЕТАН'):
        u,v=806+3*x,489+3*y
        d.rectangle((u,v,u+2,v+2),fill='white')
    img.save(OUT,optimize=True)
    print(OUT.name, OUT.stat().st_size)

if __name__=='__main__':render()
