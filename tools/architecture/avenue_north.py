"""Northern Frunze façades, in local survey metres (+east, +north, +up).

Preserve the exported structure, the sign UVs, the surveyed ground contacts
and the original roof tessellation. Large profiles belong to the envelope.
Small fittings and exposed joints follow the existing joinery LOD.
"""
import math
from math import pi, sin, cos, atan2, dist
import random

import numpy as np

import details
from details import FRAME, TAR, CAST, ENAMEL, TILED_PANEL, MOSAIC, GALVANISED
from details import span, square_frame
import openings
import shops


ROZA, TOWER, NORTH, COURT, SOUTH = 99779099, 94511643, 95867670, 95867655, 94511646
IDS = {ROZA, TOWER, NORTH, COURT, SOUTH}


def _axis(b, i):
    p = b['outline']
    a, e = np.array(p[i]), np.array(p[(i + 1) % len(p)])
    u = (e - a) / dist(a, e)
    return a, u, u[::-1] * [-1., 1.]


def _join(f, other):
    """Only append faces. Pre-existing indices in f.triangulation stay valid."""
    first = len(f.verts)
    f.verts.extend(other.verts)
    f.faces.extend(tuple(first+j for j in row) for row in other.faces)
    f.colors.extend(other.colors)
    f.tags.extend(other.tags)
    f.uv.extend(other.uv)


def _trim_packet(p, uv, col, norm, offsets, starts, tri, remove):
    """Remove whole loops. Reindex original triangulation without re-tessellating."""
    keep = np.ones(len(offsets)-1, bool)
    keep[list(remove)] = False
    mask = np.repeat(keep, np.diff(offsets))
    new_index = np.cumsum(mask) - 1
    triangles = tri[np.repeat(keep, np.diff(starts))]
    def compact(o):
        return np.r_[0, np.cumsum(np.diff(o)[keep])]
    return (p[mask], uv[mask], col[mask], norm[mask], compact(offsets),
            compact(starts), new_index[triangles].astype(tri.dtype))


def _recut(f, p, uv, col, offsets, cuts):
    """Rectangles remain in their existing UV frame. Subdivide large surfaces
    to sample the same short-range ambient shadows as the rest of the wall.
    """
    f.frame()
    for j, holes in cuts.items():
        i, end = offsets[j:j+2]
        for v, t in openings.rectangles(p[i:end], uv[i:end], holes):
            w, h = dist(v[0], v[1]), dist(v[0], v[3])
            if min(w, h) < .0002:
                continue
            nx, ny = (math.ceil(w/1.65), math.ceil(h/1.52)) if w*h > 7 else (1, 1)
            def sample(q, x, y):
                return q[0] + (q[1]-q[0])*(x/nx) + (q[3]-q[0])*(y/ny)
            for x in range(nx):
                for y in range(ny):
                    corners = [(x, y), (x+1, y), (x+1, y+1), (x, y+1)]
                    f.face([sample(v, *c) for c in corners], col[i,:3], int(col[i,3]),
                           [sample(t, *c) for c in corners])


def _line(f, points, r=.024, c='535655', m=19, sides=5):
    for a, e in zip(points, points[1:]):
        f.tube(a, e, r, c, m, sides)


def _fasteners(f, x, y, z, w, h):
    for side in (-1., 1.):
        for v in (.019, h-.019):
            u = x+side*(w*.5-.019)
            f.tube((u,y,z+v),(u,y-.008,z+v),.007,'a1a19b',FRAME,6,caps=True)


def _porch(f, avenue, panel=False):
    """Origin at the centre of the door face, z at the lower seal."""
    # A weatherproof call panel and metal card reader under a sheet-steel hood.
    x = 1.04 if avenue else -.909
    y = .04 if avenue else .067
    z = .99 if avenue else .916
    f.box(x,y,z-.013,.182,.075,.346,'5c615f',CAST)
    f.box(x,y-.049,z+.012,.157,.034,.308,'353632',CAST)
    for j in range(5):
        f.panel(x,y-.069,z+.271-j*.012,.123,.005,'88857c',19)
    for i in range(3):
        for j in range(4):
            f.box(x+(i-1)*.039,y-.07,z+.031+j*.036,.024,.012,.021,'bebbb1',FRAME,27)
    f.panel(x,y-.07,z+.181,.114,.029,'283b2d',14)
    f.panel(x+.031,y-.073,z+.194,.022,.007,'abbf79',16)
    f.box(x,y-.038,z+.333,.207,.155,.019,'818581',FRAME)
    _line(f,[(x,y+.004,z+.335),(x,y+.017,1.675),(x+.065,y+.018,1.747),
             (x+.065,y+.04,2.185)],.011,'72675a')
    if avenue:
        # The rise and run are measured from the four source stoop solids.
        f.box(0,-.552,-.656,2.366,1.626,.061,'726f65',5,27)
        for sign in (-1,1):
            u=sign*1.10
            for v,H in [(-1.239,-.496),(-.47,-.042)]:
                f.tube((u,v,H),(u,v,H+.092),.039,'5d5f59',19,7,caps=True)
            _line(f,[(u,-1.24,.055),(u,-.47,.515),(u,.036,.515)],.018,'767874',FRAME)
            _line(f,[(u,-1.24,.379),(u,-.47,.841),(u,.036,.841)],.031,'93968d',FRAME)
        if panel:return  # Deep tiled returns carry the apartment canopy.
        # Fixing plates and diagonal braces, finished trim around the soffit.
        for sign in (-1,1):
            f.box(1.33*sign,.114,1.309,.133,.091,.21,'586266',ENAMEL)
            f.box(1.33*sign,-1.329,2.198,.096,.269,.066,'727573',FRAME)
        for sign in (-1,1):
            f.box(sign*1.477,-.641,2.26,.034,1.876,.183,'787c78',19)
        for u in (-.846,.846):
            f.box(u,-.708,2.219,.042,1.606,.041,'646967',FRAME)
        f.box(0,-1.546,2.237,2.961,.086,.052,'606665',FRAME)
        f.box(0,-.342,2.165,.627,.32,.026,'9b9589',FRAME)
    else:
        f.box(0,-.516,-.565,2.54,1.64,.077,'77756b',5,27)
        # The call box has an adjacent metal-backed notice case.
        x=.987
        f.box(x,.135,1.014,.398,.129,.505,'525151',ENAMEL)
        f.panel(x,.052,1.047,.351,.442,'ada99b',FRAME)
        for u,v,w,h,c in ((.058,.27,.187,.146,'eae7d4'),(-.099,.111,.097,.187,'eeeae0'),
                          (.052,.064,.137,.128,'d9dacf'),(-.093,.302,.093,.11,'e9d9ae')):
            f.panel(u+x,.043,v+1.047,w,h,c)
            for i in range(3):
                f.panel(u+x,.039,v+1.047+h*(.42+i*.141),w*.693,.008,'6e6a5f')
        square_frame(f,x,.035,1.034,.38,.47,.019,.029,'8a8780')


def _vent(d, w, h, door_vent=False):
    # Folded steel sill, perimeter angle and removable mesh.
    square_frame(d,w/2,-.012,0,w+.036,h,.019,.035,'6d6d64')
    for i in (1,2,3):
        d.panel(w/2,-.015,i*h*.25,w-.015,.009,'656762',19)
    if door_vent:
        for j in range(8):
            d.panel((j+.5)*w/8,-.018,.017,.009,h-.038,'585854',19)


def _loggia(f, w, h, level, i, open_bay=False):
    """A folded sill and the thin shadow of a deeper top rail. The full sash
    trim at walkable heights and the reflective rooms use the same UV stiles.
    """
    c = ('bab9b1','c8c8bf','cecdc3','aea294','b7b9b4','dbd9ce')[i%6]
    if level < 17 or open_bay:
        f.face([(0,-.069,-.011),(w,-.069,-.011),(w,.014,.004),(0,.014,.004)],c,FRAME)
        f.panel(w*.5,-.069,-.041,w,.03,'72756e',FRAME)
    if level >= 9 or open_bay:
        f.panel(w*.5,-.018,h-.045,w,.047,c,FRAME)
        f.face([(0,-.054,h-.046),(0,.008,h-.046),(w,.008,h-.046),(w,-.054,h-.046)],'8e8e85',FRAME)
    if level < 10:
        for q in (.044,w-.044):
            f.panel(q,-.048,.038,.012,h-.081,'5b605e',FRAME)
        # Side latch on the aluminium sliders.
        if i%3==0:
            f.box(w-.084,-.049,.611,.031,.058,.143,'777975',FRAME,27)


def _slab(s, d, w, h, z, i, galvanized):
    """Separate the cold-formed cap, the cladding seam and the concrete edge
    on a P-44 bay. Height zero is the bottom edge of the privacy panel.
    """
    s.face([(0,-.036,h+.024),(w,-.036,h+.024),(w,.049,h+.042),(0,.049,h+.042)],
           '989b94',19)
    s.panel(w*.5,-.027,-.021,w,.03,'6b6c67',19)
    if z>21:
        return
    count=max(1,round(w/1.217))
    for j in range(1,count):
        x=w*j/count
        d.panel(x,-.009,.032,.014,h-.041,'817f76',19)
        d.panel(x+.011,-.013,.032,.009,h-.041,'c4c0b5',FRAME)
    if z < 10 and galvanized:
        for q in range(1, count*3):
            for v in (.064,h-.061):
                d.box(w*q/(count*3),-.009,v,.018,.018,.018,'85827d',FRAME,17)
    if z < 15 and i%8==1:
        # Sparse service repaint on metal panels, kept clear of the coping.
        d.panel(w*.184,-.013,.106,w*.186,.198,'aaa699',GALVANISED if galvanized else 5)


def _open_rail(d, w):
    d.box(.5*w,-.014,.013,w,.05,.031,'585653',ENAMEL,51)
    for j in range(max(2,round(w/.83))):
        x=(j+.5)*w/max(2,round(w/.83))
        d.box(x,0,-.12,.033,.049,.17,'565350',19,27)


def _porch_and_glass(b, shell, d, p, uv, col, offsets, removed):
    key=b['id']
    panel=key in (NORTH,SOUTH)
    for j,(i,end) in enumerate(zip(offsets,offsets[1:])):
        if end-i!=4 or j in removed:
            continue
        a,e,v=p[i:i+3]
        w=dist(a,e)
        z=a[2]
        h=v[2]-z
        if abs(z-e[2])>.0003 or w<.064 or h<.02:
            continue
        k=int(col[i,3])
        c=tuple(col[i,:3])
        angle=atan2(e[1]-a[1],e[0]-a[0])
        def origin(f, centre=False):
            xy=.5*(a+e) if centre else a
            f.frame(*xy[:2],angle,z)
        if k==19 and z<1 and abs(h-2.11)<.02 and abs(w-1.615)<.16:
            origin(d,True)
            _porch(d,w>1.6,panel)
            # Add an apron beneath the first step so it meets the graded entry.
            origin(shell,True)
            if w>1.6:
                shell.box(0,-.573,-.944,2.364,1.589,.304,'756f68',5,27)
            else:
                shell.box(0,-.516,-.795,2.549,1.649,.312,'7b756a',5,27)
        elif panel and k in (5,7) and abs(h-.953)<.001:
            origin(shell)
            origin(d)
            _slab(shell,d,w,h,z,j,k==7 or c in ((153,117,93),(165,154,137),(169,171,169),(204,199,189)))
        elif panel and k==0 and abs(h-.053)<.001 and c==(97,92,85):
            origin(d)
            _open_rail(d,w)
        elif k==12:
            if min(abs(h-n) for n in (1.798,1.645,1.725))<.002:
                origin(d)
                _loggia(d,w,h,z,j)
            elif z<5.9:
                # Glazing bead, rain lip and the two exposed drainage slots.
                origin(d)
                d.panel(.5*w,-.046,h-.06,w-.03,.01,'777969',FRAME)
                for x in (.095,w-.095):
                    d.panel(x,-.103,.016,.029,.009,'555950',FRAME)
        elif key==COURT and k==14 and abs(h-1.799)<.001:
            origin(d)
            _loggia(d,w,h,z,j,True)
            if z<15:
                for x in (.024,w-.024):
                    d.box(x,-.016,.0,.044,.043,h,'cfcdc1',FRAME,11)
        elif k==11 and w>1.45 and h<.61 and z<5:
            origin(d,True)
            square_frame(d,0,-.007,-.019,w+.04,h+.038,.02,.02,'929797')
            _fasteners(d,0,-.015,0,w,h)
        elif (k==0 and c==(43,40,36)) or (k==7 and c==(51,51,46)):
            origin(d)
            _vent(d,w,h,key==COURT)
        elif k==0 and abs(h-.49)<.001 and abs(w-.76)<.001 and z<19:
            # Curved insulated refrigerant line and return bracket on the
            # outward wall of the compressor only.
            adjacent = offsets[j+1:j+3]
            if len(adjacent)!=2 or abs(dist(p[adjacent[0]],p[adjacent[0]+1])-.32)>.002:
                continue
            if j==0 or tuple(col[offsets[j-1],:3])==c:
                continue
            origin(d)
            _line(d,[(.68,.087,.123),(.84,.111,.089),(.914,.147,.137),
                     (.983,.246,.311),(.992,.432,.418)],.019,'c2beae',FRAME)
            for x in (.124,.615):
                d.box(x,.366,-.064,.048,.058,.401,'737975',FRAME,27)
                _line(d,[(x,.07,-.031),(x,.32,.24)],.014,'8b8981',FRAME)


def _dish49(d,x):
    """A small dish on the low projecting bay in the south wing."""
    d.box(x,-.052,.242,.114,.117,.367,'706e65',FRAME)
    _line(d,[(x,-.035,.284),(x,-.271,.287),(x,-.317,.479)],.025,'63625c',19,6)
    r=.286
    def rim(j):
        angle=j*pi/9.
        return x+r*cos(angle),-.353+.073*sin(angle),.445+r*sin(angle)
    for j in range(18):
        a,q=rim(j),rim(j+1)
        d.face([(x,-.29,.445),a,q],'c0bdb4',FRAME)
        d.face([(x,-.272,.445),q,a],'8c8e88',FRAME)
    _line(d,[(x,-.368,.198),(x,-.623,.269),(x,-.61,.367)],.012,'585954',19,6)
    d.tube((x,-.578,.36),(x,-.659,.341),.039,'b8b3a8',FRAME,8,caps=True)


def _porch_hood(d,x,number,key,kit):
    """Folds, dark felt edge, joint covers and an unlettered posting case.
    The side returns and fascia themselves are part of the survey envelope.
    """
    depth=kit['av_porch_depth']
    lip=kit['av_porch_lip']
    a,b=kit['av_post_left']
    c,e=kit['av_post_right']
    centre=x+(a+e)*.5
    width=e-a+.281
    y=-lip-.067
    # Three horizontal seams on the folded metal fascia.
    for z in (3.082,3.168,3.254,3.336):
        d.box(centre,y,z,width,.034,.021,'72756e',19,17)
    for u in (centre-width*.5+.044,centre+width*.5-.044):
        d.box(u,y-.006,3.067,.075,.041,.296,'959790',FRAME,11)
    d.box(centre,-lip+.067,3.34,width-.015,.085,.045,'56564f',19)
    # Rough, thin layers along the side of the weathered slab.
    for side,off in ((-1,a),(1,e)):
        u=x+off+side*.121
        d.box(u,-lip*.5,3.243,.044,lip,.064,'5e5a4f',19,11)
        d.box(u,-lip*.5,3.048,.046,lip,.046,'827f70',19,11)
        for j in range(6):
            h=.037+((number+j*7+key+side)%5)*.015
            d.box(u+side*.019,-.257-.466*j,3.26-h,.027,.379,h,
                  ('888274','716b59','605f4f')[(j+number)%3],5,11)
    for u in (x+b-.067,x+c+.067):
        d.box(u,-depth-.092,.363,.167,.032,.273,'675243',19,11)
        d.box(u,-depth-.091,2.826,.164,.032,.04,'aa735a',19,11)
    for u in (x+b+.048,x+c-.048):
        d.box(u,-depth*.5,2.98,.114,depth-.015,.077,'938f85',5,43)
    d.box(x,-.54,3.016,.679,.247,.037,'7c776b',FRAME)
    for u in (x-.275,x+.275):
        d.box(u,-.54,2.951,.042,.206,.066,'777269',FRAME,11)
    # A slim folded rim protects the separate sheets on the backing plate.
    u=x+.5*(a+b)-.071
    y=-depth-.071
    z=1.394 if number%2 else 1.357
    square_frame(d,u,y-.02,z,.858,.789,.036,.048,'615b52',19)
    _fasteners(d,u,y-.047,z,.833,.772)
    # Pressed metal edge and a narrow return on the underside.
    d.box(u,y-.077,z+.764,.922,.011,.042,'64645b',19,17)
    # Dark capillary break on the two outer cheeks, above the plinth.
    for left,right in ((a,b),(c,e)):
        d.box(x+.5*(left+right),-depth-.022,.382,right-left,.035,.035,'77756b',19,17)


def _entry_plates(b,s,d,p,col,offsets,cut,kit):
    """The door sequence descends towards the southeast on both blocks.
    Replace the two different old sign formats with the same physical plaque.
    """
    first=offsets[:-1]
    a=p[first]
    width=np.linalg.norm(p[first+1]-a,axis=1)
    h=p[first+2,2]-a[:,2]
    k=col[first,3]
    old_digit=(k==0)&np.all(col[first,:3]==(35,70,101),axis=1)
    candidates=np.flatnonzero((np.abs(a[:,2]-3.063)<.001)&(np.abs(h-.32)<.001)&
                              (np.abs(width-.409)<.002)&((k==11)|old_digit))
    assert len(candidates)==6
    order=kit['av_entries'][b['id']]
    y=-kit['av_porch_lip']-.078
    for number,edge in enumerate(order,1):
        L=span(s,b,edge)
        span(d,b,edge)
        x=L*.5
        centre=s.pos(x,y,3.063)
        hits=[j for j in candidates if dist(centre,(a[j]+p[first[j]+1])*.5)<.003]
        assert len(hits)==1
        j=hits[0]
        cut.add(j)
        if old_digit[j]:
            strokes=range(j+1,j+(7 if number==6 else 6))
            assert all(tuple(col[first[u],:3])==(243,237,224) for u in strokes)
            cut.update(strokes)
        s.box(x,y-.005,3.051,.423,.022,.344,'204161',ENAMEL,59)
        square_frame(s,x,y-.019,3.059,.406,.327,.009,.009,'dcded3',FRAME)
        _letters(s,str(number),x,y-.036,3.116,.116 if number==1 else .151,
                 .211,'faf9ec','a8aba1',.015)
        _fasteners(d,x,y-.021,3.062,.406,.325)
        _porch_hood(d,x,number,b['id'],kit)


def _balcony_crown(s,d,w,key):
    """Ochre precast heads follow each face including the angled returns.
    The slim steel guard runs above the cap, clear of the glass below.
    """
    tone='b9a27c' if key==NORTH else 'bda583'
    top=1.682
    s.box(w*.5,.051,.005,w,.135,top,tone,5)
    s.box(w*.5,.022,top-.029,w+.017,.215,.083,'676b69',19)
    s.box(w*.5,.018,-.026,w+.014,.174,.086,'5c5f5c',19,59)
    if w>3:
        d.panel(w*.5,-.021,.057,.026,top-.078,'776f63',5)
        d.panel(w*.5+.021,-.023,.057,.016,top-.078,'c1b396',5)
    d.box(w*.5,.006,top+.294,w+.017,.047,.038,'525454',19,51)
    for j in range(2 if w>3 else 1):
        d.box(w*(.17+j*.62),.006,top+.017,.038,.042,.317,'575756',19,11)


def _open_loggia(s,d,w,depth,level):
    """A visible return wall, paired kitchen sash and single glazed door."""
    door_left=level%2==0
    tone='cccabf' if level%3 else 'c0b6aa'
    def x(v):return w*(v if door_left else 1.-v)
    for u,width,base,height,slot in ((.276,.203,.103,2.193,(8+level)%31),
                                      (.612,.418,.851,1.445,32+(level*5)%31)):
        X=x(u)
        s.panel(X,depth-.022,base,width*w,height,'ffffff',12,slot)
        square_frame(d,X,depth-.069,base,width*w,height,.043,.091,tone)
        d.box(X,depth-.118,base-.028,width*w+.073,.21,.044,'b3aaa0',FRAME,19)
    s.box(w*.5,-.005,1.079,w,.058,.044,'535852',ENAMEL,51)
    for j in range(5):
        d.box(w*(.052+j*.224),.007,.94,.033,.044,.152,'606359',19,27)
    d.box(w*.5,.009,2.417,w-.09,.016,.018,'656468',19,11)


def _balcony_lights(s,d,w,level,index,key,colour,count):
    """Keep the photographed fine divisions. The two slider assemblies
    share a post and each has its own independent interior variation.
    """
    seed=index*61+level*19+(13 if key==NORTH else 47)
    left=(count+seed%2)//2
    seam=w*left/count
    rail='66594c' if seed%8==1 else '94968e'
    for j,(x0,x1,n) in enumerate(((0,seam,left),(seam,w,count-left))):
        k=(seed+11*j)%32+(32 if n==3 else 0)
        X=(x0+x1)*.5
        s.panel(X,.026,1.019,x1-x0,1.645,'ffffff',12,k)
        if level<7:
            for t in ((.333,.667) if n==3 else ((.58,) if k%2==0 else (.427,))):
                d.box(x0+t*(x1-x0),.003,1.041,.049,.053,1.591,colour,FRAME,11)
            if k%6==1:
                d.box(X,.002,2.249,x1-x0,.054,.042,colour,FRAME,33)
    for u in (.043,seam,w-.043):
        s.box(u,-.006,1.021,.071,.093,1.644,colour,FRAME,11)
    s.panel(w*.5,-.047,1.011,w,.065,colour,FRAME)
    s.panel(w*.5,-.045,2.608,w,.058,colour,FRAME)
    if level<7:
        d.box(w*.5,-.036,.982,w,.139,.046,rail,FRAME,49)
        d.box(w*.5,-.032,2.625,w,.157,.038,'b0ad9f',FRAME,49)
    if level<5:
        d.box(seam+.053,-.065,1.603,.023,.054,.164,rail,FRAME,27)
        d.box(w*.5,-.11,.955,w,.038,.046,'c5c3b9',FRAME,17)


def _frunze_panels(b,s,d,p,col,offsets,kit):
    """Fit the 12 outward banks per street, leaving the floor slabs,
    party walls, ground-floor openings and roof triangulation in place.
    """
    key=b['id']
    cut=set()
    _entry_plates(b,s,d,p,col,offsets,cut,kit)
    first=offsets[:-1]
    a=p[first]
    delta=p[first+1]-a
    w=np.linalg.norm(delta,axis=1)
    h=p[first+2,2]-a[:,2]
    k=col[first,3]
    # Each stair has a nearly full-height casement and a short high light.
    # The new windows are recessed in the original generator.
    stairs=np.flatnonzero((k==12)&(np.abs(w-1.427)<.001)&(np.abs(h-1.531)<.001))
    vents=np.flatnonzero((k==12)&(np.abs(w-.961)<.001)&(np.abs(h-.665)<.001))
    assert len(stairs)==len(vents)==66
    # The close-up pass supplies a recessed pull, so suppress the simple
    # block handle present in the unadorned browser mesh.
    pulls=np.flatnonzero((k==19)&(np.abs(a[:,2]-1.43)<.001)&(np.abs(w-.044)<.001)&
                        (np.abs(h-.48)<.001)&np.all(col[first,:3]==(204,207,200),axis=1))
    assert len(pulls)==6 and np.all(np.abs(w[pulls+1]-.102)<.001)
    for j in pulls:cut.update(range(j,j+5))
    # Move low-level drainpipes to the solid jamb beside the rebuilt
    # balcony doors. The old drop was measured across both parts of the bay.
    tubes=np.flatnonzero((np.abs(h-2.38)<.001)&
        np.all(col[first,:3]==(163,163,155),axis=1)).reshape(-1,5)
    # Rebuild each wide glazed run using the old sill to locate both
    # ends. The middle panels retain their original angled side returns.
    panels=np.flatnonzero((np.abs(h-.953)<.001)&(w>3.4)&np.isin(k,(5,7)))
    crown=np.flatnonzero((np.abs(h-.839)<.001)&(w>3.4)&(k==5))
    backs=np.flatnonzero((w>4.8)&(h>30)&(k==5)&
                         np.all(col[first,:3]==(104,101,95),axis=1))
    assert len(panels)==132 and len(crown)==len(backs)==12
    for bank,group in enumerate(panels.reshape(12,11)):
        back=backs[bank]
        assert back<group[0]<group[-1]<crown[bank]
        for level,j in enumerate(group,2):
            assert abs(a[j,2]-(1.131+2.815*(level-1)))<.001
            # Original wide part + shared cap + window or open rear wall.
            edge=next(q for q in range(j+4,j+26) if abs(h[q]-.953)<.001)
            assert edge-j in (5,6,7)
            cut.update(range(j+2,edge))
            angle=atan2(delta[j,1],delta[j,0])
            for f in (s,d):f.frame(*a[j,:2],angle,a[j,2]-.037)
            if key==NORTH and bank==5 and level==2:
                _dish49(d,w[j]*.791)
            exposed,_,_,frame,count,metal=kit['av_balcony_look'](key,bank,level)
            assert exposed==(abs(h[j+2]-1.645)>.001)
            if exposed:
                normal=delta[j,:2][::-1]*[-1,1]/w[j]
                depth=(a[back,:2]-a[j,:2])@normal
                assert .93<depth<2.21
                if level<5:
                    axis=delta[j,:2]/w[j]
                    for tube in tubes:
                        centre=a[tube].mean(axis=0)
                        shift=centre-a[j]
                        x=shift[:2]@axis
                        if (abs(shift[2]-.143)<.004 and .01<x<w[j] and
                            abs(shift[:2]@normal-depth+.094)<.004):
                            target=.094*w[j] if x<w[j]*.5 else .906*w[j]
                            p[offsets[tube[0]]:offsets[tube[-1]+1],:2]+=(target-x)*axis
                _open_loggia(s,d,w[j],depth,level)
            else:_balcony_lights(s,d,w[j],level,bank,key,frame,count)
            # Blue-grey sheet fronts have a white weather lip and two
            # narrower seams. Use painted steel except on renewed metal.
            if not metal:
                s.panel(w[j]*.5,-.038,.089,w[j],.061,'d0d1c6',FRAME)
                if level<8:
                    for z in (.147,.906):
                        d.panel(w[j]*.5,-.026,z,w[j],.026,'879291',FRAME)
                    for x in (.207,.795):
                        d.panel(w[j]*x,-.019,.159,.017,.732,'939b9c',FRAME)
        j=crown[bank]
        assert abs(h[j+1]-.839)<.001 and np.all(k[j+2:j+19]==0)
        cut.update(range(j,j+19))
        for t in (j,j+1):
            angle=atan2(delta[t,1],delta[t,0])
            for f in (s,d):f.frame(*a[t,:2],angle,a[t,2])
            _balcony_crown(s,d,w[t],key)
            if t==j:
                # Join the straight and offset caps at their 22 cm step.
                post=w[j] if bank%2==0 else 0.
                s.box(post,.113,-.044,.103,.305,1.808,'776f65',19)
                s.box(post,.112,1.703,.142,.313,.064,'575858',19)
                d.box(post,.116,1.732,.043,.051,.294,'595957',19,11)
                d.box(post,.111,1.97,.047,.262,.046,'535454',19,51)
    return cut


def _panel_house(b, shell, d, p, col, offsets):
    # Surveyed roof rooms. Each lift motor room has two pairs of vents.
    i=offsets[:-1]
    a=p[i]
    e=p[i+1]
    h=p[i+2,2]-a[:,2]
    w=np.linalg.norm(e-a,axis=1)
    rooms=(col[i,3]==23)&(np.abs(h-2.37)<.001)&(np.abs(w-5.58)<.001)
    for j in np.flatnonzero(rooms & ~np.roll(rooms,2)):
        d.frame(*a[j,:2],atan2(*(e[j]-a[j])[:2][::-1]),a[j,2]+.015)
        details.roof_detail(d,2.79,2.12,0,5.58,4.24)
        for y in (.22,2.12,4.024):
            d.box(2.79,y,2.527,5.617,.046,.019,'7e807b',19,19)
        for j0 in (-1,1):
            d.box(2.79+2.687*j0,2.119,2.514,.045,4.441,.036,'60635f',19,19)
        # Protective boots where pipes pass through the old concrete cap.
        for x in (.663,4.918):
            d.box(x,1.56,2.526,.326,.325,.044,'4d4d46',19,31)
            d.tube((x,1.56,2.56),(x,1.56,2.961),.063,'8f918b',19,7)
            d.tube((x,1.56,2.915),(x,1.56,2.995),.096,'696e6b',19,7,caps=True)
    # Bring the material palette of the 1990 building up to the later pass
    # used on 51. Retain the original warmer beige and the darker plinth.
    for j,(face,k,c) in enumerate(zip(shell.faces,shell.tags,shell.colors)):
        z=shell.verts[face[0]][2]
        if k==TAR and z<20:
            shell.tags[j]=5
            shell.colors[j]=(128,125,119)
        if k==23:
            shell.tags[j]=TILED_PANEL
        if k in (23,TILED_PANEL) and c==(221,218,206):
            shell.tags[j]=MOSAIC  # Seamless ceramic lobby returns.
        if k==CAST and abs(z-.69)<.001:
            shell.colors[j]=(135,71,50) if b['id']==SOUTH else (112,78,65)
        if k==5 and c in ((89,79,71),(198,172,110)):
            shell.tags[j]=MOSAIC
        if k in (5,7) and abs(shell.verts[face[2]][2]-z-.953)<.002:
            if k==7 or c in ((153,117,93),(165,154,137),(169,171,169),(204,199,189)):
                shell.tags[j]=GALVANISED
        # Repainted resident cladding ranges from off-white to weathered
        # khaki and warm brown. Keep the late beige precast tile distinct.
        if k in (5,7,GALVANISED) and abs(shell.verts[face[2]][2]-z-.953)<.002:
            if c in ((169,171,169),(165,154,137),(153,117,93),(177,167,154)):
                shell.colors[j]=tuple(round(.851*int(v)) for v in c)
                shell.tags[j]=GALVANISED
            elif c==(198,196,188):
                shell.colors[j]=(177,175,164)
        if b['id']==NORTH:
            if c==(198,172,110):
                shell.colors[j]=(197,174,128)
            if c==(89,79,71):
                shell.colors[j]=(64,61,58)
    # Exposed concrete end panels have sealant repairs near the slab edge.
    ends=(9,19,33,51) if b['id']==NORTH else (11,31,53,65)
    for n,edge in enumerate(ends):
        L=span(d,b,edge)
        m=max(1,round(L/3.21))
        for j in range(1,m):
            x=L*j/m
            for level in range(1,12):
                if (3*j+5*level+n)%7 not in (0,2,3):
                    continue
                z=1.094+2.815*level
                d.panel(x,-.009,z+.046,.041,2.733,'98958c',5)
                d.panel(x-.006,-.016,z+.046,.012,2.733,'787974',19)
        for j in (0,1):
            x=L*(.174+j*.57)
            z=.362 if j else .327
            d.panel(x,-.011,z,.52,.27,'655d54',5)
            for dx in (-.184,.18):
                d.box(x+dx,-.028,z+.061,.037,.063,.09,'807b71',19,27)


def _frunze47(b,s,d,p,uv,col,offsets,atlas):
    """The broad avenue bay and two flanking bows have different coursing.
    Keep the actual survey sills, wall reveals and both roof levels.
    """
    first=offsets[:-1]
    a=p[first]
    e=p[first+1]-a
    w=np.linalg.norm(e,axis=1)
    h=p[first+2,2]-a[:,2]
    k=col[first,3]
    red=(k==6)&np.all(col[first,:3]==(173,85,70),axis=1)
    for match,ink in ((red&(a[:,2]<9.451),'bb7569'),(red&(a[:,2]>=9.451),'ae665a'),
                      ((k==5)&np.all(col[first,:3]==(134,82,73),axis=1),'766c64')):
        col[np.repeat(match,np.diff(offsets)),:3]=list(bytes.fromhex(ink))
    # On the southeast return the bent bay starts over the second floor.
    # Raise its soffit and the foot of both full-height brick cheeks.
    L=span(s,b,7)
    span(d,b,7)
    i0=np.flatnonzero((k==5)&(np.abs(w-3.349)<.001)&(np.abs(h-.155)<.001))
    assert len(i0)==1
    j=i0[0]
    assert abs(a[j,2]-3.564)<.001
    assert np.max(np.abs(k[j+np.array([23,35,39,40])]-[12,12,6,6]))==0
    cut=set(range(j+15,j+41))
    for face in (j+15,j+16,j+27,j+28):
        cut.remove(face)
        p[offsets[face]:offsets[face+1],2]+=2.876
    sl=p[offsets[j]:offsets[j+15]]
    sl[sl[:,2]<4.,2]+=2.876
    # The dark service aperture below the raised slab is narrower than
    # the apartment openings. Its width and the diagonal braces are inferred.
    u=L-1.635
    s.panel(u,0,3.699,3.27,.884,'bb7569',6)
    s.panel(u,0,5.846,3.27,.729,'bb7569',6)
    for sign in (-1,1):
        s.panel(u+sign*.999,0,4.583,1.272,1.263,'bb7569',6)
        _line(d,[(u+sign*1.192,-.024,5.905),(u+sign*1.192,-.689,6.446)],
              .045,'61534e',19,6)
    shops.recess(s,u,4.583,.726,1.263,0,.153,'9d746a',6)
    s.panel(u,.15,4.58,.747,1.27,'ffffff',12,14)
    square_frame(d,u,.115,4.583,.726,1.263,.033,.082,'98998c')
    d.box(u,-.047,4.546,.778,.246,.045,'a69d90',FRAME)
    # Match the tighter white sash spacing of the bowed red balconies.
    # The horizontal middle band has a mixture of two- and three-light units.
    indices=np.flatnonzero((k==12)&(np.abs(h-1.725)<.001)&(w>2.04)&(w<2.3))
    for f in indices:
        level=round((a[f,2]-1.939)/2.876)
        if level in (0,1,6) and f%3:continue
        old=int(8*uv[first[f],0])+8*int(8*uv[first[f],1])
        uv[offsets[f]:offsets[f+1]]=atlas(32+old%32)
    # The silicate brick bands project in two steps. The top two floors
    # contain tall pale surrounds, with small recessed red panels between.
    for edge in (1,2,6,7):
        length=span(s,b,edge)
        span(d,b,edge)
        left=4.04 if edge==6 else 0.
        right=length-(4.04 if edge==2 else 0.)
        centre=(left+right)*.5
        width=right-left
        if edge in (2,6):
            for x in (left+width*.25,left+width*.75):
                for sign in (-1,1):
                    s.box(x+sign*.954,-.028,29.698,.282,.128,5.671,'c6bcb0',6,27)
                    d.box(x+sign*1.094,-.051,29.701,.037,.062,5.666,'a39788',6,11)
                for z,span_z in ((29.695,.668),(31.937,1.301),(34.823,.525)):
                    s.box(x,-.027,z,1.666,.121,span_z,'c6bcb0',6,27)
                for z in (30.286,33.174):
                    s.box(x,-.086,z,1.772,.17,.088,'d2cabd',5,51)
                for z in (31.904,34.78):
                    s.box(x,-.058,z,1.751,.145,.111,'9b9488',5,51)
                s.box(x,-.096,32.276,1.392,.046,.625,'a85e50',6,27)
                for q in range(3):
                    d.panel(x,-.125,32.342+q*.192,1.376,.023,'8d5049',6)
                d.box(x,-.114,32.955,1.433,.041,.076,'d1c9b8',5,51)
                # Three broad lights in most of the avenue apartments.
                o,ax,ay=_axis(b,edge)
                rel=a[:,:2]-o
                ix=np.flatnonzero((k==12)&(np.abs(h-1.524)<.001)&
                                  (np.abs(rel@ax+w*.5-x)<.001)&(np.abs(rel@ay-.15)<.001))
                assert len(ix)==12
                for f in ix:
                    level=round((a[f,2]-1.631)/2.876)
                    if level in ((0,1,2,4,5,11) if x<centre else (2,3,4,7,9,11)):
                        old=int(8*uv[first[f],0])+8*int(8*uv[first[f],1])
                        uv[offsets[f]:offsets[f+1]]=atlas(32+old%32)
        # The course between the second and third storeys is considerably
        # deeper than the single white line at the top of the plinth.
        for z,rise,depth,c in ((.904,.18,.076,'c4bdaf'),
                               (6.374,.079,.076,'915d53'),(6.453,.445,.09,'c0b9ab'),
                               (6.898,.146,.142,'c9c1b2'),(7.044,.075,.105,'a19987'),
                               (9.271,.183,.098,'c6bfb3'),(9.454,.113,.158,'898377'),
                               (9.567,.064,.121,'d4cdbf'),
                               (29.434,.118,.127,'8d8a7d'),(29.552,.137,.153,'d2cfc0'),
                               (29.689,.095,.116,'a39787'),(35.341,.154,.104,'d2ccbf'),
                               (35.495,.089,.138,'867b71'),(35.584,.42,.093,'ac6659')):
            a0,a1=left,right
            if edge==7 and 6.426<z<10.:
                a1-=3.27
            if edge==7 and z>29:a1-=3.27
            s.box((a0+a1)*.5,-depth*.39,z,a1-a0,depth,rise,c,6,59)
        # Horizontal rustication stops at each jamb, including the return.
        for level in range(3):
            z0=.823+level*2.876
            for j in range(1,6):
                z=z0+.464*j
                if 6.35<z<7.18:continue
                spans=[(left,right)]
                if edge in (2,6) and .792<z-z0<2.358:
                    x0=left+width*.25
                    x1=left+width*.75
                    spans=[(left,x0-.801),(x0+.801,x1-.801),(x1+.801,right)]
                if edge==7:
                    if level==2:spans=[(0,length-3.27)]
                    elif .806<z-z0<2.353:
                        clear=.719 if level==0 else .373
                        spans=[(0,u-clear),(u+clear,length)]
                for low,high in spans:
                    d.panel((low+high)*.5,-.013,z,high-low,.029,'815148',6)
                    d.panel((low+high)*.5,-.015,z+.031,high-low,.014,'cf9280',6)
    # Condenser on the high pale bay close to its right-hand junction.
    L=span(s,b,4)
    span(d,b,4)
    x=L-.918
    _cooler(s,d,x,-.155,26.927)
    _line(d,[(x+.387,-.361,27.096),(x+.582,-.328,27.04),
             (x+.666,-.242,27.125),(x+.651,-.148,27.331)],.022,'aaa89a',FRAME)
    return cut


def _tower(b, shell, d):
    """Pale silicate courses interlock with red brick work at the corners.
    The narrow zinc head of the lift overrun is visible above the centre bay.
    """
    H=36.345
    L=span(shell,b,4)
    span(d,b,4)
    x=L*.5
    details.roof_detail(d,x,6.574,H,6.24,9.67)
    # Faced steel cap, seams leading to the draining edge and dark reveals
    # behind the louvres. Keep the original overrun height and vents.
    for sign in (-1,1):
        y=6.574+sign*4.882
        shell.box(x,y,H+3.152,6.307,.134,.305,'666663',19)
        d.box(x,y+.065*sign,H+3.313,6.336,.062,.036,'818383',FRAME)
        for j in range(8):
            d.box(x+(j-3.5)*.786,y+.066*sign,H+3.178,.027,.052,.259,'4b504e',FRAME,15)
        for j in (-1,0,1):
            if sign<0 and j==0:
                continue
            for u in (-1,1):
                d.box(x+1.30*j+.256*u+.019,y-.003*sign,H+.214,.064,.141,2.824,'6c6863',19,15)
        for j in range(3):
            d.box(x+3.133*sign,3.127+j*3.32,H+.017,.137,.202,.17,'757674',19)
    for j in range(6):
        d.box(x+(j-2.5)*1.024,6.574,H+3.634,.031,9.844,.029,'666e6b',19,19)
    # Coping follows both existing bent loggia fronts.
    for edge in (0,2,6,7,8):
        L=span(d,b,edge)
        width,depth=(4.04,.91) if edge in (2,6) else ((3.27,.67) if edge==7 else (3.62,.8))
        start=0 if edge in (0,6) else L-width
        for i in (0,1):
            a=start+i*width*.5
            q=a+width*.5
            y,Y=(-depth,-depth-.525) if i==0 else (-depth-.525,-depth)
            for step in range(2 if edge==7 else 1,13):
                z=.823+2.876*step
                d.face([(a,y-.042,z-.01),(q,Y-.042,z-.01),
                        (q,Y-.042,z+.041),(a,y-.042,z+.041)],'a6998c',19)
                d.face([(a,y-.042,z+.041),(q,Y-.042,z+.041),
                        (q,Y+.046,z+.065),(a,y+.046,z+.065)],'cac1b2',19)
        bottom=6.541 if edge==7 else 3.665
        d.box(start+width*.5,-depth-.544,bottom,.054,.071,35.335-bottom,'8a6a5c',19,11)
    # Lower two masonry belts stand slightly proud of the header brick.
    for edge in (0,1,2,6,7,8):
        L=span(d,b,edge)
        a={0:3.62,6:4.04}.get(edge,0)
        end=L-{2:4.04,7:3.27,8:3.62}.get(edge,0)
        for z in (.966,6.992,9.28):
            d.box((a+end)*.5,-.021,z,end-a,.072,.036,'aa9989',6,49)
            d.box((a+end)*.5,-.015,z+.15,end-a,.088,.032,'c5c1b4',6,49)
    L=span(d,b,4)
    for u in (-.913,.913):
        d.box(L*.5+u,-.064,1.262,.388,.043,2.352,'614a3d',19,27)
        for j in range(14):
            d.box(L*.5+u,-.094,1.305+.159*j,.307,.042,.031,'876a56',FRAME,17)
    # Concealed back-feed to the courtyard lobby, flanked by the downpipes.
    L=span(d,b,10)
    _line(d,[(.401,-.061,3.579),(L*.5,-.092,3.582),(L*.5,-.092,3.206)],.016,'6f6360')
    for x in (.414,.948,1.531,2.378,3.434):
        d.box(x,-.054,3.52,.048,.099,.144,'78716a',19,27)


def _ozon(f, x, y, z, h):
    """Original channel letters. Geometry keeps the word clear at an angle."""
    w=h*1.386
    for centre in (x-1.65*w,x+.55*w):
        for j in range(16):
            def point(n, inner=False):
                a=n*pi/8
                m=.311 if inner else .508
                return (centre+cos(a)*m*w,y,z+(.5+sin(a)*m)*h)
            f.face([point(j),point(j+1),point(j+1,True),point(j,True)],'f5f5f0',FRAME)
            for inner in (True,False):
                a,e=point(j,inner),point(j+1,inner)
                step=min(.078,h*.36)
                f.face([a,e,(e[0],y+step,e[2]),(a[0],y+step,a[2])],'908fa1',FRAME)
    for centre,paths in (
        (x-.55*w,[((-.41,.035),(.41,.035),(.41,.21),(-.41,.21)),
                   ((-.416,.79),(.397,.79),(.397,.969),(-.416,.969)),
                   ((-.41,.183),(-.186,.177),(.397,.798),(.156,.839))]),
        (x+1.65*w,[((-.391,0),(-.22,0),(-.22,1),(-.391,1)),
                    ((.22,0),(.39,0),(.39,1),(.22,1)),
                    ((-.252,.681),(.235,.017),(.251,.311),(-.23,.972))])):
        for shape in paths:
            f.face([(centre+w*u,y,z+h*v) for u,v in shape],'f5f5f0',FRAME)


def _letters(f, line, x, y, z, w, h, c, side='505052', depth=.064, lean=0, lit=False):
    """Project typeface, physical metal returns, optional illuminated face."""
    from shops import letters, LIGHT
    a=len(f.tags)
    letters(f,line,x,y,z,w,h,c,side,depth,lean)
    if not lit:
        for j in range(a,len(f.tags)):
            if f.tags[j]==LIGHT:
                f.tags[j]=FRAME


def _cooler(s,d,x,y,z):
    # A bracketed condenser, backed against the local wall at y.
    s.box(x,y-.163,z,.818,.333,.584,'a9a99d',FRAME)
    for u in (x-.27,x+.27):
        d.box(u,y-.178,z-.051,.06,.403,.056,'606259',FRAME)
        d.box(u,y-.031,z-.33,.053,.065,.336,'656459',FRAME)
        d.tube((u,y-.035,z-.31),(u,y-.33,z-.04),.019,'575952',19,6)
    anchor=d.x,d.y,atan2(d.s,d.c),d.z
    d.frame(*d.pos(x-.411,y-.331,z)[:2],anchor[2],z+d.z)
    details.compressor(d,.823,.584)
    for j in range(6):
        d.panel(.693,-.009,.265+j*.028,.171,.009,'77756c',FRAME)
    d.frame(*anchor)


def _plaque(f,word,x,y,z,w,style):
    """Extruded round-corner blade, written on its front plane."""
    wb=style=='WB'
    for j in range(18):
        # Tile the front in strips. The diagonal pink stripes on blue wrap
        # up around the sides of the smaller Ozon lightboxes.
        def edge(i,b):
            v=i/18.
            c=max(0.,abs(v-.5)-.31)
            end=.31+math.sqrt(max(0.,.19**2-c*c))
            a=-end if b==0 else end
            return x+w*a,y,z+v*w
        tone='c3207e' if wb else '2069c9'
        a,b,c,e=edge(j,0),edge(j,1),edge(j+1,1),edge(j+1,0)
        f.face([a,b,c,e],tone,FRAME)
        for k,q in ((a,e),(c,b)):
            f.face([k,q,(q[0],y+.089,q[2]),(k[0],y+.089,k[2])],'594056',FRAME)
        if not wb:
            for n in (-1,0,1):
                def stripe(i,m):
                    v=i/18.
                    return min(.311,max(-.311,(v-.5)*.614+n*.33+.076*m+.04*sin(v*6)))
                u=[stripe(i,m) for i,m in ((j,0),(j,1),(j+1,1),(j+1,0))]
                if u[0]+.0001<u[1] and u[3]+.0001<u[2]:
                    f.face([(x+k*w,y-.005,z+w*level/18.) for k,level in zip(u,(j,j,j+1,j+1))],
                           'd2257c',FRAME)
    f.box(x,y+.06,z,w*.62,.109,w,'883667' if wb else '204f91',FRAME,52)
    if wb:
        word(f,x+w*.017,y-.019,z+w*.323,'WB',w*.352,['faf7f3'])
    else:
        _ozon(f,x,y-.022,z+w*.421,w*.132)


def _pickup(b,s,d,word):
    """The two brands share one entrance and a right-hand rail."""
    span(s,b,9)
    span(d,b,9)
    s.box(1.17,-1.59,-.222,2.225,3.188,.249,'635d56',5,27)
    rng=random.Random(16415)
    for n in range(5):
        z=.181+n*.159
        y=-3.185+n*.3
        d.box(1.17,y+.043,z-.027,2.206,.101,.038,'795f52',FRAME,27)
        d.box(1.17,y+.111,z+.001,2.196,.041,.009,'68635b',19,17)
        for k in range(5):
            x=1.17+(k-2)*.437
            d.panel(x,y-.012,z-.159,.427,.14,
                    ['776459','725c52','856e5f'][(n+k)%3],5)
            for j in range(3):
                d.panel(x+rng.uniform(-.162,.162),y-.015,z-rng.uniform(.072,.151),
                        rng.uniform(.011,.087),rng.uniform(.009,.038),
                        rng.choice(('a7907a','8f7e6a','69574b')),5)
        for side in (-1,1):
            d.box(1.17+side*1.117,(y+.01)/2,.026+n*.159,.027,.01-y,.15,'a8aaa5',5,15)
    # Original treads stay in place. The 2026 angles show only one rail.
    X=2.246
    steel='333336'
    for n in range(21):
        y=-.126-n*.149
        z=.181+.159*max(0,min(4,math.floor((y+3.185)/.3)))
        level=1.801+min(0.,y+1.855)*.526
        width=.044 if n in (0,12,20) else .022
        s.box(X,y,z-.008,width,width,level-z+.013,steel,ENAMEL,15)
        if n%2==0:
            for u in (.439,.588):
                t=z+u
                d.tube((X,y,t-.03),(X,y,t),.014,steel,ENAMEL,6,.035)
                d.tube((X,y,t),(X,y,t+.036),.035,steel,ENAMEL,6,.014)
        d.box(X,y,z,.061,.064,.034,'54473e',19,31)
    for dz in (0.,-.155):
        _line(s,[(X,-.087,1.801+dz),(X,-1.855,1.801+dz),(X,-3.126,1.132+dz)],
              .028 if dz==0 else .014,steel,ENAMEL,7)
    # Wide blue canopy, white return, hanging flags on the right, and an
    # additional small face-mounted sign on the left of the Ozon fascia.
    s.box(1.604,-1.35,3.112,3.926,2.712,.68,'1a61ae',FRAME)
    s.box(1.603,-1.349,3.793,3.977,2.758,.044,'646364',19)
    s.box(1.603,-1.34,3.088,3.916,2.699,.025,'474846',19,43)
    for x in (-.27,1.084,X,3.405):
        d.box(x,-1.355,3.017,.049,2.67,.086,steel,ENAMEL)
    for n in range(6):
        d.box(1.606,-.156-n*.49,3.034,3.876,.039,.054,'4d4f50',19,59)
    for x in (.427,X):
        d.tube((x,-.043,2.627),(x,-1.312,3.065),.024,steel,ENAMEL,6)
    s.box(X,-2.587,.499,.055,.061,2.598,steel,ENAMEL,15)
    d.box(1.414,-.857,2.996,.749,.279,.073,'e5e5cd',16)
    _line(d,[(.35,-.65,3.049),(.481,-1.112,2.976),(.595,-1.241,2.805),
             (.624,-1.323,2.817),(.733,-1.59,3.039)],.009,'bbb6a9',19,5)
    for i in range(20):
        for n in range(-1,11):
            def corner(j,offset):
                v=j/20
                return min(3.564,max(-.357,-.347+.404*n+v*.578+.051*sin(v*5.1+n*.31)+offset))
            xs=[corner(j,dx) for j,dx in ((i,0),(i,.178),(i+1,.178),(i+1,0))]
            if xs[1]-xs[0]<.0005 or xs[2]-xs[3]<.0005:continue
            s.face([(xx,-2.712,3.116+.673*j/20.) for xx,j in zip(xs,(i,i,i+1,i+1))],
                   'b32673',FRAME)
    _ozon(s,1.691,-2.809,3.222,.466)
    _plaque(s,word,.023,-2.789,3.18,.528,'OZON')
    # At the right corner the two blades turn towards the bend in the path.
    s.box(3.483,-2.438,2.126,.041,.062,.981,steel,ENAMEL,15)
    d.box(3.538,-2.436,3.007,.314,.057,.056,steel,ENAMEL)
    for f in (s,d):
        f.frame(*f.pos(3.58,-2.435,0)[:2],atan2(f.s,f.c)-.581)
    for u,z,w,style in ((.011,2.652,.457,'WB'),(-.061,2.009,.609,'OZON')):
        _plaque(s,word,u,-.083,z,w,style)
        d.box(u,-.037,z+w,.072,.046,.047,steel,ENAMEL)
    span(s,b,9)
    span(d,b,9)
    # Both plaques are on the brick to the left of the graphite-coloured door.
    s.box(1.521,-.095,.814,1.09,.231,2.226,'a09a8e',5,27)
    s.box(1.521,-.202,.844,1.038,.057,2.149,'423731',CAST,27)
    s.panel(1.521,-.239,.888,.943,2.041,'423632',19)
    square_frame(d,1.521,-.246,.85,1.01,2.125,.044,.049,'2d292b',CAST)
    for u,style in ((.267,'OZON'),(.715,'WB')):
        _plaque(d,word,u,-.092,2.279,.355,style)
        d.box(u,-.049,2.229,.301,.083,.051,'e1dbd4',FRAME,27)
    d.box(.145,-.071,1.036,.152,.125,.18,'e4bc32',ENAMEL)
    d.tube((.145,-.139,1.124),(.145,-.158,1.124),.039,'403838',ENAMEL,10,caps=True)
    for z in (1.631,1.924):
        d.box(1.121,-.287,z,.032,.112,.043,'797067',FRAME)
    d.box(1.121,-.348,1.622,.036,.042,.334,'988e79',FRAME)
    d.panel(1.54,-.245,1.993,.291,.362,'ebeadf',FRAME)
    for i in range(7):
        d.panel(1.54,-.249,2.038+i*.039,.229 if i%3==0 else .163,.009,'736e69',FRAME)
    # Brick repairs and the wall-mounted condenser beside the first window.
    _cooler(s,d,3.008,-.077,2.731)
    for j in range(6):
        d.panel(.137+.067*(j%2),-.039,.949+j*.082,.134,.077,'b6b6af',6)
    L=span(s,b,8)
    span(d,b,8)
    s.panel(L*.5,-.031,.541,L,3.119,'d9ceb1',details.SKIN)
    s.panel(L*.5,-.043,.532,L,.291,'d5d5ce',details.SKIN)
    for a,w,z,h,c in ((L-1.926,1.923,.831,.564,'bcb9ae'),
                      (L-6.733,3.84,.803,.899,'e2d9c2'),(L-3.829,.688,1.118,.334,'c8c4b8')):
        s.panel(a+w*.5,-.056,z,w,h,c,details.SKIN)
    d.tube((.233,-.112,3.451),(L,-.112,3.451),.04,'d1a542',ENAMEL,7)
    for j in range(6):
        d.box((j+.43)*L/6,-.073,3.394,.051,.18,.116,'746943',19)
    # The address tablet sits on the return just below the bracket.
    d.box(L-.597,-.083,2.412,.834,.052,.192,'d3d7d3',FRAME)
    d.panel(L-.322,-.115,2.417,.274,.178,'456886',FRAME)
    _letters(d,'пр-т Фрунзе',L-.738,-.124,2.468,.498,.067,'395873',depth=.012)
    _letters(d,'49к2',L-.322,-.126,2.462,.216,.079,'f1eee2',depth=.012)
    s.panel(L+1.35,-.372,3.114,2.697,.676,'e1dfd5',FRAME)
    word(s,L+1.36,-.416,3.338,'WILDBERRIES',.18,
         ['852e55','683865','5d4684','39497a','27659b'])
    # Shallow return at the far end of the otherwise blank service wall.
    s.box(1.339,-.58,2.226,2.541,1.174,.081,'6f6a5f',19)
    for x in (.281,2.447):
        d.tube((x,-.065,2.624),(x,-1.075,2.259),.019,'5b534a',19,6)


def _court(b, shell, d, word):
    H=32.13
    _pickup(b,shell,d,word)
    for edge in (6,7):
        L=span(shell,b,edge)
        span(d,b,edge)
        half=L*.5
        for j in range(2):
            x=(j+.457)*half
            if edge==7:
                x=L-x
            details.roof_detail(d,x,2.335,H,half*.233-.017,4.66)
            # Brown-tinted barrel vault on curved steel bows. The original
            # surface stays as the dark underside. Narrow ribs control the
            # edge highlights, including the two braces above the entrance.
            y=-.786
            for k in range(9):
                def profile(n, offset):
                    a=(n/9-.5)*pi
                    return (x+1.638*sin(a),y-offset,2.58+.712*cos(a))
                d.face([profile(k,.022),profile(k,1.823),
                        profile(k+1,1.823),profile(k+1,.022)],
                       '887864' if k%2==0 else '80735f',FRAME)
                for z in (.08,1.843):
                    d.tube(profile(k,z),profile(k+1,z),.025,'46443d',19,6)
                if k%2:
                    d.tube((x+1.63*sin((k/9-.5)*pi),y-1.84,2.594),
                           profile(k,1.84),.014,'504d46',19,5)
            d.box(x,y-1.836,2.564,3.227,.042,.049,'504e46',ENAMEL)
            for sign in (-1,1):
                d.box(x+sign*1.601,y-.059,1.647,.123,.178,.182,'46463f',FRAME)
                d.box(x+sign*1.601,y-1.701,2.557,.102,.317,.058,'565652',FRAME)
            # Paired landing windows have a lighter sill and a narrow lintel.
            for j0 in range(1,10):
                for sign in (-1,1):
                    u=x+sign*half*.233*.24
                    z=1.02+j0*2.965
                    d.box(u,y-.014,z+.955,1.137,.046,.068,'d9d4c5',6,49)
                    if j0 in (3,5,8) and sign>0 and (j0+j+edge)%2:
                        d.frame(*d.pos(0,-.779,0)[:2],atan2(d.s,d.c))
                        details.dish(d,u-.778,z+.227)
                        span(d,b,edge)
            for dx in (-1,1):
                d.box(x+half*.233*.5*dx,y-.001,.535,.087,.093,31.324,'c6bda7',6,11)
    # Standing seams on the ochre bay hoods. Build against each of the
    # existing bevels rather than guessing a bounding box through the wings.
    for edge in (1,3,4,6,7,9):
        L=span(d,b,edge)
        if edge in (1,3):
            bays=[(L*.5,min(L-1.07,4.41),1.28)]
        elif edge in (6,7):
            bays=[]
            for j in range(2):
                for a in (.116,.787):
                    u=(j+a)*L*.5
                    bays.append((u if edge==6 else L-u,L*.094,1.51))
        else:
            bays=[((j+a)*L*.5,L*.0955,1.44) for j in range(2) for a in (.397,.728)]
        for u,w,depth in bays:
            cut=min(.72,.45*depth,w*.175)
            for s in (-1,1):
                x=u+s*w*.5
                for X,Y in ((x,-depth+cut-.082),(x-s*cut,-depth-.082)):
                    d.tube((X,Y,30.267),(u,.029,30.822),.024,'aa8e60',19,5)
        if edge in (4,9):
            # Gas pipe follows the original long horizontal supply without
            # running through the glass on the projecting loggias.
            z=2.94 if edge==4 else 3.83
            for x in [L*.161,L*.247,L*.582,L*.768,L*.945]:
                d.box(x,-.076,z-.079,.058,.15,.158,'796745',19)
            for u,w,depth in bays:
                cut=min(.72,.45*depth,w*.175)
                if edge==4:
                    continue
                a=u-w*.5
                q=u+w*.5
                _line(d,[(a-.081,-.117,z),(a-.081,-depth+cut-.017,z),
                         (a+cut-.019,-depth-.087,z),(q-cut+.019,-depth-.087,z),
                         (q+.081,-depth+cut-.017,z),(q+.081,-.117,z)],.041,'c7a654',ENAMEL,7)


def _ceiling(s,d,x,y,z,w,n,depth,warm=False):
    """A shallow ceiling grid and independently mounted diffusers."""
    spacing=w/n
    for j in range(n):
        u=x+(j+.5-n*.5)*spacing
        for k in range(2):
            v=y+depth*(k+.5)*.5
            width=min(.468,spacing*.63)
            d.box(u,v,z-.061,width+.048,.535,.061,'838583',FRAME)
            s.box(u,v,z-.069,width,.491,.019,'fff1cf' if warm else 'ebf0ec',shops.LIGHT,47)
    for j in range(1,max(2,round(w/.61))):
        u=x+w*(j/max(2,round(w/.61))-.5)
        d.box(u,y+depth*.5,z-.022,.015,depth,.023,'878982',FRAME,35)


def _stock(s,d,x,y,z,w,seed,medical=False):
    """Short runs of cartons with folded shelf edges and pricing strips."""
    rng=random.Random(seed)
    tones=(('d6d9cc','dedecf','91bfae','e9d5c3','b5d3ce','e7e7d8','ded9c3') if medical else
           ('9f4541','76593a','c99246','dccc99','d3987a','846843','779593','ac603d','7a874e'))
    s.box(x,y+.216,z,w,.067,2.033,'848885' if medical else '525a55',shops.ROOM,27)
    for side in (-1,1):
        s.box(x+side*w*.493,y,z,.041,.411,2.017,'a6aeab',shops.ROOM,27)
    for j in range(6):
        level=z+j*.367
        s.box(x,y,level,w,.451,.037,'d4d4c2' if medical else 'a09781',shops.ROOM)
        d.panel(x,y-.234,level,w-.029,.031,'92bcb3' if medical else 'b1a18b',shops.ROOM)
        u=x-w*.5+.041
        while u<x+w*.5-.106:
            span=min(rng.uniform(.113,.251) if medical else rng.uniform(.19,.361),x+w*.5-.021-u)
            height=rng.uniform(.145,.296)
            ink=rng.choice(tones)
            d.box(u+span*.5,y-.01,level+.037,span-.015,.28,height,ink,shops.ROOM,27)
            d.panel(u+span*.5,y-.153,level+height*.71,span-.023,height*.194,
                    '517e7c' if medical else 'd8ceb1',shops.ROOM)
            if rng.random()>.53:
                d.panel(u+span*.5,y-.239,level-.006,.079,.039,'e2debb',shops.ROOM)
            u+=span


def _mailer(d,x,y,z,w,h,tone,seed):
    """Wrapped parcels have crimped corners and a small adhesive label."""
    rng=random.Random(seed)
    rings=[]
    for level,scale,reach in ((0,.84,.298),(.45,1.,.417),(1.,.84,.351)):
        ring=[]
        for a,b in ((-.83,-1),(.81,-1),(1,-.76),(1,.68),(.88,1),(-.84,1),(-1,.71),(-1,-.72)):
            ring.append((x+a*scale*w*.5,y+b*reach*.5,z+level*h*rng.uniform(.88,1.04)))
        rings.append(ring)
    for low,high in zip(rings,rings[1:]):
        for j in range(8):
            tint=shops.tint(tone,rng.uniform(.89,1.07))
            d.face([low[j-1],low[j],high[j],high[j-1]],tint,shops.ROOM)
    for j in range(8):
        d.face([rings[-1][j-1],rings[-1][j],(x,y,z+h*1.08)],tone,shops.ROOM)
    u=x+w*rng.uniform(-.14,.14)
    d.face([(u-.058,y-.211,z+h*.404),(u+.058,y-.211,z+h*.404),
            (u+.058,y-.196,z+h*.761),(u-.058,y-.196,z+h*.761)],'dedfd7',shops.ROOM)


def _pickup_room(s,d,x):
    """The adjacent two-light window has a deep return. The door is solid."""
    shops.glazed(s,d,s.storefront,x,.11,1.433,2.013,1.435,2,(),'bdc0bf',shops.CLEAR,.065)
    shops.indoor(s,x,.122,.814,3.586,2.581,3.614,'b2b6b7','adb0af','bdb3a7','d9d9ce')
    # A grey stock rack and pale desk against the lilac wall, as seen
    # from the public side of the collection counter.
    s.panel(x-.604,3.722,.817,2.371,2.559,'ad69c4',shops.ROOM)
    s.box(x-.411,2.258,.816,1.87,.517,.959,'e2decf',shops.ROOM,31)
    s.box(x-.411,2.258,1.765,1.929,.55,.069,'d5ccc4',shops.ROOM)
    d.box(x-.553,2.285,1.836,.327,.22,.028,'aba29d',shops.ROOM)
    d.box(x-.884,2.158,1.835,.297,.21,.012,'dbd8ca',shops.ROOM)
    d.box(x-.861,2.168,1.847,.297,.21,.003,'b98fc3',shops.ROOM)
    d.box(x+.515,3.615,.816,.103,.237,2.578,'575659',shops.ROOM)
    s.panel(x+1.064,3.713,.832,.896,2.144,'493b37',shops.ROOM)
    square_frame(d,x+1.064,3.673,.817,.974,2.193,.058,.121,'4f5051')
    for u in (x-1.123,x-.321,x+.482,x+1.247):
        for y in (.814,1.924,3.024):
            s.tube((u,y,3.35),(u,y,3.393),.091,'faf0d2',shops.LIGHT,9,caps=True)
    # The receiving area is visible through the glass. The rack on the right
    # is tall enough to catch the eye-level sightline from the pavement.
    u=x+.956
    for k in range(6):
        z=.857+.376*k
        s.box(u,1.477,z,.985,.476,.035,'9a9c9d',shops.ROOM)
        rng=random.Random(948+k)
        j=0
        while j<6:
            units=min(rng.randint(2,4),6-j)
            if units==1:break
            X=u-.451+(j+units*.5)*.15
            w=.147*units
            if k<2 or k==5:
                h=rng.uniform(.142,.305)
                tone=rng.choice(('58483a','988673','4f5553','bba487'))
                d.box(X,1.482,z+.036,w,.362,h,tone,shops.ROOM,31)
                d.panel(X,1.298,z+.043+h*.48,.105,.044,'e3ddce',shops.ROOM)
                d.panel(X,1.295,z+.047+h*.48,.072,.019,'8f8b85',shops.ROOM)
            else:
                layers=2 if k==4 or j else 1
                for layer in range(layers):
                    tone=rng.choice(('3a3d46','aea8a5','d8d6d4','aba79e','6d5a4e','3c4141'))
                    _mailer(d,X,1.461,z+.035+layer*.148,w,.15 if layers==2 else .259,
                            tone,723+k*31+j*3+layer)
            j+=units
    for i in (-1,1):
        for j in (-1,1):
            d.box(u+i*.471,1.477+j*.214,.811,.035,.035,2.316,'838784',FRAME,15)
    for j in range(7):
        d.box(x, .266+.521*j,.815,3.506,.015,.004,'8e867e',shops.ROOM,16)


def _blind45(s,d,x,y,z,w,h):
    """Pale internal blinds. The narrow lip on each slat catches light."""
    s.box(x,y+.019,z,w,.036,h,'b8bdb8',shops.POLYMER,27)
    count=max(2,round(h/.043))
    for j in range(count):
        t=z+h*j/count
        d.face([(x-w*.5,y-.011,t),(x+w*.5,y-.011,t),
                (x+w*.5,y-.002,t+.015),(x-w*.5,y-.002,t+.015)],
               '979e9e',shops.POLYMER)
    d.box(x,y,z-.021,w+.017,.067,.032,'8e948d',shops.ROOM,59)
    for u in (x-w*.335,x+w*.335):
        d.panel(u,y-.016,z,.009,h,'c3cac3',shops.POLYMER)


def _office45(s,d,w,h,y,along):
    """Single upper light, asymmetrical lower pair and a narrow open sash."""
    g=s.storefront
    split=w*.359
    rail=1.483
    for x in (0,w):
        s.box(x,y+.018,0,.063,.142,h,'848e8d',FRAME,15)
        d.box(x,y-.055,0,.045,.021,h,'abb2b0',shops.ALLOY,11)
    for z in (0,rail,h):
        s.box(w*.5,y+.009,z-.033,w+.058,.14,.066,'899491',FRAME)
        d.box(w*.5,y-.072,z-.018,w+.068,.028,.036,'aab1b1',shops.ALLOY,11)
    s.box(split,y+.012,0,.068,.126,rail,'8b9693',FRAME,15)
    d.box(split,y-.059,.027,.047,.022,rail-.026,'a9b1ad',shops.ALLOY,11)
    shops.pane(g,w*.5,y,rail,w,h-rail,shops.DARK)
    shops.pane(g,(w+split)*.5,y,0,w-split,rail,shops.DARK,2)
    # Tilt just the two lower opening lights seen above the pharmacy.
    # Rotate the glass, seals and handle together about the bottom hinge.
    frames=(g,s,d)
    start=[len(f.verts) for f in frames]
    shops.pane(g,split*.5,y-.008,.037,split-.058,rail-.067,shops.DARK,1)
    square_frame(s,split*.5,y-.015,.031,split-.05,rail-.064,.043,.095,'8b9694')
    square_frame(d,split*.5,y-.063,.049,split-.086,rail-.103,.019,.029,'b8bdbb',shops.ALLOY)
    d.box(.102,y+.064,1.315,.023,.069,.105,'696f6e',shops.ROOM)
    if abs(along-29.756)<.01 or abs(along-32.928)<.01:
        angle=.122 if along>31 else .069
        for f,begin in zip(frames,start):
            ox,oy,_=f.pos(0,y,0)
            for i in range(begin,len(f.verts)):
                px,py,pz=f.verts[i]
                v=f.c*(py-oy)-f.s*(px-ox)
                z=pz-f.z-.037
                delta=v*(cos(angle)-1)+z*sin(angle)
                f.verts[i]=(px-f.s*delta,py+f.c*delta,pz+z*(cos(angle)-1)-v*sin(angle))
    # Compact shutter head within the reveal, leaving the upper light clear.
    s.box(w*.5,y+.188,h-.429,w-.029,.146,.431,'b6b9af',shops.POLYMER,59)
    for j in range(6):
        d.panel(w*.5,y+.109,h-.408+j*.067,w-.064,.014,'a0a39e',shops.POLYMER)


def _shop_room(s,d,w,h,y,z,n,along):
    """One envelope aperture consumes its original blank glass and frame."""
    grocery=z==1.899
    pharmacy=z==2.694
    office=z==6.384
    if z==6.263:
        _office45(s,d,w,h,y,along)
    else:
        # Keep the source mullion schedule in _shop_cuts for removing
        # legacy triangles. In the photograph the three ground-floor
        # pharmacy windows have two full-height casements apiece.
        cuts={1.899:(1.038,2.364),2.694:(),6.384:(1.674,)}
        shops.glazed(s,d,s.storefront,w*.5,y,0,w,h,2 if pharmacy else n,cuts[z],
                     '929b98' if pharmacy else ('abb1a8' if grocery else '929893'),
                     shops.DARK if office else shops.CLEAR,.081 if w>3 else .063)
    shops.sill(s,d,w*.5,y,-.008,w,'979892')
    bottom=-.115 if grocery else (-.884 if pharmacy else -.214)
    room_depth=4.431 if grocery else (2.138 if pharmacy else 2.997)
    room_width=w+.217 if w>3 else w+.519
    ceiling=h+.119
    shops.indoor(s,w*.5,y+.013,bottom,room_width,ceiling-bottom,room_depth,
                 '939890' if grocery else 'b7bbb5','92978d','868679','c8c9c1')
    if grocery or pharmacy or office:
        _ceiling(s,d,w*.5,y,ceiling,w,5 if w>3 else 1,room_depth,warm=grocery)
    if grocery:
        # Low perforated strip below the window and steel shelves behind
        # the grille. The existing discount boards stay on the street side.
        for i in range(5):
            u=w*(i+.5)/5.
            _stock(s,d,u,y+3.606,bottom+.206,w*.193,731+i)
            if i%2==0:
                s.box(u,y+2.164,bottom+.014,1.266,.744,1.083,'8b8173',shops.ROOM,31)
                s.box(u,y+2.156,1.001,1.317,.767,.063,'b4b3ac',shops.ROOM,31)
                for j in range(6):
                    X=u+(j-2.5)*.19
                    d.box(X,y+2.18,1.066,.171,.285,.22,'946343' if j%2 else 'b28454',shops.ROOM,27)
        for j in range(4):
            u=w*(j+.5)*.25
            d.box(u,y+1.834,2.411,.533,.044,.389,'a13e33',shops.ROOM)
            for v in (-.193,.193):
                d.box(u+v,y+1.837,2.782,.009,.009,ceiling-2.781,'565853',FRAME,15)
            d.panel(u,y+1.806,2.59,.347,.066,'d3c397',shops.ROOM)
    elif pharmacy:
        _stock(s,d,w*.5,y+1.636,bottom+.742,w+.279,round(s.x*19),True)
        s.box(w*.5,y+.596,bottom+.005,w+.207,.529,.911,'94aba6',shops.ROOM,31)
        s.box(w*.5,y+.596,bottom+.911,w+.231,.596,.037,'dbddcd',shops.ROOM)
        for j in range(6):
            d.box(w*(j+.5)/6,y+.622,.067,.176,.12,.17+.057*(j%3),
                  ('cbd5c5','cec8b5','8eaea1')[j%3],shops.ROOM,27)
        slot=round((along-29.086)/2.247)
        assert 0<=slot<3
        for i,lower in enumerate(((.273,.083),(.433,.298),(.101,.152))[slot]):
            _blind45(s,d,w*(.25+.5*i),y+.193,lower,w*.5-.047,h-lower)
        d.box(w*.54,y-.051,.829,.029,.068,.178,'b8c0ba',shops.ALLOY)
        d.box(w*.571,y-.099,.969,.121,.046,.026,'d8dbce',shops.ALLOY)
    elif office:
        for i in range(n):
            u=w*(i+.5)/n
            s.box(u,y+1.532,.07,1.362,.612,.634,'736855',shops.ROOM,31)
            s.box(u,y+1.532,.704,1.447,.69,.054,'847863',shops.ROOM)
            d.box(u+.177,y+1.684,.756,.041,.06,.226,'444846',FRAME)
            s.box(u+.177,y+1.693,.952,.53,.069,.32,'40474b',shops.ROOM)
            h0=(1.591,2.613,2.133,2.065,1.473)[i]
            s.box(u,y+.176,h0,w/n-.061,.026,h-h0,'c4c4bb',shops.POLYMER,27)
            d.box(u,y+.176,h0-.033,w/n-.061,.046,.03,'83857c',FRAME,27)
    else:
        s.box(w*.5,y+1.367,.04,w-.129,.71,.522,'847d76',shops.ROOM,31)
        d.box(w*.5,y+1.367,.566,w-.09,.783,.082,'635750',shops.ROOM)
        d.box(w*.5,y+1.332,1.214,w-.216,.166,.51,'726362',shops.ROOM)
        for u in (w*.176,w*.824):
            d.box(u,y+1.407,.488,.044,.044,.824,'54545a',FRAME,15)
        s.box(w*.5,y+1.776,h-.049,.813,.481,.044,'d7d8ce',shops.LIGHT)


def _follow(s):
    g=s.storefront
    g.frame(s.x,s.y,atan2(s.s,s.c),s.z)
    return g


def _open_door(s,d,x,y,z,w,h,side):
    """The public counter behind the door is only visible from the landing."""
    g=_follow(s)
    if side:
        shops.pane(g,x,y-.043,z+.714,w-.087,h-.754,shops.DARK)
        shops.indoor(s,x,y-.026,z-.011,w+.015,h+.023,.474,'88816d','a09992','69645b','988e84')
        s.box(x+.015,y+.392,z+1.127,.431,.063,.822,'7c413b',shops.ROOM)
        for j in range(3):
            d.panel(x+.015,y+.351,z+1.432+j*.101,.261-.034*j,.028,'cebf9b',shops.ROOM)
        s.box(x,y+.234,z+h-.143,.414,.187,.047,'f7e9c5',shops.LIGHT)
        return
    seam=x-.11*w
    for a,b in ((x-w*.5+.043,seam),(seam,x+w*.5-.043)):
        for level,size in ((.039,.672),(.711,h-.752)):
            shops.pane(g,(a+b)*.5,y-.043,z+level,b-a,size)
    # Upper transom, set a little farther into the entrance than the leaves.
    shops.glazed(s,d,g,x,y+.063,z+2.59,w,.921,2,(),'909795',shops.CLEAR,.069)
    shops.indoor(s,x,y-.029,z-.006,2.345,3.594,2.065,'979d93','a8ada4','bab5a7','d4d4cc')
    _ceiling(s,d,x,y,z+3.588,2.174,2,1.977,True)
    # The inner door is visible through the outer leaves. Kept opaque
    # so sightlines terminate within this room on every quality setting.
    s.box(x,y+1.815,z+.01,1.511,.229,2.389,'9c9f99',shops.ROOM,27)
    for a,b in ((-.704,-.179),(-.118,.701)):
        u=x+(a+b)*.5
        for low,h in ((.072,.631),(.761,1.575)):
            s.panel(u,y+1.693,z+low,b-a,h,'526262',shops.ROOM)
        d.box(u,y+1.66,z+2.183,b-a-.021,.043,.073,'4a5252',shops.ROOM,27)
        d.panel(u,y+1.648,z+1.652,b-a-.132,.23,'9e4635',shops.ROOM)
        for j in (0,1,2):
            d.panel(u,y+1.641,z+1.698+j*.053,b-a-.173-.03*j,.019,'d7caa8',shops.ROOM)
    d.box(x-.034,y+1.621,z+.828,.027,.031,.397,'c9c8bd',shops.ROOM)
    s.box(x+.076,y+1.678,z+2.392,.367,.094,.124,'29764a',shops.ROOM)
    d.panel(x+.076,y+1.625,z+2.426,.288,.043,'e6edcf',shops.LIGHT)
    # The exit has a broad, louvred air curtain above the inner frame.
    s.box(x,y+1.822,z+2.737,1.431,.287,.317,'ced0c7',shops.ROOM)
    d.panel(x,y+1.672,z+2.786,1.143,.216,'545856',shops.ROOM)
    for j in range(7):
        d.panel(x,y+1.666,z+2.8+j*.028,1.15,.012,'989e95',shops.ROOM)
    # Narrow grey and cream chevrons, joints between square tiles, and
    # the dark rubber mat immediately inside the glass.
    for i in range(8):
        u=x-.928+i*.232
        for j in range(15):
            v=y+.091+j*.108
            a=.106 if i%2==0 else 0
            b=.106-a
            d.face([(u,v+a,z+.011),(u+.231,v+b,z+.011),
                    (u+.231,v+b+.049,z+.011),(u,v+a+.049,z+.011)],
                   '878c86' if (i+j)%4 else '90948b',shops.FLOOR)
    for j in range(5):
        d.box(x-.928+j*.464,y+.869,z+.012,.006,1.732,.003,'575b57',shops.ROOM,16)
    for j in range(4):
        d.box(x,y+.071+j*.464,z+.012,1.856,.006,.003,'565c56',shops.ROOM,16)
    d.box(x+.019,y+.372,z+.017,.946,.619,.009,'292e2e',shops.ROOM,16)
    for j in range(17):
        d.box(x+.019,y+.081+j*.036,z+.026,.924,.014,.003,'414341',shops.ROOM,16)
    # Nested wire trolleys, the taller charcoal plastic baskets next to
    # them, and a wrapped drinks display leave the centre aisle clear.
    for i in range(3):
        X=x-.647
        Y=y+.495+i*.253
        for side in (-1,1):
            u=X+side*.202
            for v in (Y-.124,Y+.149):
                d.tube((u-.024,v,z+.084),(u+.019,v,z+.084),.083,'393c3a',shops.ROOM,8,caps=True)
                d.tube((u,v,z+.129),(u,v-.056,z+.913),.013,'999f9a',FRAME,5)
            d.box(u,Y,z+.157,.023,.302,.02,'a29992',FRAME)
            for j in range(3):
                d.box(u,Y,z+.431+j*.196,.014,.336,.016,'afb6b0',shops.ROOM,11)
        for j in range(5):
            d.box(X,Y-.167,z+.436+j*.098,.437,.017,.015,'bbc1bd',shops.ROOM,27)
        for j in range(9):
            d.box(X-.196+j*.049,Y-.166,z+.433,.011,.017,.401,'929a96',shops.ROOM,27)
        d.box(X,Y-.207,z+.932,.471,.046,.056,'468252',shops.ROOM)
    for j in range(4):
        X,Y=x-1.005,y+.305+j*.181
        d.box(X,Y,z+.106,.248,.163,.986,'444949',shops.ROOM,27)
        d.box(X,Y,z+1.043,.278,.204,.054,'7f8584',shops.ROOM)
        for i in range(7):
            d.panel(X,Y-.084,z+.665+i*.047,.21,.014,'242d32',shops.ROOM)
    s.box(x+.781,y+.801,z+.01,.612,1.174,.824,'97774d',shops.ROOM)
    for i in range(6):
        d.panel(x+.538+i*.096,y+.207,z+.038,.089,.782,
                ('b49566','b58c59','be9462')[i%3],shops.ROOM)
    d.box(x+.775,y+.293,z+.818,.613,.307,.078,'79674b',shops.ROOM,27)
    for i in range(4):
        for j in range(3):
            p,q=x+.552+i*.13,y+.318+j*.257
            d.tube((p,q,z+.832),(p,q,z+1.147),.056,'455f73',shops.ROOM,7)
            d.tube((p,q,z+1.146),(p,q,z+1.209),.056,'849a9b',shops.ROOM,7,.019)
            d.tube((p,q,z+1.21),(p,q,z+1.243),.021,'355883',FRAME,6,caps=True)
            d.tube((p,q,z+.928),(p,q,z+1.039),.058,'b7c6c5' if i%2 else '8d342e',shops.ROOM,7)
            d.panel(p,q-.058,z+.972,.076,.019,'ede2d7',shops.ROOM)


def _basement_room(s,d):
    """A view down the shallow, tiled corridor from the exterior sill."""
    g=_follow(s)
    shops.indoor(s,8.449,1.554,.225,1.813,2.262,2.73,'516567','87958f','71726a','9d9f96')
    for a,b in ((7.728,8.185),(8.185,9.167)):
        shops.pane(g,(a+b)*.5,1.564,.893,b-a,1.498,shops.CLEAR)
        s.panel((a+b)*.5,1.565,.232,b-a,.663,'74796e',FRAME)
    s.box(8.449,1.558,2.403,1.9,.115,.152,'656860',FRAME)
    s.box(8.447,1.527,.845,1.483,.077,.062,'858a84',FRAME)
    for u in (7.646,9.258):
        s.box(u,1.579,.223,.194,.092,2.221,'666a64',FRAME,27)
    _ceiling(s,d,8.452,1.626,2.487,.652,1,2.254)
    s.box(8.311,3.513,.232,.937,.244,2.026,'536e7d',shops.ROOM,27)
    d.panel(8.31,3.375,1.189,.683,.852,'9c6044',shops.ROOM)
    _cards(d,8.323,3.36,1.205,3,3,.211,.267)
    shops.radiator(d,9.034,2.557,.429,.41)


def _court_cuts(b, s, d, p, uv, col, offsets):
    cuts=openings.cut(s,p,col,offsets)
    _recut(s,p,uv,col,offsets,cuts)
    # Keep the surveyed masonry returns. The window immediately to the
    # right of the pickup door looks into a lit room behind two real panes.
    first=offsets[:-1]
    origin,ex,ey=_axis(b,9)
    x,y=((p[first,:2]-origin)@np.stack((ex,ey),axis=1)).T
    left=dist(b['outline'][9],b['outline'][0])*.108-1.0065
    which=np.flatnonzero((col[first,3]==12)&(np.abs(x-left)<.001)&
                         (np.abs(y-.110)<.001)&(np.abs(p[first,2]-1.433)<.001))
    assert len(which)==1
    j=which[0]
    assert col[first[j-1],3]==5
    old=len(s.openings)
    s.openings=[op for op in s.openings
                if dist(op[0],p[first[j]]-np.r_[ey*openings.DEPTH,0.])>.001]
    assert len(s.openings)==old-1
    for f in (s,d,s.storefront):span(f,b,9)
    _pickup_room(s,d,left+1.0065)
    # Strip the previous pickup door, canopy and two rails. Registration
    # is by the two sign UVs. All five treads and the solid plinth survive.
    u,v=uv[offsets[:-1]].T
    slot=(u*4).astype(int)+4*(v*25).astype(int)
    remove=set(cuts)
    remove.update((j-1,j))
    a,z=np.flatnonzero((col[offsets[:-1],3]==11)&np.isin(slot,[88,89]))
    assert z==a+1 and slot[a]==89 and slot[z]==88
    assert tuple(col[offsets[a-17],:3])==(83,65,50)
    assert col[offsets[a-18],3]==5 and col[offsets[a+102],3]==5
    remove.update(range(a-17,a+102))
    # A smaller street tablet is mounted on the end wall under the fascia.
    back=np.flatnonzero((col[offsets[:-1],3]==11)&(slot==80))[-1]
    assert abs(p[offsets[back],2]-2.592)<.002
    remove.update(range(back-5,back+1))
    return remove


def retrofit(b,p,uv,col,norm,offsets,starts,tri,base,kit):
    key=b['id']
    assert key in IDS
    staged=kit['Form']()
    trim=kit['Form']()
    if key in (ROZA,COURT):staged.storefront=kit['Form']()
    # Work in the source object's vertical datum. base() expects survey Z.
    local=p.astype('d')
    local[:,2]-=b['base']
    remove=set()
    if key==TOWER:
        uv,col=uv.copy(),col.copy()
        remove=_frunze47(b,staged,trim,local,uv,col,offsets,kit['atlas'])
    elif key in (NORTH,SOUTH):
        remove=_frunze_panels(b,staged,trim,local,col,offsets,kit)
    elif key==COURT:
        remove=_court_cuts(b,staged,trim,local,uv,col,offsets)
    elif key==ROZA:
        remove=_shop_cuts(b,staged,trim,local,uv,col,offsets)
    absolute=local.copy()
    absolute[:,2]+=b['base']
    packet=absolute,uv,col,norm,offsets,starts,tri
    if remove:
        packet=_trim_packet(*packet,remove)
    shell,d=base(b,*packet)
    _join(shell,staged)
    _join(d,trim)
    if hasattr(staged,'storefront'):shell.storefront=staged.storefront
    shell.openings=getattr(staged,'openings',[])
    shell.shop_panes=getattr(staged,'shop_panes',[])
    if key==ROZA:
        _shop(b,shell,d)
    else:
        _porch_and_glass(b,shell,d,local,uv,col,offsets,remove)
        if key in (NORTH,SOUTH):
            _panel_house(b,shell,d,local,col,offsets)
        elif key==TOWER:
            _tower(b,shell,d)
        elif key==COURT:
            _court(b,shell,d,kit['av_word'])
    return shell,d


# Frunze 45. Preserve the coffered corner portico and the separate roof
# channel letters. The light aluminium cassettes and their backing skin
# need full-depth openings cut through both faces.
def _reshape_corner(b,p,col,offsets):
    """Find the source blocks by their dimensions, not vertex indices."""
    first=offsets[:-1]
    k=col[first,3]
    a=p[first]
    width=np.linalg.norm((p[first+1]-a)[:,:2],axis=1)
    h=p[first+2,2]-a[:,2]
    # Replace the side elevation up to its existing rainwater leader.
    side=dist(*b['outline'][:2])
    side_start=np.flatnonzero((k==6)&(np.abs(h-1.849)<.001)&(np.abs(width-side)<.001))[0]
    side_end=np.flatnonzero((k==19)&(np.abs(h-10.51)<.001)&(np.arange(len(h))>side_start))[0]
    remove=set(range(side_start,side_end))
    origin,bx,by=_axis(b,9)
    # Return the full-length cap / plinth to the inner stair cheek.
    j=np.flatnonzero((k==6)&(np.abs(h-2.075)<.001)&(width>31))[0]
    v=p[offsets[j]:offsets[j+10]]
    v[:,:2]-=np.maximum(0.,(v[:,:2]-origin)@bx-35.895)[:,None]*bx
    # Three windows and three small grilles are visible in the close-up.
    panes=np.flatnonzero((k==14)&(np.abs(a[:,2]-2.694)<.001))
    assert len(panes)==4 and np.all(np.diff(panes)==97)
    for i,j in enumerate(panes):
        if i==3:
            remove.update(range(j-4,j+93))
            continue
        x=28.979+1.675*i
        delta=29.086+2.247*i-x
        for lo,hi,factor in ((j-4,j+26,1.314),(j+26,j+93,1.0)):
            v=p[offsets[lo]:offsets[hi]]
            v[:,:2]+=(delta+(factor-1.)*((v[:,:2]-origin)@bx-x))[:,None]*bx
    # The red and grey cassettes are recessed under the front beam.
    # Discard the old flat run together with its backing and red strip.
    j,=np.flatnonzero((k==0)&(np.abs(width-10.176)<.001)&(np.abs(h-3.927)<.001))
    assert abs(width[j+25]-10.178)<.001 and abs(h[j+25]-.708)<.001
    remove.update(range(j,j+31))
    # Keep the upper reveal. Below the beam the same bearing is
    # returned in grey and red cladding with the rest of the ramp.
    j,=np.flatnonzero((k==19)&(np.abs(width-.323)<.001)&(np.abs(h-9.449)<.001)
                       &(np.abs((a[:,:2]-origin)@bx-6.0455)<.001))
    v=p[offsets[j]:offsets[j+6]]
    v[:,2]=np.maximum(v[:,2],5.596)

    # The over-sailing left end of the roof sign is a taller, open frame.
    # Retain the actual channel letters and their returns. Compress their
    # run to leave the opening, staying within the original roof envelope.
    j,=np.flatnonzero((k==19)&(np.abs(width-15.926)<.001)&(np.abs(h-1.549)<.001)
                       &((a[:,:2]-origin)@bx<.5))
    ends=np.flatnonzero((k==0)&(np.abs(width-.121)<.001)&(np.abs(h-.103)<.001)
                         &(np.abs(a[:,2]-12.695)<.001)&((a[:,:2]-origin)@by<.2))
    assert len(ends)==2 and ends[0]>j+12
    remove.update(range(j,j+12))
    v=p[offsets[j+12]:offsets[ends[0]]]
    v[:,:2]+=(.059*(16.029-(v[:,:2]-origin)@bx))[:,None]*bx
    v[:,2]=11.414+.819*(v[:,2]-11.456)
    v=p[offsets[ends[1]]:offsets[ends[1]+17]]
    v[:,2]-=.213*np.maximum(0.,v[:,2]-11.194)
    return remove


def _shop_cuts(b,s,d,p,uv,col,offsets):
    first=offsets[:-1]
    k=col[first,3]
    rgb=col[first,:3].astype(int)
    boundary=_reshape_corner(b,p,col,offsets)
    a=p[first]
    delta=p[first+1]-a
    width=np.linalg.norm(delta[:,:2],axis=1)
    height=p[first+2,2]-a[:,2]
    panel=(np.diff(offsets)==4)&(np.abs(delta[:,2])<.001)&(height>.43)&(width>.55)
    seam=np.zeros(len(k),bool)
    for code in ('707476','6d7274','6c2d2f','732334','626664','606465','767a7c','737677'):
        seam |= np.all(rgb==list(bytes.fromhex(code)),axis=1)
    cladding=np.zeros(len(k),bool)
    for code in ('d5d7d5','ad2533','d47d74','b8bab8'):
        cladding |= np.max(np.abs(rgb-list(bytes.fromhex(code))),axis=1)<4
    wall=np.flatnonzero(panel & ((seam & (k==0)) | (cladding & (k==19)) | (k==6)))
    axes=delta[wall,:2]/width[wall,None]
    normals=axes[:,::-1]*[-1.,1.]
    cuts={}
    remove=set(boundary)
    s.shop_panes=[]
    origin,avenue,_=_axis(b,9)
    # Every assembly begins at the first clear light after its backplate.
    # The pane count and transom spacing follow the surveyed Frunze and
    # Leskova elevations. The two corner doors are rebuilt separately.
    schedule={
        .469:(1,1,.743,.118),          # grille
        1.899:(6,3,3.436,.216),        # supermarket
        2.694:(1,2,1.814,.254),        # pharmacy
        2.922:(2,2,1.762,.186),        # rear
        3.163:(2,2,1.785,.219),        # Leskova
        3.747:(2,4,6.087,.267),        # double-height stair
        4.277:(2,1,.849,.237),         # slit window
        6.263:(1,3,3.438,.324),        # upper ribbon
        6.384:(5,2,3.519,.274)         # above the ramp
    }
    for j in np.flatnonzero((k==14)&(np.roll(k,1)!=14)):
        z=round(float(a[j,2]),3)
        if z not in schedule or j in boundary:
            continue
        n,m,h,recess=schedule[z]
        high=z==6.263
        grille=z==.469
        i=first[j]
        if not np.all(k[j:j+n*m]==14):
            raise ValueError(('Unexpected retail light sequence',j,z))
        xaxis=delta[j,:2]/width[j]
        yaxis=xaxis[::-1]*[-1.,1.]
        p0=p[i].copy()
        w=(width[j]+.025)*n
        if grille:
            w=width[j]
        else:
            p0[:2]-=.0125*xaxis
        clear=.042 if grille else (.071 if high else .044)
        left,right=-clear,w+clear
        z0=-.059 if grille else -.072
        z1=h+(.059 if grille else (.082 if high else .042))
        o=p0-a[wall]
        u=(o[:,:2]*axes).sum(axis=1)
        v=o[:,2]
        y=-(o[:,:2]*normals).sum(axis=1)
        hit=(axes@xaxis>.999999)&(y>-.021)&(y<.408)
        hit&=(u+left<width[wall]-.0004)&(u+right>.0004)
        hit&=(v+z0<height[wall]-.0004)&(v+z1>.0004)
        if not np.any(hit):
            raise ValueError(('No cladding at shop opening',z,p0))
        for q in np.flatnonzero(hit):
            cuts.setdefault(wall[q],[]).append((u[q]+left,v[q]+z0,u[q]+right,v[q]+z1))
        front=y[hit].min()
        depth=y[hit].max()+recess
        # Shift all members together. Each box uses exactly the faces in
        # its source mask. The outer security bars retain their old position.
        if grille:
            start,stop=j-6,j+1
        else:
            start=j-4-(6 if high else 0)
            stop=j+n*m+4*((n+1)+(m+1)+1)+(6 if high else 0)
        p[offsets[start]:offsets[stop],:2]+=depth*yaxis
        # Keep the Leskova toys sign on its recessed window beam.
        if high and w>3:
            if k[stop+5]!=11:
                raise ValueError('Retail banner backing changed')
            p[offsets[stop]:offsets[stop+6],:2]+=depth*yaxis
        angle=atan2(xaxis[1],xaxis[0])
        for f in (s,d,s.storefront):
            f.frame(*p0[:2],angle,z)
        glass=z in (1.899,2.694,6.384) or (high and xaxis@avenue>.99999)
        if glass:
            remove.update(range(start,stop))
            _shop_room(s,d,w,h,depth,z,n,(p0[:2]-origin)@avenue+w*.5)
        else:
            for q in range(j,j+n*m):
                aim=.5*(p[first[q]]+p[first[q]+2])
                s.shop_panes.append((aim,yaxis,depth))
            s.panel(w*.5,depth+.146,z0-.032,right-left+.098,z1-z0+.068,'393c3a',19)
        y0=front-.006
        y1=depth+.124
        s.face([(left,y0,z0),(left,y1,z0),(left,y1,z1),(left,y0,z1)],'989b99',19)
        s.face([(right,y0,z0),(right,y0,z1),(right,y1,z1),(right,y1,z0)],'9d9f9a',19)
        s.face([(left,y0,z1),(left,y1,z1),(right,y1,z1),(right,y0,z1)],'737674',19)
        s.face([(left,y0-.062,z0-.023),(right,y0-.062,z0-.023),
                (right,y1,z0),(left,y1,z0)],'a5a39a',19)
        d.box(w*.5,y0-.055,z0-.056,right-left+.057,.049,.042,'81817a',FRAME,27)
        d.box(w*.5,y0-.015,z1-.017,right-left+.043,.074,.036,'b7b8b2',FRAME,51)
        for X in (left,right):
            d.box(X,y0-.003,z0,.031,.046,z1-z0,'8e8f8c',FRAME,11)
            if not grille:
                for j0 in range(1,math.ceil((z1-z0)/1.21)):
                    d.box(X+(1 if X<0 else -1)*.012,(y0+depth)*.5,z0+1.21*j0,
                          .018,depth-y0,.019,'757a76',19,15)
        if grille:
            for x in (.033,w-.033):
                for v0 in (.082,.658):
                    d.box(x,.081,v0,.043,.228,.041,'585956',ENAMEL)
        if z==1.899:
            _supermarket(s,d,w,depth)
    # Remove the old opaque window behind the supermarket vestibule.
    old=np.flatnonzero((k==14)&(np.abs(a[:,2]-1.796)<.0002))
    assert len(old)==2 and old[-1]==old[0]+2
    remove.update(range(old[0]-4,old[0]+4+4*(3+3+1)))
    # The rear of the stair is a red directory. Its door is on the right
    # and only spans the level landing. The other entrance has unequal leaves.
    for z in (1.921,1.963):
        start=np.flatnonzero((k==14)&(np.abs(a[:,2]-z)<.001))
        assert len(start)==2 and start[1]-start[0]==46
        remove.update(range(start[0]-6,start[-1]+46+6))
    u,v=uv[first].T
    slot=(u*4).astype(int)+4*(v*25).astype(int)
    def sign(i):
        return np.flatnonzero((k==11)&(slot==i))[-1]
    # Clear the older commercial panels and tenant lettering. The address
    # tablet returns beside the final ground-floor window.
    for j in (50,51,55):
        remove.update(range(sign(j)-5,sign(j)+1))
    first_letter=np.flatnonzero(np.all(rgb==[116,52,85],axis=1)&(a[:,2]>9.7))[0]
    remove.update(range(first_letter,sign(79)+1))
    # Keep the exposed metal framework under the pharmacy letters.
    back=np.flatnonzero(np.all(rgb==[219,222,218],axis=1)&(np.abs(height-.874)<.001))[0]
    remove.update(range(back,back+6))
    origin,bx,by=_axis(b,9)
    # Keep the Pyatyorochka '5' crest, reduce it to match the spandrel
    # height and set it farther along the ramp. Replace both wordmarks.
    remove.update(range(sign(52)-5,sign(52)+1))
    badge=p[offsets[sign(52)+1]:offsets[sign(49)-5]]
    badge[:,:2]+=((8.932-6.799)-.31*((badge[:,:2]-origin)@bx-6.799))[:,None]*bx
    badge[:,2]=5.982+.69*(badge[:,2]-6.028)
    remove.update(range(sign(49)-5,sign(49)+1))
    # Open the entrance to the right of the three pharmacy windows through
    # both tiled skin and gasket faces. The stair rises entirely inside.
    x0=35.895
    for q,index in enumerate(wall):
        if index in remove or axes[q]@bx<.999999:continue
        start=(a[index,:2]-origin)@bx
        normal=(a[index,:2]-origin)@by
        z=a[index,2]
        if -.132<normal<.054 and start+width[index]>x0 and z<6.106:
            cuts.setdefault(index,[]).append((x0-start,-z-.6,38.104-start,6.106-z))
    # Superseded six flat colour swatches on the old supermarket glass.
    remove.update(np.flatnonzero(((k==19)&(np.abs(height-.803)<.0001)&(np.abs(width-1.289)<.001)) |
                                  ((k==0)&(np.abs(height-.124)<.0001)&(np.abs(width-.924)<.001))))
    _recut(s,p,uv,col,offsets,cuts)
    remove.update(cuts)
    return remove


def _number(d,x,y,z,word,h,c):
    segments={'1':'bc','4':'bcfg','5':'afgcd','7':'abc','9':'abcdfg','0':'abcdef','2':'abged'}
    for j,token in enumerate(word):
        u=x+(j-(len(word)-1)/2)*.689*h
        for segment in segments[token]:
            if segment in 'agd':
                Z={'a':.929,'g':.496,'d':.061}[segment]
                d.panel(u,y,z+h*(Z-.06),h*.509,h*.119,c)
            else:
                Z=.487 if segment in 'bf' else .044
                d.panel(u+h*(.21 if segment in 'bc' else -.21),y-.003,z+h*Z,h*.117,h*.469,c)


def _supermarket(s,d,w,y):
    """Street-window promotional strip and the pale diamond grille below."""
    gap=w/6
    for j in range(6):
        u=gap*(j+.5)
        # Opaque pale display backs behind the three rightmost grilles.
        if j>=3:
            s.box(u,y+.173,.046,gap-.037,.062,.957,'c3b898',shops.ROOM,27)
            d.box(u,y+.131,.087,.034,.04,.887,'b4ad92',shops.ROOM,11)
            for v in (.099,.859):
                d.box(u,y+.113,v,gap-.066,.036,.03,'aea78e',shops.ROOM,11)
        colour=('843032','704a33','44483c','424841','49433c','743932')[j]
        s.panel(u,y-.019,1.091,gap-.112,1.054,colour,FRAME)
        s.panel(u,y-.028,2.039,gap-.129,.094,'aeb39e',FRAME)
        if j in (0,5):
            s.tube((u,y-.042,1.623),(u,y-.06,1.623),.383,'e3dec9',FRAME,20,caps=True)
            s.tube((u,y-.067,1.623),(u,y-.075,1.623),.322,'b5282d',FRAME,20,caps=True)
            _number(s,u,y-.082,1.405,'5',.435,'efece1')
        else:
            _number(s,u,y-.047,1.223,('','5','9','49','79','')[j],.576,'d9a359')
            d.panel(u,y-.054,1.859,.769,.099,'ded5c1')
            d.panel(u,y-.058,1.895,.545,.019,'8d7961')
        # Nested lozenges on the security screens. Clip each bar to
        # the frame, with a short return across its centreline.
        for side in (-1,1):
            for up in (-1,1):
                for n in range(1,10):
                    r=n*.116
                    lo=max(0,r-.469/1.228)
                    hi=min(.685,r)
                    if hi-lo<.02:continue
                    points=[(u+side*t,y-.021,.524+up*((r-t)*1.228+dz))
                            for t,dz in ((lo,-.01),(hi,-.01),(hi,.01),(lo,.01))]
                    if side*up<0:points.reverse()
                    d.face(points,'9ca3a1',FRAME)


def _shop(b, shell, d):
    a,x,y=_axis(b,9)
    for j,(face,c,k) in enumerate(zip(shell.faces,shell.colors,shell.tags)):
        # Smooth folded aluminium on the street corner uses the same
        # coated finish as the reconstructed recesses. The original
        # industrial sheet shader left heavy rust streaks on every cell.
        if k==19 and all(abs(int(u)-v)<4 for u,v in zip(c,(213,215,213))):
            shell.tags[j]=shops.CASSETTE
            shell.colors[j]=(int(c[0])-14,int(c[1])-12,int(c[2])-9)
        # Backing gaskets belong directly behind the silver folds. A
        # deep gap at oblique angles produced isolated black crosses.
        if k==0 and tuple(c) in ((115,118,119),(118,122,124),(109,114,116),(112,116,118)):
            p,q=(np.array(shell.verts[i],float) for i in face[:2])
            v=(q-p)[:2]
            if np.linalg.norm(v)>1e-5:
                step=.015*v[::-1]*[1.,-1.]/np.linalg.norm(v)
                for i in face:
                    px,py,pz=shell.verts[i]
                    shell.verts[i]=(px+step[0],py+step[1],pz)
                shell.tags[j]=FRAME
                shell.colors[j]=(113,118,119)
        if k==5 and c==(121,119,117) and all(abs(shell.verts[i][2]-10.884)<.002 for i in face):
            shell.tags[j]=TAR
            for i in face:
                q=np.array(shell.verts[i][:2])-a
                shell.uv[i]=(x@q,y@q)


    span(shell,b,9)
    span(d,b,9)
    _entrance45(shell,d)
    _pharmacy(shell,d)
    _plant45(shell,d)
    _south_end(b,shell,d)
    span(d,b,9)
    # Split ashlar with dark mortar. Only selected individual stones project
    # from the base courses. Break these strips around the basement openings.
    _ashlar(d,-.032,.508,-.166,[],91)
    _ashlar(d,16.48,35.894,-.031,
            [17.427+j*1.514 for j in range(6)]+[29.086+j*2.247 for j in range(3)],61)
    L=span(d,b,8)
    span(shell,b,8)
    _ashlar(d,.06,L-3.142,-.027,[9.831,14.282],31)
    _ashlar(d,L-3.133,L-.062,-.029,[],82)
    # Metal returns where the red stair shaft ends above the rough plinth.
    for j in range(7):
        d.box(L-5.026,-.447,2.35+j*1.224,.331,.024,.018,'7e3435',ENAMEL,17)
    # Return wall of the recessed door, with a lit tenant directory.
    shell.box(L-3.904,.109,1.774,1.342,.392,3.258,'962535',ENAMEL,27)
    d.box(L-3.914,-.122,2.353,1.001,.105,1.989,'55363a',FRAME)
    _cards(d,L-3.914,-.181,2.384,3,5,.32,.378)
    d.box(L-3.914,-.203,4.361,.289,.256,.101,'b6b5b0',FRAME)
    d.box(L-3.914,-.245,4.339,.23,.124,.04,'f8e6bd',16)
    # Water staining and repairs are concentrated near the splash line.
    rng=random.Random(143)
    for i in range(29):
        x=L-rng.uniform(5.395,8.451)
        z=rng.uniform(1.808,2.011)
        d.panel(x,-.069,z,rng.uniform(.027,.13),rng.uniform(.021,.077),
                rng.choice(['8a3839','95454b','b06560','b28a7e']),ENAMEL)
    # Service approaches. Their tread heights are unchanged.
    for edge,index in ((1,0),(2,2),(5,0)):
        L=span(shell,b,edge)
        span(d,b,edge)
        x=L*(index+.5)/max(2,round(L/4.5))
        shell.box(x,-1.619,-.247,2.008,3.002,.328,'6c6760',5,27)
        shell.box(x,-.421,-.211,2.341,.951,.271,'756d60',5,27)
        for j in range(9):
            d.box(x,-1.181-j*.236,1.574-j*.17,2.006,.055,.023,'84776b',FRAME,17)
        for side in (-1,1):
            _line(d,[(x+side*1.131,-.103,3.614),(x+side*1.131,-1.091,4.292)],
                  .031,'646461',19,6)
        square_frame(d,x,-.181,1.815,1.841,2.462,.053,.083,'898b86')
    # The grey over-sail at the end of the shopping-centre sign has an
    # open perforated support, carried on narrow steel uprights.
    span(d,b,9)
    span(shell,b,9)
    for x in (.452,16.31):
        for n in range(3):
            d.box(x,.631+n*.69,11.128,.043,.062,1.644 if x<1 else 1.303,'695c5b',ENAMEL,15)
    # Step in the top and the missing square just before the first letter.
    for l,r,low,high in ((.447,.674,11.232,12.748),(.674,1.461,11.232,11.379),
                         (.674,1.461,12.186,12.748),(1.461,3.664,11.232,12.748),
                         (3.664,16.373,11.232,12.407)):
        shell.box((l+r)*.5,.214,low,r-l,.31,high-low,'a28179',shops.CASSETTE)
    for l,r,z in ((.41,3.689,12.735),(3.664,16.426,12.394)):
        shell.box((l+r)*.5,.159,z,r-l,.388,.089,'766c68',FRAME)
    d.box(1.071,.192,12.168,.832,.303,.026,'715f54',FRAME)


def _cards(f,x,y,z,cols,rows,w,h):
    tones=('bfa453','ca6449','eae6d6','a2b4b8','d9d4bd',
           '8a3653','466181','8b9552','cbbaa9','e7dbcd','ca794a')
    for i in range(cols):
        for j in range(rows):
            centre=x+(i+.5-.5*cols)*w
            ink=tones[(j*3+7*i+2)%len(tones)]
            level=z+h*j
            f.panel(centre,y,level,w-.014,h-.013,ink)
            c='e5e2d4' if ink in ('8a3653','466181','8b9552') else '5d5350'
            f.panel(centre,y-.006,level+h*.681,w*.7,h*.094,c)
            f.panel(centre,y-.006,level+h*.575,w*.577,h*.045,c)
            for q in range(3):
                f.panel(centre,y-.007,level+h*(.18+q*.111),w*(.4+q*.09),h*.033,c)


def _ashlar(d,start,end,y,windows,seed):
    rng=random.Random(seed)
    for j in range(15):
        z=.031+j*.112
        runs=[(start,end)]
        if .299<z<1.294:
            for window in windows:
                runs=[piece for left,right in runs
                      for piece in [(left,min(right,window-.509)),
                                    (max(left,window+.509),right)]
                      if piece[1]-piece[0]>.044]
        for x,finish in runs:
            while x<finish-.033:
                w=min(finish-x,rng.uniform(.232,.708))
                if finish-x-w<.136:
                    w=finish-x
                tone=rng.choice(('747269','817d75','76746f','817d79','6f6d69','858179'))
                face=y-rng.uniform(.004,.017)
                d.panel(x+w*.5,face,z,w-.009,.103,tone,details.SKIN)
                d.face([(x,face,z+.103),(x+w-.009,face,z+.103),
                        (x+w-.009,y+.02,z+.115),(x,y+.02,z+.115)],'8d8a81',5)
                x+=w


def _ramp_recess(s,d):
    """Sheltered ramp and the glazed return immediately beside the door."""
    left,right=6.742,16.053
    depth=1.084
    w=right-left
    x=(left+right)*.5
    # A continuous ceiling, a rough base and a thin folded sill. The
    # structural plinth, ramp plane, guardrails and approach stay in place.
    s.box(x-.248,(depth-.169)*.5,5.558,w+.547,depth+.231,.119,'a0a5a4',FRAME,43)
    s.box(x-.237,(depth+.026)*.5,1.704,w+.512,depth+.189,.081,'676964',FRAME,27)
    d.box(x-.239,-.057,1.747,w+.527,.112,.036,'8d9089',shops.ALLOY,51)
    _ashlar(d,6.279,16.047,-.037,[],728)
    s.box(x,depth+.058,1.773,w+.065,.063,3.798,'545757',FRAME,11)
    # The grey cassettes continue across both jambs. The red band
    # follows those returns, below the overhang, as in both 2026 views.
    s.box(6.34,1.139,1.786,.868,.134,3.793,'595e5c',FRAME,11)
    s.box(right+.049,(depth+.003)*.5,1.775,.097,depth+.074,3.793,'5f615e',FRAME,11)
    courses=((1.793,.988),(2.795,1.059),(3.868,1.05),(4.934,.628))
    for j,(z,h) in enumerate(courses):
        red=j==3
        for i in range(6):
            c='ad3036' if red else ('a6a7a5','a8aaaa','a5a8a7')[(i+2*j)%3]
            s.box(left+(i+.5)*w/6,depth,z,w/6-.016,.066,h,c,shops.CASSETTE,59)
        c='86262a' if red else '909595'
        s.box(6.343,1.014,z,.779,.126,h,c,shops.CASSETTE,59)
        s.box(right-.017,(depth+.273)*.5,z,.055,depth-.273,h,c,shops.CASSETTE,61)
    for i in range(7):
        d.box(left+i*w/6,.437,5.538,.02,1.209,.022,'747976',FRAME,35)
    d.box(x,.431,5.533,w,.018,.026,'727571',FRAME,35)
    # Face the narrow side light towards the entrance mat. Inside this
    # return a shallow, lit white panel backs the panes beside the post.
    charts=[(f.x,f.y,atan2(f.s,f.c),f.z) for f in (s,d)]
    for f in (s,d):f.frame(*f.pos(5.864,.871,0)[:2],atan2(f.s,f.c)-pi*.5)
    shops.glazed(s,d,_follow(s),.465,0,1.822,.928,3.471,1,(1.159,2.438),
                 '9ea39f',shops.CLEAR,.064)
    shops.indoor(s,.46,.016,1.788,1.018,3.53,.147,'a2aca8','91938b','837d71','a3a8a1')
    s.box(.463,.094,5.306,1.022,.272,.262,'a1a4a1',FRAME)
    d.box(.507,.128,1.815,.039,.044,3.47,'838984',shops.ROOM,11)
    for f,c in zip((s,d),charts):f.frame(*c)
    # The end of the wall projects at the head of the ramp. Keep the
    # original 323 mm wide bearing at the surveyed collision location.
    s.box(5.952,-.083,1.789,.21,.077,3.771,'7e8281',FRAME)
    s.box(6.207,.338,1.778,.311,1.262,3.8,'595b58',FRAME)
    for j,(z,h) in enumerate(courses):
        c='83252b' if j==3 else '909494'
        s.box(6.207,-.301,z,.323,.033,h,c,shops.CASSETTE,59)
        s.box(6.36,.323,z,.017,1.217,h,c,shops.CASSETTE,59)
        s.box(6.054,.323,z,.017,1.217,h,c,shops.CASSETTE,61)
        d.panel(5.949,-.126,z,.193,h,'79272c' if j==3 else '717678',FRAME)
    d.box(6.507,-.053,5.556,.581,.159,.063,'979e9d',FRAME)


def _pull45(d,x,y,z):
    """One continuous tube. Keep the elbows closed at hand distance."""
    for level in (z+.874,z+1.311):
        d.tube((x,y-.057,level),(x,y-.113,level),.031,'9fa6a2',shops.ALLOY,10,caps=True)
    rings=[]
    path=[(y-.108,z+.874,0)]
    for i in range(6):
        a=pi*i/10
        path.append((y-.169-.045*sin(a),z+.919-.045*cos(a),a))
    for i in range(6):
        a=pi*.5+pi*i/10
        path.append((y-.169-.045*sin(a),z+1.266-.045*cos(a),a))
    path.append((y-.108,z+1.311,pi))
    for v,h,a in path:
        rings.append([(x+.017*cos(t*pi/4),v+.017*sin(t*pi/4)*sin(a),
                       h+.017*sin(t*pi/4)*cos(a)) for t in range(8)])
    for A,B in zip(rings,rings[1:]):
        for j in range(8):
            d.face([A[j-1],A[j],B[j],B[j-1]],'c2c7bf',shops.ALLOY)


def _entrance45(s,d):
    # Lightboxes and open metal letters in the March and November views.
    _letters(s,'ЛОМБАРД',4.866,-.332,8.314,2.625,.465,'dba72d','8c6528',.172)
    s.box(4.871,-.232,9.091,2.619,.162,.519,'e6e4d7',FRAME)
    d.panel(4.881,-.323,9.106,1.421,.132,'673944',FRAME)
    _letters(s,'Пятёрочка',10.586,-.352,5.808,2.589,.376,'a72c31','5a3837',.191)
    _letters(s,'24',12.187,-.349,5.809,.394,.316,'b4242c','602d2f',.181)
    d.box(12.187,-.246,5.769,.451,.169,.027,'77303a',ENAMEL)
    # Bright yellow newcomer on inset black rails above the shop windows.
    s.box(21.597,-.078,5.565,6.992,.108,.391,'363538',ENAMEL,27)
    _letters(s,'МАСТЕР ПАМЯТНИКИ',21.593,-.245,5.604,6.913,.317,
             'eac437','746336',.126,lit=True)
    s.tube((17.615,-.116,5.855),(17.615,-.244,5.855),.197,'dfb537',FRAME,13,caps=True)
    s.box(17.632,-.176,5.594,.417,.146,.115,'e3bd32',FRAME)
    d.tube((17.698,-.268,5.672),(17.503,-.263,5.977),.029,'80632d',ENAMEL,6)
    # A bare frame remains around the corner, with exposed cable ends.
    d.box(4.873,-.242,6.544,2.861,.076,.066,'45644e',ENAMEL)
    _line(d,[(3.637,-.198,6.674),(3.673,-.238,6.398),(3.661,-.231,6.203),
             (3.704,-.224,6.081)],.009,'625c58',19,5)
    # The pink oval is a small blade fixed on the left pilaster.
    for z in (5.336,5.703):
        d.box(.292,-.213,z,.049,.28,.041,'55514f',FRAME)
    s.tube((.237,-.437,5.551),(.349,-.437,5.551),.341,'9c2e5d',FRAME,18,caps=True)
    for dx in (-.063,.064):
        for j in range(4):
            d.tube((.293+dx,-.598+j*.105,5.486),(.293+dx,-.526+j*.105,5.609),
                   .017,'e8d4d1',FRAME,6)
    d.box(14.935,-.234,5.642,1.722,.398,.308,'aca176',FRAME)
    d.panel(14.935,-.439,5.666,1.614,.263,'e3dcb1',16)
    # Support skirts under all exterior treads. The original meshes started
    # 7–9 cm above the pavement. Stay inside the original side faces.
    s.box(1.658,.739,-.336,2.473,3.069,.42,'77736a',5,27)
    s.box(4.55,1.632,-.319,3.261,5.771,.429,'767268',5,27)
    s.box(1.501,2.882,-.319,2.922,1.222,.394,'797367',5,27)
    s.box(10.725,-.463,-.186,9.388,1.521,.225,'746d62',5,27)
    s.box(15.387,-.481,-.116,.068,1.497,.245,'8b8273',5,27)
    # The lift-free access slopes down on the right. Keep the surveyed angle.
    for k in range(12):
        x=6.027+k*.783
        z=1.795-k*.138
        for j in range(max(0,int((z-.051)/.577))):
            a=.088+.539*j
            if a<z-.167:
                d.panel(x+.39,-1.235,a,.773,.012,'706c66',5)
        d.panel(x,-1.235,.014,.011,z-.105,'6d6c66',5)
        for v in (0,.5):
            u=x+.783*v
            level=z-.138*v
            d.face([(u,-1.123,level+.005),(u+.018,-1.123,level+.002),
                    (u+.018,-.118,level+.002),(u,-.118,level+.005)],'8c8174',5)
    for x in (3.399,4.015,4.631,5.247,5.863):
        d.panel(x,-1.266,.08,.013,1.626,'716c61',5)
        for z in (.617,1.155):
            d.panel(x-.136,-1.267,z,.62,.012,'706d66',5)
    # Turned stanchion shoes where the polished cap rail meets the granite.
    for y in (-1.194,.029):
        for j in range(8):
            x=6.053+9.358*j/7
            z=1.791-1.653*j/7
            d.tube((x,y,z-.018),(x,y,z+.067),.056,'858989',FRAME,8,caps=True)
    for x in (.541,2.734):
        for n in range(3):
            y=-.774+n*1.5225
            z=.272+n*.7685
            d.tube((x,y,z-.163),(x,y,z+.021),.047,'797e7c',FRAME,7,caps=True)
        _line(d,[(x,-.771,1.252),(x,-.878,1.233),(x,-.898,1.17),(x,-.793,.949)],
              .023,'8f9393',FRAME,6)
    for j in range(10):
        z=.247+j*.1714
        d.box(1.658,-.711+j*.307,z+.003,2.39,.033,.009,'887e61',19,17)
    # The red wall faces the street. The shopping centre door is at
    # right angles to it, wholly on the landing above the final step.
    _ramp_recess(s,d)
    s.box(2.957,1.389,1.795,.221,1.66,3.773,'868886',19,27)
    s.box(2.957,2.641,4.219,.221,.86,1.349,'868886',19,43)
    s.box(1.531,3.109,1.794,2.851,.214,3.742,'8c2630',ENAMEL,27)
    d.box(1.546,2.993,2.443,2.244,.059,2.571,'3c3431',FRAME,27)
    _cards(d,1.545,2.956,3.193,5,3,.433,.43)
    d.panel(1.55,2.947,4.518,2.193,.442,'312e29',FRAME)
    d.panel(1.545,2.95,2.541,2.161,.579,'41493c',FRAME)
    for u in (1.079,2.137):
        d.panel(u,2.943,2.66,.954,.226,'556542',FRAME)
        for j in range(3):
            d.panel(u,2.935,2.618+j*.151,.632+.058*j,.036,'d0ca8a',FRAME)
        for j in range(4):
            d.panel(u,2.932,4.59+j*.089,.723-.055*j,.019,'a49b88',FRAME)
    for z in (2.229,3.227,4.811):
        d.box(1.492,2.99,z,2.876,.056,.013,'58292a',ENAMEL,19)
    left=.39
    s.box(3.434,.985,1.791,.715,.221,3.752,'bfc1bd',FRAME)
    s.box(5.706,.985,1.791,.537,.221,3.752,'bcc0bd',FRAME)
    s.box(4.622,.986,4.245,1.716,.214,.156,'797d7b',FRAME,27)
    for z in (2.931,4.102,5.18):
        for u,w in ((3.436,.702),(5.716,.524)):
            d.panel(u,.863,z,w,.018,'6e7070',FRAME)
    # The dark hours panel and circular badge sit to the left of the door.
    d.box(3.537,.837,3.27,.381,.063,.615,'252827',FRAME)
    d.panel(3.537,.801,3.448,.378,.222,'444a4b',FRAME)
    _letters(d,'24',3.537,.79,3.511,.204,.127,'e7e9e3',depth=.005)
    d.panel(3.537,.793,3.485,.236,.01,'dadfd7',FRAME)
    d.panel(3.537,.793,3.463,.139,.009,'c7c9c1',FRAME)
    for x in (3.367,3.707):
        for z in (3.289,3.867):
            d.tube((x,.8,z),(x,.81,z),.009,'939994',FRAME,7,caps=True)
    d.tube((3.537,.799,3.782),(3.537,.779,3.782),.062,'b1282d',ENAMEL,12,caps=True)
    _number(d,3.537,.767,3.744,'5',.073,'f6f4e9')
    for i,r in enumerate(('7fa054','b98942','b53a31')):
        d.tube((3.423+i*.114,.809,3.362),(3.423+i*.114,.786,3.362),
               .051,r,ENAMEL,10,caps=True)
    d.box(3.752,.828,3.117,.068,.082,.071,'33342e',19)
    for side in (False,True):
        # Set both leaves inside the reveal. Their curved pulls meet
        # the existing movement limits at 2.681 and .762 metres.
        charts=[(f.x,f.y,atan2(f.s,f.c),f.z) for f in (s,d)]
        if side:
            for f in (s,d):
                f.frame(*f.pos(2.917,2.614,0)[:2],atan2(f.s,f.c)-pi*.5)
            u,y,z,w,h=0.,0.,1.802,.781,2.417
        else:
            u,y,z,w,h=4.61,.997,1.795,1.654,2.451
        _open_door(s,d,u,y,z,w,h,side)
        square_frame(s,u,y-.056,z,w,h,.086,.083,'b6bbb7')
        seam=u+(.5 if side else left-.5)*w
        if not side:
            s.box(seam,y-.059,z+.064,.079,.097,h-.128,'bcbfb9',FRAME,27)
            d.box(seam-.019,y-.118,z+.046,.011,.027,h-.082,'676b68',FRAME,11)
        s.box(u,y-.057,z+.676,w-.091,.091,.076,'b1b8b2',FRAME)
        if side:
            s.panel(u,y-.054,z+.044,w-.121,.648,'9a9f9d',FRAME)
        else:
            # Paper offers sit behind the narrow leaf, with a much
            # smaller red stripe across the broad door at eye level.
            for i in range(3):
                h0=z+.969+.249*i
                d.panel(u-.501,y-.049,h0,.412,.233,'e5dfcf',shops.ROOM)
                for j in (0,1):
                    X=u-.602+j*.203
                    d.panel(X,y-.054,h0+.177,.181,.037,'af4636' if (i+j)%2 else 'd1a85f',shops.ROOM)
                    d.panel(X,y-.059,h0+.101,.127,.033,'615b53',shops.ROOM)
                    d.panel(X,y-.059,h0+.071,.102,.014,'80796d',shops.ROOM)
                    for n in (0,1):
                        d.panel(X,y-.058,h0+.023+n*.019,.137-.022*n,.009,'989082',shops.ROOM)
            d.panel(u-.501,y-.049,z+1.753,.411,.214,'917e58',shops.ROOM)
            d.panel(u-.501,y-.053,z+1.877,.301,.032,'e6dcc7',shops.ROOM)
            d.panel(u+.236,y-.062,z+1.367,.533,.126,'a7473e',FRAME)
            d.panel(u+.236,y-.067,z+1.426,.352,.021,'e1d9bf',FRAME)
        for X in (u-w*.5+.079,u+w*.5-.079):
            for v in (.26,h*.684,h-.227):
                d.tube((X,y-.109,z+v),(X,y-.109,z+v+.106),.019,'bdbcbc',FRAME,7,caps=True)
        pull=seam+(-.083 if side else .059)
        for level in (z+.874,z+1.311):
            d.box((pull+seam)*.5,y-.083,level,.103,.032,.051,'969f9d',shops.ALLOY,27)
        _pull45(d,pull,y,z)
        _line(d,[(u,y-.163,z+h-.067),(u+w*.145,y-.193,z+h-.111),
                 (u+w*.266,y-.086,z+h-.003)],.012,'474945',19,5)
        s.box(u,y-.091,z-.033,w+.051,.18,.058,'8a887e',5)
        for f,c in zip((s,d),charts):f.frame(*c)
    # Stained dark granite panels on the ramp cheek. The November photo
    # shows the once-missing tile already replaced.
    for i in range(5):
        for j in range(3):
            u=3.241+i*.65
            d.panel(u,-1.273,.027+j*.569,.637,.558,
                    ('777676','716e6e','727170','7a7875')[(2*i+j)%4],5)
    for i in range(12):
        x=6.027+i*.783
        h=1.795-i*.138
        for j in range(3):
            z=.024+j*.538
            if h-.186<=z:continue
            d.face([(x+.006,-1.244,z),(x+.775,-1.244,z),
                    (x+.775,-1.244,min(z+.525,h-.183)),(x+.006,-1.244,min(z+.525,h-.049))],
                   ('686968','727171','716e6d','74726f')[(j+i)%4],5)
    d.box(4.731,.121,1.792,1.892,.767,.014,'474640',5,17)
    for j in range(14):
        d.box(4.731,-.196+j*.047,1.807,1.867,.019,.004,'575852',19,17)
    for x in (.237,3.028,6.206,16.214):
        for j in range(7):
            v=2.57+j*1.197
            if x==6.206 and v<5.596:continue
            d.box(x,-.103 if x<4 else -.319,v,.516 if x<4 else .314,.021,.016,'777878',FRAME,11)
        if x<4:
            for sign in (-1,1):
                d.box(x+sign*.264,-.093,1.828,.022,.041,9.306,'9a9f9c',FRAME,11)
    # Ceiling cassettes and fluorescent fittings over both approaches.
    for x in (.327,1.491,2.658,3.821,4.985,6.146):
        d.box(x,1.636,5.544,.023,3.224,.021,'898d89',FRAME,35)
    for y in (.465,1.971):
        d.box(3.133,y,5.543,6.209,.017,.024,'898985',FRAME,35)
        for x in (1.51,4.719):
            d.box(x,y,5.469,.843,.346,.031,'838480',FRAME)
            d.box(x,y,5.461,.775,.276,.017,'fcf7e6',16)


def _pharmacy(s,d):
    # The projecting green cross and pale backing are visible at the very
    # end of the Frunze elevation. Its supports are separate steel angles.
    x=37.531
    for z in (5.181,5.791):
        d.box(x,-.299,z,.078,.58,.067,'595d58',ENAMEL)
        d.box(x,-.051,z-.052,.144,.126,.155,'737978',FRAME)
    for w,depth,h,z,c in ((.206,1.001,.361,5.318,'2a594b'),(.206,.369,.993,5.002,'2a594b'),
                          (.228,.961,.324,5.336,'27aa70'),(.228,.329,.951,5.023,'27aa70')):
        s.box(x,-.867,z,w,depth,h,c,FRAME)
    # Pair of anchors behind the steel rails and the projecting cross.
    d.box(37.536,-.416,5.481,.105,.289,.076,'454843',ENAMEL)
    # Vertical ШТОРЫ column. White stroke paths drawn in the project frame.
    s.box(26.619,-.213,1.777,1.337,.071,3.844,'b2393c',ENAMEL)
    paths={'Ш':[((0,1),(0,0),(1,0),(1,1)),((.5,1),(.5,0))],
           'Т':[((0,1),(1,1)),((.5,1),(.5,0))],
           'О':[((.22,0),(.78,0),(1,.25),(1,.78),(.8,1),(.2,1),(0,.78),(0,.25),(.22,0))],
           'Р':[((.04,0),(.04,1),(.73,1),(.97,.83),(.97,.57),(.73,.41),(.04,.41))],
           'Ы':[((0,1),(0,0),(.493,0),(.683,.136),(.683,.373),(.493,.507),(0,.507)),
                ((1,1),(1,0))]}
    for j,letter in enumerate('ШТОРЫ'):
        for stroke in paths[letter]:
            for a,e in zip(stroke,stroke[1:]):
                dx,dy=e[0]-a[0],e[1]-a[1]
                scale=.078/math.hypot(dx,dy)
                def point(p,sign,t):
                    return (26.619+.435*(p[0]-.5+(sign*dy+t*dx)*scale),-.269-j*.0006,
                            4.826-j*.619+.433*(p[1]+(-sign*dx+t*dy)*scale))
                s.face([point(a,-1,-.56),point(a,1,-.56),point(e,1,.56),point(e,-1,.56)],'f0e5d8',FRAME)
    d.box(26.619,-.237,1.774,1.395,.159,.076,'7e6968',19)
    d.box(26.619,-.254,5.589,1.393,.14,.079,'8a7976',FRAME)
    for j in range(3):
        u=29.086+j*2.247
        d.box(u,-.046,4.622,.194,.141,.108,'484944',19)
        d.tube((u,-.097,4.676),(u,-.176,4.668),.047,'767670',FRAME,7,caps=True)
    # Junction box beneath the curtain sign with a cable run on the plinth.
    d.box(27.174,-.179,.335,.484,.344,1.023,'8a918b',CAST)
    d.panel(27.174,-.357,.381,.403,.879,'a1a7a1',CAST)
    for j in range(4):
        d.panel(27.174,-.37,1.009+j*.049,.296,.017,'66716f',FRAME)
    details.warning(d,27.174,-.368,.794)
    d.tube((27.177,-.158,.068),(27.177,-.158,.335),.04,'6d7471',FRAME,6)


def _south_end(b,s,d):
    """Frunze 45. Two entrances at different levels on the short return."""
    from shops import modules,recess
    span(s,b,9)
    span(d,b,9)
    # Commercial graphics visible above the avenue windows. The dark logo
    # on the upper ribbon is italic with slim returns.
    for z in (10.205,10.642):
        s.box(32.17,-.088,z,4.058,.143,.033,'423c42',19)
    _letters(s,'Fit Стиль',32.22,-.302,10.247,4.01,.563,'432038','301c30',.176,.147)
    # Narrow runoff marks under the mounting rails, interrupted by the seams.
    for x in (30.481,30.604,31.473,32.939,33.312,33.429,33.966):
        d.panel(x,-.024,9.986,.032,.206,'bcbbb4',FRAME)
        d.panel(x+.009,-.025,9.926,.011,.074,'bdbebb',FRAME)
    for x,ink in ((29.756,'66813e'),(32.928,'5e3e65')):
        d.panel(x,.093,8.013,1.19,.752,ink,FRAME)
        for j in range(3):
            d.panel(x,.084,8.115+.171*j,.697+.057*j,.046,'d1c8b8',FRAME)
    # Brackets visible between the original avenue pharmacy letters.
    for z in (4.878,5.468):
        d.box(31.681,-.332,z,5.281,.058,.034,'68675f',ENAMEL)
        for j in range(6):
            d.box(29.394+j*.951,-.199,z-.013,.036,.342,.062,'717069',FRAME)
    d.box(32.094,-.214,4.572,.491,.466,.214,'4e453e',CAST)
    for u in (31.971,32.234):
        d.tube((u,-.365,4.664),(u,-.461,4.664),.064,'292c2d',CAST,9,caps=True)
    d.box(35.106,-.083,3.547,1.017,.089,.349,'32475a',FRAME)
    _letters(d,'пр-т ФРУНЗЕ 45',35.106,-.146,3.669,.958,.106,'e7e9e2',depth=.023)
    d.box(35.532,-.084,1.894,.513,.082,.699,'35665e',FRAME)
    for j in range(4):
        d.panel(35.532,-.134,2.021+j*.123,.271+.033*j,.026,'b5c8c0',FRAME)
    # Stairs lead from the avenue up to a landing which looks onto the side
    # street. Remain inside the mapped outline including the top tread.
    # Return the stair cheek around the upper door. The two local
    # axes meet within a few millimetres here. Leave a small reveal.
    for l,r,low,high in ((-.016,5.074,-.264,6.144),(6.224,6.736,-.264,6.144),
                         (5.074,6.224,-.264,2.351),(5.074,6.224,4.797,6.144)):
        s.box(35.89,(l+r)*.5,low,.091,r-l,high-low,'918f89',FRAME)
    s.box(37.825,.659,-.145,.382,1.359,2.532,'696457',details.SKIN)
    s.box(36.967,1.721,6.085,2.157,3.478,.113,'979996',19)
    for n in range(12):
        y=.008+.284*n
        z=.198+.194*n
        s.box(36.828,y+.143,-.219,1.788,.291,z+.219,'837970',5,31)
        d.box(36.828,y+.022,z-.037,1.789,.061,.045,'665b4e',19,19)
        if n%2==0:
            d.box(37.624,y+.066,z-.015,.041,.037,.947,'827961',ENAMEL,15)
    for dz in (0.,-.312):
        _line(s,[(37.624,.031,1.101+dz),(37.624,3.246,3.295+dz),(37.624,4.263,3.295+dz)],
              .028 if dz==0 else .017,'9d926e',19,6)
    for j in range(4):
        z=4.791 if j==3 else 2.151
        s.box(35.938,.917+j*1.632,z,.043,.021,6.115-z,'636362',19,9)
    d.box(35.985,.411,2.614,.046,.786,.349,'d9d5c7',FRAME)
    d.box(36.013,.524,2.624,.018,.593,.129,'475870',FRAME)
    L=span(s,b,0)
    span(d,b,0)
    # Plinth, pier and handrails around the head of the stair.
    def cassette(u,w,z,h,n,m,y=-.021,c='c9cdcb'):
        modules(s,u,y,z,w,h,c,n,m,.017,FRAME,'585957')
    s.box(3.594,.067,-.259,7.184,.202,2.617,'6d695f',details.SKIN,31)
    s.box(5.315,1.046,2.273,3.822,2.091,.085,'888579',5,31)
    _ashlar(d,.003,7.18,-.049,[],128)
    for j in range(6):
        for i in range(15):
            w=.47
            d.panel(.238+i*.478,-.067,1.707+j*.106,w,.095,
                    ('74716b','736d61','757067','86827a')[(j*3+i)%4],details.SKIN)
    s.box(3.572,-.064,2.328,7.163,.217,.079,'7c7c73',FRAME)
    for u,w in ((.63,1.258),(6.749,1.048)):
        s.box(u,.253,2.368,w,.559,3.745,'b6b7b2',FRAME,31)
        cassette(u,w,2.375,3.737,1,3,-.046)
    for z in (2.514,3.339):
        d.box(3.72,-.059,z,5.112,.042,.049,'55554c',19)
    for j in range(8):
        d.box(1.33+j*.688,-.067,2.381,.035,.038,.978,'535850',19,15)
    # The recessed end wall closes the passage behind the stair. A small
    # plaque hangs immediately beside the right-hand door.
    s.box(3.673,1.095,6.08,7.363,2.236,.101,'929590',19,47)
    s.box(6.654,1.132,2.325,.867,1.917,3.804,'9e9d92',FRAME,27)
    s.box(7.208,1.132,-.236,.857,2.273,2.619,'706d62',details.SKIN,31)
    cassette(3.154,3.905,2.376,3.732,3,3,2.014,'aaaead')
    cassette(5.651,1.089,4.771,1.337,1,1,2.014,'aaaead')
    # A warm vestibule is visible through the upper doorway in November.
    # Keep the game door shut. Only the view behind its glass is open.
    shops.recess(s,5.646,2.354,1.098,2.438,1.814,2.241,'726f67')
    shops.indoor(s,5.646,2.204,2.338,1.384,2.582,1.594,
                 'ba9f77','987f60','65594c','d8c69f')
    s.box(5.646,3.706,2.334,1.025,.18,2.237,'6e6558',shops.ROOM,27)
    s.panel(5.646,3.602,2.39,.907,2.122,'947d61',shops.ROOM)
    s.panel(5.646,3.59,3.064,.771,1.369,'5e5647',shops.ROOM)
    d.box(5.25,3.544,3.243,.033,.052,.298,'b6aa8c',shops.ROOM)
    d.box(5.646,3.576,4.297,.792,.042,.035,'81755b',shops.ROOM,27)
    for side in (-1,1):
        d.box(5.646+side*.663,2.969,2.339,.042,1.527,.084,'78624d',shops.ROOM,27)
    s.box(5.632,2.921,4.796,.701,.367,.089,'fff0c6',shops.LIGHT)
    shops.pane(_follow(s),5.646,1.846,2.974,1.016,1.738,shops.CLEAR)
    s.box(5.646,1.881,2.368,1.018,.089,.654,'484843',FRAME,27)
    square_frame(s,5.646,1.813,2.365,1.079,2.41,.059,.096,'50504e')
    d.box(5.646,1.816,2.951,.991,.098,.061,'454542',FRAME,27)
    shops.handle(d,6.046,1.851,3.255,.377)
    d.box(4.738,1.966,3.791,.376,.139,.343,'8f2a61',FRAME)
    _ozon(d,4.738,1.877,3.921,.058)
    _cooler(s,d,3.752,1.991,5.136)
    d.tube((5.71,2.009,4.942),(5.71,1.88,4.942),.119,'463e30',CAST,11,caps=True)
    d.tube((5.71,1.873,4.942),(5.71,1.85,4.942),.084,'c7b890',16,11,caps=True)
    _line(d,[(1.21,1.945,4.371),(2.275,1.923,4.195),(3.71,1.94,4.381)],.012,'493e32',19,5)
    # Side street canopy and vertical return, with an aluminium-framed
    # two-light window behind striped blinds above the lower entrance.
    cassette(3.596,7.196,6.093,1.772,4,2)
    cassette((7.196+L)*.5,L-7.196,5.387,2.478,2,2)
    cassette(L*.5,L,7.865,3.333,7,3)
    cassette((9.489+L)*.5,L-9.489,2.381,3.006,1,3)
    s.box(7.266,.526,3.435,.236,1.039,2.028,'adb0ac',19)
    s.box(9.423,.146,3.438,.146,.341,1.991,'9da09b',FRAME)
    s.box(9.657,.106,2.322,.658,.234,.146,'968f84',5)
    s.box(9.739,.56,-.211,.602,1.194,2.618,'8c887d',6)
    # Pale, staggered brick at the exposed end of the lower entrance.
    for j in range(26):
        z=.318+j*.079
        for k in range(4):
            a=9.439+(.213*k-.106*(j%2))
            left,right=max(9.44,a),min(a+.203,10.038)
            if right-left<.03:continue
            d.panel((left+right)*.5,-.05,z,right-left,.07,
                    ('c1bfb6','c7c4b6','bab8b0')[(k+5*j)%3],details.SKIN)
        d.face([(9.432,-.049,z),(9.432,-.049,z+.07),
                (9.432,1.145,z+.07),(9.432,1.145,z)],'b3b0a6',details.SKIN)
    shops.indoor(s,8.304,.212,2.959,2.186,2.579,2.585,'a1a29e','858982','85847c','babbb6')
    _stock(s,d,8.301,2.321,3.113,1.986,1987)
    _ceiling(s,d,8.307,.307,5.538,1.491,1,2.146)
    recess(s,8.304,3.453,2.148,1.949,-.027,.249,'8d8b82')
    for u in (7.771,8.837):
        shops.pane(_follow(s),u,.214,3.473,1.066,.744)
        shops.pane(s.storefront,u,.214,4.217,1.066,1.161,shops.DARK)
    square_frame(s,8.304,.164,3.452,2.144,1.946,.047,.083,'878783')
    s.box(8.303,.164,3.506,.043,.082,1.844,'98968e',19)
    s.box(8.303,.164,4.194,2.083,.081,.049,'898c8a',19)
    for i,u in enumerate((7.771,8.837)):
        z=3.594+.063*i
        _blind45(s,d,u,.388,z,1.01,5.359-z)
    # Basement entrance, physical jambs, overhead light and a short
    # paved sill. The ground mesh remains uncut beyond the outer doors.
    recess(s,8.457,.202,1.864,2.345,-.032,1.659,'847e71',6)
    s.box(8.441,.739,-.25,1.963,1.963,.446,'c1b9a8',5,31)
    s.box(8.44,.811,.19,1.856,1.93,.033,'777268',5,31)
    # Alternating rectangular pavers over the rough outer sill. Keep
    # the original .227 m finished height and its collision footprint.
    for i in range(8):
        for j in range(8):
            for side in (-1,1):
                swap=(i+j)%2
                x=7.635+i*.23+swap*side*.0575
                y=-.031+j*.23+(1-swap)*side*.0575
                d.box(x,y,.223,.224-.115*swap,.109+.115*swap,.004,
                      ('898272','958d7c','8f887c')[(i+j*2+side)%3],5,16)
    _basement_room(s,d)
    square_frame(s,8.449,1.52,.222,1.461,2.197,.056,.086,'7a7e75',FRAME)
    s.box(8.185,1.524,.234,.047,.082,2.116,'888884',19)
    d.box(8.413,1.462,.941,.034,.112,.421,'787a6f',FRAME)
    d.panel(8.384,1.521,1.588,.28,.285,'b9b4a9',FRAME)
    for j in range(6):
        d.box(9.332,.04+j*.252,.223,.051,.028,2.14,'827666',19,15)
    for z in (.296,2.289):
        d.box(9.306,.678,z,.052,1.339,.042,'696458',FRAME,59)
    d.box(7.47,-.129,.226,.097,.102,.033,'77543d',FRAME,27)
    for j in range(2):
        d.box(8.449,.345+j*.775,2.362,.317,.163,.056,'c3bba7',16)
    _line(d,[(7.47,-.154,.177),(7.47,-.154,1.16),(7.47,.111,1.051)],
          .023,'835132',ENAMEL,6)
    # Side lettering in the November gallery. Two levels of unrelated
    # entrances share this elevation and the terrace rail carries a banner.
    for z in (6.666,7.267):
        d.box(3.434,-.167,z,6.024,.063,.046,'56504c',19)
        for i in range(6):
            d.box(.763+i*1.069,-.084,z,.041,.206,.044,'574c49',19)
    _letters(s,'АПТЕКА',3.477,-.384,6.632,5.914,.757,'a6383d','613132',.211)
    _letters(s,'ПАМЯТНИКИ',3.867,-.237,9.992,3.726,.38,'c4c3ba','404043',.222)
    s.box(.196,-.517,6.617,.911,.132,.747,'2b2925',ENAMEL)
    s.panel(.196,-.437,6.617,.911,.747,'35302a',ENAMEL,reverse=True)
    _letters(s,'ПАМЯТНИКИ',.196,-.621,6.704,.852,.098,'e2c457','6d5c3c',.054)
    d.tube((.197,-.589,7.059),(.197,-.604,7.059),.126,'d2b447',FRAME,12,caps=True)
    for z in (6.774,7.179):
        d.box(.581,-.27,z,.049,.523,.05,'45413c',19)
    s.box(8.216,-.233,2.417,3.178,.487,1.042,'8d8d87',FRAME)
    _letters(s,'Уют',8.222,-.66,2.656,2.432,.644,'c22d34','89462e',.205,.061)
    s.box(3.822,-.121,2.646,3.826,.058,.669,'d7bc50',FRAME)
    _letters(s,'ХОЗТОВАРЫ',3.491,-.173,2.938,2.942,.313,'a82d2b','6e482d',.027)
    _letters(d,'ДЛЯ ДОМА И ДАЧИ',3.481,-.175,2.693,2.953,.169,'244d3a','62553c',.031)
    for a,c in [(0,'7a402a'),(.022,'c95e38')]:
        d.face([(u,-.172-a,v) for u,v in ((5.019,3.102),(5.158,3.237),(5.539,2.963),(5.427,2.816))],c,FRAME)
        d.face([(u,-.174-a,v) for u,v in ((5.212,2.758),(5.618,2.696),(5.599,3.059))],c,FRAME)
    for u,z,bg,ink,label in ((.62,2.473,'dfd6c8','48382e','ВСЕ ДЛЯ ДОМА'),
                              (.631,1.486,'333030','c09853','ПАМЯТНИКИ'),
                              (1.713,1.496,'dddac9','377198','Яроблтур'),
                              (5.76,1.55,'396580','c9c3a8','ОФИС'),
                              (6.749,1.558,'2e2b29','bfbaa9','ПАМЯТНИКИ')):
        d.box(u,-.122,z,.942,.104,.814,bg,FRAME)
        _letters(d,label,u,-.192,z+.591,.806,.105,ink,depth=.021)
        for i in range(4):
            d.panel(u,-.185,z+.128+i*.089,.407+.089*(i%3),.027,ink,FRAME)


def _plant45(s,d):
    z=10.884
    for x in (4.67,14.21):
        # The commercial units at the back have shallow overhanging hoods.
        # Model the service door, insect screen, metal base and seams.
        y=19.464
        details.roof_detail(d,x,y,z,2.864,3.983)
        details.louvre(s,d,x+.497,17.393,z+.558,1.238,.701)
        s.box(x-.762,17.42,z+.067,.783,.143,1.536,'656867',CAST,27)
        d.box(x-.754,17.344,z+.117,.699,.025,1.441,'828581',CAST)
        d.box(x-.53,17.286,z+.761,.041,.111,.186,'c3c3b7',FRAME)
        details.warning(d,x-.749,17.316,z+1.113)
        d.box(x-.756,17.305,z+.035,.837,.519,.088,'948f84',5)
        for j in range(3):
            d.box(x-.921+j*.921,19.461,z+1.881,.026,4.073,.037,'747571',FRAME,19)
        for j in range(5):
            d.box(x+1.431,18.014+j*.74,z+.018,.032,.026,1.722,'737774',FRAME,15)
    for x in (4.806,15.535,27.224):
        for side in (-1,1):
            u=x+.525*side
            for i in range(18):
                def ring(j,r):
                    return (u+cos(j*pi/9)*r,4.871+sin(j*pi/9)*r,z+1.062)
                d.face([ring(i,.409),ring(i+1,.409),ring(i+1,.378),ring(i,.378)],
                       '9e9f97',FRAME)
            for j in (-2,-1,0,1,2):
                d.box(u,4.871+j*.122,z+1.066,.731-abs(j)*.079,.014,.014,'8d908b',FRAME,19)
        for j in range(3):
            d.box(x+.797+j*.1,5.762,z+.125,.053,.741,.091,'989387',FRAME,27)
    # Expansion joints, seams and ballast under the long roof trunk.
    for i in range(15):
        x=4.44+i*2.03
        d.box(x,6.073,z+.008,.148,.369,.249,'696e6d',FRAME,27)
        d.box(x,6.073,z+.018,.072,.395,.267,'a2a39a',FRAME,27)
    for u in (1.3,4.7,8.5,12.3,15.63):
        d.box(u,.384,11.012,.092,.141,1.653,'6e5d56',19)
        _line(d,[(u,.389,12.447),(u,1.892,10.926)],.023,'756861',19,6)
        d.box(u,1.874,z,.196,.379,.133,'6e6862',19)

