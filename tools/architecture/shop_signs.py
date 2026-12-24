"""Original small graphics for the five Frunze Avenue commercial buildings.

The mesh generator imports just the layout, so Pillow is not needed in
Blender. Coordinates in CELLS start at the upper left, including gutters.
"""
from math import sin, cos, pi
from pathlib import Path

WIDTH,HEIGHT=2048,2048
CELLS={
    'hiring':(0,0,1024,256),'delivery':(1024,0,1024,256),
    'chef':(0,256,512,512),'hours':(512,256,512,512),
    'pizza':(1024,256,256,320),'flowers':(1280,256,256,320),
    'directory':(1536,256,224,320),'tyres':(1760,256,288,320),
    'no_smoking':(1024,576,192,192),'cctv':(1216,576,192,192),
    'workshop':(1408,576,320,192),'service':(1728,576,320,192),
    'pizza_no':(0,768,320,160),'clinic_no':(320,768,320,160),
    'hyper_no':(640,768,320,160),'automatic':(0,928,320,96),
    'staff':(320,928,320,96),'entry':(640,928,320,96),
    **{'bay'+str(i+1):(960+i*144,768,144,160) for i in range(6)},
    'fire':(1824,768,224,160),'shop':(960,928,448,96),
    'clinic':(1408,928,320,96),'flowers_no':(1728,928,320,96),
    'food0':(0,1024,1024,512),'food1':(1024,1024,1024,512),
    'food2':(0,1536,1024,512),'supplies':(1024,1536,512,512),
    'bouquets':(1536,1536,512,512)
}
GAP=5


def uv(key,u,v):
    x,y,w,h=CELLS[key]
    return ((x+GAP+(w-GAP*2)*u)/WIDTH,1-(y+GAP+(h-GAP*2)*(1-v))/HEIGHT)


def make(path):
    from PIL import Image,ImageFont,ImageDraw
    from functools import lru_cache
    sheet=Image.new('RGB',(WIDTH,HEIGHT))
    folder=Path(__file__).resolve().parents[2]/'Unity/Frunze/Assets/Frunze/Fonts'
    @lru_cache(maxsize=None)
    def font(bold):
        return ImageFont.truetype(str(folder/('ManropeBold.ttf' if bold else 'ManropeText.ttf')),172)

    def cell(key,bg):
        nonlocal im,draw
        x,y,w,h=CELLS[key]
        im=Image.new('RGB',(w,h),bg)
        draw=ImageDraw.Draw(im)
        return w,h

    def save(key):
        x,y,w,h=CELLS[key]
        assert im.size==(w,h)
        sheet.paste(im,(x,y))

    def word(s,cx,cy,w,h,col,bold=True,tilt=0):
        f=font(bold)
        ink=Image.new('L',(int(f.getlength(s))+52,320))
        ImageDraw.Draw(ink).text((20,15),s,font=f,fill=255,stroke_width=2 if bold else 0,stroke_fill=255)
        ink=ink.crop(ink.getbbox()).resize((int(w),int(h)),Image.Resampling.LANCZOS)
        if tilt:ink=ink.rotate(tilt,Image.Resampling.BICUBIC,expand=True)
        im.paste(col,(int(cx-ink.width/2),int(cy-ink.height/2),int(cx-ink.width/2)+ink.width,int(cy-ink.height/2)+ink.height),ink)

    def disk(x,y,r,color):
        draw.ellipse((x-r,y-r,x+r,y+r),fill=color)

    def sunflower(x,y,r):
        for i in range(15):
            a=i*2*pi/15
            disk(x+cos(a)*r*.77,y+sin(a)*r*.77,r*.25,'#ffcf23')
        disk(x,y,r*.77,'#ffca16')
        disk(x,y,r*.52,'#1a4086')

    im=draw=None
    white,blue,yellow,red='#fffef2','#183c83','#ffd337','#bd282b'
    cell('hours',blue)
    draw.arc((44,44,467,467),-56,264,fill=white,width=13)
    draw.polygon([(244,19),(293,50),(244,80)],fill=white)
    word('8–23',256,256,335,155,yellow)
    save('hours')

    cell('hiring','#274f93')
    for y in range(256):
        draw.line((0,y,1024,y),fill=(26,70+int(y*.12),144+int(y*.13)))
    for j,x in enumerate((762,820,896)):
        draw.polygon([(x-80,256),(x+32,0),(x+96,0),(x-10,256)],fill=['#2154a2','#2769b1','#2b75b9'][j])
    sunflower(794,135,135)
    sunflower(85,74,34)
    word('Лента',223,69,169,47,white)
    word('Приглашаем на работу',323,142,549,55,white)
    word('Приходите в нашу команду',268,209,437,36,'#dfedfc',False)
    save('hiring')
    cell('delivery','#9ac5e5')
    disk(874,132,240,yellow)
    disk(877,130,160,blue)
    sunflower(785,131,36)
    word('Лента',907,114,156,45,white)
    word('онлайн',908,160,147,28,white,False)
    word('О, доставка!',332,95,550,100,blue)
    word('Продукты к вашему дому',301,186,481,40,blue,False)
    save('delivery')

    # A stylised chef's hat over an enamel medallion.
    cell('chef','#87251e')
    for r,col in ((247,white),(226,'#a93128'),(197,'#c73b2e'),(154,yellow),(139,'#eb9f37')):
        disk(256,256,r,col)
    for dx,c in ((9,'#63352a'),(0,white)):
        draw.rectangle((171-dx,118-dx,333+dx,230+dx),fill=c)
        for x,y,r in ((171,136,54),(246,99,71),(328,143,53)):disk(x,y,r+dx,c)
    for x in (209,280):
        draw.arc((x-7,104,x+40,188),104,199,fill='#d3b79b',width=8)
    draw.polygon([(39,241),(467,192),(470,312),(42,360)],fill='#90312d')
    word('Пицца',257,266,373,105,white,True,7)
    word('Ф А Б Р И К А',264,387,246,38,white)
    save('chef')

    for key,color,head,rows in (
        ('pizza','#25282a','ПиццаФабрика',('ЧАСЫ РАБОТЫ','ВС – ЧТ','11 – 22','ПТ – СБ','11 – 23')),
        ('flowers','#2c3431','МИЛЛИОН РОЗ',('МАГАЗИН ЦВЕТОВ','ОТКРЫТО','24 ЧАСА','БЕЗ ВЫХОДНЫХ','ДОБРО ПОЖАЛОВАТЬ')),
        ('directory','#e4e1d5','ВЕЙДЕНТ',('СТОМАТОЛОГИЯ','3 ЭТАЖ','ДЕТСКОЕ','ОТДЕЛЕНИЕ','2 ЭТАЖ')),
        ('tyres','#f3eddd','ШИНОМОНТАЖ',('РЕМОНТ ШИН','БАЛАНСИРОВКА','МОНТАЖ','ДЕМОНТАЖ','ПОДКАЧКА'))):
        w,h=cell(key,color)
        c='#27313a' if key in ('directory','tyres') else white
        draw.rounded_rectangle((11,11,w-12,h-12),radius=12,outline=c,width=3)
        word(head,w/2,49,w-47,26,red if key=='tyres' else c)
        draw.line((21,83,w-21,83),c,2)
        for j,line in enumerate(rows):
            big=(j in (2,4) and key=='pizza') or (j==2 and key=='flowers')
            word(line,w/2,112+j*41,min(w-48,len(line)*(24 if big else 13)),30 if big else 19,c,big)
        save(key)

    cell('no_smoking',white)
    draw.ellipse((18,18,174,174),outline=red,width=13)
    draw.line((47,117,140,117),'#121719',13)
    draw.line((62,108,62,126),white,4)
    draw.arc((54,61,95,107),174,311,fill='#1e2327',width=6)
    draw.line((31,43,151,162),red,13)
    save('no_smoking')
    cell('cctv',white)
    draw.rectangle((8,9,183,38),fill=red)
    word('ВНИМАНИЕ',96,24,126,18,white)
    draw.polygon([(33,67),(140,47),(153,83),(49,109)],fill='#282a2b')
    draw.line((97,90,102,131,152,131),'#282a2b',12)
    word('ВИДЕОНАБЛЮДЕНИЕ',96,161,157,15,'#282a2b')
    save('cctv')

    for key,no in [('pizza_no','56В'),('clinic_no','56Г'),('hyper_no','56Д'),('workshop','51 к4'),('service','56И')]:
        w,h=cell(key,'#24466a')
        draw.rounded_rectangle((10,10,w-10,h-10),radius=10,outline=white,width=3)
        word('проспект ФРУНЗЕ',w/2,h*.25,223,23,white)
        word(no,w/2,h*.635,141 if key!='workshop' else 173,h*.39,white)
        save(key)
    for i in range(6):
        key='bay'+str(i+1)
        w,h=cell(key,blue)
        draw.rounded_rectangle((9,9,w-9,h-9),radius=9,outline='#f8c93f',width=5)
        word(str(i+1),72,79,47 if not i else 68,93,white)
        save(key)
    for key,caption,bg,fg in [
            ('automatic','АВТОМАТИЧЕСКАЯ ДВЕРЬ',blue,white),
            ('staff','СЛУЖЕБНЫЙ ВХОД','#3f4b4b',white),
            ('shop','ШАШЛЫК МАШЛЫК','#221b19',yellow),
            ('clinic','СТОМАТОЛОГИЯ',white,blue),
            ('flowers_no','МИЛЛИОН РОЗ','#3c3531','#ff4245'),
            ('entry','ВХОД',blue,white)]:
        w,h=cell(key,bg)
        draw.rectangle((9,9,w-10,h-10),outline=fg,width=2)
        word(caption,w/2,h/2,min(w-42,len(caption)*39),38 if key!='automatic' else 24,fg)
        save(key)
    cell('fire',red)
    word('ПГ',112,81,140,87,white)
    save('fire')
    # Lower atlas half. The distance across a shop window does not warrant
    # individual 3D packets. Each shelf has several staggered sections in
    # the mesh. Their artwork and rails are cut from this deterministic grid.
    import random
    rng=random.Random(481261831)
    cream='#f3e0be'
    colors=['#d6402f','#ec9339','#e0c252','#32642f','#46807c','#334987','#9c2532',
            '#d5c6af','#e6d19b','#be7792','#979c57','#603e32','#ae8051','#612c53']
    def shade(color,s):
        return tuple(min(255,max(0,int(v*s))) for v in bytes.fromhex(color[1:]))

    def packet(x,b,w,h,group,tone,count):
        # Original miniature labels and product graphics. No real brands.
        y=b-h
        r=x+w
        mid=x+w//2
        label='#f4ead0' if count%3 else '#efd562'
        accent='#7e3421' if count%2 else '#254a58'
        draw.rectangle((x,y,r,b),fill=shade(tone,.46))
        if group==0:
            # Tetrahedra, cereal boxes, tubs and pull-tab tins.
            draw.rectangle((x,y,r-2,b-1),fill=tone)
            draw.rectangle((x+1,y+1,r-4,y+3),fill=shade(tone,1.22))
            draw.rectangle((x+2,y+7,r-5,y+h*.38),fill=label)
            draw.rectangle((x+4,y+10,r-7,y+12),fill=accent)
            if h>44:
                draw.ellipse((x+3,b-h*.53,r-5,b-5),fill=shade(label,.85))
                disk(mid-3,b-h*.31,w*.18,'#c45e38' if count%2 else '#719031')
                disk(mid+1,b-h*.35,w*.14,'#e7b241')
            for k in range(3):
                draw.line((x+4+k*4,y+h*.38+2,x+4+k*4,y+h*.38+4),label,2)
        elif group==1:
            # A folded bag with a darker side gusset.
            draw.polygon([(x+1,y),(r-1,y),(r-3,y+9),(r,b-6),(r-2,b),
                          (x,b),(x+2,b-9),(x+1,y+10)],fill=tone)
            draw.rectangle((x+1,y+2,r-1,y+4),fill=shade(tone,1.53))
            draw.ellipse((x+3,y+8,r-3,b-10),fill=label)
            draw.line((x+6,y+14,r-6,y+14),accent,3)
            draw.arc((x+4,b-27,r-4,b-13),12,172,fill=shade(tone,.84),width=4)
            draw.line((x+4,b-5,r-5,b-5),shade(tone,.68),2)
        else:
            # Bottle silhouette, pale highlights and wraparound foil.
            neck=max(3,w//5)
            t=y+max(8,h//4)
            draw.rectangle((x,y,r,t),fill='#302e2b')
            draw.rounded_rectangle((x,t-3,r,b),radius=max(3,w//3),fill=tone)
            draw.rectangle((mid-neck,y+3,mid+neck,t+1),fill=tone)
            draw.rectangle((mid-neck-1,y,mid+neck+1,y+5),fill=label if count%2 else accent)
            draw.rectangle((x,t+h*.19,r,b-9),fill=label)
            draw.rectangle((x+3,t+h*.19+2,r-3,t+h*.19+6),fill=accent)
            draw.line((x+3,t+3,x+3,b-4),shade(tone,1.32),2)
            draw.line((r-2,t+5,r-2,b-4),shade(tone,.66),2)
            draw.ellipse((mid-3,b-18,mid+3,b-12),fill=tone)

    def assortment(key,rows):
        w,h=cell(key,'#2c2c2a')
        for j in range(rows):
            a=GAP+round(j*(h-2*GAP)/rows)
            b=GAP+round((j+1)*(h-2*GAP)/rows)-1
            draw.rectangle((0,a,w,b),fill=shade('#433826',.78+.058*j))
            x=GAP
            while x<w-GAP-11:
                count=rng.randint(2,8)
                group=rng.randint(0,2)
                wid=rng.randint(17,22) if group==2 else rng.randint(24,42)
                ht=rng.randint(54,78) if group==2 else rng.randint(38,77)
                col=rng.choice(colors)
                for i in range(count):
                    if x>=w-GAP-11:break
                    if rng.random()>.045:
                        packet(x,b-12,wid-2,ht+rng.randint(-3,1),group,col,count)
                    x+=wid
                x+=rng.randint(1,6)
            draw.rectangle((0,b-11,w,b),fill='#736e62')
            draw.rectangle((0,b-10,w,b-8),fill='#bac0b5')
            draw.rectangle((0,b-7,w,b-2),fill='#535147')
            for i in range(18):
                x=round((i+.5)*w/18)+rng.randrange(-6,7)
                draw.rectangle((x-10,b-9,x+10,b),fill='#f1c02d' if i%3 else '#f5ead5')
                draw.line((x-8,b-7,x+6,b-7),'#473326')
                draw.line((x-6,b-4,x+2,b-4),'#4c4334',2)
            for i in range(5):
                x=GAP+round(i*(w-2*GAP)/4)
                draw.rectangle((x-2,a,x+2,b),fill='#75716a')
                draw.line((x-3,a,x-3,b),'#c0bcb1',2)
        save(key)
    for i in range(3):assortment('food'+str(i),5)
    w,h=cell('supplies','#302e2c')
    # Workshop oil jugs, small filter cartons and stacks of boxed parts.
    for j in range(4):
        b=GAP+round((j+1)*(h-2*GAP)/4)-12
        x=GAP+2
        while x<w-24:
            if (x+j*109)%7>2:
                W=rng.randrange(37,68)
                H=rng.randrange(61,107)
                col=rng.choice(['#827c6f','#335679','#85918d','#ad402e','#4a504a','#cd8d27'])
                y=b-H
                draw.rounded_rectangle((x,y+16,x+W-2,b),radius=7,fill=shade(col,.87))
                draw.rounded_rectangle((x+1,y+17,x+W-7,b-3),radius=6,fill=col)
                draw.rectangle((x+3,y+6,x+20,y+21),fill=col)
                draw.rectangle((x+1,y+4,x+22,y+10),fill='#3c3c38')
                draw.rounded_rectangle((x+W//2,y+3,x+W-5,y+29),radius=5,outline=col,width=5)
                draw.rectangle((x+5,b-36,x+W-10,b-11),fill='#cec8af')
                draw.rectangle((x+7,b-33,x+W-11,b-27),fill='#312f2c')
                draw.rectangle((x+9,b-24,x+W-13,b-20),fill=col)
            else:
                W=rng.randrange(37,66)
                for k in range(rng.randint(1,3)):
                    t=b-k*29
                    col=rng.choice(['#927b60','#ad9375','#6c756e'])
                    draw.rectangle((x+1,t-26,x+W-1,t),fill=col)
                    draw.rectangle((x+1,t-26,x+W-1,t-22),fill=shade(col,1.16))
                    draw.rectangle((x+7,t-16,x+21,t-7),fill=cream)
            x+=W+rng.randrange(1,6)
        draw.rectangle((0,b+1,w,b+9),fill='#636968')
        draw.line((0,b+1,w,b+1),'#b2b3ac',2)
    save('supplies')

    # Assorted wrapping paper, stems and shaded flower heads provide the
    # background behind the physically modelled pots, vases and bouquets.
    w,h=cell('bouquets','#424237')
    for j in range(3):
        floor=165+j*164
        draw.rectangle((0,floor-1,w,floor+4),fill='#948770')
        for x in range(29,510,56):
            draw.polygon([(x-21,floor-54),(x+22,floor-54),(x+16,floor-2),(x-15,floor-2)],fill='#8c8f84')
            draw.polygon([(x-22,floor-50),(x+21,floor-50),(x+16,floor-6),(x,floor-5)],fill='#5e635c')
            base=rng.choice([cream,'#d497a0','#a9343d','#cc3b48','#eda849','#af5c6b','#e7c8be'])
            for k in range(17):
                u=x+rng.randrange(-27,28)
                v=floor-rng.randrange(83,140)
                draw.line((x+k-8,floor-51,u,v),'#6d8157',2)
                draw.polygon([(u,v+14),(u-8,v+4),(u+3,v+7),(u+4,v+19)],fill='#7a944c')
                disk(u,v,rng.randrange(6,11),shade(base,rng.uniform(.65,1.03)))
                disk(u+2,v-3,4,shade(base,1.27))
                disk(u-1,v,3,shade(base,.58))
    save('bouquets')
    path.parent.mkdir(parents=True,exist_ok=True)
    sheet.save(path)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('destination',type=Path)
    make(parser.parse_args().destination)
