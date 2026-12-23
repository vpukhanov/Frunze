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


def _right_hand_bays(p, norm, col, offsets):
    """Mirror the *winding* of the reversed balcony banks as well as the mesh.

    In the earlier export the right-hand stack was copied with its X axis
    reflected. Both faces were visible, but the catch, rails and pressure
    plates then landed behind the glazing. Orient each window against the
    plane of its own loggia, including the splayed outer light.
    """
    first = offsets[:-1]
    tag = col[first,3]
    a = p[first]
    delta = p[first+1]-a
    h = p[first+2,2]-a[:,2]
    size = np.linalg.norm(delta[:,:2], axis=1)
    vertical = (np.diff(offsets)==4) & (np.abs(delta[:,2])<.001)
    inner = vertical & (tag==5) & np.all(col[first,:3]==[104,101,95],axis=1) & (h>30)
    start = a[inner,:2]
    width = size[inner]
    axes = delta[inner,:2]/width[:,None]
    inward = axes[:,::-1]*[-1.,1.]
    height = np.array([.953, .152, .076, 1.645, .047, 1.624, 1.658, .053, .839, .046])
    target = np.any(np.abs(h[:,None]-height[None,:])<.0001,axis=1)
    target &= vertical & (a[:,2]>3.78) & np.isin(tag, [0,5,7,12,19])
    for j in np.flatnonzero(target):
        u = delta[j,:2]/size[j]
        rel = a[j,:2] + .5*delta[j,:2] - start
        x = (rel*axes).sum(axis=1)
        y = (rel*inward).sum(axis=1)
        match = (x>-.02) & (x<width+.02) & (y<-.51) & (y>-2.38)
        if not np.any(match & (axes@u < -.91)):
            continue
        i = first[j]
        idx = i + np.array([1,0,3,2])
        p[i:i+4] = p[idx]
        norm[i:i+4] *= -1


def _address_clearance(b,p,col,offsets):
    """The old signs crossed the concrete slab above the ground floor.
    Place the avenue plates on the blank gable returns. Scale the entry plates
    into the clear space above the sill and below the next slab.
    """
    if b['id']==NORTH:
        ends={10:9,32:33}
    else:
        ends={32:31,64:65}
    for j in np.flatnonzero(col[offsets[:-1],3]==11):
        i=offsets[j]
        w=dist(p[i],p[i+1])
        if abs(w-1.728)>.001:
            continue
        section=slice(offsets[j-5],offsets[j+1])
        mid=(p[i,:2]+p[i+1,:2])*.5
        axis=(p[i+1,:2]-p[i,:2])/w
        inward=axis[::-1]*[-1.,1.]
        for edge,gable in ends.items():
            a,along,normal=_axis(b,edge)
            if dist(mid,a+1.079*along-.153*normal)>.01:
                continue
            corner,ax,ay=_axis(b,gable)
            L=dist(corner,b['outline'][(gable+1)%len(b['outline'])])
            # The first gable runs towards the street. The other runs back.
            x=L-1.637 if edge in (10,32) and gable in (9,31) else 1.625
            centre=corner+x*ax-.153*ay
            rot=np.stack((axis,inward)).T@np.stack((ax,ay))
            p[section,:2]=centre+(p[section,:2]-mid)@rot
            p[section,2]-=.474
            break
        else:
            local=p[section,:2]-mid
            p[section,:2]-=.31*(local@axis)[:,None]*axis
            p[section,2]=3.452+(p[section,2]-3.442)*.64


def _line(f, points, r=.024, c='535655', m=19, sides=5):
    for a, e in zip(points, points[1:]):
        f.tube(a, e, r, c, m, sides)


def _fasteners(f, x, y, z, w, h):
    for side in (-1., 1.):
        for v in (.019, h-.019):
            u = x+side*(w*.5-.019)
            f.tube((u,y,z+v),(u,y-.008,z+v),.007,'a1a19b',FRAME,6,caps=True)


def _porch(f, avenue):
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


def _porch_and_glass(b, shell, d, p, uv, col, offsets):
    key=b['id']
    panel=key in (NORTH,SOUTH)
    for j,(i,end) in enumerate(zip(offsets,offsets[1:])):
        if end-i!=4:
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
            _porch(d,w>1.6)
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
            for step in range(1,13):
                z=.823+2.876*step
                d.face([(a,y-.042,z-.01),(q,Y-.042,z-.01),
                        (q,Y-.042,z+.041),(a,y-.042,z+.041)],'a6998c',19)
                d.face([(a,y-.042,z+.041),(q,Y-.042,z+.041),
                        (q,Y+.046,z+.065),(a,y+.046,z+.065)],'cac1b2',19)
        d.box(start+width*.5,-depth-.544,3.665,.054,.071,31.67,'8a6a5c',19,11)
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


def _pickup(b,s,d,word):
    """A shared flight, brick end, perpendicular fascia and two blade signs."""
    L=span(s,b,9)
    span(d,b,9)
    # Folded edges, paper notices and contrasting tiled cheeks on the stoop.
    for n in range(5):
        z=.181+n*.159
        y=-3.185+n*.3
        d.box(1.17,y+.043,z-.027,2.206,.101,.038,'765c4f',FRAME,27)
        d.box(1.17,y+.111,z+.001,2.196,.041,.009,'68635b',19,17)
        for k in range(5):
            d.panel(1.17+(k-2)*.437,y-.012,z-.159,.427,.14,
                    ['776459','725c52','856e5f'][(n+k)%3],5)
    s.box(1.17,-1.59,-.222,2.225,3.188,.249,'635d56',5,27)
    for X in (.171,2.277):
        for n in range(4,8):
            y=-.4-n*.362
            z0=.181+.159*max(0,min(4,math.floor((y+3.185)/.3)))
            z1=.775-(n-4)*.176
            if z1>z0:
                d.box(X,y,z0-.017,.032,.032,z1-z0+.026,'494a48',19)
        d.box(X,-2.934,.165,.042,.043,.119,'4a4844',19)
    for side in (-1,1):
        for n in range(5):
            y0=-3.185+n*.3
            d.box(1.17+side*1.117,(y0+.01)/2,.026+n*.159,.027,.01-y0,.15,'a8aaa5',5,15)
        for n in range(6):
            d.box(1.17+side*1.117,-1.733+n*.31,.025,.041,.014,.755,'938a80',5,15)
    # Reeded steel underside and concealed anchors along the two exposed edges.
    for x in (.021,3.052):
        d.box(x,-1.366,3.019,.074,2.684,.101,'343a3b',ENAMEL)
    for n in range(7):
        d.box(1.53,-.158-n*.393,3.051,3.038,.051,.084,'4f5153',19,59)
    d.box(1.532,-1.06,3.018,.749,.279,.051,'e5e5cd',16)
    d.box(1.532,-1.352,3.793,3.162,2.795,.036,'57585b',19)
    # The 2025 shop photo shows a blue and magenta front, with the other
    # lettering on a white return. Superseded flat decals were removed.
    s.panel(1.54,-2.724,3.112,3.085,.681,'116eb7',FRAME)
    for x in (.035,2.17,2.58):
        s.face([(x,-2.731,3.125),(x+.202,-2.731,3.125),
                (x+.47,-2.731,3.782),(x+.261,-2.731,3.782)],'d32c78',FRAME)
    _ozon(s,1.534,-2.796,3.243,.431)
    # Two suspended flags on steel brackets.
    for x,colour,text in ((.148,'1371ca','OZON'),(2.834,'993171','WB')):
        d.box(x,-2.193,2.961,.103,.138,.176,'454953',19)
        s.box(x,-2.187,2.405,.55,.119,.578,colour,FRAME)
        d.box(x,-2.186,2.983,.572,.143,.033,'8e9496',FRAME)
        if text=='WB':
            word(s,x,-2.261,2.603,'WB',.186,['f5f3e9'])
        else:
            for u in (-.253,-.019):
                s.face([(x+u,-2.253,2.435),(x+u+.087,-2.253,2.435),
                        (x+u+.253,-2.253,2.935),(x+u+.153,-2.253,2.935)],'d42b82',FRAME)
            _ozon(s,x,-2.275,2.665,.081)
    # Dark shop-door surround, pull bar and two colour brand plates.
    square_frame(d,1.17,-.264,.85,1.411,2.197,.055,.07,'504744',CAST)
    d.box(1.171,-.275,.875,1.264,.066,.156,'82604e',CAST)
    for u in (.215,2.167):
        d.box(u,-.088,1.836,.329,.094,.423,'8a255e',FRAME)
        word(d,u,-.141,1.987,'WB',.111,['eeeae6'])
    for z in (1.57,1.93):
        d.box(1.75,-.317,z,.049,.151,.04,'9d8d76',FRAME)
    d.box(1.75,-.397,1.549,.04,.048,.417,'c6beab',FRAME)
    square_frame(d,1.17,-.266,2.991,1.437,.126,.028,.04,'aca492',FRAME)
    # Painted plinth and utility line around the blank return.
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
    # Keep the existing sign mounting plane perpendicular to the main wall.
    s.panel(L+1.356,-.063,3.114,2.697,.676,'e1dfd5',FRAME)
    word(s,L+1.364,-.083,3.315,'WILDBERRIES',.181,
         ['bf2769','a33076','785197','484a8b','24609a'])
    # Part of the canopy overhang lies above the drive, outside the wall.
    # Its sign is on the exposed west end of the canopy itself.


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


def _court_cuts(s, p, uv, col, offsets):
    cuts=openings.cut(s,p,col,offsets)
    _recut(s,p,uv,col,offsets,cuts)
    # The flat canopy lettering is replaced with raised faces.
    u,v=uv[offsets[:-1]].T
    slot=(u*4).astype(int)+4*(v*25).astype(int)
    remove=set(cuts)
    remove.update(np.flatnonzero((col[offsets[:-1],3]==11)&np.isin(slot,[88,89])))
    return remove


def retrofit(b,p,uv,col,norm,offsets,starts,tri,base,kit):
    key=b['id']
    assert key in IDS
    staged=kit['Form']()
    trim=kit['Form']()
    # Work in the source object's vertical datum. base() expects survey Z.
    local=p.astype('d')
    local[:,2]-=b['base']
    remove=set()
    if key in (NORTH,SOUTH):
        norm=norm.copy()
        _right_hand_bays(local,norm,col,offsets)
        _address_clearance(b,local,col,offsets)
    elif key==COURT:
        remove=_court_cuts(staged,local,uv,col,offsets)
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
    shell.openings=getattr(staged,'openings',[])
    shell.shop_panes=getattr(staged,'shop_panes',[])
    if key==ROZA:
        _shop(b,shell,d)
    else:
        _porch_and_glass(b,shell,d,local,uv,col,offsets)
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
def _shop_cuts(b,s,d,p,uv,col,offsets):
    first=offsets[:-1]
    k=col[first,3]
    rgb=col[first,:3].astype(int)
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
    remove=set()
    s.shop_panes=[]
    # Every assembly begins at the first clear light after its backplate.
    # The pane count and transom spacing follow the surveyed Frunze and
    # Leskova elevations. The corner doors are already recessed.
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
        if z not in schedule:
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
        # Keep the hanging toys sign on its recessed window beam.
        if (high and w>3) or z==6.384:
            if k[stop+5]!=11:
                raise ValueError('Retail banner backing changed')
            p[offsets[stop]:offsets[stop+6],:2]+=depth*yaxis
        # Comparison points for the drawing set and the isolated ray test.
        for q in range(j,j+n*m):
            aim=.5*(p[first[q]]+p[first[q]+2])
            s.shop_panes.append((aim,yaxis,depth))
        angle=atan2(xaxis[1],xaxis[0])
        for f in (s,d):
            f.frame(*p0[:2],angle,z)
        # A dark folded liner behind the frame closes every narrow cut.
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
    # The pair of doors behind the corner columns must open on to the
    # landing. Turn the side entrance to face the head of the stair instead
    # of crossing the two top treads. Keep all closer and handle geometry.
    old,ax,ay=_axis(b,8)
    new,bx,by=_axis(b,9)
    start=np.flatnonzero((k==14)&(np.abs(a[:,2]-1.921)<.001))
    assert len(start)==2
    section=slice(offsets[start[0]-6],offsets[start[-1]+46+6])
    old_c=np.asarray(b['outline'][9])-1.944*ax+2.719*ay
    new_c=new+1.645*bx+2.802*by
    rot=np.stack((ax,ay)).T @ np.stack((bx,by))
    p[section,:2]=new_c+(p[section,:2]-old_c)@rot
    p[section,2]+=.015
    # Set the shop plaque in front of the corner fin. The lower fixing
    # and the cast shadow are both conspicuous from Leskova.
    u,v=uv[first].T
    n=np.flatnonzero((k==11)&((u*4).astype(int)+4*(v*25).astype(int)==50))
    if len(n)==1:
        p[offsets[n[0]-5]:offsets[n[0]+1],:2]-=.158*ay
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
        colour=('8e2930','704a33','44483c','424841','646141','7e6447')[j]
        s.panel(u,y-.019,1.091,gap-.112,1.054,colour,FRAME)
        s.panel(u,y-.028,2.039,gap-.129,.094,'aeb39e',FRAME)
        if j in (0,5):
            s.tube((u,y-.042,1.623),(u,y-.06,1.623),.383,'e3dec9',FRAME,20,caps=True)
            s.tube((u,y-.067,1.623),(u,y-.075,1.623),.322,'b5282d',FRAME,20,caps=True)
            _number(s,u,y-.082,1.405,'5',.435,'efece1')
        else:
            _number(s,u,y-.047,1.223,('','19','49','79','49','')[j],.576,'d9a359')
            d.panel(u,y-.054,1.859,.769,.099,'ded5c1')
            d.panel(u,y-.058,1.895,.545,.019,'8d7961')
        if j<4:
            # Expanded-metal pattern clipped to the lower pane.
            for side in (-1,1):
                for n in range(-8,10):
                    a=n*.16
                    lo=max(.056,-.686-a)
                    hi=min(.993,.686-a)
                    if hi<=lo+.019:
                        continue
                    d.face([(u+side*(a+v)+dx,y-.021,v) for dx,v in
                            ((-.008,lo),(.008,lo),(.008,hi),(-.008,hi))],'889293',FRAME)


def _shop(b, shell, d):
    a,x,y=_axis(b,9)
    for j,(face,c,k) in enumerate(zip(shell.faces,shell.colors,shell.tags)):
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
    # Split ashlar with dark mortar. Only selected individual stones project
    # from the base courses. Break these strips around the basement openings.
    _ashlar(d,16.48,37.87,-.031,
            [17.427+j*1.514 for j in range(6)]+[28.979+j*1.675 for j in range(4)],61)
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
    for x in (.452,16.31):
        for n in range(3):
            d.box(x,.631+n*.69,11.128,.043,.062,1.644,'695c5b',ENAMEL,15)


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


def _entrance45(s,d):
    # Three small wall lights and a looped supply wire below the red belt.
    for x in (6.853,10.945,14.941):
        d.box(x,-.176,4.898,.071,.352,.115,'53524c',ENAMEL)
        d.box(x,-.354,4.813,.219,.169,.12,'5c5d59',FRAME)
        d.box(x,-.364,4.801,.183,.129,.018,'d9dccd',16)
    for start,end in ((6.853,10.945),(10.945,14.941)):
        _line(d,[(start+(end-start)*t,-.117,4.982-.221*t*(1-t))
                 for t in (0,.25,.5,.75,1)],.013,'535550',19,5)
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
    # Fit the two glazed vestibules against the surrounding cladding.
    s.box(5.969,1.817,1.789,.323,1.903,3.781,'888b8b',19,27)
    s.box(6.117,.374,1.791,.196,1.098,3.79,'aaaba7',19,27)
    s.box(2.957,1.819,1.795,.221,2.52,3.773,'868886',19,27)
    for u,y,z,w,h in ((1.645,2.802,1.804,1.866,2.798),(4.734,.961,1.831,2.07,2.835)):
        s.box(u,y-.07,1.771,w+.211,.465,z-1.652,'8c877c',5,27)
        square_frame(d,u,y-.081,z,w+.104,h+.043,.066,.069,'8c908c')
        d.box(u,y-.093,z+.075,.047,.058,h-.132,'989b99',FRAME,11)
        for sign in (-1,1):
            X=u+sign*(w*.5-.013)
            for v in (.32,h*.546,h-.246):
                d.tube((X,y-.119,z+v),(X,y-.119,z+v+.126),.023,'bdbcbc',FRAME,7,caps=True)
            d.box(u+sign*w*.24,y-.084,z+.091,w*.454,.06,.124,'8f928e',FRAME,27)
            d.box(u+sign*.316,y-.121,z+1.312,.156,.072,.088,'eee2bc',FRAME)
            d.panel(u+sign*.316,y-.164,z+1.339,.103,.023,'766f62')
            _line(d,[(u+sign*w*.25,y-.191,z+h-.051),
                     (u+sign*w*.303,y-.219,z+h-.112),(X,y-.099,z+h-.003)],
                  .014,'444642',19,5)
    # Vertical directory beside the left door and a shadowed entrance mat.
    d.box(.556,2.066,2.007,.533,.109,2.341,'762b37',FRAME)
    _cards(d,.556,1.999,2.034,2,6,.253,.377)
    d.box(4.731,.121,1.792,1.892,.767,.014,'474640',5,17)
    for j in range(14):
        d.box(4.731,-.196+j*.047,1.807,1.867,.019,.004,'575852',19,17)
    for x in (.237,3.028,6.206,16.214):
        for j in range(7):
            v=2.57+j*1.197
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
    for j in range(4):
        u=28.979+j*1.675
        d.box(u,-.046,4.622,.194,.141,.108,'484944',19)
        d.tube((u,-.097,4.676),(u,-.176,4.668),.047,'767670',FRAME,7,caps=True)
    # Junction box beside the pickup sign with a cable run behind the plinth.
    d.box(27.174,-.179,.335,.484,.344,1.023,'8a918b',CAST)
    d.panel(27.174,-.357,.381,.403,.879,'a1a7a1',CAST)
    for j in range(4):
        d.panel(27.174,-.37,1.009+j*.049,.296,.017,'66716f',FRAME)
    details.warning(d,27.174,-.368,.794)
    d.tube((27.177,-.158,.068),(27.177,-.158,.335),.04,'6d7471',FRAME,6)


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

