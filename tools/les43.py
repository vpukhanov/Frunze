"""ТЦ Лес, Фрунзе 43/30. See les43_references.md for the evidence and survey.

Exec alongside tools/model.py for Blender. The survey can also import this file
in regular Python. Elevation numbers follow the returned counterclockwise ring.
"""

def les43_footprint():
    """Local metres, rear, north-west, avenue, then the side at the bus stop."""
    return [[-44.558,395.716],[-64.859,427.364],
            [-89.605,411.491],[-69.305,379.842]]


def les43_building(b):
    if b.get('id') != 169317857:
        return None

    from math import atan2, cos, dist, pi, sin
    from pathlib import Path
    import bpy

    f = Form()
    # Also support a stand-alone preview with a pre-survey world.json.
    p = b.get('outline') or les43_footprint()
    if len(p)!=4 or abs(dist(p[2],p[3])-37.6)>.01:
        p = les43_footprint()
    pave, store, belt, roof = .128, 3., 4.20, 11.64
    panel, box, face = f.panel, f.box, f.face
    paint, glass, lamp, metal = 13, 14, 16, 19
    base, joint, rim = '30353b','11161b','191f25'
    slate, chalk, zinc = '394149','d4d4cf','aaaead'
    white, sign, pale = 'e2e2db','fbf9ed','c7cdca'
    pink, red, gold = 'da1661','cd292e','ffcb17'
    lengths = [dist(p[i],p[(i+1)%4]) for i in range(4)]

    def edge(i):
        a,b = p[i],p[(i+1)%4]
        f.frame(*a,atan2(b[1]-a[1],b[0]-a[0]),pave)
        return lengths[i]

    def disk(x,y,z,r,c,n=16):
        face([(x+r*cos(i*2*pi/n),y,z+r*sin(i*2*pi/n)) for i in range(n)],c,paint)

    def reveal(a,b,z,h,depth,wall=rim,y=0):
        # Actual negative space. Floor, soffit and jambs face the opening.
        t,u = z+h,y+depth
        for q in ([(a,y,z),(b,y,z),(b,u,z),(a,u,z)],
                  [(a,y,t),(a,u,t),(b,u,t),(b,y,t)],
                  [(a,y,z),(a,u,z),(a,u,t),(a,y,t)],
                  [(b,u,z),(b,y,z),(b,y,t),(b,u,t)]):
            face(q,wall,metal)

    def joints(a,b,src):
        """Split a horizontal strip around window or door openings."""
        x=a
        for l,r in sorted(src):
            if l>x+.001:
                yield x,min(l,b)
            x=max(r,x)
        if x<b-.001:
            yield x,b

    def casing(a,b,z,t,c,apertures=(),step=1.2,seam=joint,y=0):
        # Broad planes stay continuous. The joints never cross an opening.
        cuts=sorted({z,t,*[k for _,_,u,v in apertures for k in (u,v) if z<k<t]})
        for bottom,top in zip(cuts,cuts[1:]):
            gaps=[(l,r) for l,r,u,v in apertures if u<top and v>bottom]
            for l,r in joints(a,b,gaps):
                panel((l+r)/2,y,bottom,r-l,top-bottom,c,paint)
        for j in range(1,round((b-a)/step)):
            x=a+(b-a)*j/round((b-a)/step)
            for i,k in joints(z,t,[(m,n) for l,r,m,n in apertures if l<x<r]):
                panel(x,y-.007,i,.015,k-i,seam)
        for j in range(1,round((t-z)/.6)):
            h=z+(t-z)*j/round((t-z)/.6)
            for l,r in joints(a,b,[(l,r) for l,r,m,n in apertures if m<h<n]):
                panel((l+r)/2,y-.009,h-.007,r-l,.014,seam)

    def opening(a,b,z,t,cols=1,tint='506374',aluminium=pale,depth=.118):
        """Recessed powder-coated perimeter, drained sill and dark inner seal."""
        x=(a+b)/2
        w=b-a
        reveal(a,b,z,t-z,depth,'30363b')
        panel(x,depth,z,w,t-z,joint)
        for x0 in (a+.043,b-.043):
            box(x0,depth-.039,z,.076,.077,t-z,aluminium,metal,11)
        for h in (z+.038,t-.038):
            box(x,depth-.039,h-.038,w-.159,.077,.076,aluminium,metal,49)
        if cols==1:
            panel(x,depth-.008,z+.095,w-.19,t-z-.190,tint,glass)
            panel(x,depth-.015,t-.164,w-.18,.025,'34454d')
        else:
            leaf=(w-.13)/cols
            for j in range(cols):
                u=a+.065+(j+.5)*leaf
                panel(u,depth-.008,z+.084,leaf-.025,t-z-.168,
                      ('405660','536365','535e5d','6a7371','475b65')[j],glass)
                panel(u,depth-.019,z+.083,leaf-.024,.336,'424b4a',glass)
                panel(u,depth-.014,t-.234,leaf-.023,.153,'343d3f',glass)
            for j in range(1,cols):
                box(a+.065+leaf*j,depth-.037,z+.072,.054,.071,t-z-.144,aluminium,metal,11)
        box(x,depth/2-.037,z-.018,w+.037,depth+.086,.044,pale,metal,59)

    def window_band(L,z,t,centres,slabs):
        spaces=[(x-.545,x+.545) for x in centres]
        for a,b in joints(0,L,spaces):
            panel((a+b)/2,0,z,b-a,t-z,slate,paint)
            for j in range(1,4):
                panel((a+b)/2,-.006,z+j*(t-z)/4,b-a,.012,'303842')
        for x in slabs:
            if all(abs(x-w)>.70 for w in centres):
                panel(x,-.012,z,.154,t-z,'333b42',metal)
        tints=('526679','647d8a','263743','8e999c','425460','758087','496273','304350')
        for j,(a,b) in enumerate(spaces):
            opening(a,b,z,t,1,tints[(j+int(z))%len(tints)],white)

    def upper_wall(i):
        L=edge(i)
        # The 2024 construction view has a blank upper front. By 2025 only
        # the western group was opened on its top band. Eight on each SE row.
        se=(3.60,6.81,9.89,12.96,16.02,19.06,22.09,27.28)
        nw=(7.76,10.23,20.50,23.36,26.25)
        lower=((),nw,(),se)[i]
        upper=((),nw,(7.83,11.99,14.97,17.93,22.16),se)[i]
        slabs=([.15,6.35,12.55,18.80,25.05,31.25,L-.15] if i%2==0
               else [.15,4.97,10.96,16.89,22.93,L-.15])
        for z,t in ((belt,5.56),(7.54,8.88),(10.82,roof)):
            panel(L/2,0,z,L,t-z,chalk,paint)
            panel(L/2,-.006,(t+z)/2,L,.014,'b6b9b7',metal)
            for x in slabs:
                panel(x,-.012,z,.154,t-z,'c4c7c5',metal)
        window_band(L,5.56,7.54,lower,slabs)
        window_band(L,8.88,10.82,upper,slabs)
        box(L/2,.07,roof-.054,L+.042,.215,.092,'b4b8b7',metal)
        panel(L/2,.164,roof-.34,L,.29,'767e7e',metal,reverse=True)

    def door(x,w,h,c,leaves=2,transom=0,opaque=0,y=0,tint='434f54'):
        """A glazed outward door held just behind its jambs."""
        a=x-w/2
        reveal(a,a+w,0,h,.119,base,y)
        panel(x,y+.116,0,w,h,c,metal)
        if transom:
            panel(x,y+.099,h-transom+.036,w-.12,transom-.088,tint,glass)
        leaf=(w-.092)/leaves
        for j in range(leaves):
            u=a+.046+(j+.5)*leaf
            panel(u,y+.096,.024,leaf-.008,h-transom-.059,'373d3d')
            panel(u,y+.086,.041,leaf-.026,h-transom-.089,c,metal)
            panel(u,y+.079,.139+opaque,leaf-.168,h-transom-.283-opaque,tint,glass)
            if not opaque:
                panel(u,y+.064,.742,leaf-.137,.074,c,metal)
            bar = u+(1 if j==0 and leaves==2 else -1)*(leaf/2-.096)
            box(bar,y+.026,.908,.034,.064,.328,'b9bdbb',metal)
        box(x,y+.055,.004,w,.165,.033,'a1a7a6',metal)

    def steel_door(x,w,h,c):
        reveal(x-w/2,x+w/2,0,h,.09)
        panel(x,.084,0,w,h,'686d72')
        panel(x,.073,.025,w-.062,h-.054,c,metal)
        box(x+w/2-.142,.046,.936,.152,.077,.033,joint,metal)

    def canopy(a,b,depth,bottom=2.82):
        x,w=(a+b)/2,b-a
        box(x,-depth/2,bottom,w,depth,.34,'22282e',metal,59)
        box(x,-depth-.012,bottom,w+.024,.041,.046,'0d1317',metal,59)
        box(x,-depth/2,bottom+.339,w+.034,depth+.045,.034,'545a5d',metal,31)
        for j in range(1,round(w/1.27)):
            panel(a+w*j/round(w/1.27),-depth-.009,bottom+.049,.015,.27,joint)
        for x in (a+.57,b-.57):
            box(x,-depth*.55,bottom-.034,.187,.189,.036,'fbf5d9',lamp,47)

    def ac(x):
        y,z=-.351,4.52
        for s in (-.368,.368):
            box(x+s,-.273,z-.063,.045,.593,.066,zinc,metal,59)
            f.tube((x+s,-.021,z-.283),(x+s,-.503,z-.056),.022,zinc,metal,4)
        box(x,y,z,1.054,.43,.807,'c2c3b9',metal)
        disk(x-.11,y-.221,z+.399,.336,'575d5e',20)
        disk(x-.11,y-.229,z+.399,.094,'9c9f9a',12)
        for j in range(-4,5):
            panel(x-.11,y-.235,z+.397+j*.069,2*(.325**2-(j*.069)**2)**.5,.014,'878b87',metal)
        for j in range(6):
            panel(x+.355,y-.223,z+.16+.082*j,.13,.018,'8d908b')
        for s in (-1,1):
            for j in range(4):
                box(x+s*.528,y-.122+j*.078,z+.121,.007,.041,.558,'595f5d',metal,10)

    # Real letter shapes using the existing OFL typeface. Keep channel returns
    # only on large signs, otherwise a single shallow face suffices at distance.
    path=Path(__file__).resolve().parents[1]/'Unity/Frunze/Assets/Frunze/Fonts/ManropeBold.ttf'
    font=bpy.data.fonts.load(str(path),check_existing=True)
    def word(text,x,y,z,w,h,c=sign,depth=0):
        shape=bpy.data.curves.new('Les type','FONT')
        shape.font=font
        shape.body=text
        shape.resolution_u=1
        shape.extrude=.04 if depth else 0
        obj=bpy.data.objects.new('Les type',shape)
        bpy.context.scene.collection.objects.link(obj)
        try:
            bpy.context.view_layer.update()
            mesh=obj.to_mesh()
            a,b,d=[min(v.co[j] for v in mesh.vertices) for j in range(3)]
            W,H,D=obj.dimensions
            coords=[(x+((u-a)/W-.5)*w, y+depth*(1-(s-d)/(D or 1)), z+(v-b)*h/H)
                    for u,v,s in (vt.co for vt in mesh.vertices)]
            for poly in mesh.polygons:
                if poly.normal.z<-.95 or poly.area<1e-8:
                    continue
                front=poly.normal.z>.95
                face([coords[j] for j in poly.vertices],c if front else '65585b',lamp if front else metal)
        finally:
            obj.to_mesh_clear()
            bpy.data.objects.remove(obj,do_unlink=True)
            bpy.data.curves.remove(shape)

    def fascia(a,b,c,breaks):
        casing(a,b,store,belt,c,step=1.18,seam='a3204d' if c==pink else 'a82529',y=-.054)
        box((a+b)/2,-.025,store,b-a,.063,.033,'791732',metal,32)
        box((a+b)/2,-.026,belt-.015,b-a,.082,.029,'949292',metal,19)
        for l,r in joints(a,b,breaks):
            box((l+r)/2,-.095,3.226,r-l,.098,.056,'f6e7e5',lamp,59)
        for j in range(int((b-a)/3.2)):
            x=a+.83+3.2*j
            box(x,-.083,4.20,.173,.155,.065,'888c90',metal,59)

    def mark(x):
        # Individually set initial and an open box, without importing a mark.
        word('М',x,-.182,3.432,.324,.326)
        for s in (-1,1):
            box(x-.051*s,-.129,3.56+.309*s,.555,.099,.075,sign,lamp,59)
            box(x-.293*s,-.129,3.431+.138*s,.075,.099,.329,sign,lamp,59)

    def fix(x):
        for z in (4.685,5.02):
            box(x,-.069,z,3.44,.115,.038,'7f8588',metal,59)
        disk(x-1.445,-.146,4.88,.329,'145778')
        disk(x-1.445,-.155,4.88,.284,'81b94a')
        disk(x-1.445,-.161,4.88,.217,white)
        word('F',x-1.445,-.176,4.74,.19,.279,'235075')
        word('FIX',x-.424,-.192,4.56,1.246,.66,sign,.089)
        word('price',x+.948,-.178,4.77,1.388,.416)
        for j in range(3):
            disk(x+.686+j*.358,-.176,4.68,.109,sign,12)

    # Lower wall. Upstands run down past the raised external paving.
    for i in range(4):
        upper_wall(i)
        L=lengths[i]
        panel(L/2,.009,-.20,L,.209,'747675',5)

    # Frunze Avenue, facing southwest. West to east.
    L=edge(2)
    west,side=.49,1.43
    for u,c in ((0,pink),(L,red)):
        box(u,-.024,store,.109,.072,belt-store,c,paint,59)
    mouth=L-.49
    jamb=mouth-3.44
    cuts=[(13.47,15.94,.562,2.795),(16.,23.16,0,2.85),(24.95,25.94,0,2.48),(jamb,mouth,0,store)]
    casing(0,L,0,store,base,cuts)
    opening(13.47,15.94,.562,2.795,3,'435b5e')
    door(25.445,.99,2.48,white,1,.38,.22)
    for j,col in enumerate(('905437','5d7942','a77444')):
        panel(25.445,.066,.464+j*.28,.65,.222,col)
    for x in (28.84,29.48):
        f.tube((x,0,1.15),(x,-.094,1.15),.046,'7c6e5b',metal,8,caps=True)
    fascia(0,L,pink,[(5.,13.59),(25.8,30.53)])
    word('МАГНИТ',7.011,-.169,3.379,3.573,.482,sign,.104)
    mark(9.289)
    word('КОСМЕТИК',11.59,-.169,3.379,3.69,.482,sign,.104)
    mark(26.247)
    word('МАГНИТ',28.609,-.169,3.374,3.694,.485,sign,.104)
    fix(L-2.343)
    word('СЛЕТАТЬ',32.82,-.102,8.059,2.13,.293,'2480c1')
    word('LET’S FLY',35.0,-.102,8.059,1.818,.293,'db693b')
    word('ТУРЫ',36.68,-.102,8.059,1.30,.293,'289fbb')
    box(32.662,-.018,2.675,.929,.056,.296,'2b739b',paint,59)
    panel(32.95,-.052,2.703,.295,.238,white)
    word('43',32.954,-.058,2.738,.223,.158,'145684')
    word('ФРУНЗЕ',32.505,-.058,2.823,.467,.087)
    word('ЧИЖИК',2.438,-.116,4.576,2.657,.437,gold,.101)
    # Projecting circular blade and its two mounting arms at the NW corner.
    for z in (4.637,4.941):
        box(.435,-.362,z,.063,.717,.061,joint,metal)
    f.tube((.367,-.701,4.79),(.503,-.701,4.79),.349,'275d76',paint,16,caps=True)
    f.tube((.36,-.701,4.79),(.51,-.701,4.79),.277,'a6bb64',paint,16,caps=True)

    # Arena stair enclosure. Its west return, not the broad graphic wall, is
    # where the club's street door is located. No photographs on the banner.
    canopy(15.66,26.36,1.82)
    box(19.58,-.77,0,7.16,1.54,2.835,base,paint,3)
    panel(19.58,-1.548,.046,7.074,2.742,'211f29')
    for j,(color,z) in enumerate((('632140',.12),('aa2365',.57),('ca467d',1.22))):
        face([(16.078,-1.558-j*.004,z),(16.89,-1.558-j*.004,z),
              (19.52-j*.35,-1.558-j*.004,2.708),(18.641-j*.35,-1.558-j*.004,2.708)],color)
    word('ARENA',20.925,-1.594,1.089,3.576,.543)
    word('КОМПЬЮТЕРНЫЙ КЛУБ',20.925,-1.594,.789,3.257,.161,'d1c8c7')
    word('ARENA',18.606,-.118,4.81,2.825,.473,sign,.109)
    word('КОМПЬЮТЕРНЫЙ КЛУБ',18.606,-.061,4.558,2.932,.157)
    word('ШАУРМА',25.065,-1.871,2.91,1.473,.197,'f02f38')
    u,v,_=f.pos(16,0,0)
    f.frame(u,v,atan2(f.s,f.c)-pi/2,pave)
    casing(0,1.54,0,2.82,base,[(.209,1.257,0,2.193)],step=.77)
    door(.733,1.048,2.193,white,1,0,.537,tint='20282c')
    word('ARENA',.733,.062,1.545,.518,.098)
    box(.727,-.054,2.44,.117,.147,.084,'979796',metal)

    # Main entrance wraps around the masonry corner pier. The open side of
    # the recess is visible from the bus approach.
    edge(2)
    x=(jamb+mouth)/2
    face([(jamb,0,0),(L,0,0),(L,side,0),(jamb,side,0)],'a5a296',5)
    face([(jamb,0,store),(jamb,side,store),(L,side,store),(L,0,store)],'464749',metal)
    face([(jamb,0,0),(jamb,side,0),(jamb,side,store),(jamb,0,store)],base,paint)
    face([(mouth,west,0),(mouth,0,0),(mouth,0,store),(mouth,west,store)],base,paint)
    panel((L+mouth)/2,west,0,L-mouth,store,base,paint,reverse=True)
    panel((L+jamb)/2,side,0,L-jamb,store,'515d5d',glass)
    # Side lite, the upright returns of the inner vestibule and the metal
    # transom seen through the outer pair of sliding doors.
    face([(mouth,west,0),(mouth,side,0),(mouth,side,store),(mouth,west,store)],'364748',glass)
    face([(mouth-.018,side,.05),(mouth-.018,west,.05),(mouth-.018,west,store),
          (mouth-.018,side,store)],'344540',glass)
    for h in (.045,2.196,2.677):
        box(mouth,(west+side)/2,h,.061,side-west,.055,zinc,metal,59)
    for u in (x-.605,x+.605):
        panel(u,side-.018,.118,.028,1.813,'878d86',glass)
    panel(x,side-.017,.097,1.683,.268,'697170',glass)
    panel(x,side-.02,1.917,1.677,.029,'828681',glass)
    panel(x,side-.015,2.565,3.308,.042,'b2ac8c',glass)
    for u in (x-.377,x+.377):
        panel(u,side-.027,2.063,.516,.035,'a29d89',glass)
    panel((L+mouth)/2,side-.012,0,L-mouth,store,base,paint)
    for a in (jamb+.051,x-.828,x,x+.828,mouth-.052):
        box(a,side-.044,.026,.049,.075,2.956,'bbbdb7',metal,11)
    for z in (.041,2.196,2.678,2.93):
        box(x,side-.051,z,mouth-jamb,.078,.054,'bcbdb8',metal,59)
    for s,c in ((-1,pink),(1,red)):
        box(x+s*1.094,side-.125,0,.527,.171,2.29,c,paint,59)
        box(x+s*.679,side-.124,2.209,1.358,.17,.163,c,paint,59)
        disk(x+s*.406,side-.098,1.234,.064,'f8cf30',12)
        word('М',x+s*1.094,side-.225,1.704,.274,.227)
        for j,w in enumerate((.376,.268,.344)):
            panel(x+s*1.094,side-.223,1.579-.074*j,w,.021,white)
    box(x,side-.194,2.173,.11,.089,.073,joint)
    box(x,.832,2.937,1.819,.102,.069,'ffedc9',lamp)
    # Narrow trim covers join the red and magenta sign bands.
    box(L+.021,-.026,store,.076,.067,belt-store,'c5293f',paint,59)

    # Leskova elevation. The dark utility end past the red fascia and the
    # projection of each of the three wall condensers are visible from the stop.
    L=edge(3)
    casing(0,L,0,store,base,[(west,side,0,store),(5.74,7.52,0,2.687),
                             (11.95,16.81,.397,2.70),(25.32,25.89,1.31,2.12)])
    door(6.63,1.78,2.687,white,2,.485)
    opening(11.95,16.81,.397,2.70,5,'465b60')
    opening(25.32,25.89,1.31,2.12,1,'243039',rim)
    fascia(0,23.73,red,[(3.69,9.38),(12.49,17.70)])
    casing(23.73,L,store,belt,base)
    mark(4.202)
    word('КОСМЕТИК',6.993,-.171,3.365,4.437,.49,sign,.108)
    mark(13.072)
    word('МАГНИТ',15.532,-.171,3.365,3.846,.49,sign,.108)
    fix(2.36)
    for x in (9.45,15.49,21.46):
        ac(x)

    # NW frontage at No. 41, last checked in a June 2026 storefront image.
    L=edge(1)
    casing(0,L,0,store,base,[(4.80,6.09,0,2.112),(7.54,9.083,0,2.533),
                             (10.16,11.36,0,2.171),(27.34,28.84,0,2.511)])
    door(5.445,1.29,2.112,gold,1,tint='565b54')
    panel(5.068,.069,.115,.077,1.914,gold,metal)
    door(8.3115,1.543,2.533,white,2,.408,.555)
    steel_door(10.76,1.2,2.171,'c9c8c1')
    door(28.09,1.50,2.511,white,2,.366,.463)
    fascia(0,14.85,pink,[(5.402,10.31)])
    fascia(14.85,L,red,[(21.41,26.59)])
    mark(5.918)
    word('КОСМЕТИК',8.345,-.174,3.364,3.864,.477)
    mark(21.884)
    word('МАГНИТ',23.982,-.174,3.364,3.236,.477)
    panel(25.997,-.181,3.578,.537,.068,sign,lamp)
    face([(26.162,-.193,3.395),(26.506,-.193,3.615),(26.162,-.193,3.824)],sign,lamp)
    word('ЧИЖИК',8.256,-.128,4.566,2.636,.459,gold)
    disk(6.52,-.108,4.796,.315,gold)
    disk(6.52,-.117,4.796,.182,rim)
    canopy(4.598,9.28,1.136)
    canopy(27.018,L,.93)
    box(6.87,-.027,1.176,1.08,.068,.548,'d9dacf',paint,59)
    panel(6.87,-.068,1.346,1.035,.158,'43806b')
    panel(9.715,-.024,1.041,.504,.781,'dfb340',paint)
    ac(26.181)

    # Rear service access is weakly documented. Retain simple closed finishes.
    L=edge(0)
    casing(0,L,0,belt,base,[(4.876,7.88,0,2.94),(13.28,14.46,0,2.226)])
    reveal(4.876,7.88,0,2.94,.148)
    panel(6.378,.143,0,3.004,2.94,'878985',metal)
    for j in range(17):
        panel(6.378,.131,.106+.164*j,2.995,.016,'5c6060',metal)
    steel_door(13.87,1.18,2.226,'767b7c')

    # Membrane and service masses. Use only silhouettes corroborated by
    # the oblique stop views and the footprint visible in the aerial survey.
    W=edge(2)
    D=lengths[3]
    deck=roof-.325
    face([(0,0,deck),(W,0,deck),(W,D,deck),(0,D,deck)],'a9a9a0',5)
    for j in range(1,16):
        box(W*j/16,D/2,deck+.004,.025,D-.339,.004,'959790',5,16)
    X,Y,H=W-12.16,D-5.79,roof+2.827
    box((X+W)/2-.051,(Y+D)/2-.037,deck,W-X-.076,D-Y-.042,H-deck,'45494c',metal,29)
    box((X+W)/2-.033,(Y+D)/2-.021,H,W-X+.081,D-Y+.098,.088,'8a8d87',metal,31)
    for x,w,y,d,h in ((28.63,1.159,17.83,1.387,1.905),(30.13,.878,18.11,1.046,1.076)):
        box(x,y,deck,w,d,.192,'666d6c',metal,31)
        box(x,y,deck+.19,w-.142,d-.131,h,'939c9e',metal,31)
        box(x,y,deck+.18+h,w,d,.126,'737f81',metal,31)
    # Sight lines to the two narrow zinc shafts converge close to the SE
    # edge, separate from the broader low cluster visible in the roof survey.
    for x,y,w,d,h in ((35.015,16.751,1.03,1.056,3.622),
                      (35.837,19.078,.858,.838,3.035)):
        box(x,y,deck,w+.153,d+.116,.178,'60676a',metal,31)
        box(x,y,deck+.176,w,d,h-.176,'8c989d',metal,31)
        box(x,y,deck+h-.063,w+.06,d+.062,.095,'565e63',metal,31)
        for z in (deck+.88,deck+1.986,deck+h-.507):
            box(x,y,z,w+.03,d+.03,.042,'697478',metal,15)
        box(x+w/2+.008,y,deck+.572,.026,.027,h-.681,'696f71',metal,11)
    box(35.321,17.937,deck+.232,1.039,3.543,1.474,'a7aeae',metal,31)
    box(35.313,17.974,deck+1.68,1.101,3.575,.086,'858d90',metal,31)
    for x,y,h in ((20.97,4.986,1.521),(22.28,21.42,1.15),(30.27,9.21,1.83)):
        f.tube((x,y,deck),(x,y,deck+h),.114,'aab4b4',metal,8)
        f.tube((x,y,deck+h),(x,y,deck+h+.106),.198,'424b4e',metal,10,caps=True)
    x,y=W-1.162,Y-.928
    box(x,y,deck,1.062,.775,1.314,'929795',metal,31)
    for u in (x-.296,x+.296):
        f.tube((u,y,deck+1.32),(u,y,H-.356),.059,'3a4345',metal,7)
        f.tube((u,y,H-.356),(u,Y,H-.356),.059,'3a4345',metal,7)
    edge(3)
    casing(Y,D-.016,deck,H,'393e41',[(26.63,27.78,roof+.553,roof+2.30)],
           step=1.16,seam='2e3337',y=.089)
    reveal(26.63,27.78,roof+.553,1.747,.09,rim,.089)
    panel(27.205,.176,roof+.553,1.15,1.747,joint,metal)
    panel(27.205,.166,roof+.623,1.004,1.608,'587487',glass)
    f.frame()
    return f
