"""Five Frunze Avenue commercial and workshop sites. See shops_evidence.md."""
from math import atan2, cos, dist, sin, pi, sqrt, ceil
from pathlib import Path
from details import span, square_frame, strip, louvre, ENAMEL, FRAME, GALVANISED, TAR

TYRE, GARAGE, MARKET, PIZZA, CLINIC = 118481774,364446968,481261831,894952980,1495438872
WAYS={TYRE,GARAGE,MARKET,PIZZA,CLINIC}

from functools import lru_cache
import bpy
import shop_signs

# Tags are the single byte that the district importer stores in mesh colour alpha.
INK, ROOM, FLOOR, WOOD, CASSETTE, ALLOY, SIDING, CLEAR, DARK, FROST, AWNING, PAVING, LIGHT, PROFILE, PORCELAIN, POLYMER = range(44,60)
FINISHES={INK:'Printed enamel',ROOM:'Interior finish',FLOOR:'Interior floor',WOOD:'Oiled timber',
          CASSETTE:'Enamelled cassette',ALLOY:'Brushed aluminium',SIDING:'Shiplap',
          CLEAR:'Clear glass',DARK:'Solar glass',FROST:'Obscured glass',AWNING:'Blue canopy',
          PAVING:'Entrance granite',LIGHT:'Light diffuser',PROFILE:'Standing seam roof',
          PORCELAIN:'Porcelain facing',POLYMER:'Roller blind'}
RIM='34393e'
GASKET='181f24'
SILVER='b7bcbd'
RUBBER='303436'
WHITE='ecebe8'


def tint(c,scale=1):
    if isinstance(c,str):c=bytes.fromhex(c)
    return tuple(max(0,min(255,round(value*scale))) for value in c)


def frame(s,d,g,b,i):
    span(g,b,i)
    span(d,b,i)
    return span(s,b,i)


def plate(s,x,y,z,w,h,key):
    """Coordinates are centre, street plane, bottom."""
    a=x-w/2
    b=x+w/2
    s.face([(a,y,z),(b,y,z),(b,y,z+h),(a,y,z+h)],'ffffff',INK,
           [shop_signs.uv(key,u,v) for u,v in ((0,0),(1,0),(1,1),(0,1))])


def badge(s,x,y,z,r,key):
    s.tube((x,y+.133,z),(x,y+.012,z),r,'414746',ALLOY,36,caps=True)
    ring=[(cos(i*pi/18),sin(i*pi/18)) for i in range(36)]
    s.face([(x+r*u,y,z+r*v) for u,v in ring],'ffffff',INK,
           [shop_signs.uv(key,.5+.5*u,.5+.5*v) for u,v in ring])


def notice(d,x,y,z,w,h,key):
    strip(d,x,y,z,w+.037,h+.037,.035,'706f69',ALLOY)
    plate(d,x,y-.022,z+.018,w,h,key)


@lru_cache(maxsize=1)
def typeface():
    path=Path(__file__).resolve().parents[2]/'Unity/Frunze/Assets/Frunze/Fonts/ManropeBold.ttf'
    return bpy.data.fonts.load(str(path),check_existing=True)


def letters(s,line,x,y,z,w,h,c,side='6c6864',depth=.088,lean=0,back=None):
    """Use Blender's font tessellator with the project's OFL typeface.
    Physical channel returns stay visible at grazing angles. The unlit
    rear is omitted where the letters attach to a continuous spandrel.
    """
    curve=bpy.data.curves.new('Manrope sign','FONT')
    curve.font=typeface()
    curve.size=1
    curve.resolution_u=2
    curve.body=line
    curve.extrude=.05
    obj=bpy.data.objects.new('Raised letters',curve)
    bpy.context.scene.collection.objects.link(obj)
    try:
        bpy.context.view_layer.update()
        me=obj.to_mesh()
        a,b,t=[min(v.co[i] for v in me.vertices) for i in range(3)]
        width,height,thickness=obj.dimensions
        def pos(v):
            u,j,k=v.co
            return x+w*((u-a)/width-.5)+lean*((j-b)/height-.5),y+depth*(1-(k-t)/thickness),z+h*(j-b)/height
        coords=[pos(v) for v in me.vertices]
        for poly in me.polygons:
            if poly.area<.00000001:continue
            if poly.normal.z<-.99:
                if back:s.face([coords[i] for i in poly.vertices],back,ALLOY)
                continue
            front=poly.normal.z>.99
            s.face([coords[i] for i in poly.vertices],c if front else side,LIGHT if front else FRAME)
    finally:
        obj.to_mesh_clear()
        bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.curves.remove(curve)


def wall(s,L,h,c,k,holes=(),z0=.08,depth=0,maxsize=2.13):
    """Close an elevation except for rectangular windows or actual recesses.
    Holes are left, right, bottom, top. Wall panels always retain metric UVs.
    """
    cuts=[(max(a,0),min(b,L),max(u,z0),min(v,h)) for a,b,u,v in holes]
    levels=sorted({h,z0,*[j for a,b,u,v in cuts for j in (u,v)]})
    assert levels[0]==z0 and levels[-1]==h,(L,h,levels)
    for low,high in zip(levels,levels[1:]):
        if high-low<.0001:continue
        voids=sorted([(a,b) for a,b,u,v in cuts if u<=low and v>=high]+[(L,L)])
        x=0
        for a,b in voids:
            if a>x+.0001:
                nx=max(1,ceil((a-x)/maxsize))
                ny=max(1,ceil((high-low)/maxsize))
                for i in range(nx):
                    for j in range(ny):
                        s.panel(x+(a-x)*(i+.5)/nx,depth,low+(high-low)*j/ny,
                                (a-x)/nx,(high-low)/ny,c,k)
            x=max(b,x)


def recess(s,x,z,w,h,y0,y1,c,k=FRAME):
    """Four inner faces only, with the normals pointing into the opening."""
    a,b=x-w/2,x+w/2
    for j,t in enumerate((a,b)):
        corners=[(t,y0,z),(t,y1,z),(t,y1,z+h),(t,y0,z+h)]
        st=[(y0,z),(y1,z),(y1,z+h),(y0,z+h)]
        if j:corners.reverse();st.reverse()
        s.face(corners,c,k,st)
    for j,t in enumerate((z,z+h)):
        corners=[(a,y0,t),(b,y0,t),(b,y1,t),(a,y1,t)]
        if j:corners.reverse()
        s.face(corners,c,k)


def modules(s,x,y,z,w,h,c,nx,ny,gap=.017,tag=CASSETTE,back='353e46'):
    """Individually weathered panels with fine, recessed dark joints."""
    s.panel(x,y+.021,z,w,h,back)
    for i in range(nx):
        for j in range(ny):
            scale=.968+.054*((i*41+j*7+i*j*61+int(x*8))%19)/18.
            s.panel(x+w*((i+.5)/nx-.5),y,z+h*j/ny+gap/2,w/nx-gap,h/ny-gap,tint(c,scale),tag)


def pier(s,x,y,z,w,h,c,d=.18,k=6):
    strip(s,x,y,z,w,h,d,c,k)


def footing(s,b,top=.12,c='756e66'):
    for i in range(len(b['outline'])):
        L=span(s,b,i)
        s.box(L*.5,.071,-1.15,L,.163,1.15+top,c,5,27)


def coping(s,d,L,H,c='56585a',lip=.31,rail=False):
    strip(s,L/2,.086,H-lip-.02,L,lip+.025,.191,c,FRAME)
    strip(s,L/2,.06,H-.025,L+.077,.073,.316,tint(c,1.28),ALLOY)
    for y in (-.092,.213):
        strip(d,L/2,y,H-.082,L+.052,.068,.015,tint(c,1.12),ALLOY)
    n=ceil(L/2.67)
    for j in range(n):
        x=(j+.12)*L/n
        d.box(x,.06,H+.045,.041,.343,.02,'7d8589',ALLOY,31)
    if rail:
        for j in range(n+1):
            strip(s,j*L/n,.076,H+.012,.046,.694,.05,'44484b')
            d.box(j*L/n,.072,H+.052,.134,.149,.048,'454648',19,31)
        for z in (.382,.705):strip(s,L/2,.072,H+z,L+.054,.032,.038,'43484d')


def flat(s,b,h,c='8a8279',origin=0):
    """Mapped outline, one UV frame shared across nonconvex deck triangles."""
    P=b['outline']
    s.frame()
    start=len(s.faces)
    s.roof(P,h,c)
    a,e=P[origin],P[(origin+1)%len(P)]
    dx,dy=(e[0]-a[0])/dist(a,e),(e[1]-a[1])/dist(a,e)
    for i in range(start,len(s.faces)):
        s.tags[i]=TAR
        for k in s.faces[i]:
            x,y,z=s.verts[k]
            s.uv[k]=((x-a[0])*dx+(y-a[1])*dy,(y-a[1])*dx-(x-a[0])*dy)


def pane(g,x,y,z,w,h,tag=CLEAR,seed=0):
    u=x-w*.5
    v=x+w*.5
    phase=(seed*31+round(17*x)+round(29*z))%47
    # Independent tint/flatness per manufactured sheet. UVs are normalised
    # for a perimeter seal, condensation and edge roll in the glass shader.
    c=(171+phase,191+(phase*13)%42,192+(phase*9)%45)
    g.face([(u,y,z),(v,y,z),(v,y,z+h),(u,y,z+h)],c,tag,[(0,0),(1,0),(1,1),(0,1)])


def glazed(s,d,g,x,y,z,w,h,n,breaks=(),tone=RIM,k=CLEAR,width=.066):
    """The glass surface sits between two physical glazing beads."""
    rows=[0,*breaks,h]
    assert rows==sorted(rows) and len(rows)==len(set(rows)),(z,h,breaks)
    step=w/n
    for i in range(n):
        for j,(a,b) in enumerate(zip(rows,rows[1:])):
            pane(g,x+step*(i-(n-1)*.5),y,z+a,step,b-a,k,i*5+j)
    for i in range(n+1):
        u=x+w*(i/n-.5)
        strip(s,u,y+.012,z,width,h,.136,tone,FRAME)
        strip(d,u,y-.048,z+.008,width+.024,h-.016,.011,GASKET,FRAME)
        strip(d,u,y-.061,z,width*.69,h,.012,tint(tone,1.27),ALLOY)
    for j in rows:
        u=z+j
        strip(s,x,y+.002,u-width*.48,w+width,width,.144,tone,FRAME)
        strip(d,x,y-.064,u-width*.64,w+.026,width*1.27,.009,GASKET,FRAME)
        strip(d,x,y-.072,u-width*.38,w+width*.71,width*.75,.014,tint(tone,1.25),ALLOY)


def indoor(s,x,y,z,w,h,depth,c='968779',side='877e71',floor='867d71',ceiling='938e82'):
    """A shallow real room behind the aperture. The front stays open.
    The side walls, floor and ceiling always meet even at grazing angles.
    """
    a,b=x-w*.5,x+w*.5
    s.panel(x,y+depth,z,w,h,c,ROOM)
    for j,t in enumerate((a,b)):
        corners=[(t,y,z),(t,y+depth,z),(t,y+depth,z+h),(t,y,z+h)]
        if j:corners.reverse()
        s.face(corners,side,ROOM)
    s.face([(a,y,z),(b,y,z),(b,y+depth,z),(a,y+depth,z)],floor,FLOOR)
    s.face([(a,y,z+h),(a,y+depth,z+h),(b,y+depth,z+h),(b,y,z+h)],ceiling,ROOM)


def handle(d,x,y,z,h=.56):
    a,b=(x,y-.104,z),(x,y-.104,z+h)
    d.tube(a,b,.021,SILVER,ALLOY,8,caps=True)
    for u in (z+.051,z+h-.051):
        d.tube((x,y,u),(x,y-.105,u),.016,'b0afaa',ALLOY,7)


def entry(s,d,g,x,y,z,w=1.98,h=2.37,tone=RIM,fixed=False,sticker=True,glass=CLEAR):
    glazed(s,d,g,x,y,z,w,h,2,(),tone,glass,.089)
    for sign in (-1,1):
        X=x+sign*w*.25
        strip(s,X,y-.021,z+.016,w/2-.061,.132,.12,tone)
        strip(d,X,y-.085,z+.022,w/2-.086,.089,.012,SILVER,ALLOY)
        if sign>0 or not fixed:handle(d,x+sign*.108,y-.085,z+.71,.811)
        for j in (.194,h-.28,h*.525):
            U=x+sign*(w*.5-.032)
            d.tube((U,y-.072,z+j),(U,y-.072,z+j+.122),.016,'76787a',ALLOY,6)
        if sticker:
            d.tube((X,y-.009,z+1.218),(X,y-.017,z+1.218),.085,'f4c443',LIGHT,16,caps=True)
    strip(d,x+.224,y-.138,z+h-.122,.25,.086,.067,'5f676d',ALLOY)
    d.tube((x+.18,y-.144,z+h-.12),(x+.47,y-.175,z+h-.018),.014,'a7afb0',ALLOY)
    strip(s,x,y-.015,z-.023,w+.144,.034,.193,'75797b',ALLOY)


def sill(s,d,x,y,z,w,c='9a9890'):
    strip(s,x,y,z-.058,w+.085,.068,.281,c,ALLOY)
    strip(d,x,y-.134,z-.091,w+.102,.039,.031,tint(c,.81),ALLOY)


def radiator(d,x,y,z,w):
    strip(d,x,y,z,w,.29,.106,'b1ada1',ROOM)
    for i in range(int(w/.069)):
        t=x-w*.46+i*w*.92/max(1,int(w/.069)-1)
        d.panel(t,y-.061,z+.013,.042,.266,'e7e5d8',ROOM)
    for t in (-.32,.32):strip(d,x+t*w,y+.02,z-.084,.031,.088,.047,'bdbaa9',ROOM)


def pipe(s,d,x,h,y=-.149,c='72777b',r=.064):
    s.tube((x,y,.355),(x,y,h),r,c,ALLOY,9)
    s.tube((x,y,.366),(x,y-.205,.191),r,c,ALLOY,9)
    d.tube((x,y-.193,.201),(x,y-.219,.179),r*1.11,'343839',FRAME,9,caps=True)
    for i in range(ceil(h/1.7)):
        a=.523+i*1.67
        d.tube((x,y,a),(x,y,a+.041),r+.009,tint(c,.65),ALLOY,8)
        strip(d,x,y+.05,a+.008,.045,.031,.119,'515659')


def lamp(s,d,x,z,y=0,c=RIM,security=False):
    strip(s,x,y-.191,z,.059,.081,.424,c)
    strip(s,x,y-.38,z-.108,.361,.18,.117,c)
    strip(s,x,y-.384,z-.12,.305,.022,.098,'fff1cc',LIGHT)
    for dx in (-.135,.135):
        strip(d,x+dx,y-.391,z-.127,.022,.205,.146,'747675',ALLOY)
    if security:
        d.box(x+.11,y-.094,z-.46,.115,.182,.091,'b8b9b4',ALLOY)
        d.tube((x+.11,y-.19,z-.407),(x+.189,y-.41,z-.546),.071,'ebebe5',ALLOY,9,caps=True)
        d.tube((x+.189,y-.41,z-.546),(x+.201,y-.438,z-.563),.054,'151717',FRAME,9,caps=True)


def build(s,d,b):
    g=s.storefront=type(s)()
    {TYRE:workshop,GARAGE:garage,MARKET:market,PIZZA:restaurant,CLINIC:clinic}[b['id']](s,d,g,b)
    assert s.faces and g.faces and d.faces,b['id']
    return s,d


def stock(s,d,x,y,z,w,h,kind='supplies'):
    """Five short rows of packets on each rack, four in a workshop.
    The little printed sections step in and out behind physical shelf edges.
    They also show the price strip when the close joinery layer is culled.
    """
    rows=4 if kind=='supplies' else 5
    bays=2 if kind=='supplies' else 4
    s.panel(x,y+.163,z,w,h,'514b3d',ROOM)
    for i in range(bays+1):
        u=x+w*(i/bays-.5)
        strip(s,u,y+.028,z,.031,h,.326,'87847d',ROOM)
        strip(d,u,y-.157,z,.019,h,.019,'c2beb2',ALLOY)
    for j in range(rows):
        Z=z+h*j/rows
        s.box(x,y+.008,Z,w,.389,.021,'8b8475',ROOM,31)
        for i in range(bays):
            left=x+w*(i/bays-.5)
            right=left+w/bays
            t=y-.117+.012*((i*73+j*17+int(x))%6)
            top=Z+h/rows
            s.face([(left,t,Z),(right,t,Z),(right,t,top),(left,t,top)],'c7c7c3',INK,
                   [shop_signs.uv(kind,(i+u)/bays,(j+v)/rows) for u,v in ((0,0),(1,0),(1,1),(0,1))])
            if (i+j)%3==0:
                d.panel(left+w/bays*.44,y-.189,Z-.003,.134,.048,'ffd667',ROOM)
    strip(s,x,y-.064,z+h,w,.042,.117,'bcb39e',ROOM)


def exhaust(s,d,x,y,z,h=.62,r=.145):
    s.box(x,y,z,2.93*r,2.93*r,.097,'575651',19,31)
    s.tube((x,y,z+.094),(x,y,z+h),r,'9e9f9c',ALLOY,10)
    for h1 in (.123,h*.88):
        d.tube((x,y,z+h1),(x,y,z+h1+.037),r*1.086,'85898a',ALLOY,10)
    s.tube((x,y,z+h),(x,y,z+h+.115),r*1.37,'b5b7b4',ALLOY,12,r*.77,True)
    d.tube((x,y,z+h-.085),(x,y,z+h),r*1.11,'40464b',FRAME,10)


def sheet(s,d,x0,x1,y0,y1,z0,z1,c,gap=.606):
    """Real standing seams on a sloping roof, folded eaves at both ends."""
    pts=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1)]
    s.face(pts,c,PROFILE)
    for j,(x,y,z) in enumerate(pts):
        a,b,t=pts[j-1]
        s.face([(a,b,t-.062),(x,y,z-.062),(x,y,z),(a,b,t)],tint(c,.74),ALLOY)
    nx=max(1,round((x1-x0)/gap))
    for j in range(nx+1):
        x=x0+.009+(x1-x0-.018)*j/nx
        for k in (-1,1):
            d.face([(x+k*.014,y0,z0),(x+k*.014,y1,z1),(x,y1,z1+.029),(x,y0,z0+.029)],
                   tint(c,1.18 if k>0 else .796),ALLOY)
        if j%2==0:
            for y,z in ((y0,z0),(y1,z1)):
                dx=.041
                d.box(x,y+(dx if y==y0 else -dx),z+.024,.061,.047,.018,'697884',FRAME,31)


def steel_door(s,d,x,y,z,w,h,c='455367',two=False,hood=False):
    strip(s,x,y+.078,z,w+.107,h+.048,.173,'2c3034',FRAME)
    square_frame(s,x,y-.016,z,w+.085,h+.051,.072,.165,'454847',ALLOY)
    n=2 if two else 1
    for j in range(n):
        u=x+w*((j+.5)/n-.5)
        strip(s,u,y-.071,z+.031,w/n-.052,h-.067,.049,c,ENAMEL)
        for v in (.17,h-.26,h*.49):
            t=u+(.5*w/n-.046)*(-1 if not j else 1)
            d.tube((t,y-.099,z+v),(t,y-.099,z+v+.122),.026,'797e79',ALLOY,7,caps=True)
        strip(d,u,y-.107,z+.039,w/n-.089,.158,.02,'727977',ALLOY)
    p=x-.11 if two else x+w*.298
    strip(d,p,y-.106,z+.87,.084,.293,.043,'303539')
    strip(d,p-.037,y-.159,z+1.039,.182,.03,.07,SILVER,ALLOY)
    d.tube((p,y-.111,z+.932),(p,y-.135,z+.932),.025,'ae995f',ALLOY,7,caps=True)
    if hood:
        s.box(x,y-.335,z+h+.087,w+.55,1.013,.083,tint(c,1.3),FRAME)
        strip(s,x,y-.823,z+h+.035,w+.56,.148,.062,c,ALLOY)
        for t in (-.4,.4):
            u=x+w*t
            d.tube((u,y+.043,z+h-.382),(u,y-.664,z+h+.095),.024,'676a69',ALLOY,5)
        notice(d,x,y-.13,z+1.613,.49,.149,'staff')


def shutter(s,d,g,x,w,h,skin='909893',y=.102,z=.091,lights=3,idx=0):
    """Door panel behind a deep gasket. Small windows occupy a cut-out
    section with a dark interior beyond, rather than a solid steel panel.
    """
    square_frame(s,x,y-.071,z-.045,w+.188,h+.152,.096,.266,'42484b',FRAME)
    square_frame(d,x,y-.135,z-.012,w+.047,h+.057,.027,.166,'2b3034',FRAME)
    Z=z+.635*h
    fh=.119*h
    if lights:
        s.panel(x,y,z,w,Z-z,skin,SIDING)
        s.panel(x,y,Z+fh,w,z+h-Z-fh,skin,SIDING)
        indoor(s,x,y+.039,Z-.026,w+.017,fh+.061,1.13,'333437','343335','6c6561','3b3d3c')
        for j in range(lights):
            W=w/lights
            u=x+(j-(lights-1)/2)*W
            a=W*.696
            for sign in (-1,1):
                s.panel(u+sign*(W+a)*.25,y,Z,(W-a)*.5,fh,skin,SIDING)
            glazed(s,d,g,u,y+.018,Z,a,fh,1,(),'3b4245',DARK,.042)
            d.panel(u,y+1.101,Z+fh*.79,a*.58,.016,'ebf0db',LIGHT)
            d.panel(u+.094*(j-1),y+.624,Z-.002,.083,fh-.021,'61665c',ROOM)
    else:s.panel(x,y,z,w,h,skin,SIDING)
    n=round(h/.401)
    for i in range(1,n):
        t=z+i*h/n
        if lights and Z-.07<t<Z+fh+.07:continue
        strip(d,x,y-.012,t,w-.036,.018,.027,tint(skin,.47))
        strip(d,x,y-.014,t+.021,w-.044,.015,.039,tint(skin,1.22),ALLOY)
    strip(s,x,y-.023,z,w,.099,.083,'343739',FRAME)
    for sign in (-1,1):
        u=x+(.5*w-.064)*sign
        for i in range(1,5):
            v=z+.044+h*.173*i
            if lights and Z-.031<v<Z+fh:continue
            strip(d,u,y-.029,v,.075,.061,.048,'626a6e',ALLOY)
    U=x+(.27 if idx%2 else -.27)*w
    strip(d,U,y-.021,z+.61,.366,.114,.041,'2b3133')
    strip(d,U,y-.05,z+.646,.273,.022,.041,'8a918c',ALLOY)
    d.tube((U,y-.039,z+.834),(U,y-.071,z+.834),.029,'93958e',ALLOY,7,caps=True)


def workshop(s,d,g,b):
    """51 к4. See shops_evidence.md for the frontal and north-end views."""
    D=dist(*b['outline'][:2])
    L=frame(s,d,g,b,3)
    peak=4.385
    low=2.996
    wallh=3.197
    footing(s,b,.081,'64605b')
    frame(s,d,g,b,3)

    # The shutter bay has vertical ribs. The occupied section has pale blue
    # horizontal siding, a broad steel double door, and two security grilles.
    windows=((11.248,1.679,.997,.932),(17.233,1.516,1.013,.904))
    door=15.218
    split=5.425
    holes=[(.895,4.432,.081,2.934),(door-.851,door+.851,.081,2.265)]
    holes+=[(x-w/2,x+w/2,z,z+h) for x,w,z,h in windows]
    wall(s,split,wallh,'b9bbb9',7,holes[:1],maxsize=1.44)
    wall(s,L,wallh,'829eb0',SIDING,[(0,split,.08,wallh),*holes[1:]],maxsize=1.44)
    shutter(s,d,g,2.6635,3.537,2.846,'b8b7af',.078,.087,0)
    for j in range(25):
        x=.109+j*.218
        z=3.039 if .785<x<4.544 else .089
        strip(d,x,-.017,z,.044,wallh-z,.047,'a4a8a8',ALLOY)
    # Siding's shadow course remains legible from the apron, below the canopy.
    for j in range(1,22):
        z=.08+j*.142
        last=split
        for a,b1,u,v in sorted(holes[1:]+[(L,L,0,wallh)]):
            if u-.011<z<v+.011:
                strip(d,(last+a)*.5,-.006,z,a-last,.011,.017,'668599',SIDING)
                last=b1
    for x in (split,6.289,9.393,12.554,16.141,L-.065):
        strip(s,x,-.021,.079,.067,wallh-.079,.062,'a7b8c2',ALLOY)
    for x,w,z,h in windows:
        recess(s,x,z,w,h,0,.135,'748183')
        indoor(s,x,.116,z-.044,w+.097,h+.095,1.72,'5d605f','57554e','675f5a','777a74')
        glazed(s,d,g,x,.083,z,w,h,3,(),'c6ccc7',DARK,.052)
        sill(s,d,x,.018,z,w)
        stock(s,d,x,1.423,z-.021,w+.01,h+.038)
        # Dark welded grille with small circular knots across the mid-rail.
        tone='444b49'
        square_frame(s,x,-.085,z-.045,w+.105,h+.094,.034,.054,tone)
        n=10 if w>1.6 else 9
        for i in range(1,n):
            u=x+w*(i/n-.5)
            strip(d,u,-.093,z,.016,h,.025,tone)
        for t in (.18,.49,.82):
            strip(d,x,-.097,z+h*t,w+.059,.015,.021,tone)
        for i in range(n):
            u=x+w*((i+.5)/n-.5)
            for j in range(8):
                a=j*pi/4
                c=a+pi/4
                r=.071
                d.face([(u+q*cos(t),-.117,z+h*.49+q*sin(t))
                        for t,q in ((a,r),(c,r),(c,r-.011),(a,r-.011))],tone,FRAME)
    steel_door(s,d,door,.069,.081,1.705,2.181,'766355',True)
    strip(s,door-.419,-.038,.129,.766,2.074,.027,'b8b8ac',ENAMEL)
    for i in range(4):
        strip(d,door-.408,-.055,.159+i*.039,.711-i*.099,.018,.017,'786557')
    strip(d,door-.018,-.061,.146,.043,2.086,.036,'333537')
    notice(d,door+.422,-.066,1.474,.275,.341,'tyres')
    strip(s,door,.024,2.249,1.827,.068,.135,'bec0b4',ALLOY)
    # Lower planks of the counter wall are dulled by overspray.
    for i in range(5):
        for a,t in ((split,door-.944),(door+.96,L-.082)):
            d.panel((a+t)*.5,-.004,.087+i*.142,t-a,.126,
                    tint('849eae',.739+i*.048),SIDING)
    # Three upright discarded tyres. The back shoulder touches the wall.
    def casing(x,r,depth):
        rings=((r*.589,0),(r*.626,-.032),(r*.904,-.038),(r,-.002),
               (r,.137),(r*.909,.173),(r*.608,.16),(r*.589,0))
        for j in range(20):
            a0=2*pi*j/20
            a1=2*pi*(j+1)/20
            def point(a,R,y):return (x+R*cos(a),depth+y+.154*R*sin(a),r+.011+R*sin(a))
            for k,((p,u),(q,v)) in enumerate(zip(rings,rings[1:])):
                d.face([point(a0,p,u),point(a0,q,v),point(a1,q,v),point(a1,p,u)],
                       ('2b2b2a','28292a','23262a','292b2e','242529','272827','16171a')[k],FRAME)
            for y in (.027,.076,.119):
                d.face([point(a0,r+.003,y),point(a0,r+.003,y+.011),
                        point(a1,r+.003,y+.011),point(a1,r+.003,y)],'181a1d',FRAME)
    for x,r in ((11.366,.313),(12.004,.307),(13.175,.291)):
        casing(x,r,-.248)

    # Fitted to the straight and oblique views. Keep the entrance clear
    # except for the five round steel posts just under the fascia.
    front=-3.405
    back=.763
    eave=2.962
    header=2.693
    strip(s,L*.5,-.044,3.012,L+.111,.156,.134,'b2babd',ALLOY)
    posts=(.064,5.963,9.409,15.174,L-.059)
    for x in posts:
        s.tube((x,front+.128,-.382),(x,front+.128,header+.065),.063,'c4c4bc',ALLOY,10)
        d.tube((x,front+.128,-.087),(x,front+.128,.123),.067,'796f61',ALLOY,10)
        d.tube((x,front+.128,.112),(x,front+.128,.192),.065,'999489',ALLOY,10)
        strip(d,x,front+.128,header-.077,.138,.097,.166,'a4a8a7',ALLOY)
        for dz in (.26,header-.114):
            d.tube((x,front+.075,dz),(x,front+.058,dz),.014,'717677',ALLOY,6,caps=True)
    strip(s,L*.5,front+.142,header,L+.433,.075,.114,'afb5b3',ALLOY)
    for k in range(28):
        strip(d,.071+k*(L-.142)/27,front+.136,header+.064,.045,eave-header-.061,.074,'8f989b',FRAME)
    def arch(t):
        return front+(back-front)*(1-cos(t*pi*.5)),eave+(peak-eave)*sin(t*pi*.5)
    for i in range(11):
        x=.065+(L-.124)*i/10
        strip(s,x,(front+.14)*.5,header+.02,.065,.082,.16-front,'99a5a6',ALLOY)
        for j in range(6):
            y,z=arch(j/6); Y,Z=arch((j+1)/6)
            d.tube((x,y,z-.036),(x,Y,Z-.036),.029,'768693',ALLOY,5)
            if j>0 and y<0:
                d.tube((x,y,header+.088),(x,Y,Z-.058),.019,'a6b0b2',ALLOY,5)
                d.tube((x,y,header+.088),(x,y,z-.035),.019,'a7b3b5',ALLOY,5)
        if i in (0,10):
            for j in range(4):
                u=back*j/4
                d.tube((x,u,wallh-.011),(x,u,peak-.087),.024,'bbc4be',FRAME,5)
    for j in range(14):
        y,z=arch(j/14);Y,Z=arch((j+1)/14)
        s.face([(-.217,y,z),(L+.208,y,z),(L+.208,Y,Z),(-.217,Y,Z)],'316cbb',AWNING,
               [(u,v) for u,v in ((0,j/14),(L,j/14),(L,(j+1)/14),(0,(j+1)/14))])
        for x in (-.217,L+.208):
            s.tube((x,y,z),(x,Y,Z),.034,'335788',ALLOY,5)
        if j%4==1:strip(d,L*.5,y,z-.075,L+.302,.052,.051,'9baab9',FRAME)
    strip(s,L/2,front+.019,eave-.059,L+.472,.069,.061,'325888',ALLOY)
    strip(s,L/2,back,peak-.058,L+.473,.098,.122,'667781',ALLOY)
    sheet(s,d,-.219,L+.209,back,D+.237,peak,low,'9eb1b6',.723)
    # Close the head of the wall below the workshop ridge.
    s.panel(L/2,back,wallh-.004,L,peak-wallh,'979f9e',SIDING)
    s.face([(0,0,wallh),(L,0,wallh),(L,back,wallh),(0,back,wallh)],'78837e',19)
    # Offset white sign between the middle two supports, three downlights.
    sx=(posts[2]+posts[3])*.5
    strip(s,sx,front-.075,2.708,5.814,.766,.147,'c6413b',CASSETTE)
    square_frame(d,sx,front-.152,2.716,5.804,.751,.026,.028,'9d302e')
    letters(s,'ШИНОМОНТАЖ',sx,front-.206,2.832,5.451,.502,'edece3','8c443e',.058)
    for x in (sx-2.437,sx+.375,sx+2.229):
        d.tube((x,front-.113,3.458),(x+.126,front-.431,3.673),.018,'45494c',FRAME,6)
        strip(d,x+.127,front-.439,3.615,.139,.072,.113,'4f5659')
        d.box(x+.127,front-.439,3.599,.121,.092,.021,'d6d8cd',LIGHT)
    # Short runs of unlit pendant lights hang below the printed fascia.
    for j in range(20):
        x=sx-2.684+j*.281
        a=2.513-.021*((j*7)%9)
        u=x+.012*((j*11)%5-2)
        d.tube((x,front-.047,2.716),(u,front-.041,a),.006,'939690',FRAME,4)
        d.tube((u,front-.041,a),(u,front-.041,a-.033),.012,'ccc9b7',ALLOY,5,caps=True)
    for x in (sx-2.235,sx+.037,sx+2.317):
        d.tube((x,front+.12,header+.023),(x,front+.12,header-.053),.022,'656862',ALLOY,7)
        d.tube((x,front+.12,header-.052),(x,front+.12,header-.127),.036,'e0dcc7',LIGHT,8,caps=True)
    for j in range(14):
        x=sx-2.724+j*.419
        for z in (2.767,3.424):
            d.tube((x,front-.141,z),(x,front-.168,z),.011,'b08275',ALLOY,6,caps=True)
    for i in range(3):
        W=frame(s,d,g,b,i)
        if i==1:
            wall(s,W,low+.049,'9b9e97',7)
            for x in (1.418,6.61,14.25):louvre(s,d,x,-.048,2.11,1.003,.516)
            for x in (.202,W-.185):pipe(s,d,x,low,-.171)
            strip(s,W*.5,-.171,low-.143,W+.341,.145,.189,'606e70',ALLOY)
            continue
        holes=[]
        if i==2:
            for x in (1.608,4.832):
                holes.append((x-.687,x+.687,2.118,2.755))
                indoor(s,x,.112,2.079,1.477,.742,1.05,'3a3a39')
                glazed(s,d,g,x,.059,2.118,1.374,.637,2,(),'717573',DARK,.048)
                recess(s,x,2.118,1.374,.637,0,.122,'838783')
                sill(s,d,x,.027,2.118,1.374)
                for j in range(7):strip(d,x+(j-3)*.173,-.045,2.11,.016,.66,.023,'787c78')
        else:
            # Gable on the access lane. Small wicket, two hinged vehicle
            # leaves, worn sign remnant, blue triangular end to the awning.
            x=W*.586
            holes=[(.529,1.526,.081,2.331),(x-1.703,x+1.703,.081,2.879)]
            steel_door(s,d,1.027,.062,.081,.997,2.25,'aaada6')
            steel_door(s,d,x,.061,.081,3.406,2.798,'828681',True)
            strip(d,x,-.051,2.875,3.564,.085,.159,'52585a')
            for u in (x-1.598,x-.099,x+.097,x+1.601):
                strip(d,u,-.064,.144,.044,2.665,.043,'606764',ALLOY)
            for u in (x-1.354,x+1.354):
                strip(d,u,-.081,.189,.099,.074,.083,'514e46')
                d.tube((u,-.125,.134),(u,-.125,.565),.019,'726052',FRAME,6,caps=True)
            for j in range(14):
                z=.097+j*.207
                for a,t in ((0,.464),(1.59,x-1.77),(x+1.77,W)):
                    if z>2.883:continue
                    strip(d,(a+t)/2,-.007,z,t-a,.012,.016,'89989b',ALLOY)
            strip(d,x-.491,-.038,3.002,1.779,.476,.054,'966965',SIDING)
            for j in range(4):strip(d,x-.491,-.071,3.052+j*.109,1.778,.017,.015,'938683')
            for j in range(1,14):
                u,z=arch(j/14);v,Z=arch((j+1)/14)
                if u>=0:break
                if v>0:
                    Z=z+(Z-z)*(-u)/(v-u);v=0
                s.face([(u,-.105,eave-.01),(v,-.105,eave-.01),(v,-.105,Z-.041),(u,-.105,z-.041)],
                       '397bbc',ENAMEL,[(u,eave),(v,eave),(v,Z),(u,z)])
            s.face([(0,-.036,wallh-.011),(back,-.036,peak-.011),(0,-.036,peak-.087)],
                   'b4c0c1',SIDING,[(0,wallh),(back,peak),(0,peak-.087)])
            letters(s,'АРГОН',-1.308,-.145,3.167,1.988,.557,'d8c367','7a7255',.041)
            for a in (-1.322,.492):
                strip(d,a,.173,4.008,.056,.746,.056,'555758')
            strip(s,-.39,.173,4.508,2.348,.595,.132,'383534',FRAME)
            s.panel(-.39,.246,4.533,2.251,.546,'b8b09c',ENAMEL,reverse=True)
            for x in (-1.512,-1.307,-.49,.729):
                strip(d,x,.255,4.511,.047,.582,.043,'4c5152',ALLOY)
            square_frame(d,-.39,.099,4.501,2.368,.602,.025,.034,'4f4944')
        wall(s,W,low+.032,'b4c0c1' if i==0 else 'c2c1b8',SIDING if i==0 else 7,holes)
        peakAt=back if i==0 else W-back
        for a,b0,top0,top1 in ((0,peakAt,wallh if i==0 else low+.052,peak),(peakAt,W,peak,low+.052 if i==0 else wallh)):
            s.face([(a,0,low+.032),(b0,0,low+.032),(b0,0,top1),(a,0,top0)],'b4c0c1' if i==0 else 'bdc0b6',
                   SIDING if i==0 else 7,[(a,low+.032),(b0,low+.032),(b0,top1),(a,top0)])
        for u in (.061,W-.054):strip(s,u,-.025,.069,.114,low-.03,.065,'89928f',ALLOY)


def garage(s,d,g,b):
    """56И. The four bay axes and entrance follow existing collision boxes."""
    low=3.604
    rise=.325
    keys=(2.994,7.845,12.708,17.598)
    footing(s,b,.094,'726d63')
    for i in range(4):
        L=frame(s,d,g,b,i)
        h=low+(rise if i==2 else 0)
        holes=[]
        if i==0:
            for j,x in enumerate(keys):
                w=3.812
                holes.append((x-w*.5,x+w*.5,.094,3.233))
                shutter(s,d,g,x,w,3.131,('77818b','8e989a','707f84','9a9b9a')[j],-.063,.098,3,j)
                for t in (-1,1):
                    strip(s,x+t*1.956,-.063,.082,.114,3.216,.263,'535c62',ALLOY)
                    strip(d,x+t*1.96,-.197,.139,.033,3.13,.029,'768796',ALLOY)
                    for dz in (.342,1.47,2.868):
                        X=x+t*1.958
                        d.tube((X,-.201,dz),(X,-.233,dz),.018,'9eaaae',ALLOY,6,caps=True)
                strip(s,x,-.11,3.181,4.013,.131,.219,'434d54',ENAMEL)
                strip(s,x,-.211,3.257,.531,.092,.199,'3c4549')
                strip(d,x,-.292,3.241,.477,.065,.101,'d2d3ca',LIGHT)
                notice(d,x-1.529,-.129,2.939,.185,.209,'bay'+str(j+1))
                if j in (0,3):
                    Y=-.141
                    X=x+1.174
                    strip(d,X,Y,1.067,.158,.196,.041,'404447')
                    strip(d,X,Y-.023,1.118,.098,.16,.024,'aeb4b3',ALLOY)
                    d.tube((X,Y-.011,1.153),(X,Y-.075,1.153),.021,'403834',FRAME,7,caps=True)
            louvre(s,d,L-1.409,-.041,2.284,1.158,.603)
            x=L-1.539
            strip(s,x,-.071,.736,.515,.83,.17,'677577',ENAMEL)
            square_frame(d,x,-.168,.764,.48,.764,.02,.047,'545856')
            strip(d,x+.176,-.182,.905,.026,.087,.03,'292c2c')
            plate(d,x,-.167,1.175,.233,.159,'fire')
            for u in (x-.121,x+.139):
                d.tube((u,-.097,1.56),(u,-.097,3.398),.019,'494d47',FRAME,5)
        if i==2:
            for j in range(3):
                x=2.548+4.276*j
                w=2.215
                z=2.321
                holes.append((x-w/2,x+w/2,z,z+.717))
                indoor(s,x,.07,z-.048,w+.112,.833,.703,'373c36')
                recess(s,x,z,w,.717,0,.146,'85857c',5)
                glazed(s,d,g,x,.083,z,w,.717,3,(),'74818c',FROST,.048)
                sill(s,d,x,-.014,z,w)
                for k in range(10):
                    strip(d,x+(k-4.5)*.203,-.039,z,.017,.717,.016,'51585a')
                strip(d,x,-.031,z+.396,w+.031,.024,.029,'545452')
                if j in (1,3):louvre(s,d,x,-.06,1.436,.83,.375)
        if i in (0,2):
            if i==0:
                for x in (.282,L-.316):
                    pipe(s,d,x,3.385,-.245,'718694')
                    s.tube((x,-.245,3.385),(x,-.245,h-.066),.064,'718694',ALLOY,9)
            strip(s,L*.5,-.19,h-.167,L+.383,.214,.319,'6e8293',ALLOY)
            strip(d,L*.5,-.351,h-.081,L+.426,.032,.08,'94aab4',ALLOY)
            for j in range(23):
                strip(d,.21+j*(L-.42)/22,-.229,h-.186,.043,.183,.297,'576a76',FRAME)
        else:
            peak=L if i==1 else 0
            s.face([(0,0,h),(L,0,h),(peak,0,h+rise)],'9aa4ab',GALVANISED,[(0,h),(L,h),(peak,h+rise)])
            if i==1:
                x=L*.5-2.61
                steel_door(s,d,x,-.174,.074,1.217,2.268,'566876',hood=True)
                notice(d,x-1.173,-.063,1.738,.693,.409,'service')
                lamp(s,d,x,2.93,security=True)
                u=L*.5+.944
                z=1.552
                holes.append((u-1.306,u+1.306,z,z+1.205))
                recess(s,u,z,2.612,1.205,-.161,.07,'a3a9ab',5)
                indoor(s,u,.054,z-.109,2.658,1.356,1.437,'6f6d5d')
                glazed(s,d,g,u,-.112,z,2.612,1.205,3,[.91],'657581',DARK,.058)
                sill(s,d,u,-.086,z,2.612)
                stock(s,d,u,1.126,1.388,2.403,1.146)
                for j in range(11):strip(d,u+(j-5)*.236,-.213,z,.018,1.211,.021,'484e53')
                for h1 in (.168,.866):strip(d,u,-.204,z+h1,2.649,.022,.019,'4b5154')
                d.box(u,.513,2.586,1.747,.134,.034,'f2f2e1',LIGHT)
            else:
                louvre(s,d,7.791,-.039,2.369,1.499,.673)
        wall(s,L,h,'b3ad9e',6,holes,z0=.094,maxsize=1.517)
        # Segmented concrete plinths and cement lintels below the eaves.
        n=ceil(L/2.343)
        for j in range(n):
            t=L*(j+.5)/n
            if i!=0:
                if i==1 and abs(t-(L*.5-2.61))<1.536:continue
                s.box(t,-.022,.018,L/n-.013,.086,.473,tint('837e72',.95+(j%3)*.055),5,31)
            if i!=0:strip(s,t,-.027,3.254,L/n-.007,.245,.114,'96938a',5)
        for x in (.074,L-.074):strip(s,x,-.038,.031,.142,h-.071,.093,'97998c',5)
    # 2016, 2021 and 2025 imagery all read as a single uninterrupted
    # sheet plane. Extend only the rear half toward the cooperative.
    L=frame(s,d,g,b,0)
    w=dist(b['outline'][1],b['outline'][2])
    def roofline(y):return low+rise*y/w
    a,c=-3.676,4.543
    high=roofline(w)
    s.box((a+.09)/2,(w+c)/2,-.55,.09-a,w-c,roofline(c)+.55,'a8a69b',6,13)
    s.box((a+.09)/2,(w+c)/2,-.17,.14-a,w-c+.089,.61,'777469',5,13)
    s.face([(a,w,roofline(c)),(a,c,roofline(c)),(a,w,high)],'9ca7a7',GALVANISED)
    s.panel((a+.03)/2,w,roofline(c),.03-a,high-roofline(c),'9ba7a7',GALVANISED,reverse=True)
    strip(s,a*.5,c-.055,3.292,-a,.228,.148,'8e9089',5)
    for x in (a+.062,-.104):
        strip(s,x,c-.036,.067,.111,roofline(c)-.09,.113,'92968d',5)
    louvre(s,d,a*.5,c-.05,2.19,1.327,.588)
    # Fascia, dark soffit and seam cap against the original eave.
    strip(s,a*.5,c-.156,roofline(c)-.189,-a+.282,.181,.312,'7b8b91',ALLOY)
    strip(s,a*.5,w+.224,high-.179,-a+.256,.179,.551,'788890',ALLOY)
    for x in (a-.145,L+.101):
        y=4.267 if x<0 else -.55
        s.tube((x,y,roofline(y)-.074),(x,w+.54,roofline(w+.54)-.074),.12,'76848b',ALLOY,6,caps=True)
    for y,u in ((-.48,0),(w+.45,a)):
        strip(s,(L+u)*.5,y,roofline(y)-.104,L-u+.431,.094,.212,'7a898e',FRAME)
    # The visible pale rectangle behind the eave is lower. The long
    # October shadow runs across part of this roof before reaching the yard.
    s.box(4.102,w+2.054,-.65,6.32,4.252,3.262,'aaa699',GALVANISED,14)
    s.box(4.102,w+2.054,-.34,6.388,4.313,.662,'746f63',5,14)
    for x in (.943,7.261):
        for j in range(4):
            y=w+.075+j*1.021
            d.box(x,y,.315,.055,.035,2.272,'837f75',ALLOY)
        s.box(x,w+2.054,2.575,.081,4.257,.078,'8c8e88',ALLOY)
        s.box(x,w+4.174,.284,.093,.109,2.324,'72776f',ALLOY)
        points=[(x,w-.011,2.569),(x,w+4.184,2.569),
                (x,w+4.184,2.642),(x,w-.011,2.854)]
        s.face(points if x>4 else points[::-1],'a2a199',GALVANISED)
        s.tube((x,w,2.776),(x,w+4.319,2.559),.081,'797d77',ALLOY,6,caps=True)
    for j in range(10):
        x=.96+j*.698
        strip(s,x,w+4.212,.251,.046,2.379,.075,'83857e',ALLOY)
        for z in (.464,2.362):
            d.tube((x,w+4.242,z),(x,w+4.271,z),.015,'bbbdb7',ALLOY,6,caps=True)
    for z in (.357,2.521):
        strip(s,4.102,w+4.228,z,6.437,.076,.077,'797c74',ALLOY)
    sheet(s,d,-.24,L+.24,-.55,w+.54,roofline(-.55),roofline(w+.54),'95a5ad',.576)
    sheet(s,d,-3.894,-.24,4.267,w+.54,roofline(4.267),roofline(w+.54),'90a0a7',.576)
    sheet(s,d,.781,7.424,w-.018,w+4.401,2.874,2.648,'a6a397',.691)
    for x in (-.24,-3.894,L+.24):
        y=4.267 if x<-.25 else -.55
        s.tube((x,y,roofline(y)+.009),(x,w+.54,roofline(w+.54)+.009),.041,'728189',ALLOY,6,caps=True)
    x,y=10.224,w-.857
    exhaust(s,d,x,y,roofline(y)-.039,.669,.152)
    s.box(x,y,roofline(y)-.054,.629,.614,.075,'6f7f87',FRAME)


def condenser(s,d,x,y,z,scale=1):
    """Twin fan packaged unit on hot-dipped rails. Propellers, grilles and
    access covers go in the near fittings mesh, housings stay on the roof."""
    a=scale
    for sign in (-1,1):s.box(x,y+sign*.418*a,z,2.413*a,.116*a,.172*a,'595b58',FRAME,31)
    s.box(x,y,z+.144*a,2.17*a,1.26*a,.827*a,'afb5af',ALLOY)
    s.box(x,y,z+.964*a,2.238*a,1.318*a,.057*a,'b1b5b2',ALLOY,31)
    for sign in (-1,1):
        u=x+sign*.54*a
        s.tube((u,y,z+a*1.017),(u,y,z+a*1.075),a*.416,'434a4e',FRAME,16,caps=True)
        for k in range(6):
            angle=k*pi/3
            pts=[]
            for r,dr in ((.073,-.29),(.29,-.13),(.357,.199),(.333,.449),(.172,.347),(.078,.12)):
                pts.append((u+r*a*cos(angle+dr),y+r*a*sin(angle+dr),z+a*1.081))
            d.face(pts,'79848c',ALLOY)
        d.tube((u,y,z+a*1.083),(u,y,z+a*1.112),a*.082,'999d9b',ALLOY,8,caps=True)
        for j in range(-5,6):
            R=sqrt(.414**2-(j*.071)**2)
            d.box(u+j*.071*a,y,z+a*1.123,.011*a,2*R*a,.009*a,'a9b0ad',ALLOY,16)
        for j in (-.27,0,.27):d.box(u,y+j*a,z+a*1.132,.697*a,.016*a,.014*a,'979e98',ALLOY,16)
        s.panel(x,y+sign*.637*a,z+.246*a,1.989*a,.61*a,'65696a',FRAME,reverse=sign>0)
        for j in range(7):
            d.panel(x,y+sign*.64*a,z+(.27+.082*j)*a,1.976*a,.031*a,'9da19c',ALLOY)
    for q in (-.91,.951):
        d.box(x+q*a,y,z+.916*a,.029*a,1.357*a,.121*a,'747878',FRAME,31)
    d.box(x+1.197*a,y+.02*a,z+.215*a,.239*a,.591*a,.628*a,'929797',ALLOY,31)


def rooftop_run(s,d,x,y,z,length,w):
    s.box(x,y,z+.088,w,length,.254,'959a9a',ALLOY)
    for i in range(ceil(length/2.35)):
        v=y-length*.5+.407+2.32*i
        if v>y+length*.5:break
        s.box(x,v,z,w+.182,.105,.104,'545f62',FRAME,31)
        d.box(x,v,z+.088,w+.027,.037,.284,'707676',FRAME,31)


def sitting(d,x,y,z,w,c):
    # Upholstery seams and slightly recessed plinths on the banquettes.
    d.box(x,y,z,w*.92,.449,.242,'412f2b',ROOM,31)
    d.box(x,y,z+.231,w,.496,.177,c,ROOM,31)
    d.box(x,y+.211,z+.359,w,.137,.592,tint(c,.88),ROOM,31)
    d.box(x,y+.203,z+.918,w,.149,.058,tint(c,1.1),ROOM,31)
    for j in range(max(1,round(w/.404))):
        u=x-w*.49+.411*j
        if u>x+w*.48:break
        strip(d,u,y+.139,z+.428,.011,.493,.027,tint(c,.64),ROOM)


def plants(d,x,y,z,w):
    d.box(x,y,z,w,.337,.528,'83583c',ROOM,31)
    for j in range(5):d.panel(x,y-.173,z+.032+.099*j,w-.021,.084,'b9804e',ROOM)
    n=max(1,round(w/.158))
    for i in range(n):
        u=x+w*((i+.5)/n-.5)
        for j in range(3):
            dy=sin(16.21*i+3.82*j)*.109
            a=.28*cos(i*8.153+3.958*j)
            h=.295+.105*sin(i*1.7+j)
            d.face([(u,y+dy,z+.511),(u+.487*a-.055,y+dy+.041,z+.54+h*.53),
                    (u+a,y+dy-.035,z+.542+h),(u+.46*a+.048,y+dy-.029,z+.54+h*.66)],
                   ('68803c','85944a','475c27','566631')[(i+j)%4],ROOM)


def restaurant_table(s,d,x,y,z,w=.889):
    s.box(x,y,z+.719,w,.72,.058,'ad8159',ROOM,31)
    d.box(x,y,z+.019,.447,.451,.038,'322829',ROOM,31)
    d.box(x,y,z+.039,.093,.12,.694,'3e3836',ROOM,31)
    d.box(x+.214,y+.177,z+.777,.191,.123,.119,'664933',ROOM,31)
    d.box(x+.214,y+.177,z+.856,.144,.042,.133,'ead8b9',ROOM,31)
    d.tube((x-.201,y,z+.778),(x-.201,y,z+.806),.097,'e1decb',ROOM,10,caps=True)
    d.tube((x-.19,y,z+.807),(x-.19,y,z+.927),.057,'e4ded8',ROOM,9,.068,True)
    d.tube((x-.19,y,z+.927),(x-.19,y,z+.931),.054,'623922',ROOM,9,caps=True)
    d.box(x-.067,y+.27,z+.777,.231,.052,.034,'806446',ROOM,31)
    d.panel(x-.067,y+.268,z+.801,.182,.209,'557c57',ROOM)
    d.panel(x-.067,y+.266,z+.888,.135,.036,'ece1b4',ROOM)
    for j in range(3):
        d.panel(x-.067,y+.266,z+.865-j*.013,.146,.006,'ece1b4',ROOM)


def pendant(s,d,x,y,z,r=.524,ceiling=None):
    """Suspended LED rings hang in front of the far wall and above the tables."""
    for i in range(24):
        a,b=i*pi/12,(i+1)*pi/12
        def q(t,k):return x+k*cos(t),y+k*sin(t)
        s.face([(*q(a,r),z),(*q(b,r),z),(*q(b,r),z+.047),(*q(a,r),z+.047)],'ffedc3',LIGHT)
        diffuser=[(*q(a,r),z),(*q(b,r),z),(*q(b,r-.04),z),(*q(a,r-.04),z)]
        s.face(diffuser[::-1] if ceiling else diffuser,'fff6d4',LIGHT)
        if i%8==0:d.tube((*q(a,r),z+.047),(*q(a,r),ceiling or z+.349),.005,'4c4740',ROOM,4)


def booth(s,d,x,y,c,tufted=True):
    """One pair of high-backed couches. X is along the window, Y into the room."""
    w=1.385
    for sign in (-1,1):
        u=x+sign*.657
        # Recessed black feet, velvet seat, welt, padded back and piping.
        for i in (-1,1):
            for j in (-1,1):
                d.box(u+i*.205,y+j*.611,.125,.042,.043,.146,'292429',ROOM,15)
        s.box(u,y,.269,.575,w,.294,tint(c,.91),ROOM,31)
        d.box(u,y,.517,.579,w+.009,.046,tint(c,1.1),ROOM,15)
        a=x+sign*.808
        s.box(a+sign*.073,y,.528,.146,w,.788,c,ROOM,15)
        # Soft rolled top edge and a short welt visible from the street.
        profile=((0,1.316),(.021,1.359),(.117,1.359),(.146,1.316))
        for i,((u,h),(v,k)) in enumerate(zip(profile,profile[1:])):
            pts=[(a+u*sign,y-w*.5,h),(a+v*sign,y-w*.5,k),(a+v*sign,y+w*.5,k),(a+u*sign,y+w*.5,h)]
            s.face(pts if sign>0 else pts[::-1],tint(c,(1.11,1.052,.943)[i]),ROOM)
        for j in (-1,1):
            pts=[(a+u*sign,y+j*w*.5,h)for u,h in profile]
            s.face(pts if j*sign>0 else pts[::-1],c,ROOM)
        if not tufted:continue
        # Creases converge on the buttons in staggered rows. The diamond
        # highlights are strongest on the upper shoulders of each pleat.
        for row in range(4):
            for j in range(5+row%2):
                v=y+.226*(j-2-.5*(row%2))
                h=.681+.186*row
                mid=(a-sign*.004,v,h)
                for t in (-1,1):
                    for r in (-1,1):
                        p=(a-sign*.016,v+.109*t,h+.091*r)
                        q=(a-sign*.006,v+.037*t,h+.006*r)
                        d.face([mid,p,q] if sign*t*r>0 else [mid,q,p],tint(c,.76 if r>0 else .93),ROOM)
                pts=[(a-sign*.01,v+dv,h+dz)for dv,dz in ((0,.018),(.019,0),(0,-.018),(-.019,0))]
                d.face(pts if sign>0 else pts[::-1],tint(c,.491),ROOM)
    s.box(x,y,.844,.764,1.298,.048,'533b31',ROOM,31)
    d.box(x,y,.131,.507,.931,.024,'353131',ROOM,31)
    for sign in (-1,1):
        d.tube((x,y+.31*sign,.154),(x,y+.31*sign,.849),.042,'938a80',ROOM,7)
    # The two seat cushions meet along a thin seam.
    for sign in (-1,1):
        d.box(x+sign*.668,y,.563,.563,.009,.002,tint(c,.662),ROOM,16)
    # Unlettered table cards and napkin holder against the glass.
    d.box(x,y-.445,.892,.193,.103,.105,'9a6742',ROOM,31)
    d.box(x,y-.445,.975,.156,.037,.092,'fbf3e5',ROOM,31)
    if int(1.86*x)%3:
        d.box(x+.137,y-.411,.892,.043,.182,.028,'a36c42',ROOM,31)
        d.box(x+.137,y-.411,.919,.016,.148,.21,'82adb9',ROOM,15)
    if tufted and int(3.5*x)%2:
        d.box(x-.193,y-.422,.892,.037,.053,.101,'877969',ROOM,31)
        for j in (-1,1):
            u=x-.193+j*.048
            d.tube((x-.193,y-.421,.98),(u,y-.436,1.124),.005,'667032',ROOM,4)
            d.box(u,y-.434,1.107,.041,.049,.047,'e6bc52',ROOM,31)


def planter(s,d,x,y,z,w,h):
    """Slatted trough, with broad leaves rising out of the dark planting bed."""
    s.box(x,y,z,w,.315,h,'67412d',ROOM,31)
    n=max(3,round(h/.082))
    for j in range(n):
        d.box(x,y,z+j*h/n,w+.015,.329,h/n-.011,tint('ca9059',1-.036*(j%4)),ROOM,15)
    n=max(3,round(w/.143))
    for i in range(n):
        u=x+w*((i+.5)/n-.5)
        for j in range(3):
            t=i*2.712+j*2.17
            a,b=cos(t)*.215,sin(t)*.195
            tip=.167+.198*(.5+.5*cos(i*5.08+j*4.19))
            q=z+h-.009
            pts=[(u,y,q),(u+a*.42-.051,y+b*.48+.024,q+.177),
                 (u+a,y+b,q+tip),(u+a*.54+.053,y+b*.52-.026,q+.159)]
            # Front leaves face the north glass. Turn alternating blades to
            # catch the perpendicular light entering the east-facing wall.
            if j==2:pts=[(u+py-y,y-px+u,pz)for px,py,pz in pts]
            d.face(pts[::-1],('658a38','96aa4a','345d2d','47722c')[(i+j)%4],ROOM)


def dining_window(s,d,x,w,top):
    # Cream gathered curtains at the reveals. The low glass cross-rail is
    # below the centres of the panes, as in the November parking-lot view.
    strip(d,x,-.146,.622,w,.039,.052,'394044',FRAME)
    for sign in (-1,1):
        u=x+sign*(w*.5-.043)
        for j in range(8):
            a=u+sign*(j-4)*.037
            v=.196+.049*(j%2)
            d.face([(a,v,.221),(a+.037,.441-v,.221),(a+.046,.441-v,top+.108),(a,v,top+.108)],
                   ('beb09a','dfd5c0')[j%2],ROOM)
    # The photographs show small suspended timber planters against the
    # parking-side glass and a clear view out towards the entrance walk.
    if top<2.3:
        for u in (x-w*.257,x+w*.257):
            planter(s,d,u,.321,1.728,.654,.167)
            for sign in (-1,1):
                d.tube((u+.271*sign,.321,1.876),(u,.321,2.446),.008,'534a3a',ROOM,4)
            d.tube((u,.321,2.446),(u,.321,4.024),.006,'534a3a',ROOM,4)


def pizza_screen(s,d):
    """Teal spine and open black steel dividers with staggered timber inserts."""
    s.box(7.411,4.309,.127,.345,2.061,3.907,'29728b',ROOM,15)
    for k in (-1,1):
        start=4.309+k*1.031
        for i in range(4):
            s.box(7.341,start+k*.719*i,.125,.046,.035,3.916,'292627',ROOM,15)
        for i in range(3):
            a=start+k*.719*i
            for j in range(3):
                low=.153+1.254*j
                left=low+(.488 if i%2 else 0)
                right=low+(.488 if not i%2 else 0)
                pts=[(7.338,a,left),(7.338,a+k*.719,right),(7.338,a+k*.719,right+.767),(7.338,a,left+.767)]
                for face in (pts,pts[::-1]):s.face(face,'cd995c',ROOM)
                for h in (0,.767):
                    d.tube((7.334,a,left+h),(7.334,a+k*.719,right+h),.013,'282526',ROOM,4)
    # A free-standing black mesh cloak rack near the meeting of the two
    # window walls. Shelf and perimeter, with open space for hanging coats.
    s.box(2.059,1.231,2.038,.677,1.929,.145,'bc9369',ROOM,31)
    s.box(2.362,1.133,.127,.024,2.092,1.931,'454644',ROOM,10)
    for i in range(12):
        d.box(2.345,.209+i*.166,.128,.017,.009,1.937,'232323',ROOM,10)
    for u in (1.766,2.363):
        for v in (.31,2.152):strip(s,u,v,.13,.039,1.919,.039,'252325',ROOM)
        d.box(u,1.231,1.788,.028,1.842,.037,'22252a',ROOM)
    d.box(2.053,1.231,1.788,.027,1.863,.037,'292629',ROOM)
    for v in (.311,2.152):d.box(2.053,v,1.788,.638,.043,.037,'292629',ROOM)
    for j in range(6):
        v=.45+.266*j
        d.box(2.053,v,1.752,.016,.016,.062,'6b6561',ROOM,15)
        for i in (-1,1):d.tube((2.053,v,1.759),(2.053+i*.218,v,1.632),.018,'8a603a',ROOM,5)
        d.box(2.053,v,1.629,.402,.024,.017,'765038',ROOM,15)


def playroom(s,d):
    """The glazed internal screen sits on a white masonry knee wall."""
    s.box(7.617,6.329,.127,10.638,.185,.587,'eee9e2',ROOM,31)
    for i in range(9):strip(s,2.299+1.329*i,6.338,.691,.047,3.33,.081,'24272a',ROOM)
    for z in (.694,2.358,3.287):
        s.box(7.617,6.338,z,10.678,.085,.054,'202124',ROOM,31)
    s.box(7.617,6.346,3.34,10.642,.163,.689,'ebe6db',ROOM,31)
    # Padded frame and coloured platforms behind the internal glass.
    for i in range(7):
        u=3.114+i*1.371
        s.tube((u,7.083,.131),(u,7.083,3.391),.055,'dd7448' if i%2 else '5389a2',ROOM,7)
        if i==6:break
        for j in range(2):
            z=1.022+1.071*j+.347*(i%2)
            s.box(u+.686,7.261,z,1.371,.665,.143,('4891bf','d95746','edbd41')[(i+j)%3],ROOM)
    for i in range(2):
        u=5.671+4.117*i
        s.tube((u,7.566,2.533),(u,6.818,2.533),.474,'ebc443',ROOM,14,.496,True)
        d.tube((u,6.877,2.533),(u,6.812,2.533),.519,'facb35',ROOM,14)
    # Use narrow single strips for the protective net. The room material
    # is two-sided. Return the screen at the end seen through the east bay.
    for i in range(11):d.panel(7.611,6.737,.824+i*.186,10.351,.008,'b99d6d',ROOM)
    for i in range(52):d.panel(2.586+i*.196,6.74,.813,.007,1.932,'cfb887',ROOM)
    s.box(2.314,7.107,.13,.133,1.434,.578,'ebe7df',ROOM,31)
    for h in (.698,2.355,3.287):s.box(2.312,7.105,h,.056,1.437,.052,'24272a',ROOM,31)
    for v in (7.131,7.778):s.box(2.312,v,.692,.054,.047,3.328,'24272a',ROOM,15)
    for v in (6.804,7.543):s.box(2.678,v,.698,.093,.096,2.478,'e1923f',ROOM,15)
    for h,c in ((1.087,'4f97c4'),(2.135,'c85243'),(3.163,'ecb942')):
        s.box(2.68,7.166,h,.147,.888,.093,c,ROOM,31)
    d.box(2.384,7.134,2.967,.052,1.192,.044,'fff6d3',LIGHT)


def pizza_hall(s,d):
    """One continuous hall in the north wall frame. X west, Y south.
    The room limits beyond the visible furniture are estimates. Each
    entrance has a clear aisle to the counter or playroom.
    """
    cream='e9e4dc'
    s.box(10.741,6.241,.099,21.414,12.422,.027,'b89e82',ROOM,16)
    for i in range(48):
        s.box(10.741,.149+i*.259,.126,21.414,.254,.004,tint('c4aa8d',.946+.054*cos(5.3*i)),ROOM,16)
    s.box(10.741,6.241,4.017,21.414,12.422,.092,'5f6060',ROOM,32)
    # Backing walls are still visible through the display glazing.
    s.panel(11.214,7.822,.126,20.485,3.904,'758595',ROOM)
    s.box(21.398,6.241,.126,.077,12.422,3.9,cream,ROOM,8)
    s.panel(10.741,12.424,.126,21.414,3.901,'e6e1d8',ROOM)
    s.box(7.746,5.301,.126,.104,6.707,3.902,cream,ROOM,15)
    s.box(7.746,10.932,.126,.104,3.035,3.902,cream,ROOM,15)
    # Paint and curtains around the interior returns.
    for u,w in ((.512,.964),(5.317,.861),(11.696,.861),(18.131,1.481),(21.218,.493)):
        s.box(u,.122,.127,w,.181,3.896,'217493' if u in (5.317,11.696) else cream,ROOM,15)
    s.box(10.741,.11,2.195,21.414,.151,1.832,cream,ROOM,4)
    s.box(.086,4.344,2.553,.108,8.618,1.473,cream,ROOM,2)
    for v,w in ((.403,.742),(4.422,.412),(9.049,.715),(12.243,.359)):
        s.box(.101,v,.132,.128,w,3.907,cream,ROOM,15)
    blue='6899ab'
    grey='6a6a68'
    rust='ac6052'
    for x,c in ((3.406,grey),(5.344,grey),(7.282,blue),(9.222,blue),(11.16,grey),(13.098,blue),(15.036,blue),(16.974,grey)):
        booth(s,d,x,1.094,c)
    # Planted rows between the window seats and the glass play enclosure.
    for x,w in ((4.785,4.198),(12.862,8.123)):
        planter(s,d,x,4.018,.131,w,1.169)
    for i,x in enumerate((3.743,5.707,9.935,11.899,13.863,15.827)):
        booth(s,d,x,3.148,rust if i%3 else grey,False)
    # White masonry piers carrying the ceiling grid.
    for u,v in ((2.414,5.619),(8.341,5.729),(17.383,5.733),(2.602,8.837)):
        s.box(u,v,.126,.362,.344,3.906,cream,ROOM,15)
        for j in range(25):
            d.box(u,v,.161+.092*j,.365,.347,.007,'c7c2b9',ROOM,9)
    pizza_screen(s,d)
    playroom(s,d)
    dining_entries(s,d)
    # Exposed ducts and tracks, suspended rings and alternating strip lights.
    for x in (2.525,5.613,8.571,11.676,14.681,17.594,20.721):
        s.tube((x,.059,3.735),(x,12.379,3.735),.136,'9d9c99',ROOM,9)
        for y in ((1.351,3.856) if x<17 else (3.856,)):
            pendant(s,d,x,y,2.894+.051*sin(x*y),.731,4.016)
    for y in (2.532,5.871,10.53):
        s.box(10.715,y,3.423,21.332,.038,.047,'2a2927',ROOM)
        for i in range(12):
            x=.72+i*1.767
            if i%3==0:d.box(x,y,3.45,.012,.012,.577,'3b3837',ROOM,15)
            d.tube((x,y,3.448),(x+.071,y+.059,3.255),.049,'282421',ROOM,6,caps=True)
    for j in range(16):
        u=1.045+j*1.073
        s.tube((u-.51,.971-.214*(-1)**j,2.693),(u+.51,.971+.214*(-1)**j,2.693),.036,'fff8e9',LIGHT,4)
        d.tube((u,.971,2.693),(u,.971,4.025),.006,'363533',ROOM,4)
def dining_entries(s,d):
    """Counter at the glazed vestibule. Playroom and seating beside the
    other door. These are views into the hall from the street."""
    cream='ebe4db'
    charcoal='39393b'
    # The hexagonal timber shelves and slatted soffit are visible above
    # the drinks counter. Use simple undecorated silhouettes on the shelf.
    s.panel(17.193,7.795,.134,8.374,3.885,cream,ROOM)
    s.box(18.966,6.409,.128,4.688,.844,.933,'86543a',ROOM,31)
    s.box(18.966,6.409,1.057,4.763,.926,.087,'48362d',ROOM)
    for i in range(25):
        u=16.824+i*.173
        d.box(u,6.469,3.163,.085,2.275,.107,'684431',ROOM)
    for u in (16.88,19.14,20.865):
        d.box(u,6.447,3.242,.063,.092,.779,'534734',ROOM,15)
    for i in range(4):
        u=17.925+i*.872
        d.tube((u,5.901,3.247),(u,5.901,2.329),.008,'302e2e',ROOM,4)
        s.tube((u,5.901,2.214),(u,5.901,2.376),.132,'82634c',ROOM,9,.036)
        s.tube((u,5.901,2.209),(u,5.901,2.217),.118,'fff2d7',LIGHT,9,caps=True)
    for i in range(7):
        u=17.721+i*.449
        h=1.571+.257*(i%2)
        tone=('82512c','6e462e','34302d')[i%3]
        loop=[(u+.296*cos(j*pi/3),h+.296*sin(j*pi/3))for j in range(6)]
        s.face([(a,7.71,z)for a,z in loop],tone,ROOM)
        for j,(a,z) in enumerate(loop):
            b,t=loop[j-1]
            d.tube((a,7.55,z),(b,7.55,t),.021,tint(tone,1.32),ROOM,4)
            d.face([(a,7.552,z),(b,7.552,t),(b,7.71,t),(a,7.71,z)],tint(tone,1.14),ROOM)
        for j,tone in enumerate(('545645','c69851','312726')):
            x=u+.086*(j-1)
            d.box(x,7.568,h-.253,.057,.061,.139+j*.029,tone,ROOM,31)
            d.box(x,7.568,h-.116+j*.029,.023,.026,.077,tint(tone,1.24),ROOM,31)
    planter(s,d,18.076,4.659,.129,2.341,1.068)
    s.box(20.397,6.324,1.132,.135,.088,.238,charcoal,ROOM,31)
    s.box(20.397,6.324,1.209,.479,.058,.267,charcoal,ROOM,31)
    # Return from the playroom to the east door. Low timber planters
    # and a russet booth frame an aisle beside the bright play enclosure.
    planter(s,d,4.969,8.415,.127,4.029,1.164)
    booth(s,d,4.713,11.531,'a55e51',False)
    s.box(4.086,12.343,.128,7.608,.083,.684,cream,ROOM,31)
    s.panel(4.086,12.388,.811,7.608,2.908,'57616a',ROOM)
    for i in range(7):
        u=.318+i*1.194
        s.box(u,12.292,.81,.051,.061,2.891,charcoal,ROOM,15)
        d.box(u+.253,12.329,.877,.067,.056,2.462,'e89c3f' if i%2 else '719ec3',ROOM,15)
    for h in (.803,2.081,3.41):
        s.box(4.061,12.294,h,7.589,.065,.057,charcoal,ROOM,31)
    s.box(7.648,10.982,.127,.176,2.879,3.914,'247794',ROOM,15)
    for v in (10.108,11.747):
        s.box(7.543,v,.136,.146,.653,3.881,cream,ROOM,15)
        for i in range(25):
            d.box(7.476,v,.197+i*.094,.021,.654,.009,'c8c2ba',ROOM,8)
    # Dark-square host stand, small screen, low oak top, and timber wall trim.
    s.box(6.928,10.745,.131,.748,1.615,.938,'674535',ROOM,31)
    s.box(6.928,10.745,1.067,.822,1.669,.058,'b98557',ROOM,31)
    s.box(6.976,10.751,1.125,.097,.331,.143,charcoal,ROOM,31)
    s.box(6.981,10.751,1.268,.048,.532,.28,'272427',ROOM,31)
    for v in (9.754,11.822):
        d.box(7.343,v,.129,.048,.418,3.889,'cb8d58',ROOM,15)
        for j in range(3):
            d.tube((7.315,v-.209,1.125+j*.993),(7.315,v+.209,1.45+j*.993),.018,charcoal,ROOM,4)
    for j in range(9):
        d.box(6.55,10.745,.171+j*.099,.024,1.587,.083,'95633f',ROOM,8)
    for i in range(3):
        pendant(s,d,2.007+2.124*i,10.628,2.717+i*.081,.731,4.016)


def pizza_wheel(s,x,y,z,r):
    # The 2026 views of both entrances show a small red roundel with
    # a pale ring, pale dots and short bars extending to the left.
    for radius,d,c in ((1,.093,'63302b'),(.928,.11,'b13b33'),(.712,.124,'ebdfcb'),(.61,.138,'b43832')):
        s.tube((x,y,z),(x,y-d,z),radius*r,c,ALLOY,32,caps=True)
    for j in range(5):
        u=x+.407*r*cos(2*pi*j/5+.174)
        v=z+.407*r*sin(2*pi*j/5+.174)
        s.tube((u,y-.137,v),(u,y-.154,v),.121*r,'f9f1df',LIGHT,10,caps=True)
    for j,w in enumerate((.63,.53,.43)):
        strip(s,x-r*(.76+w*.5),y-.057,z+r*(.24-.207*j),w*r,.144*r,.098,'af3831',ALLOY)


def pizza_pictograms(s,x):
    """Three line illustrations mounted on the left timber panel."""
    def line(points,t=.026):
        for a,b in zip(points,points[1:]):
            s.tube((x+a[0],-.232,3.491+a[1]),(x+b[0],-.232,3.491+b[1]),t,'fbf7ef',LIGHT,6,caps=True)
    def dot(u,v,r,c='f9f7f4'):
        s.tube((x+u,-.153,3.491+v),(x+u,-.234,3.491+v),r,c,LIGHT if c=='f9f7f4' else FRAME,16,caps=True)
    dot(-.93,-.016,.278,'54403a')
    line([(-.93+.248*cos(i*pi/10),-.016+.248*sin(i*pi/10)) for i in range(5,22)]+[(-.93,-.016),(-.93,.232)])
    line([(-.854,.075),(-.854,.327),(-.741,.301),(-.651,.245),(-.61,.154),(-.854,.075)])
    for a,b in ((-1.048,.051),(-1.054,-.106),(-.874,-.134)):dot(a,b,.038)
    for u,v in ((-.192,.148),(.119,.148),(-.192,-.12)):
        dot(u,v,.122,'503f37')
        line([(u+.11*cos(i*pi/5),v+.095*sin(i*pi/5)) for i in range(11)],.024)
        dot(u,v,.031)
    for u in (-.067,.073):line([(u,-.256),(.36+u,.069)],.022)
    line([(.689,.099),(.766,-.233),(1.003,-.233),(1.069,.099),(.689,.099)])
    line([(.632,.104),(1.13,.104)])
    for v in (.191,.288):line([(.893,v),(1.201,v+.019)],.017)
    for u in (.813,.875):line([(u,.084),(u,.297)],.019)
    dot(.881,-.049,.046)


def pizza_door(s,d,C,y,z,w,north):
    """A low cross member and head-mounted air curtain. Only the north
    door has the second, recessed glazed screen seen from inside the café."""
    h=2.081 if north else 2.467
    strip(d,C,y-.052,z+.432,w,.058,.073,'3b4145',FRAME)
    s.box(C,.164,z+h+.013,w*.877,.317,.155,'e5e3da',ROOM,31)
    d.box(C,.171,z+h+.008,w*.761,.134,.011,'55504d',ROOM)
    d.box(C,.924,.131,w*.797,1.815,.012,'565351',ROOM,16)
    if not north:return
    for sign in (-1,1):
        # About two metres from the outer threshold to the inner screen.
        u=C+sign*1.252
        s.box(u,1.012,.13,.133,1.967,3.887,'484543',ROOM,15)
        s.box(u-sign*.181,1.976,.131,.437,.078,2.514,'42403e',ROOM,15)
        s.box(C+sign*.874,1.983,.13,.068,.137,2.21,'35363a',ROOM,15)
        d.box(C+sign*.826,1.971,.288,.019,.14,1.98,'86888c',ROOM,15)
    s.box(C,1.982,2.265,2.544,.109,1.763,'4d4947',ROOM)
    s.box(C,1.972,.13,1.756,.082,.082,'312f2e',ROOM,31)
    s.box(C,1.012,2.318,2.534,1.966,.036,'625d55',ROOM,32)
    s.box(C,.947,2.281,1.917,.054,.039,'fff8e9',LIGHT)
    # Lit schedule panel on the left-hand return, opposite the right poster.
    u=C-1.543
    d.box(u,-.88,1.032,.062,.481,.721,'373b41',ALLOY,31)
    d.box(u+.035,-.88,1.046,.021,.451,.69,'fff7da',LIGHT,2)
    for i in range(8):
        d.box(u+.049,-.875,1.176+i*.052,.011,.362,.023,'739ca6',ROOM,2)
    for h in (1.105,1.608):
        d.box(u+.049,-.875,h,.011,.399,.068,'dd5742',ROOM,2)


def north_restaurant(s,d,g,holes,L,H,dark):
    # Westward along the parking frontage. Fit the unequal bays on either
    # side of the cassette piers to the June 2022 and April 2023 elevations.
    for j,(a,b,label) in enumerate(((1.006,4.866,''),(5.757,11.238,'СЕМЕЙНОЕ'),(12.129,17.391,'КАФЕ'))):
        x,w=(a+b)/2,b-a
        holes.append((a,b,.136,2.169))
        recess(s,x,.136,w,2.033,-.154,.071,'44474b')
        glazed(s,d,g,x,-.054,.152,w,1.997,3,(),dark,CLEAR,.063)
        strip(s,x,-.119,.012,w+.074,.187,.229,'656560',5)
        strip(s,x,-.119,2.153,w+.063,.093,.23,'393c40')
        strip(s,x,-.121,1.711,w/3,.062,.109,'46484c')
        square_frame(d,x,-.113,.195,w/3-.026,1.559,.032,.049,'515359')
        for sign in (-1,1):radiator(d,x+sign*w*.228,.097,.313,w*.403)
        dining_window(s,d,x,w,2.169)
        boards(s,x,-.136,2.243,w+.027,2.465,'bd9070')
        strip(s,x,-.078,4.708,w+.065,.047,.167,dark)
        if label:
            letters(s,label,x,-.281,3.303,4.13 if j==1 else 2.083,.441 if j==1 else .388,'fff9f0','785a4b',.148)
        else:pizza_pictograms(s,x)
    # Both the shadows and the oblique 2026 views show this full-depth
    # second entrance. Keep the lintel open below and the door on the wall.
    C=19.971
    W=2.134
    holes.append((C-W/2,C+W/2,.095,2.201))
    for sign in (-1,1):
        u=C+sign*1.918
        strip(s,u,-.774,-.076,.704,5.922,1.588,'42474c',FRAME)
        modules(s,u,-1.587,.025,.704,5.812,'52565b',1,6,.013)
        for z in (1.001,1.969,2.936,3.905,4.873):
            strip(d,u,-.794,z,.714,.012,1.561,'2d3339')
        # Stainless inner corner trim and the pale lined returns.
        strip(d,u-sign*.349,-1.582,.075,.027,5.16,.046,'737980',ALLOY)
        strip(s,C+sign*1.329,-.084,.086,.467,5.264,.225,'c3c5c1',CASSETTE)
        modules(s,C+sign*1.329,-.215,.09,.467,5.222,'d6d8d4',1,5,.013,CASSETTE,'878887')
    s.box(C,-.774,5.275,3.147,1.59,.571,dark,FRAME)
    modules(s,C,-1.589,5.279,3.139,.564,'53595e',2,1,.014)
    s.box(C,-.765,5.844,4.598,1.677,.047,'636972',ALLOY,31)
    for v in (-.359,-.925,-1.384):
        d.box(C,v,5.239,3.146,.037,.042,'292e34',FRAME)
    strip(s,C,-.118,2.192,2.232,3.071,.154,'bfc0bc',CASSETTE)
    modules(s,C,-.215,2.214,2.221,3.06,'ebeae5',1,3,.012,CASSETTE,'999b9a')
    strip(s,C,-.179,2.159,W+.087,.085,.174,'383c3e')
    pizza_wheel(s,C,-.212,3.563,.389)
    entry(s,d,g,C,-.154,.107,W,2.081,dark,True,False)
    # Small coloured decal on the left light. The schedule stays on the return.
    d.panel(C-.536,-.243,.836,.586,.192,'ab4432',ROOM)
    for i in range(3):d.panel(C-.59,-.247,.895+i*.047,.273-i*.041,.016,'f4e5d2',ROOM)
    d.panel(C-.332,-.248,.866,.093,.127,'d29c56',ROOM)
    pizza_door(s,d,C,-.154,.107,W,True)
    pizza_hall(s,d)
    # The low threshold and mat share their plan with retail_colliders.
    s.box(C,-.834,-.086,3.162,1.728,.159,'9b9489',PAVING)
    s.box(C,-.776,.073,2.316,1.149,.021,'474542',FRAME)
    for j in range(19):d.box(C,-1.327+j*.061,.094,2.284,.024,.005,'666461',ALLOY,16)
    # Poster inset on the inner face of the right pier.
    x=C+1.553
    strip(d,x,-.865,1.162,.05,.756,.506,'3a3b3f',ALLOY)
    d.face([(x-.028,-.636,1.191),(x-.028,-1.094,1.191),(x-.028,-1.094,1.886),(x-.028,-.636,1.886)],
           'ffffff',INK,[shop_signs.uv('pizza',u,v) for u,v in ((0,0),(1,0),(1,1),(0,1))])
    for x,y,z in ((C+1.273,-.245,3.072),(L-.742,-.019,3.143)):
        strip(d,x,y-.051,z,.096,.133,.123,'4e5356',ALLOY)
        d.tube((x,y-.088,z+.057),(x-.052,y-.291,z-.079),.065,'c3c6c5',ALLOY,9,caps=True)
        d.tube((x-.052,y-.291,z-.079),(x-.058,y-.311,z-.091),.054,'212226',FRAME,9,caps=True)
    # Two short windows with offset lights and pale blinds.
    for x in (25.892,31.953):
        w=2.263
        holes.append((x-w*.5,x+w*.5,1.169,2.155))
        recess(s,x,1.169,w,.986,-.067,.176,'3b3f42')
        glazed(s,d,g,x-.839,.124,1.186,.585,.94,1,(),dark,FROST,.061)
        glazed(s,d,g,x+.297,.124,1.186,1.669,.94,1,(),dark,FROST,.061)
        sill(s,d,x,-.029,1.177,w,'949ea4')
        indoor(s,x,.168,1.148,w+.047,1.045,.778,'646766')
        for j,(dx,bw) in enumerate(((-.839,.546),(.297,1.657))):
            strip(s,x+dx,.336,1.195,bw,.934,.018,'868983' if j==0 else 'c4bba8',POLYMER)
            for t in range(12):d.panel(x+dx,.324,1.218+t*.075,bw,.012,'76786f' if j==0 else 'a19f93',POLYMER)


def restaurant(s,d,g,b):
    H=5.59
    ash='606469'
    dark='353a40'
    oak='bc9173'
    footing(s,b,.119,'766f6a')
    # The membrane on the overhead image is a lighter colour than the
    # nearby residential buildings. The blue channel selects that response.
    flat(s,b,H-.31,'8d919f')
    for i in range(4):
        L=frame(s,d,g,b,i)
        holes=[]
        coping(s,d,L,H,'47494b')
        if i==1:
            # Recessed entrance glazing under the tall, lined portal.
            a=L*.252
            w=L*.229
            C=a+w*.5
            W=w-1.259
            holes.append((C-W/2,C+W/2,.122,2.695))
            for sign in (-1,1):
                u=C+sign*(w*.5-.256)
                strip(s,u,-.318,.081,.527,H+.604,.677,dark,FRAME)
                modules(s,u,-.669,.088,.527,H+.589,'565b61',1,6,.012)
                strip(d,u+sign*.237,-.674,.097,.027,H+.468,.029,'788187',ALLOY)
            strip(s,C,-.292,H+.064,w,.718,.611,dark)
            strip(s,C,-.272,H-.134,w-.99,.627,.415,dark)
            modules(s,C,-.667,H+.086,w,.594,ash,4,1,.012)
            strip(s,C,-.029,2.691,w-1.012,H-2.841,.246,'c6c6bd',CASSETTE)
            modules(s,C,-.161,2.699,w-1.027,H-2.876,'eeeae2',2,3,.009,CASSETTE,'aaa9a2')
            recess(s,C,2.697,w-1.009,H-2.851,-.652,-.158,'888887',ALLOY)
            pizza_wheel(s,C,-.158,4.134,.532)
            strip(s,C,-.191,2.657,W+.24,.089,.215,'292b2e',ALLOY)
            strip(d,C,-.211,2.629,W*.819,.031,.066,'ffeac2',LIGHT)
            entry(s,d,g,C,-.225,.186,W,2.467,'41484f',True,False)
            pizza_door(s,d,C,-.225,.186,W,False)
            notice(d,C-.636,-.273,1.071,.614,.772,'pizza')
            s.box(C,-.662,-.04,w-.308,1.282,.208,'9c9689',PAVING)
            s.box(C,-.794,.168,w-1.033,.793,.027,'4b4744',FRAME)
            for j in range(16):
                d.box(C,-1.151+j*.046,.195,W+.077,.016,.006,'6a665f',ALLOY,16)
            lamp(s,d,a*.53,3.338,-.003,security=True)
            notice(d,a-.791,-.042,1.667,.217,.248,'cctv')
            notice(d,1.386,-.042,2.102,.684,.353,'pizza_no')
            width=(L-a-w)/2
            for j,word in enumerate(('ДЕТСКАЯ','ИГРОВАЯ')):
                x=a+w+width*(j+.5)
                bay=width-.485
                holes.append((x-bay*.5,x+bay*.5,.35,2.528))
                recessed_dining(s,d,g,x,bay)
                boards(s,x,-.129,2.598,bay+.086,2.431,oak)
                strip(s,x,-.116,5.037,width-.191,.085,.249,dark)
                letters(s,word,x,-.291,3.614,width-.968,.483,'fcf9f2','866c59',.152)
                strip(s,x+width*.5-.108,-.084,.087,.233,H-.212,.223,dark)
            for x,c in ((10.21,'6d9bad'),(12.301,'678fa3'),(14.409,'777678')):
                booth(s,d,x,1.017,c)
        elif i==0:
            # Pantry windows and a separate door to the playground. The
            # playground panorama shows solid panels over the long wall.
            X=9.163
            holes.append((X-1.099,X+1.099,.119,2.597))
            entry(s,d,g,X,-.208,.145,2.198,2.443,dark)
            indoor(s,X,-.13,.139,2.28,2.546,1.612,'676661')
            s.box(X,-.301,2.65,2.608,.755,.147,dark,FRAME)
            for x in (4.572,13.098):
                holes.append((x-.92,x+.92,1.238,2.473))
                glazed(s,d,g,x,.142,1.238,1.84,1.235,2,[.89],dark,FROST)
                recess(s,x,1.238,1.84,1.235,-.153,.202,'5b6161',ALLOY)
                sill(s,d,x,-.034,1.238,1.84)
                indoor(s,x,.164,1.218,1.876,1.321,.837,'717570')
                stock(s,d,x,.767,1.264,1.622,1.09)
            W=5.009
            X=21.035
            holes.append((X-W*.5,X+W*.5,.158,2.892))
            indoor(s,X,-.179,.103,W+.096,2.843,3.892,'7a6254')
            for sign in (-1,1):
                u=X+sign*1.647
                glazed(s,d,g,u,-.156,.188,1.715,2.654,1,[2.134],dark)
                sitting(d,u,1.712,.133,1.449,'8a4c3b')
                restaurant_table(s,d,u,.842,.125)
                strip(s,X+sign*2.639,-.069,.11,.265,2.803,.235,ash,CASSETTE)
            entry(s,d,g,X,-.154,.177,1.561,2.146,dark,False,False)
            glazed(s,d,g,X,-.154,2.345,1.561,.495,1,(),dark)
            strip(s,X,-.178,.074,W+.18,.087,.206,'72736a',PAVING)
            strip(s,X,-.054,2.868,W+.534,.247,.284,dark,ALLOY)
            notice(d,X+2.621,-.218,1.817,.211,.223,'no_smoking')
            notice(d,X+2.621,-.218,2.12,.212,.221,'cctv')
            lamp(s,d,X-2.755,3.346)
            for u in (.28,L-.352):pipe(s,d,u,H-.158,-.212,dark)
        elif i==2:
            north_restaurant(s,d,g,holes,L,H,dark)
            for u in (.28,L-.352):pipe(s,d,u,H-.189,-.212,dark)
        else:
            for x in (2.45,9.826):
                steel_door(s,d,x,-.123,.227,2.139,2.786,'626768',True,True)
                s.box(x,-.559,-.04,2.318,1.092,.293,'948e82',PAVING)
                notice(d,x+1.454,-.061,1.27,.213,.237,'no_smoking')
            lamp(s,d,6.694,3.56,security=True)
            louvre(s,d,L-2.746,-.072,2.486,1.651,.927)
            d.tube((L-2.845,-.195,3.493),(L-2.845,-.195,H),.094,'999b99',ALLOY,9)
        # Square folded cassette cladding trimmed around every opening.
        cladding(s,L,H,holes,ash,-.017 if i!=0 else -.098)
    frame(s,d,g,b,0)
    deck=H-.31
    for x in (2.351,3.436,4.583,14.291,26.328):
        for y in (6.553,11.498):exhaust(s,d,x,y,deck,.563,.142)
    condenser(s,d,7.456,12.062,deck,1.4)
    condenser(s,d,21.093,11.936,deck,1.002)
    for x in (7.496,21.113):
        rooftop_run(s,d,x,9.914,deck,3.582,.318)
    strip(s,17,8.526,deck,33.664,.178,.219,'a8aba7',ALLOY)
    for k in range(17):d.box(1+k*1.983,8.526,deck+.033,.058,.275,.177,'7a7e7b',FRAME,31)


def boards(s,x,y,z,w,h,c):
    n=round(h/.166)
    s.panel(x,y+.013,z,w,h,'574033',FRAME)
    for j in range(n):
        scale=.948+.013*((j*7+int(x))%9)
        s.panel(x,y,z+j*h/n+.005,w,h/n-.009,tint(c,scale),WOOD)
        s.panel(x,y-.003,z+j*h/n+.006,w,.012,tint(c,scale*1.092),WOOD)


def recessed_dining(s,d,g,x,w):
    z=.363
    recess(s,x,.349,w,2.181,-.186,.081,'47494a',FRAME)
    glazed(s,d,g,x,-.069,z,w,2.15,3,(),'44474c',CLEAR,.065)
    strip(s,x,-.129,.091,w+.126,.311,.278,'d6d6ce',5)
    strip(s,x,-.109,2.518,w+.247,.136,.281,'38393d')
    strip(s,x,-.105,z+1.734,w/3,.087,.094,'46484c')
    square_frame(d,x,-.116,z+.023,w/3-.033,1.721,.031,.055,'606365')
    radiator(d,x-w*.336,.057,.442,w*.267)
    radiator(d,x+w*.335,.057,.442,w*.266)
    dining_window(s,d,x,w,2.528)


def cladding(s,L,h,holes,c,y):
    # A global rainscreen grid clipped at all voids. Narrow spandrels and
    # corner returns keep their real subdivisions at steep viewing angles.
    z0=.091
    mx=round(L/1.316)
    my=round(h/1.138)
    wall(s,L,h-.041,'34383c',FRAME,holes,z0,y+.022,4.31)
    for i in range(mx):
        for j in range(my):
            a,b=i*L/mx,(i+1)*L/mx
            low=z0+j*(h-z0-.041)/my
            high=z0+(j+1)*(h-z0-.041)/my
            cuts=[(max(a,x),min(b,X),max(low,z),min(high,Z)) for x,X,z,Z in holes if z<high and Z>low and x<b and X>a]
            levels=sorted({low,high,*[k for row in cuts for k in row[2:]]})
            for u,v in zip(levels,levels[1:]):
                p=a
                for t,r in sorted([(x,X) for x,X,z,Z in cuts if z<=u and Z>=v]+[(b,b)]):
                    gap=.009
                    if t>p+gap*2 and v>u+gap*2:
                        shade=.96+.01*((i*11+j*17+i*j*7)%9)
                        z=u+(gap if u==low else 0)
                        s.panel((p+t)/2,y,z,t-p-gap*2,v-z-(gap if v==high else 0),tint(c,shade),CASSETTE)
                    p=max(p,r)
    strip(s,L*.5,y-.019,.03,L+.053,.113,.066,'505456',ALLOY)
    strip(s,L*.5,y-.04,h-.133,L+.041,.104,.111,'393d41',FRAME)


def _clinic_grid(s,d,g,x,y,z,widths,h,rails=(),tone='30383e',tag=DARK,t=.066):
    """Continuous beads across equal or unequal lights. Jambs and sash
    hardware follow the pane edges, including the narrow stair sidelights."""
    w=sum(widths)
    if len(set(widths))==1:
        return glazed(s,d,g,x,y,z,w,h,len(widths),rails,tone,tag,t)
    rows=(0,*rails,h)
    cuts=[x-w/2]
    for i,span in enumerate(widths):
        for j,(a,b) in enumerate(zip(rows,rows[1:])):
            pane(g,cuts[-1]+span*.5,y,z+a,span,b-a,tag,4*i+j)
        cuts.append(cuts[-1]+span)
    for u in cuts:
        strip(s,u,y+.012,z,t,h,.136,tone)
        strip(d,u,y-.048,z+.008,t+.021,h-.016,.011,GASKET)
        strip(d,u,y-.061,z,t*.68,h,.012,tint(tone,1.26),ALLOY)
    for ht in rows:
        strip(s,x,y+.002,z+ht-t*.48,w+t,t,.144,tone)
        strip(d,x,y-.064,z+ht-t*.64,w+.024,t*1.27,.009,GASKET)
        strip(d,x,y-.072,z+ht-t*.38,w+t*.71,t*.75,.014,tint(tone,1.25),ALLOY)


def _clinic_hopper(s,d,x,y,z,w,h,opened=False):
    """Bottom hinge. A dark tapered return shows at each side when open."""
    a,b=x-w*.5+.034,x+w*.5-.034
    square_frame(s,x,y-.085,z+.032,w-.066,h-.064,.059,.071,'22292e')
    strip(d,x,y-.123,z+.041,w-.118,.021,.027,'454c50',ALLOY)
    if opened:
        for i,X in enumerate((a,b)):
            tri=[(X,y-.118,z+.052),(X,y-.118,z+h-.041),(X,y-.197,z+h-.061)]
            d.face(tri[::-1] if i else tri,'444d53',ALLOY)
        strip(d,x,y-.155,z+h-.113,w-.086,.062,.117,'20272a')
    for u in (a+.113,b-.113):
        d.tube((u-.039,y-.127,z+.061),(u+.039,y-.127,z+.061),.011,'858887',ALLOY,6)


def _clinic_door(s,d,g,x,y,z,head,w=1.82):
    """Narrow passive leaf, larger opening leaf and one long pull bar."""
    stile=x-w*.109
    tone='282e33'
    _clinic_grid(s,d,g,x,y,z,(w*.391,w*.609),head-z,(),tone,CLEAR,.088)
    strip(s,stile,y-.058,z+.018,.127,head-z-.032,.068,tone)
    strip(d,stile-.019,y-.096,z+.012,.012,head-z-.033,.012,'16191c')
    for sign in (-1,1):
        u=x+sign*(w*.5-.032)
        for h in (.187,head-z-.637,head-z-.204):
            strip(d,u,y-.079,z+h,.079,.094,.049,'262a2c')
            d.tube((u+sign*.032,y-.109,z+h-.008),(u+sign*.032,y-.109,z+h+.103),
                   .017,'292b2b',ALLOY,7,caps=True)
    # Brushed metal on either side of the active leaf, with two small saddles.
    handle(d,stile+.114,y-.079,z+.537,1.157)
    for h in (z+.606,z+1.619):
        d.tube((stile+.114,y+.007,h),(stile+.114,y+.103,h),.015,SILVER,ALLOY,6)
    d.tube((stile+.114,y+.103,z+.537),(stile+.114,y+.103,z+1.694),.019,SILVER,ALLOY,8,caps=True)
    d.tube((stile+.022,y-.098,z+.858),(stile+.022,y-.111,z+.858),.019,'afa994',ALLOY,9,caps=True)
    strip(s,x,y-.012,z-.032,w+.133,.039,.216,'696d6b',ALLOY)


def _clinic_threshold(s,d,x,y,z,w=1.82):
    """Bring the low pavers up to the existing sole height without
    inventing a stair or rail. The door support sits within this strip."""
    front=y-.713
    xs=(x-w*.5-.373,x-w*.5-.063,x+w*.5+.063,x+w*.5+.373)
    ys=(front,front+.159,-.012)
    edge=.195 if y>-.21 else .178 if z<.23 else .188
    for j in range(3):
        for k in range(2):
            def at(a,b):
                return xs[a],ys[b],z-.003 if a in (1,2) and b else edge
            s.face([at(j,k),at(j+1,k),at(j+1,k+1),at(j,k+1)],'98948b',PAVING)
    for i in range(1,9):
        a=xs[1]+i*(xs[2]-xs[1])/9
        d.box(a,(ys[1]+ys[2])*.5,z-.002,.006,ys[2]-ys[1],.001,'75736d',PAVING,16)
    for j in range(4):
        d.box(x,ys[1]+.069+j*.157,z-.001,w+.115,.006,.001,'797671',PAVING,16)
    strip(s,x,-.022,.137,w+.125,z-.138,.037,'7c7974',PAVING)


def _clinic_heater(d,x,w):
    """Open cast fins stand on risers just behind the outside pane."""
    w=min(w*.663,.968)
    color='eaded0'
    for z in (.318,.647):
        d.tube((x-w*.534,.104,z),(x+w*.534,.104,z),.018,color,ROOM,6,caps=True)
    for i in range(10):
        a=x+(i-4.5)*w*.1
        d.box(a,.106,.296,.043,.087,.369,'dedecf',ROOM,27)
        d.panel(a,.061,.307,.022,.345,'efece0',ROOM)
    for t in (-1,1):
        u=x+t*w*.519
        d.tube((u,.11,.121),(u,.11,.334),.013,color,ROOM,5)
        d.box(u,.105,.307,.042,.047,.031,'aaa796',ROOM,27)


def floral_display(s,d,x,y,z,w):
    """Short clusters in kraft and green sleeves on the window sides."""
    s.box(x,y,z,w,.607,.281,'65594a',ROOM,31)
    colors=('ae3346','de8b95','e8c8a1','b8272f','ecb951','dda4b5','f2e4d5')
    n=max(3,round(w/.316))
    for i in range(n):
        u=x+w*((i+.5)/n-.5)
        v=y+.146*(1 if i%2 else -1)
        t=z+.423+.164*(i%3)
        d.tube((u,v,z+.273),(u,v,t+.123),.075,('78694c','68723f','b79570')[i%3],ROOM,7,.127,True)
        for j in range(4):
            a=2.39996*(j+3*i)
            A=u+.123*cos(a);B=v+.118*sin(a)
            base=t+.249+(j%3)*.026
            d.face([(u-.027,v,t+.079),(u+.031,v,t+.061),(A+.047,B,base+.067),(A-.047,B,base+.018)],
                   ('677842','51652c','839347')[(i+j)%3],ROOM)
            c=colors[(i*3+j//3)%len(colors)]
            d.tube((A,B,base-.008),(A+.011,B+.008,base+.083),.034,c,ROOM,6,.073,True)
            # Folded petal tips shade the otherwise flat top of each bloom.
            for theta in (a,a+2.06,a+4.13):
                d.face([(A+.011,B+.008,base+.084),
                        (A+.073*cos(theta),B+.062*sin(theta),base+.077),
                        (A+.049*cos(theta+.89),B+.048*sin(theta+.89),base+.123)],
                       tint(c,1.21),ROOM)


def clinic_room(s,d,x,z,widths,h,blinds,plant=False):
    w=sum(widths)
    indoor(s,x,.008,z-.002,w+.034,h+.021,2.629,'8d908d','787d7c','71706e','c7cbc6')
    left=x-w*.5
    for j,span in enumerate(widths):
        u=left+span*.5
        left+=span
        d.box(u,.889,z+h-.062,.036,1.323,.039,'c1c2bb',ROOM,31)
        size=min(span*.642,.722)
        s.box(u,.933+(j%2)*.745,z+h-.103,size,.429,.042,'ecf3eb',LIGHT,31)
        if j in blinds:
            low=z+.689+(.033 if j%2 else 0)
            s.panel(u,.151,low,span-.047,z+h-low+.006,'bac8ce',POLYMER)
            for q in range(32):
                d.panel(u,.142,low+.022+q*.065,span-.059,.009,'8fa1a8',ROOM)
            strip(d,u,.123,low-.018,span-.052,.041,.035,'a5adac')
            strip(d,u+span*.416,.105,low+.016,.011,2.013,.012,'e0e2db',ROOM)
        elif not plant:
            s.panel(u,2.522,z+.293,span*.863,h*.686,'758383',ROOM)
            d.panel(u,2.51,z+.416,span*.713,h*.535,'c8d0c9',ROOM)
            if j%2:d.box(u,1.97,z+.012,span*.662,.421,.662,'969994',ROOM,31)
    if plant:
        # The upper corner ceiling and exposed beam show in the night view.
        s.box(x-w*.217,1.289,z+h-.646,w*.553,.188,.315,'d5a333',ROOM,31)
        s.box(x+w*.261,2.51,z,w*.448,.167,h-.043,'c6bcab',ROOM,31)
        for y in (.522,1.679,2.211):
            d.tube((x-w*.491,y,z+h-.167),(x+w*.491,y,z+h-.167),.024,'aaa99e',ROOM,6)
        for j in range(8):
            u=x+w*(j-3.5)/8
            d.box(u,1.408,z+h-.048,.042,2.38,.046,'acaea9',ROOM,27)
    elif not blinds:
        plants(d,x,.541,z+.142,min(w*.642,1.476))



def _florist_room(s,d,x,w,z):
    """A pale slatted soffit and spots above a clear central vestibule."""
    indoor(s,x,.012,.117,w+.043,3.196,3.368,'d4c1a7','c7c4aa','a59884','e3dfcd')
    for sign in (-1,1):
        u=x+sign*w*.318
        shelf=min(2.627,w*.328)
        plate(s,u,3.276,.183,shelf,1.976,'bouquets')
        for q in (.178,.856,1.513,2.166):
            strip(d,u,3.216,q,shelf+.021,.039,.146,'675a4c',ROOM)
        floral_display(s,d,u,2.514,.137,shelf*.961)
    # Behind the working aisle the inside partition can be read through
    # the entrance. No second transparent draw is needed.
    for sign in (-1,1):
        u=x+sign*.434
        s.panel(u,2.968,z,.855,2.315,'aca893',ROOM)
        d.panel(u,2.934,z+.11,.74,1.938,'bfb9a1',ROOM)
    for j in (-1,0,1):
        strip(s,x+j*.874,2.893,z,.063,2.332,.102,'58554b',ROOM)
    strip(s,x,2.883,z+2.283,1.801,.068,.116,'666559',ROOM)
    strip(d,x+.081,2.795,z+.586,.019,.937,.049,'d1c4ac',ROOM)
    count=round(w/.133)
    for j in range(count):
        u=x+w*((j+.5)/count-.5)
        d.box(u,1.598,3.142,.089,2.918,.103,'ccc5b5',ROOM,43)
    for j in range(2):
        v=.59+1.405*j
        for k in range(ceil(w/1.33)):
            u=x+w*((k+.5)/ceil(w/1.33)-.5)
            d.tube((u,v,3.088),(u,v,3.141),.086,'b4aa94',ROOM,8)
            d.tube((u,v,3.075),(u,v,3.089),.073,'fff5dd',LIGHT,8,caps=True)
    s.box(x,.228,2.692,w-.093,.062,.037,'f6f2e3',LIGHT)
    for j in (-1,1):
        d.box(x+w*.24*j,1.547,3.069,.026,2.424,.032,'fff5dd',LIGHT)


def _grill_room(s,d,x,w):
    indoor(s,x,.012,.135,w+.043,3.14,3.358,'434043','877462','b5a995','929087')
    for sign in (-1,1):
        a=x+w*.291*sign
        sitting(d,a,1.652,.151,w*.224,'d6a43c' if sign<0 else '498081')
        restaurant_table(s,d,a,1.082,.154,.792)
        for j in range(14):
            strip(d,a+(j-6.5)*.132,3.314,.153,.119,2.876,.063,
                  ('b8966a','bba787','d1ac7f')[j%3],ROOM)
    s.box(x+.537,2.685,.151,2.069,.681,.952,'346565',ROOM,31)
    d.box(x+.537,2.681,1.097,2.147,.734,.047,'ae9067',ROOM)
    for j in range(4):
        a=x+w*((j+.5)/4-.5)
        d.box(a,1.614,3.045,.114,2.805,.123,'706d63',ROOM)
        for k in (.817,2.381):s.box(a,k,3.004,.081,1.103,.035,'fff8d9',LIGHT)
    for j,name in enumerate(('24ч','КАФЕ','24ч')):
        letters(d,name,x+(j-1)*w*.205,-.078,2.849,w*(.107 if j==1 else .081),.234,
                'f38972' if j==1 else '6fc981','4c5246',.018)


def clinical_bay(s,d,g,x,w,n,site):
    # The angled bay has five lights, with the centre widened over the door.
    tone='2f373f'
    wing=(w-1.826)/2
    widths=(wing/2,wing/2,1.826,wing/2,wing/2) if site=='roses' else (w/n,)*n
    for z in (3.255,7.122):
        a=x-w/2
        for step in widths:
            s.panel(a+step*.5,-.164,z,step,1.036,'22292e',FRAME)
            s.panel(a+step*.5,-.181,z,step-.015,1.036,'39414b',FRAME)
            a+=step
        strip(s,x,-.194,z-.023,w+.029,.056,.084,tone)
        strip(d,x,-.202,z+1.014,w+.044,.036,.061,'51595d',ALLOY)
    for j in range(2):
        z,h,rails=(8.158,2.112,(.666,)) if j else (4.291,2.812,(.676,2.333))
        _clinic_grid(s,d,g,x,-.126,z,widths,h,rails,tone)
        openers=(3,) if site=='roses' else (1,3) if n==5 else (0,2)
        u=x-w*.5
        for k,step in enumerate(widths):
            if k in openers:
                _clinic_hopper(s,d,u+step*.5,-.126,z,step,rails[0],site=='flowers' and not j and k==2)
            u+=step
        blinds=() if j else {'grill':tuple(range(n)),'lease':(0,),'flowers':(n-1,)}.get(site,())
        clinic_room(s,d,x,z,widths,h,blinds,j==1 and site=='roses')
    # The heater and the low opening light sit in distinct, stacked panes.
    # Only the outside leaf on each flank has a black pivot frame.
    threshold=.222 if site=='roses' else .242
    h=.163
    for sign in (-1,1):
        X=x+(w-wing)*.5*sign
        count=2 if n==5 else 1
        span=wing/count
        _clinic_grid(s,d,g,X,-.126,h,(span,)*count,3.255-h,(.735,1.451,2.557),tone,CLEAR)
        for i in range(count):
            _clinic_heater(d,X+(i-.5*(count-1))*span,span)
        _clinic_hopper(s,d,X+sign*(wing-span)*.5,-.126,h+.735,span,.716,site=='flowers' and sign>0)
        if site in ('flowers','roses'):
            floral_display(s,d,X,.737,.133,wing*.785)
    head=2.357
    # The flanks supply both jambs of this fixed transom.
    pane(g,x,-.126,head,1.826,2.72-head,CLEAR)
    pane(g,x,-.126,2.72,1.826,.535,CLEAR)
    for z in (2.72,3.255):
        strip(s,x,-.124,z-.032,1.781,.066,.144,tone)
        strip(d,x,-.191,z-.042,1.775,.084,.009,GASKET)
        strip(d,x,-.198,z-.025,1.778,.049,.014,'394448',ALLOY)
    strip(s,x,-.179,head-.048,1.823,.096,.196,tone)
    _clinic_threshold(s,d,x,-.239,threshold)
    _clinic_door(s,d,g,x,-.226,threshold,head)
    for sign in (-1,1):strip(s,x+sign*.921,-.185,.133,.067,head-.102,.22,tone)
    if site in ('flowers','roses'):_florist_room(s,d,x,w,.152)
    if site=='grill':
        _grill_room(s,d,x,w)
        letters(s,'ШАШЛЫК МАШЛЫК',x,-.348,3.447,w*.956,.562,'ffcb3b','936a26',.161,.017)
        letters(s,'ДЕТСКОЕ ОТДЕЛЕНИЕ',x,-.328,7.378,w*.832,.491,'f2f3eb','7e8285',.134)
    elif site=='lease':
        letters(s,'СТОМАТОЛОГИЯ',x,-.321,7.391,w*.812,.458,'f3f4ed','737d83',.131)
        indoor(s,x,.012,.132,w+.043,3.141,2.62,'646369','726c67','847973','8a8577')
        # The frontal reference shows an empty bay. Omit the contact number.
        letters(d,'АРЕНДА',x-w*.352,-.078,1.844,wing*.821,.176,'f3eee1','8f8982',.012)
    elif site=='flowers':
        letters(s,'ЦВЕТЫ',x-w*.259,-.329,3.459,w*.464,.497,'db3735','922423',.138)
        letters(s,'24 ЧАСА',x+w*.232,-.335,3.475,w*.493,.463,'52aa59','306534',.146)
    else:
        letters(s,'МИЛЛИОН РОЗ',x,-.315,3.458,w*.673,.472,'df3636','823432',.126)
        letters(s,'ВЗРОСЛАЯ СТОМАТОЛОГИЯ',x,-.311,7.391,w*.881,.476,'eae9e3','737477',.122)
        letters(s,'ИМПЕРИУМ',x-w*.035,-.158,10.775,w*.476,.456,'efece8','999895',.153)
        for i,label in enumerate(('КЛУБ','КИБЕР')):
            letters(s,label,x+w*(.267+.013*i),-.161,10.793+i*.237,w*(.091+.026*i),.191,'efbe3e','987138',.156)
        for sign in (-1,1):
            u=x-w*.324
            blade=[(u,-.153,10.76),(u+sign*.342,-.153,11.242),(u+sign*.081,-.153,11.09)]
            if sign<0:blade.reverse()
            s.face(blade,'dbb043',LIGHT)
            for j,b in enumerate(blade):
                a=blade[j-1]
                s.face([a,(a[0],-.004,a[2]),(b[0],-.004,b[2]),b],'90743c',ALLOY)
    for sign in (-1,1):
        strip(s,x+sign*(w*.5+.037),-.103,.123,.126,10.169,.272,'36383b')
        strip(d,x+sign*(w*.5+.04),-.242,.129,.056,10.149,.018,'656669',ALLOY)
    strip(s,x,-.051,10.268,w+.125,.126,.242,'37373a')



def tooth(s,d,x,z):
    profile=[(-.016,.225),(-.165,.281),(-.286,.19),(-.24,.046),(-.182,-.047),(-.161,-.226),
             (-.101,-.308),(-.048,-.246),(0,-.117),(.057,-.247),(.114,-.315),(.178,-.212),
             (.193,-.042),(.249,.075),(.251,.22),(.154,.284)]
    for i,(a,b) in enumerate(profile):
        c,e=profile[i-1]
        s.tube((x+a,-.189,z+b),(x+c,-.189,z+e),.022,'283544',FRAME,5)
    for i in range(32):
        a=i*pi/16
        b=(i+1)*pi/16
        d.tube((x+.451*cos(a),-.189,z+.451*sin(a)),(x+.451*cos(b),-.189,z+.451*sin(b)),.013,'36434c',FRAME,4)


def _clinic_print(d,line,x,y,z,w,h,col):
    # Printed faces only. Channel returns would add unseen geometry here.
    glyphs=type(d)()
    letters(glyphs,line,x,y,z,w,h,col,col,.004)
    for face,tag in zip(glyphs.faces,glyphs.tags):
        if tag==LIGHT:d.face([glyphs.verts[k] for k in face],col,ROOM)


def _stair_notices(d,C):
    # Three tenant boards. These are plain typeset summaries of the large
    # print in the April entry view. No codes, copied artwork or contacts.
    x=C-1.779
    strip(d,x,-.028,1.283,.426,.677,.052,'ded8cb',PORCELAIN)
    _clinic_print(d,'ВЕЙДЕНТ',x,-.061,1.816,.293,.047,'5e5547')
    _clinic_print(d,'9-21',x+.026,-.061,1.526,.281,.125,'413e37')
    _clinic_print(d,'2 ЭТАЖ',x,-.061,1.344,.16,.033,'665b4b')
    strip(d,x-.164,-.056,1.457,.037,.266,.009,'5e5146',ROOM)
    for sign in (-1,1):
        for u in (-1,1):
            d.tube((x+u*.189,-.056,1.618+.31*sign),(x+u*.189,-.065,1.618+.31*sign),
                   .008,'837f71',ALLOY,6,caps=True)
    x=C+1.792
    strip(d,x,-.028,1.831,.713,.427,.051,'414545')
    _clinic_print(d,'ИМПЕРИУМ',x,-.06,2.10,.47,.058,'f7efdf')
    _clinic_print(d,'24',x,-.06,1.951,.086,.096,'e2ba44')
    for i in range(17):
        u=x-.344+.04*i
        for z in (1.844,2.207):
            d.face([(u,-.058,z),(u+.019,-.058,z),(u+.044,-.058,z+.037),(u+.025,-.058,z+.037)],
                   'd6b63f',ROOM)
    strip(d,x,-.022,1.133,.493,.646,.037,'78b690',ENAMEL)
    strip(d,x,-.044,1.175,.437,.561,.014,'e4e5d5',PORCELAIN)
    _clinic_print(d,'8:00',x,-.058,1.497,.237,.066,'456450')
    _clinic_print(d,'21:00',x,-.058,1.385,.274,.067,'456450')
    for u in (-1,1):strip(d,x,-.054,1.457+.174*u,.356,.011,.009,'62926f',ROOM)
    # Reader is on the left reveal, close to the passive leaf.
    strip(d,C-1.387,-.077,1.242,.096,.205,.059,'292d2c')
    d.panel(C-1.387,-.11,1.358,.056,.043,'8ba48f',LIGHT)


def _tower_stairs(s,d,x,w):
    # A return flight and half landing fit behind the transparent staircase.
    # Only the landings and ceiling lamps can be positioned from the photos.
    indoor(s,x,.14,.181,w+.053,13.165,4.078,'ad9b84','978b78','8e816d','8d8176')
    for level in range(4):
        z=.196+level*3.375
        if level:
            s.box(x,.633,z-.162,w-.011,.984,.162,'a19281',ROOM)
            d.box(x,.202,z-.165,w-.046,.037,.19,'c0b6a6',ROOM)
        s.box(x,.817,z+2.854,.926,.356,.042,'f4e7d5',LIGHT,31)
        if level==3:continue
        pendant(s,d,x,.831,z+2.552,.312)
        s.box(x,3.749,z+1.517,w-.033,.922,.17,'ae9e8a',ROOM)
        for side in (-1,1):
            u=x+side*.611
            def run(j):
                return 1.125+j*.241, z+.1875*(j if side<0 else 18-j)
            for j in range(9):
                y,h=run(j+.5)
                s.box(u,y,h-.157,1.143,.247,.251,'aba28e',ROOM,31)
                d.box(u,y-.115,h+.092,1.141,.03,.012,'ded5ba',ROOM,19)
            for j in (0,3,6,9):
                y,h=run(j)
                d.tube((x+side*.067,y,h),(x+side*.067,y,h+.864),.016,'9e998e',ROOM,6)
            v,t=run(0)
            a,b=run(9)
            s.tube((x+side*.067,v,t+.86),(x+side*.067,a,b+.86),.026,'9a8b76',ROOM,7)
        d.tube((x-.069,3.294,z+2.548),(x+.069,3.294,z+2.548),.027,'9a8b76',ROOM,7)


def tower(s,d,g,L,T):
    C=L/2
    w=L*.584
    shade='30383c'
    y=.038
    leaves=(w*.148,w*.704,w*.148)
    # Independent glass fields interrupted by opaque spandrels. A wide
    # bottom-hinged centre sash is flanked by slim fixed side lights.
    for bottom,top,rails in ((2.367,3.319,()),(4.489,6.962,(.762,2.082)),
                             (8.205,10.,(.745,)),(11.274,13.161,(.68,))):
        _clinic_grid(s,d,g,C,y,bottom,leaves,top-bottom,rails,shade,DARK,.058)
        if rails:_clinic_hopper(s,d,C,y,bottom,leaves[1],rails[0])
    for low,high in ((3.319,4.489),(6.962,8.205),(10.,11.274)):
        u=C-w*.5
        for step in leaves:
            s.panel(u+step*.5,y-.053,low,step-.013,high-low,'353d46')
            u+=step
        s.panel(C,y-.045,low,w,high-low,'191e23')
    for z,r in ((7.59,.498),(10.625,.399)):
        s.tube((C,.014,z),(C,-.152,z),r+.033,'44454a',ALLOY,28,caps=True)
        s.tube((C,-.151,z),(C,-.173,z),r,'e8ebe9',LIGHT,32,caps=True)
    tooth(s,d,C,7.59)
    for sign in (-1,1):
        s.face([(C+sign*u,-.19,10.637+t) for u,t in
                ((.008,-.224),(.019,.034),(.187,.202),(.333,.237),(.273,.04),(.116,-.122))],'e4b231',LIGHT)
    for sign in (-1,1):
        u=C+sign*(w+1.835)/4
        _clinic_grid(s,d,g,u,y+.024,.156,((w-1.836)*.5,),2.211,(),shade,DARK)
    _clinic_threshold(s,d,C,-.183,.237,1.828)
    _clinic_door(s,d,g,C,.016,.237,2.367,1.828)
    strip(s,C,.066,2.32,w+.086,.097,.201,shade,ALLOY)
    strip(s,C,.062,.106,w+.066,.055,.272,'4c4b46')
    strip(s,C,.064,13.136,w+.176,.134,.226,'3f4447',ALLOY)
    _stair_notices(d,C)
    _tower_stairs(s,d,C,w)


def _tower_return(s,d,g,L,i,holes):
    # Both re-entrant faces are dark glazing within the brick piers.
    # Stay at the masonry line to leave the re-entrant pavement clear.
    left,right=(.217,L-.733) if i==2 else (.733,L-.217)
    x,w=(left+right)*.5,right-left
    holes.append((left,right,.149,13.151))
    recess(s,x,.149,w,13.002,0,.19,'736963',6)
    for z,h,rails in ((.149,3.17,(.859,2.577)),(4.489,2.473,(.762,2.082)),
                      (8.205,1.795,(.745,)),(11.274,1.877,(.68,))):
        glazed(s,d,g,x,.119,z,w,h,1,rails,'2e353b',DARK)
        indoor(s,x,.208,z-.009,w+.039,h+.022,.383,'343a40','3e4241','433f3d','404240')
    for low,high in ((3.319,4.489),(6.962,8.205),(10.,11.274)):
        strip(s,x,.11,low,w,high-low,.113,'333b42')
    for u in (left,right):
        strip(s,u,.081,.124,.066,13.077,.171,'343839')
    if i!=2:return
    # Black foot, yellow offset and grey valve bands on the south jamb.
    a=right-.292
    path=((a-.34,.014,.101),(a-.34,.014,.763),(a-.269,.014,.823),
          (a-.053,.014,.823),(a,.014,.882),(a,.014,13.528))
    for i1,(p,q) in enumerate(zip(path,path[1:])):
        s.tube(p,q,.041,'d8ae38',ALLOY,9)
        if i1<4:d.tube((q[0],q[1],q[2]-.027),(q[0],q[1],q[2]+.027),.043,'d4a731',ALLOY,8)
    s.tube((a-.34,.014,.061),(a-.34,.014,.493),.049,'242929',FRAME,9,caps=True)
    d.tube((a,.014,1.361),(a,.014,1.504),.055,'666666',ALLOY,10)
    d.tube((a,.014,1.269),(a,.014,1.374),.048,'a63f35',ENAMEL,9)
    for j in range(6):
        z=2.008+2.157*j
        d.box(a+.161,.014,z,.387,.053,.032,'686e69',ALLOY)
        d.tube((a,.014,z-.015),(a,.014,z+.051),.052,'6c6b63',ALLOY,9)



def cabinet(s,d):
    # The source map already reserves this equipment pad and a 1.77 m solid.
    for f in (s,d):f.frame(135.85,-104.1,pi*.5)
    blue='26648c'
    yellow='e7b834'
    # The yellow marker stands in front of the flower shop, inside the cage.
    s.tube((.981,.461,.039),(.981,.461,10.559),.034,'d1aa40',ALLOY,8)
    d.tube((.981,.461,10.555),(.981,.461,10.776),.016,'414649',FRAME,6,caps=True)
    for z in (.467,1.489):
        strip(d,.987,.588,z,.062,.045,.305,'335575')
    for sign in (-1,1):
        strip(s,.686*sign,0,-.148,.086,1.019,.173,'676968',ALLOY)
        s.tube((.906*sign,.018,-.093),(.906*sign,.018,1.421),.058,yellow,ENAMEL,9)
        s.tube((.906*sign,.018,1.416),(.691*sign,.018,1.416),.061,yellow,ENAMEL,9)
        for a in (.221,.487,1.003):
            d.tube((.906*sign,.018,a),(.906*sign,.018,a+.047),.077,'956e29',ALLOY,9)
    s.box(0,0,.746,1.598,.585,.842,yellow,CASSETTE)
    s.box(0,0,1.583,1.668,.651,.034,'ce9f29',ALLOY)
    for sign in (-1,1):
        d.box(.393*sign,-.318,.772,.773,.054,.787,'f2bc28',ENAMEL)
        d.box(.06*sign,-.362,.904,.051,.042,.156,'8b611e',FRAME)
        for i in range(3):d.panel(.393*sign,-.357,1.342+.049*i,.245,.018,'8f6f2b',FRAME)
        for t in (-1,1):
            strip(s,1.116*sign,.704*t,-.145,.048,1.879,.054,blue)
        for z in (.147,1.717):
            s.box(0,sign*.704,z,2.277,.048,.048,blue,FRAME)
            s.box(1.116*sign,0,z,.048,1.431,.046,blue,FRAME)
        for j in range(16):
            d.panel((j-7.5)*.139,sign*.707,.154,.013,1.574,'467fa3',FRAME)
        for j in range(10):
            d.box(sign*1.116,(j-4.5)*.139,.154,.011,.011,1.573,'376892',FRAME,3)
        for j in range(11):
            d.box(sign*1.122,0,.21+j*.144,.011,1.4,.012,'367099',FRAME,3)
            d.panel(0,sign*.709,.21+j*.144,2.241,.012,'3a6d92',FRAME)
    strip(d,.617,-.723,.121,.047,1.639,.069,blue)
    d.panel(.034,-.351,1.108,1.229,.017,'ad3525',ENAMEL)


def _clinic_pavement(s,d,i,L):
    # One low strip of small pavers, with a deeper projection around the
    # stair tower. Keep the thresholds on the existing walkable steps.
    if i==3:
        a,b,front,rear=-.737,L+.731,-1.387,-.012
    elif i==2:
        a,b,front,rear=.971,L,-.737,-.012
    elif i==4:
        a,b,front,rear=0,L-.963,-.731,-.012
    elif i==6:
        a,b,front,rear=-.291,L+.203,-.959,-.012
    else:
        a,b,front,rear=0,L,-.969 if i==1 else -.962,-.012
    z={1:.182,2:.185,3:.189,4:.185,5:.182,6:.172}[i]
    width=b-a
    depth=rear-front
    s.box((a+b)*.5,(rear+front)*.5,-.147,width,depth,z+.147,'98948b',PAVING,31)
    n=ceil(width/.969)
    for j in range(n):
        u=a+(j+.5)*width/n
        d.box(u,front+.04,-.01,width/n-.008,.093,z+.014,'a19e97',PAVING,31)
    if i in (1,3,5,6):
        count=ceil(width/.247)
        for j in range(1,count):
            u=a+j*width/count
            d.box(u,(front+rear+.091)*.5,z+.001,.006,depth-.093,.001,'716f6a',PAVING,16)
        for j in range(1,ceil((depth-.09)/.158)):
            d.box((a+b)*.5,front+.087+j*.158,z+.003,width-.002,.006,.001,'73716a',PAVING,16)


def _clinic_lamp(s,d,x,z=4.116):
    """Small up/down wall light. Warm discs use the existing light finish."""
    strip(d,x,-.039,z-.092,.092,.183,.084,'363638')
    s.tube((x,-.101,z-.12),(x,-.101,z+.12),.067,'24282b',FRAME,10)
    for sign in (-1,1):
        a=z+.122*sign
        d.tube((x,-.101,z+.106*sign),(x,-.101,a),.069,'383a38',ALLOY,10)
        s.tube((x,-.101,a),(x,-.101,a+.007*sign),.058,'ffe2a5',LIGHT,10,caps=True)


def _clinic_membrane(s,p,back,h):
    """Split the membrane at the penthouse and the light T on the aerial.
    Coplanar triangles share one metric UV system for the deck AO pass."""
    s.frame()
    first=len(s.faces)
    south,north=p[2][1],p[5][1]
    inner,outer=122.608,124.651
    def west(y):
        a,b=p[0],p[8]
        return a[0]+(y-a[1])*(b[0]-a[0])/(b[1]-a[1]),y
    def east(y):
        a,b=p[1:3] if y<=south else p[5:7]
        return a[0]+(y-a[1])*(b[0]-a[0])/(b[1]-a[1]),y
    dark='686969'
    s.roof([p[0],p[1],east(-119.113),west(-119.113)],h,dark)
    levels=(-119.113,-117.567,-114.921,south,north,-109.748)
    for j,(a,b) in enumerate(zip(levels,levels[1:])):
        s.roof([west(a),(inner,a),(inner,b),west(b)],h,dark)
        s.roof([(inner,a),(outer,a),(outer,b),(inner,b)],h,'b9b8ae')
        right=(back,a),(back,b)
        if j!=3:right=east(a),east(b)
        s.roof([(outer,a),*right,(outer,b)],h,'bbb9b1' if j==1 else dark)
    s.roof([west(-109.748),east(-109.748),*p[6:]],h,dark)
    for i in range(first,len(s.faces)):
        s.tags[i]=TAR
        for v in s.faces[i]:
            a,b=s.verts[v][:2]
            s.uv[v]=(a-p[0][0],b-p[0][1])


def _clinic_roof(s,d,g,b,H,T,xback,color):
    # The satellite view sets the west wall about 4.5 m in from the
    # back of the main block. The tower is longer than the street projection.
    W=frame(s,d,g,b,3)
    p=b['outline']
    depth=p[3][0]-xback
    a,b2=p[3][0]-p[2][0],p[4][0]-p[5][0]
    # A closed slab below the visible felt also provides a level landing.
    s.box(W*.5,depth*.5,T-.169,W+.065,depth+.057,.201,'646563',ALLOY)
    s.face([(-.031,-.025,T+.049),(W+.031,-.025,T+.049),
            (W+.031,depth+.025,T+.049),(-.031,depth+.025,T+.049)],'676967',TAR)
    s.box(W*.5,depth-.048,H-.364,W,.098,T-H+.245,color,6,15)
    for x,start in ((.042,a),(W-.042,b2)):
        dr=depth-start
        s.box(x,(start+depth)*.5,H-.364,.087,dr+.008,T-H+.245,color,6,15)
        s.box(x,(start+depth)*.5,T-.131,.175,dr+.076,.147,'4e5557',FRAME,31)
        for j in range(1,5):
            strip(s,x,start+j*dr/4,T,.046,.739,.049,'414647')
        for z in (.347,.693):
            strip(s,x,(start+depth)*.5,T+z,.043,.039,dr+.045,'434748')
    strip(s,W*.5,depth-.039,T-.131,W+.042,.147,.169,'4e5557')
    strip(s,W*.5,depth-.05,T,.046,.739,.051,'44484a')
    for z in (.347,.693):
        strip(s,W*.5,depth-.04,T+z,W+.04,.039,.039,'40464a')
    for f in (s,d):f.frame()
    # Pale, small pieces of plant are clustered by the west edge. Individual
    # unit types, risers and the short line into the enclosure are estimates.
    for x,y,k in ((121.758,-115.32,.535),(121.955,-114.294,.476)):
        condenser(s,d,x,y,H-.31,k)
    exhaust(s,d,121.284,-98.448,H-.31,.571,.187)
    exhaust(s,d,121.825,-116.48,H-.31,.558,.132)
    for off in (0,.129):
        s.tube((122.367,-114.298+off,H-.098),(xback+.038,-114.298+off,H-.098),.042,'aca79a',ALLOY,8)
        s.tube((xback-.166,-114.298+off,H-.098),(xback-.166,-114.298+off,H+.179),.042,'a49d90',ALLOY,8)
        s.tube((xback-.166,-114.298+off,H+.171),(xback+.031,-114.298+off,H+.171),.043,'a49d90',ALLOY,8)


def _clinic_base(s,L,h,color,holes,base):
    """Salt staining is strongest at the foot of the entrance piers.
    The coloured lower units follow the world-space bond in Envelope."""
    low=.163
    wall(s,L,low,'8b837c',6,holes,z0=.104,maxsize=.725)
    origin=s.x*s.c+s.y*s.s
    edges=sorted((a,b) for a,b,_,_ in holes)+[(L,L)]
    for j in range(int((low+base)//.083),ceil((.546+base)/.083)):
        top=(j+1)*.083-base
        phase=origin+.13*(j%2)
        left=0
        for right,skip in edges:
            first=int((left+phase)//.26)
            for k in range(first,ceil((right+phase)/.26)):
                a,end=max(left,k*.26-phase),min(right,(k+1)*.26-phase)
                if end-a<.0001:continue
                fade=max(0.,min(1.,(.542-low)*2.95))
                salt=fade*(.23+((k*13+j*37)%19)*.036)
                shade=tuple(round(u+(v-u)*salt) for u,v in zip(bytes.fromhex(color),(181,179,171)))
                s.panel((a+end)*.5,0,low,end-a,top-low,shade,6)
            left=skip
        low=top
    wall(s,L,h-.04,color,6,holes,z0=low,maxsize=1.174)


def clinic(s,d,g,b):
    H,T=11.68,14.5
    color='72665d'
    dark='40464a'
    footing(s,b,.113,'554f48')
    p=b['outline']
    back=124.971
    _clinic_membrane(s,p,back,H-.31)
    for i in range(9):
        L=frame(s,d,g,b,i)
        h=T if i in (2,3,4) else H
        holes=[]
        if i in (1,5,6):
            sites=(((L*.297,L*.485,5,'grill'),(L*.803,L*.357,3,'lease')) if i==1 else
                   ((L*.5,L*.876,3,'flowers'),) if i==5 else ((L*.5,L*.823,5,'roses'),))
            for x,w,n,name in sites:
                holes.append((x-w*.5,x+w*.5,.135,10.274))
                clinical_bay(s,d,g,x,w,n,name)
            if i==1:
                for x in (.349,.508*L):_clinic_lamp(s,d,x)
            if i==6:
                # Fine pale conductor clamped to the corner pier.
                s.tube((.143,-.053,.089),(.143,-.053,h-.083),.013,'a4a09a',ALLOY,6)
                for j in range(12):
                    strip(d,.143,-.044,.212+j*.987,.046,.029,.079,'9d9990',ALLOY)
                for x in (.466,L-.427):_clinic_lamp(s,d,x)
            if i==5:_clinic_lamp(s,d,L-.144)
            for x in (.149,L-.117):
                strip(d,x,-.063,3.026,.067,.104,.106,'4c4c48')
                d.tube((x,-.113,3.075),(x,-.145,3.075),.031,'e1decd',ALLOY,8,caps=True)
        if i==3:
            holes=[(L*.208,L*.792,.135,13.208)]
            tower(s,d,g,L,T)
            for j in (-1,1):
                strip(s,L*.5+L*.296*j,.048,.128,.118,13.117,.169,'514e49',6)
                strip(d,L*.5+L*.294*j,-.051,.119,.035,13.143,.046,'494744',ALLOY)
                _clinic_lamp(s,d,L*.5+2.002*j)
        if i in (2,4):
            _tower_return(s,d,g,L,i,holes)
        if i in (1,2,3,4,5,6):
            _clinic_pavement(s,d,i,L)
        # The 2025 panoramas show uninterrupted brick on the short north
        # and south returns. The rear service wall remains an estimate.
        if i==8:
            n=7
            for j in range(n):
                x=(j+.5)*L/n
                if j==1:
                    holes.append((x-.841,x+.841,.172,2.561))
                    indoor(s,x,.024,.126,1.731,2.523,1.168,'4f5654')
                    entry(s,d,g,x,-.078,.169,1.682,2.388,'33393e')
                    lamp(s,d,x,2.916)
                for level in range(3):
                    if level==0 and j in (1,3,6):continue
                    z=1.08+3.476*level
                    holes.append((x-.984,x+.984,z,z+2.08))
                    y=-.105 if level==0 else .153
                    indoor(s,x,y+.077,z-.04,2.047,2.156,.713,'6b736d')
                    recessed_office(s,d,g,x,z,1.968,2.08,y,(j+level+1)%3)
            for x in (.32,L-.299):pipe(s,d,x,H-.04,c='656968')
            for x in (3.248,11.687,19.347,26.187):ac(s,d,x,3.703)
        # The pale bottom courses are most noticeable beside the stair door.
        if i in (1,2,3,4,5,6):
            _clinic_base(s,L,h,color,holes,b['base'])
        else:wall(s,L,h-.04,color,6,holes,z0=.104,maxsize=1.174)
        if i==8:
            for z in (3.226,7.076,10.375):
                strip(s,L*.5,-.028,z,L+.018,.109,.065,'594b41',6)
                strip(d,L*.5,-.068,z+.095,L+.042,.016,.065,'817362',6)
        coping(s,d,L,h,dark,.31,True)
    _clinic_roof(s,d,g,b,H,T,back,color)
    cabinet(s,d)



def recessed_office(s,d,g,x,z,w,h,y,blinds):
    recessed=max(y,0.)+.075
    recess(s,x,z,w,h,min(y-.061,0),recessed,'695c4e',6)
    glazed(s,d,g,x,y,z,w,h,2,[h-.562],'363c40',DARK,.064)
    sill(s,d,x,-.018,z,w)
    square_frame(d,x+w*.25,y-.076,z+h-.556,w*.5-.066,.553,.045,.054,'31383a')
    if blinds:
        for sign in (-1,1):
            f=.778 if sign>0 else .613
            s.panel(x+sign*w/4,y+.131,z+h*(1.-f),w*.5-.059,h*f,'919a9d',POLYMER)
    else:
        d.box(x,y+.533,z+h-.081,1.135,.224,.026,'f4f1df',LIGHT,31)
        d.panel(x+.146,y+.63,z+.12,w*.357,h*.66,'7e817c',ROOM)


def ac(s,d,x,z):
    s.box(x,-.336,z,.945,.582,.527,'bbbab3',ALLOY)
    s.tube((x,-.623,z+.255),(x,-.655,z+.255),.216,'41484b',FRAME,14,caps=True)
    d.tube((x,-.654,z+.255),(x,-.674,z+.255),.063,'8a8d8e',FRAME,10,caps=True)
    for j in range(-5,6):
        strip(d,x,-.673,z+.254+j*.034,2*sqrt(.044-(.034*j)**2),.012,.014,'a0a1a0',ALLOY)
    for sign in (-1,1):
        strip(d,x+sign*.337,-.316,z-.051,.061,.061,.63,'747979',ALLOY)
        d.tube((x+sign*.34,-.012,z-.433),(x+sign*.34,-.476,z-.044),.023,'737777',ALLOY,5)
    d.tube((x+.464,-.212,z+.115),(x+.665,-.12,z+.105),.034,'bab9ad',ALLOY,6)
    d.tube((x+.665,-.12,z+.109),(x+.665,-.025,z-.21),.034,'b6b2a5',ALLOY,6)


def loading_dock(s,d,x,index):
    """Inflatable truck seal, slab, folded loading ramp and recessed door."""
    strip(s,x,-.148,.226,4.44,4.251,.304,'393d3e',FRAME)
    strip(s,x,-.285,.738,3.761,3.573,.332,'858b8f',SIDING)
    strip(s,x,-.351,.127,4.227,.627,.712,'706a63',5)
    strip(s,x,-.688,.298,2.284,.477,.118,'343839',FRAME)
    strip(s,x,-.728,.667,2.268,.075,.096,'6b6d65',ALLOY)
    for q in (-1,1):
        u=x+q*1.921
        strip(s,u,-.451,.267,.269,3.998,.474,'35383b')
        strip(s,u,-.628,.814,.316,3.357,.142,'292c2e',FRAME)
        strip(s,x+q*1.632,-.705,.129,.212,.738,.225,'dca727',ENAMEL)
        for j in range(3):
            strip(d,x+q*1.632,-.819,.174+j*.218,.209,.109,.013,'3d3931')
            strip(d,u,-.704,1.491+.839*j,.117,.164,.018,'dfdfa9',ALLOY)
        strip(d,x+q*1.017,-.797,.149,.15,.391,.075,'393b3b')
        for j in range(8):strip(d,u,-.711,.991+j*.422,.291,.02,.02,'545459',ALLOY)
        # Folded flap and paired stop lamps at each side.
        if q<0:
            strip(s,x-2.243,-.257,1.531,.163,.406,.181,'4e5050',FRAME)
            for j,c in enumerate(('3b6f48','ac3931')):
                d.tube((x-2.243,-.346,1.639+.186*j),(x-2.243,-.392,1.639+.186*j),.059,c,LIGHT,8,caps=True)
        d.tube((u,-.275,4.047),(u,-.956,4.481),.03,'858482',FRAME,5)
    for j in range(1,9):
        strip(d,x,-.469,.753+j*.409,3.623,.034,.028,'62686c',ALLOY)
        for k in (-1,1):
            strip(d,x+k*1.159,-.48,.723+j*.409,.104,.054,.03,'a9a9a3',ALLOY)
    strip(s,x,-.599,4.049,4.03,.332,.156,'2a3031',FRAME)
    s.box(x,-.581,4.466,4.402,1.277,.155,'989fa0',PROFILE)
    strip(s,x,-1.206,4.391,4.483,.129,.104,'7c8689',ALLOY)
    strip(s,x,-.664,4.403,1.143,.047,.126,'fff5d8',LIGHT)
    plate(s,x,-.703,4.081,.266,.288,'bay'+str(index+1))
    for j in range(-6,7):strip(d,x+j*.156,-.763,.25,.027,.396,.012,'50524f',ALLOY)
    strip(d,x,-.461,1.353,.561,.093,.025,'343e40',FRAME)


def market_crest(s,d,C,H):
    """Individual raised letters, an original radial flower, visible back
    supports and angled galvanised braces set on the main membrane."""
    z=H+.763
    yellow='ffcb2d'
    letters(s,'ЛЕНТА',C+.064,-.194,z,14.576,3.003,yellow,'b98313',.34,.125,back='737775')
    X=C-8.557
    Z=z+2.383
    for j in range(17):
        def v(r,a,y):return (X+sin(a)*r,y,Z+cos(a)*r)
        a=j*2*pi/17
        ring=[v(.774,a-.185,-.214),v(1.322,a-.147,-.214),v(1.553,a-.013,-.214),
              v(1.399,a+.131,-.214),v(.813,a+.209,-.214)]
        s.face(ring,yellow,LIGHT)
        s.face([(x,.051,z0) for x,_,z0 in ring],'876b26',FRAME)
        for k in range(1,4):
            x,y,z0=ring[k-1]
            t,u,v0=ring[k]
            s.face([(x,y,z0),(t,u,v0),(t,.063,v0),(x,.063,z0)],'b17c19',ALLOY)
    s.tube((X,-.24,Z),(X,.127,Z),1.082,yellow,LIGHT,34,caps=True)
    s.tube((X,-.27,Z),(X,-.244,Z),.83,'25438a',CASSETTE,32,caps=True)
    strip(s,X,-.104,H+.019,.134,z+1.371-H,.191,'408846',CASSETTE)
    for q in (-1,1):
        s.face([(X+q*r,-.208,H+.308+h) for r,h in ((0,.514),(.343,.898),(.841,1.072),
                                                       (1.274,1.021),(.864,.467),(.271,.164),(0,.098))],'408f47',LIGHT)


def market_soffit(s,d,C,gold,navy):
    """Shallow bow over a recess. All lower returns respect the existing
    two pilasters and the clear width of the mapped forecourt."""
    W=36.48
    n=46
    y=-1.441
    h=3.806
    for j in range(n):
        a=-W/2+W*j/n
        b=-W/2+W*(j+1)/n
        u=6.334+.323*(1-(2*a/W)**2)
        v=6.334+.323*(1-(2*b/W)**2)
        s.face([(C+a,y+.026,h),(C+b,y+.026,h),(C+b,y+.026,v),(C+a,y+.026,u)],'956c27',FRAME)
        for k in range(4):
            A=h+(u-h)*k/4+.009
            B=h+(v-h)*k/4+.009
            ash=tint(gold,.981+.0085*((j*13+k*3)%5))
            s.face([(C+a+.009,y,A),(C+b-.009,y,B),(C+b-.009,y,B+(v-h)*.25-.018),
                    (C+a+.009,y,A+(u-h)*.25-.018)],ash,PORCELAIN)
        s.face([(C+a,y,u),(C+b,y,v),(C+b,.016,v),(C+a,.016,u)],'b39b71',ALLOY)
        s.face([(C+b,.016,5.983),(C+a,.016,5.983),(C+a,.016,u),(C+b,.016,v)],'998462',ALLOY)
        d.tube((C+a,y-.018,u),(C+b,y-.018,v),.023,'d6af58',ALLOY,5)
    for sign in (-1,1):
        x=C+sign*18.34
        s.box(x,-.746,.124,.251,1.402,3.746,'364984',CASSETTE)
        s.box(x,-.784,3.774,.25,1.316,2.564,gold,CASSETTE)
    s.box(C,.033,3.712,W,3.021,.118,'b4b2a6',ALLOY)
    for j in range(94):
        d.box(C+(j-46.5)*.381,.036,3.701,.014,2.965,.019,'70716e',FRAME,32)
    # Eight round recessed downlights in the doorway photograph.
    for j in range(8):
        x=C+(j-3.5)*1.924
        s.tube((x,-.211,3.665),(x,-.211,3.713),.138,'6a6d68',ALLOY,12,caps=True)
        s.tube((x,-.211,3.656),(x,-.211,3.664),.106,'fff9e9',LIGHT,12,caps=True)
        d.tube((x,-.211,3.649),(x,-.211,3.652),.065,'ffffff',LIGHT,12,caps=True)
    letters(s,'ВХОД',C,y-.134,4.873,1.517,.619,'284876','132c51',.129)
    for x in (C-10.2,C+.1,C+10.2):
        d.tube((x,-1.41,6.62),(x,-1.76,6.815),.019,'6c737b',ALLOY,6)
        strip(d,x,-1.757,6.803,.215,.076,.106,'8b8f91',ALLOY)


def market_doors(s,d,g,C,navy):
    # Two automatic sliding pairs and two hinged exit pairs. Three fixed
    # panes separate the sliders, with a single fixed pane near each exit.
    y=1.145
    z=.213
    dark='263d83'
    width=15.848
    indoor(s,C,y+.013,.166,width+.082,3.551,6.151,'6b675f','646a75','858681','66635e')
    modules(s,C,y-.019,3.028,15.897,.687,navy,20,1,.016,PORCELAIN)
    glazed(s,d,g,C,y,2.394,width,.612,13,(),dark,DARK,.067)
    spans=(2.116,1.202,2.391,4.43,2.391,1.202,2.116)
    left=C-width*.5
    for j,w in enumerate(spans):
        x=left+.5*w
        n=(2,1,2,3,2,1,2)[j]
        if j in (0,6):
            entry(s,d,g,x,y-.073,z,w,2.177,dark,False,False,DARK)
        elif j in (2,4):
            glazed(s,d,g,x,y-.083,z,w,2.175,2,(),dark,CLEAR,.059)
            strip(s,x,y-.151,2.318,w*2,.082,.176,'819094',ALLOY)
            strip(d,x,y-.267,2.306,.221,.066,.094,'252e32',FRAME)
            for sign in (-1,1):
                u=x+sign*(w/2-.046)
                strip(s,u,y-.154,z,.061,2.107,.039,'24539b',FRAME)
                strip(s,x+sign*w*.25,y-.146,z,w*.488,.132,.017,'28589b',FRAME)
            strip(d,x,y-.277,.192,w+.03,.019,.531,'686864')
        else:
            glazed(s,d,g,x,y,z,w,2.184,n,(),dark,DARK,.061)
            if j==5:
                # The yellow stickers sit low on the fixed light.
                for sign in (-1,1):
                    u=x+sign*.275
                    d.tube((u,y-.031,.817),(u,y-.041,.817),.143,'cdb34c',LIGHT,16,caps=True)
                    for k in range(3):d.panel(u,y-.047,.783+.035*k,.19,.014,'655842',FRAME)
        left+=w
    # Continuous inset entrance grid, twin darker strips and bright edging.
    # All of it stays inside the existing granite walk-in slab.
    s.box(C,-.246,.178,11.095,2.343,.018,'928d84',ALLOY,31)
    for sign in (-1,1):
        s.box(C+sign*1.451,-.246,.196,.482,2.333,.006,'544f4a',FRAME,16)
        d.box(C+sign*5.534,-.246,.196,.037,2.343,.01,'79746d',ALLOY,16)
        d.box(C,-.246+sign*1.154,.196,11.09,.04,.01,'79746d',ALLOY,16)
    for j in range(12):d.box(C+(j-5.5)*.886,-.246,.196,.015,2.316,.006,'615f59',FRAME,16)
    for j in range(43):d.box(C,-1.379+j*.054,.196,11.014,.011,.009,'706c64',ALLOY,16)
    # Fully modelled short interior. Lamps and aisle signs remain in the
    # base mesh when the near layer containing packets and frames is culled.
    for x in (C-6.013,C-2.981,C+.068,C+3.185,C+6.332):
        for v in (2.107,4.494,6.657):
            s.box(x,v,3.257,2.691,.112,.047,'fff5d5',LIGHT,31)
            strip(d,x,v,3.296,.031,.378,.059,'666764',ROOM)
    for j in range(3):
        x=C+(j-1)*4.872
        stock(s,d,x,6.914,.208,4.215,2.146,'food'+str(j))
        strip(s,x,6.717,2.376,4.251,.32,.077,'bd843b' if j!=1 else '45688e',ROOM)
    for i in range(9):
        strip(s,C+(i-4)*1.86,3.746,.179,.069,2.617,.094,'868785',ROOM)
    strip(s,C,3.731,2.761,15.342,.109,.12,'7f827c',ROOM)
    # Interior door heads behind the two dark outer transoms. Keep
    # straight view lines through the vestibule into the illuminated aisles.
    for sign in (-1,1):
        x=C+3.411*sign
        strip(s,x,3.636,2.369,2.596,.136,.216,'4e565a',ROOM)
        for j in (-1,0,1):
            strip(s,x+1.172*j,3.614,.198,.061,2.198,.071,'43515b',ROOM)
        strip(s,x,3.611,2.251,2.385,.061,.081,'43515b',ROOM)
    # Checkout and stacked goods beside the clear vestibule.
    for sign in (-1,1):
        x=C+5.528*sign
        s.box(x,2.758,.217,1.802,.713,.701,'40546a',ROOM,31)
        s.box(x,2.752,.928,1.905,.835,.091,'958878',ROOM,31)
        d.box(x-.317,2.739,1.017,.116,.092,.323,'53504c',ROOM,31)
        d.box(x-.317,2.729,1.34,.438,.087,.317,'403d3c',ROOM,31)
        d.panel(x-.317,2.675,1.367,.391,.256,'668c8c',ROOM)
        for j in range(5):
            d.box(x+.19*j,2.554,1.019,.157,.222,.311+.123*(j%2),'95734a' if j%2 else '9b5142',ROOM,31)
    s.box(C,.143,-.052,16.028,3.313,.231,'93908b',PAVING)
    for sign in (-1,1):
        x=C+8.331*sign
        modules(s,x,-.351,.146,.953,3.553,navy,1,5,.014,PORCELAIN)
        strip(s,x,.473,.137,.917,3.589,1.613,navy,CASSETTE)
        strip(s,x,-.329,.081,.949,.457,.125,'6f6b61',5)
        # Tile the deep side returns. The close photograph shows a
        # second no-smoking decal facing inward from each side of the hall.
        u=C+sign*7.859
        for j in range(3):
            a=-.343+j*.48
            for i in range(5):
                z0=.159+.708*i
                s.face([(u,a,z0),(u,a+.464,z0),(u,a+.464,z0+.694),(u,a,z0+.694)],
                       tint(navy,.966+.021*((j+i*2)%4)),PORCELAIN)
        t=u-.007*sign
        d.face([(t,.227,1.273),(t,.542,1.273),(t,.542,1.588),(t,.227,1.588)],'ffffff',INK,
               [shop_signs.uv('no_smoking',a,b) for a,b in ((0,0),(1,0),(1,1),(0,1))])
        plate(s,x,-.372,1.239,.363,.362,'no_smoking')
        notice(d,x,-.387,2.024,.284,.116,'entry')
        # Cylindrical litter bins in the existing low obstacle boxes.
        u=C+8.58*sign
        s.tube((u,-.454,.082),(u,-.454,.861),.282,'a3a7a8',ALLOY,14,caps=True)
        s.tube((u,-.454,.755),(u,-.454,.903),.317,'989d9f',ALLOY,14,.246,True)
        strip(d,u,-.74,.56,.276,.129,.017,'383f42')
        for t in (.232,.469):
            d.tube((u,-.454,t),(u,-.454,t+.026),.286,'797c7b',ALLOY,14)


def pickup_windows(C):
    # Match the blue wall's horizontal tile joints to the opening heads.
    u=(C-26.636)/33
    return [(a*u,b*u,2.016,2.652) for a,b in ((5,9),(12,16),(20,24))]+[(26*u,31*u,.213,2.652)]


def pickup_front(s,d,g,C,blue):
    width=C-26.636
    pitch=width/33
    openings=pickup_windows(C)
    # Keep this wall on one grid. A glazed bay takes five tile columns,
    # then two more blue columns return to the gold section.
    wall(s,width,3.898,'192c53',FRAME,openings,.144,-.231)
    for i in range(33):
        x=(i+.5)*pitch
        for j in range(6):
            z=.144+j*.627
            if any(a<x<b and t<z+.314<u for a,b,t,u in openings):continue
            s.panel(x,-.253,z+.009,pitch-.017,.61,tint(blue,.971+.008*((i*7+j*23)%8)),PORCELAIN)
    for a,b,z,z1 in openings:
        x=(a+b)/2
        w=b-a
        wide=z<1.
        dark='243449'
        recess(s,x,z,w,z1-z,-.256,-.08,dark,ALLOY)
        glazed(s,d,g,x,-.129,z+.023,w-.052,z1-z-.04,3 if wide else 2,(),dark,DARK,.059)
        sill(s,d,x,-.176,z,w-.046,'434e60')
        indoor(s,x,-.033,.151,w+.088,3.187,3.286,'746c5c','756a60','68635e','6d6963')
        for v in (.734,1.826,2.825):
            strip(s,x,v,2.899,w*.511,.044,.197,'fffce3',LIGHT)
        if wide:
            stock(s,d,x,2.849,.177,w-.116,2.03,'food1')
            for j in (-1,1):strip(s,x+j*w*.275,1.36,.168,.069,2.981,.106,'747676',ROOM)
        else:
            # A narrow strip of ceiling lights is visible above the counters.
            strip(s,x,3.013,2.347,w*.751,.068,.162,'ffedbe',LIGHT)
            strip(s,x,2.52,.178,w-.264,1.673,.397,'827665',ROOM)
    for x,w,label in ((10.071,2.272,'OZON'),(13.831,4.194,'WILDBERRIES')):
        strip(s,x,-.286,2.943,w+.097,.071,.088,'283f5c',FRAME)
        letters(s,label,x,-.423,2.778,w,.443,'f5f4f2','354777',.153)
    # Square violet projecting blade, matching flush tile and a direction arrow.
    strip(s,7.518,-.583,2.728,.096,.601,.686,'a3379e',ALLOY)
    for sign in (-1,1):
        for j in range(5):
            y=-.866+j*.115
            v=7.57 if sign>0 else 7.466
            p=[(v,y,2.751),(v,y+.029,2.751),(v,y+.198,3.303),(v,y+.169,3.303)]
            s.face(p if sign>0 else p[::-1],'586dba',LIGHT)
    strip(s,8.24,-.351,2.733,.626,.569,.171,'bb368f',ALLOY)
    letters(s,'OZON',8.238,-.469,2.964,.577,.122,'fafbf8','712c7b',.043)
    strip(s,16.381,-.306,2.793,.134,.385,.147,'ae244b',FRAME)
    s.face([(16.337,-.381,2.957),(16.425,-.381,2.957),(16.381,-.381,3.067)],'ffdee3',LIGHT)

def market(s,d,g,b):
    from runpy import run_path
    site=run_path(str(Path(__file__).resolve().parents[1]/'lenta.py'))['Market'](b['outline'])
    H=site.hall
    gold='eab339'
    blue='294987'
    navy='233f7d'
    footing(s,{'outline':site.p},.156,'696963')
    for ring,z in site.decks():
        flat(s,{'outline':ring},z,'969ab0')
    def orient(i,u=0,v=0):
        for form in (s,d,g):form.frame(*site.origin(i,u,v))
    for i,u,L,h,z in site.walls():
        orient(i,u)
        # Each side changes height where it meets the lower storefront
        # or the small rear plant room. Side exits keep their old anchors.
        if not z:wall(s,L,3.959,blue,CASSETTE,z0=.134,maxsize=2.411)
        wall(s,L,h,gold,CASSETTE,z0=max(z,3.959),maxsize=2.421)
        for j in range(1,12):
            if z<.134+j*.929<h-.023:
                c='204071' if j<5 else 'b48b3c'
                strip(s,L/2,-.017,.134+j*.929,L,.023,.039,c)
        for pos in site.pipes(i):
            if not u<pos<u+L:continue
            pipe(s,d,pos-u,h-.082,c='acaeaa')
            strip(s,pos-u,-.097,h-.626,.332,.472,.284,'878b8b',ALLOY)
        if i==6 and not z:
            for j,x in enumerate(site.bays):loading_dock(s,d,x,j)
        if i in (1,3) and h==H:
            for frac in (.143,.794):
                x=site.lengths[i]*frac-u
                steel_door(s,d,x,-.149,.191,1.765,2.47,'797d82',True,True)
                s.box(x,-.395,-.058,2.12,.99,.256,'958f84',PAVING)
                lamp(s,d,x,3.794,security=True)
                notice(d,x+1.546,-.057,1.753,.248,.184,'fire')
        if i in (1,3,6) and h==H:
            for f in (.238,.386 if i==6 else .428,.588,.828):
                x=site.lengths[i]*f-u
                if 1<x<L-1:louvre(s,d,x,-.097,6.382,1.314,.915)
        for x in (.083,L-.084):
            strip(s,x,-.048,max(.155,z),.132,h-max(.155,z)-.018,.127,'a49e87',ALLOY)
        coping(s,d,L,h,'aca895')
    L=site.width
    C=L*.5
    orient(2)
    wall(s,L,site.front-.019,'454960',FRAME,[(C-7.973,C+7.973,.119,3.733),
        *pickup_windows(C)],z0=.119,depth=.082,maxsize=9)
    strip(s,C,.128,5.991,L,.343,.178,'a7987c',ALLOY)
    for x in (.022,L-.022):
        strip(s,x,-.109,.131,.047,6.212,.332,'b29b63',ALLOY)
    for x in (C*.5-4,C*1.5+4):strip(s,x,-.124,.107,C-7.996,.071,.29,'787369',5)
    market_soffit(s,d,C,gold,navy)
    market_doors(s,d,g,C,navy)
    for x,width,caption in ((-22.081,2.15,'АПТЕКА'),(21.38,3.657,'САЛОН СВЯЗИ'),(32.029,2.484,'БАНКОМАТЫ')):
        strip(s,C+x,-.284,4.839,width+.113,.415,.081,'554936')
        letters(s,caption,C+x,-.416,4.864,width,.368,'f3f1e9','655b4e',.098)
    notice(d,C+19.679,-.312,1.934,.684,.356,'hyper_no')
    # Both overhead traces and the December forecourt photograph place the
    # clerestory, fascia and sign behind a low, full-width strip of roof.
    orient(2,0,site.setback)
    coping(s,d,L,H,'aea593')
    wall(s,L,H-.069,'454960',FRAME,[(C-7.949,C+7.949,6.678,10.14)],
         z0=5.989,depth=.082,maxsize=9)
    strip(s,C,-.054,6.001,15.863,.705,.265,'6e7576',ALLOY)
    for x in (.022,L-.022):
        strip(s,x,-.016,5.998,.049,H-6.002,.182,'ad9561',ALLOY)
    # Lower projecting wings. Leave the central recess open.
    for sign in (-1,1):
        def field(a,b0,z,h,c,y,tag=PORCELAIN):
            width=b0-a
            modules(s,C+sign*(a+b0)*.5,y,z,width,h,c,round(width/.812),round(h/.8),.017,tag,
                    '926b24' if c==gold else '192c53')
        orient(2)
        field(8.039,18.237,.142,3.593,navy,-.248)
        field(18.237,26.636,.144,6.183,gold,-.254)
        if sign<0:pickup_front(s,d,g,C,blue)
        else:field(26.636,C,.144,3.754,blue,-.253)
        field(26.636,C,3.898,2.435,gold,-.254)
        strip(s,C+sign*(C+18.243)/2,-.061,6.321,C-18.238,.071,.462,'c29a5d',ALLOY)
        orient(2,0,site.setback)
        field(31.832,C,6.333,H-6.333,gold,-.088,CASSETTE)
        field(7.914,31.832,6.333,H-6.333,blue,-.091,CASSETTE)
        strip(s,C+sign*(C+7.93)/2,-.05,6.001,C-7.907,.334,.238,'6f7069',ALLOY)
        x=C+sign*(C-4.11)
        badge(s,x,-.331,8.712,1.846,'hours')
        if sign>0:
            # Paired pale cases at the far end of the low wing.
            for pos in (L-1.871,L-.785):ac(s,d,pos,6.491)
        u=C+sign*22.486
        strip(s,u,-.137,6.771,16.854,4.327,.106,'4a5660',FRAME)
        plate(s,u,-.208,6.843,16.707,4.178,'delivery' if sign>0 else 'hiring')
        square_frame(d,u,-.217,6.765,16.887,4.36,.044,.071,'85878a',ALLOY)
        for j in range(22):
            d.box(u+(j-10.5)*.771,-.241,6.799,.044,.052,.041,'b9b9ac',ALLOY,31)
    # Reflective three-row clerestory seen in the 2025 drive.
    glazed(s,d,g,C,-.137,6.701,15.827,3.393,9,(1.081,2.252),'374354',DARK,.084)
    indoor(s,C,-.036,6.667,15.86,3.474,2.544,'5f605b','595a55','6e6c62','777872')
    for j in range(5):
        s.box(C+(j-2)*2.914,.958,9.801,1.912,.237,.071,'d9e3dc',LIGHT,31)
        for sign in (-1,1):
            u=C+(j-2)*2.914+sign*.612
            d.panel(u,2.429,6.781,1.149,2.411,'62697a' if j%2 else '727575',POLYMER)
    modules(s,C,-.093,10.122,15.829,H-10.122,blue,20,2,.012,CASSETTE)
    market_crest(s,d,C,H)
    site.braces(s,d,ALLOY,FRAME)
    for j in range(19):
        x=C+(j-9)*4.817
        lamp(s,d,x,H-.115,-.04,'606562')
    site.plant(s,d,ALLOY,FRAME)
