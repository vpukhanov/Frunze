"""Architecture overlay for the Leskova courtyard and Lebedevskaya 24–26.

The authoritative Blender deck triangles come from the Unity survey. Facades
are assembled in edge-local metres, +X to the observer's right and +Y into
the building. See schools_evidence.md for views, dates and inference limits.
"""
from math import atan2, cos, dist, hypot, pi, sin
from random import Random

IDS = {95867592, 95867595, 95867617, 95867666, 95867673, 109830384, 432077750}

# West end of the north classroom wing (edge 7). The first three prisms
# cover groups of seven treads. Existing survey flights have their own masks.
EXTRA_SOLIDS = [
    {'p': [[135.7964,242.7517],[136.5844,241.5345],[137.5329,242.1486],[136.7449,243.3658]], 'height': 1.394},
    {'p': [[136.5844,241.5345],[137.3724,240.3173],[138.3209,240.9314],[137.5329,242.1486]], 'height': 2.667},
    {'p': [[137.3724,240.3173],[138.1604,239.1001],[139.1089,239.7142],[138.3209,240.9314]], 'height': 3.94},
    {'p': [[138.047,239.0268],[138.7943,237.8725],[140.0241,238.6687],[139.2768,239.8229]], 'height': 3.94},
]

FRAME, TAR, CAST, SKIN, ENAMEL, SHUTTER, ZINC = 33, 34, 35, 36, 37, 38, 43
WHITE, IVORY, ZINCGREY, IRON = 'ffffff', 'dcdacf', '858982', '474e4b'


def _deck(s,b,p,col,norm,offsets,starts,tri):
    """Keep exact source winding, tessellation, levels and first-person landing.

    Apply one metric roofing direction even when the roof is concave. Keep
    the original z values until here so offsets cannot be counted twice.
    """
    import numpy as np
    outline=b['outline']
    a,v=max(zip(outline,outline[1:]+outline[:1]),key=lambda q:dist(*q))
    ax,ay=[(v[i]-a[i])/dist(a,v) for i in (0,1)]
    s.triangulation={}
    s.openings=[]
    levels=[]
    # Contact and atlas packing retain the surveyed roof palette. The
    # Leskova shed has a distinct red-brown membrane.
    roofing={432077750:'93a6b4',95867617:'795d52'}
    first=offsets[:-1]
    top=(col[first,3]==5)&(norm[first,2]>124)&np.isin(col[first,0],[96,102,121])
    for j in np.flatnonzero(top):
        i,k=int(offsets[j]),int(offsets[j+1])
        if tuple(col[i,:3]) not in ((96,94,91),(102,102,97),(121,93,82)):continue
        slab=p[i:k].astype('d')
        slab[:,2]-=b['base']
        verts=[tuple(row) for row in slab]
        uv=[((x-a[0])*ax+(y-a[1])*ay,(y-a[1])*ax-(x-a[0])*ay) for x,y,_ in verts]
        levels.append(verts[0][2])
        s.triangulation[len(s.faces)]=tri[starts[j]:starts[j+1]].astype('int64')-i+len(s.verts)
        # Blue-weighted vertex colour selects the pale membrane in
        # Envelope.hlsl. Keep the smaller roofs in the original atlas.
        s.face(verts,roofing.get(b['id'],'686866'),TAR,uv)
    if len(levels)!=len(outline)-2 or max(levels)-min(levels)>.00001:
        raise ValueError(f"Resurvey required for the building {b['id']} roof")
    return levels[0]


def _edges(s,d,b):
    q=b['outline']
    for k,(a,c) in enumerate(zip(q,q[1:]+q[:1])):
        angle=atan2(c[1]-a[1],c[0]-a[0])
        s.frame(*a,angle)
        d.frame(*a,angle)
        yield k,dist(a,c)


def _scale(tone,factor):
    return tuple(max(0,min(255,round(v*factor))) for v in bytes.fromhex(tone))


def _frame(f,x,y,z,w,h,th,depth,tone,mat=FRAME):
    for k in (-1,1):
        f.box(x+k*(w-th)*.5,y,z,th,depth,h,tone,mat,59)
    for a in (z,z+h-th):
        f.box(x,y,a,w-th*2,depth,th,tone,mat,49)


def _patch(s,l,r,b,t,y,c,k=5):
    if r-l>.0005 and t-b>.0005:s.panel((l+r)*.5,y,b,r-l,t-b,c,k)


def _wall(s,L,z,top,c,k,holes=(),y=0,cell=2.55):
    """Split at the real jamb and lintel coordinates. Leave clear openings
    through the face. Small panels receive contact shadows from the trim."""
    bands=sorted({z,top,*(v for _,a,_,b in holes for v in (a,b) if z<v<top)})
    for low,high in zip(bands,bands[1:]):
        x=0
        for left,bottom,right,upper in sorted(holes)+[(L,z,L,top)]:
            if bottom>=high or upper<=low:continue
            if left-x>.0005:
                w=left-x
                n=max(1,round(w/cell))
                m=max(1,round((high-low)/2.18))
                for j in range(n):
                    for k0 in range(m):
                        b=low+(high-low)*k0/m
                        t=low+(high-low)*(k0+1)/m
                        _patch(s,x+j*w/n,x+(j+1)*w/n,b,t,y,c,k)
            x=max(x,right)


def _kerb(s,d,L,H,base,z,c,h=.176,lip=.181):
    s.panel(.5*L,-.007,-1.8,L,1.8+z,base,5)
    s.box(.5*L,-.016,z-.043,L,.068,.056,'928878',19,59)
    # Turn the roof covering up the inner parapet. The return and ventilator
    # flashings stop moisture streaks from terminating in midair.
    s.box(L*.5,.065,H-.092,L,.179,h+.092,c,5,11)
    s.box(L*.5,.044,H+h-.021,L+.017,lip+.073,.061,'787d78',19,31)
    d.box(L*.5,-.083,H+h-.044,L,.022,.038,'666b66',19,9)
    for j in range(1,max(1,round(L/2.46))):
        d.box(j*L/round(L/2.46),.045,H+h+.039,.028,lip+.079,.011,'8b8881',19,27)


def _window(s,d,x,z,w,h,tile,y=0,trim='dad9ce',reveal='bab7a9',bar=False):
    """One 171 mm deep structural opening. Five test rays must reach atlas
    glass through the shell. Frame geometry is kept in the near LOD."""
    import openings
    depth=openings.DEPTH
    l=x-w*.5
    r=x+w*.5
    top=z+h
    back=y+depth
    s.openings.append((s.pos(l,y,z),(s.c,s.s),w,h))
    s.panel(x,back,z,w,h,WHITE,12,tile)
    s.face([(l,y,z),(l,back,z),(l,back,top),(l,y,top)],reveal,5)
    s.face([(r,back,z),(r,y,z),(r,y,top),(r,back,top)],reveal,5)
    s.face([(l,y,top),(l,back,top),(r,back,top),(r,y,top)],'9f998c',5)
    s.face([(l-.033,y-.087,z-.026),(r+.033,y-.087,z-.026),
            (r,back,z),(l,back,z)],'b3b2a6',19)
    s.panel(x,y-.087,z-.047,w+.066,.021,'8f9088',19)
    # Stiles share the procedural glazing shader's atlas split ratios.
    _frame(d,x,back-.036,z+.003,w-.008,h-.006,.046,.07,trim)
    splits=(.333,.667) if tile>=32 else ((.58,) if tile%2==0 else (.427,))
    for u in splits:
        d.box(l+u*w,back-.041,z+.043,.062,.086,h-.086,trim,FRAME,11)
    if tile%6==1 or bar:
        d.box(x,back-.048,z+h*.774-.028,w-.071,.08,.056,trim,FRAME,49)
    if z<4.8:
        u=l+splits[-1]*w-.061
        d.box(u,back-.072,z+.419*h,.027,.065,.103,'bdbeb2',FRAME,59)
        d.box(u,back-.116,z+.377*h,.022,.025,.139,trim,FRAME,59)
        for a in (-1,1):
            d.box(x+a*w*.358,back-.093,z+.021,.063,.027,.016,'a9a89b',FRAME,17)


def _hood(s,d,x,y,H,w=1.17,depth=.85,h=.535):
    """Short ventilator with a wrapped base and an overhanging pressed cap."""
    s.box(x,y,H-.012,w+.22,depth+.23,.138,'605f5b',19,31)
    s.box(x,y,H+.113,w,depth,h-.095,'b3afa1',5,15)
    s.box(x,y,H+h,w+.158,depth+.158,.092,'737675',19,63)
    if h>.38:
        for sign in (-1,1):
            f=y+sign*(depth*.5+.007)
            s.panel(x,f,H+.207,w*.74,h-.28,'4e504e',19,reverse=sign==1)
            n=max(2,round((h-.266)/.099))
            for j in range(n):
                d.box(x,f+sign*.021,H+.202+(h-.28)*(j+.5)/n,w*.768,.059,.032,
                      '898a81',FRAME,53)
    for j in (-1,1):
        d.box(x+j*w*.452,y,H+h+.092,.019,depth+.157,.014,'898e88',19,27)


def _vent(s,d,x,y,H,r=.117,h=.731):
    s.box(x,y,H-.009,r*3.57,r*3.57,.101,'64635c',19,31)
    s.tube((x,y,H+.069),(x,y,H+h),r,'93958d',19,9)
    s.tube((x,y,H+h-.072),(x,y,H+h+.046),r*1.27,'686d69',19,9,caps=True)
    d.tube((x,y,H+h+.047),(x,y,H+h+.139),r*1.69,'838883',19,10,r*.36,True)


def _drain(s,d,u,H,offset=.11,tone='888d87'):
    outlet=min(.264,offset+.157)
    s.tube((u,-offset,.36),(u,-offset,H+.09),.068,tone,19,8)
    s.tube((u,-offset,.379),(u,-outlet,.21),.069,tone,19,8)
    s.tube((u,-offset,H+.053),(u,.04,H+.19),.07,tone,19,8)
    d.tube((u,-outlet+.001,.211),(u,-outlet-.004,.203),.059,'373d39',19,8,caps=True)
    for a in range(1,int(H),3):
        d.tube((u,-offset,a),(u,-offset,a+.047),.079,'64675f',19,8)
        d.box(u,-offset*.45,a+.008,.032,offset,.032,'64675f',19,11)


def _sign(s,d,x,y,z,w,h,index):
    if y>-.4:
        # Short rear stand-offs anchor the plate to the actual wall.
        for sign in (-1,1):
            d.box(x+sign*w*.337,y*.5,z+.076,.037,-y+.012,h-.112,'6b726b',19,59)
    s.box(x,y,z,w+.046,.043,h+.04,'787c75',19,59)
    s.panel(x,y-.023,z+.02,w,h,WHITE,11,index)
    for i in (-1,1):
        for j in (-1,1):
            a=x+i*(w*.5-.034)
            b=z+.02+h*.5+j*(h*.5-.033)
            d.tube((a,y-.026,b),(a,y-.032,b),.008,'d6d6c8',19,6,caps=True)


def _door(s,d,x,num,school=False,main=False):
    """Survey step and door rectangles. Ground the lowest riser below the
    pad and keep the existing 495 mm landing and 2.74 m entry caps."""
    light='d5d6cb' if school else 'ccc0a7'
    body='668e9d' if school else ('5f7169','585b52','52646a')[num%3]
    rail='467c92' if school else '4e5756'
    for i in range(3):
        front=-1.607+.293*i
        z=.165*i
        low=-.284 if i==0 else z-.007
        w=2.56-.075*i
        s.box(x,(front+.032)*.5,low,w,.032-front,z+.165-low,'a4a295',5,27)
        d.box(x,front+.019,z+.141,w+.008,.046,.026,'878679',19,17)
        d.box(x,front+.079,z+.165,w-.084,.047,.004,'706f66',19,17)
    s.box(x,-.107,.494,1.62,.295,2.246,'484f4d',CAST,27)
    # The inner shadow stop shares the standard doorway profile. Its bottom
    # is 319 mm over the first tread, as sampled by ArchitectureTest.Entries.
    s.panel(x,-.256,.484,1.46,2.11,'353d3c',CAST)
    _frame(s,x,-.25,.495,1.594,2.197,.069,.067,'657372' if school else '424844',FRAME)
    # Two different leaf widths, each with a lower scuff plate and a lock.
    for l,r in ((-.724,.267),(.284,.724)):
        u=x+(l+r)*.5
        s.box(u,-.253,.558,r-l,.049,2.058,body,CAST,27)
        d.box(u,-.284,.586,r-l-.02,.023,.174,'818880',19,11)
        if school:
            s.panel(u,-.279,1.214,r-l-.126,1.246,'496570',14)
            _frame(d,u,-.302,1.181,r-l-.074,1.316,.045,.045,light)
            d.box(u,-.314,2.163,r-l-.129,.042,.036,light,FRAME,49)
        else:
            for v in (l+.047,r-.047):
                d.box(x+v,-.279,.809,.021,.013,1.724,'58605d',19,11)
        for z in (.73,2.282):
            a=x+(l if l<0 else r)
            d.tube((a,-.301,z),(a,-.301,z+.132),.021,'96968c',19,7,caps=True)
    d.box(x+.165,-.302,1.225,.087,.052,.243,'494c49',19,11)
    for z in (1.336,1.681):d.box(x+.166,-.345,z,.036,.135,.032,'a3a59d',19)
    d.tube((x+.166,-.406,1.311),(x+.166,-.406,1.735),.021,'b9baaf',19,7,caps=True)
    # The handset grille and keypad sit on a bracket fixed to the jamb.
    s.box(x-.942,-.142,1.48,.172,.301,.32,'404a4b',CAST,27)
    d.panel(x-.942,-.295,1.715,.113,.049,'869682',19)
    for i in range(4):
        for j in range(3):
            d.panel(x-.982+j*.04,-.296,1.521+.044*i,.026,.023,'989e95',19)
    s.box(x,-.274,2.692,.47,.241,.094,'858a7d',19,59)
    s.box(x,-.321,2.676,.404,.174,.089,'f3e8c7',16,59)
    for sign in (-1,1):
        u=x+1.13*sign
        for y,z in ((-1.505,.165),(-.872,.495),(-.354,.495)):
            top=1.118+(1.505+y)*.247
            s.tube((u,y,z-.026),(u,y,top),.026,rail,19,6)
            d.box(u,y,z-.006,.103,.103,.033,rail,19,27)
        for height,r in ((1.118,.032),(.704,.018)):
            s.tube((u,-1.553,height-.012),(u,-.337,height+.286),r,rail,19,7,caps=True)
        s.tube((x+sign*1.263,.013,2.009),(x+sign*1.263,-1.494,2.887),.033,rail,19,6)
        d.box(x+sign*1.263,-.013,1.961,.132,.044,.15,rail,19,59)
    s.box(x,-.792,2.843,2.914,1.841,.159,'aaa89b',5)
    s.box(x,-.778,2.985,3.001,1.903,.082,'58676e' if school else '575952',19)
    d.box(x,-1.728,2.968,2.995,.036,.066,'91978f',FRAME,59)
    for i in range(7):
        d.box(x+(i-3)*.391,-.792,3.067,.022,1.882,.014,'6c7a77',19,27)
    if main:_sign(s,d,x,-1.748,2.849,2.567,.405,93)
    elif not school:_sign(s,d,x+1.012,-.17,2.174,.366,.305,24+num if num<4 else 90+num-4)


def _stair(s,d,L,west=False):
    """Blue tread, two sloping channel stringers, and a guarded landing.
    Return the centre of the door that opens onto the upper platform."""
    if west:
        x,run,y,width,direction=2.25,4.35,-.84,1.13,1
        landing,depth,mid=1.375,1.465,-.8075
    else:
        x,run,y,width,direction=L-.453,5.09,-.823,1.17,-1
        landing,depth,mid=1.355,1.614,-.847
    edge=x+direction*run
    centre=edge+direction*(landing*.5 if west else .621)
    steel='407d97'
    top=3.94 if west else 3.935
    rise=(top-.121)/21
    step=run/21
    for i in range(21):
        u=x+direction*step*(i+.5)
        z=top-(20-i)*rise
        s.box(u,y,z-.056,step+.022,width,.056,steel,19,63)
        d.box(u-direction*step*.47,y,z-.012,.018,width-.018,.017,'708c96',19,27)
        if i%2==0:
            for sign in (-1,1):
                f=y+sign*(width*.5-.011)
                h=1.026-rise*.5
                s.box(u,f,z-.137,.032,.038,h+.132,steel,19,15)
    s.box(x+direction*.118,y,-.233,.339,width+.095,.476,'898b81',5,31)
    for v in (-1,1):
        f=y+v*(width*.5-.012)
        # A folded lower flange remains visible from below the flight.
        for a,r in ((-.038,.077),(.515,.019),(1.023,.029)):
            s.tube((x,f,.121+a),(edge,f,top+a),r,steel,19,6)
        end=centre+direction*landing*.477
        for a,r in ((.518,.019),(1.022,.029)):
            s.tube((edge,f,top+a),(end,f,top+a),r,steel,19,6)
        s.box(end,f,top-.08,.047,.047,1.115,steel,19,15)
        for i in range(1,5):
            d.box(edge+(end-edge)*i/5,f,top,.022,.024,1.01,steel,19,15)
    s.box(centre,mid,top-.116,landing,depth,.116,steel,19,63)
    for u in (centre-landing*.453,centre+landing*.453):
        s.box(u,mid-depth*.437,-.173,.078,.083,top+.144,'3a7285',ENAMEL,15)
        s.box(u,mid-depth*.437,-.179,.194,.197,.355,'8d8b80',5,31)
        d.tube((u,mid-depth*.437,top-.831),(u,-.249,top-.111),.037,steel,19,6)
    end=centre+direction*landing*.477
    for a in (.515,1.024):
        s.tube((end,y-width*.49,top+a),(end,y+width*.49,top+a),.024,steel,19,6)
    # Fixed steel door and painted stop on the opaque upper infill.
    s.box(centre,-.108,top,.996,.161,2.14,'436270',CAST,27)
    s.panel(centre,-.191,top+.042,.899,2.022,'739cb0',ENAMEL)
    _frame(d,centre,-.2,top,.981,2.137,.037,.048,'6d8792')
    d.box(centre+.29,-.235,top+1.024,.117,.105,.028,'b1b3a6',19)
    return centre


def _classroom_roofs(s,d,k,L,H):
    """One hood per pale patch across the three long classroom wings.

    Edge 4 and the eastern end of edge 6 face away from one another
    across the same roof. Count that mark once, from edge 6 only.
    """
    rows={
        6: ((.157,5.34),(.365,6.63),(.642,6.42),(.843,6.02)),
        12:((.284,4.36),(.672,4.46)),
        0: ((.264,5.58),(.744,2.56)),
        20:((.135,4.43),(.333,5.34),(.628,3.88),(.822,3.56)),
    }
    for pos,depth in rows.get(k,()):
        _hood(s,d,L*pos,depth,H,1.04,1.486,.505)


def _gable24(s,d,L):
    """Driveway-end fittings at the north wing of Lebedevskaya 24.

    The arrow of the short edge runs from the inner yard to the outer
    loggias. The street plate, cabinet and lamp are near the latter.
    """
    _sign(s,d,L-1.263,-.072,2.379,1.387,.305,86)
    steel='71685a'
    yellow='d7a432'
    blue='467997'
    x=L-2.375
    # Cabinet, sloping cap, blue angle legs and pipe dropping into the soil.
    for u in (x-.374,x+.374):
        s.box(u,-.142,-.229,.064,.092,1.147,blue,ENAMEL,31)
        d.box(u,-.196,-.193,.079,.036,1.107,'487fa7',19,27)
    s.box(x,-.13,.831,1.013,.253,.871,yellow,ENAMEL,31)
    s.box(x,-.135,1.699,1.088,.299,.052,'936841',19,31)
    d.box(x,-.263,.896,.912,.029,.724,'ebbb4f',ENAMEL,27)
    for u in (x-.421,x+.431):
        for z in (1.021,1.496):d.box(u,-.276,z,.042,.049,.095,'826d48',19,27)
    d.box(x-.041,-.287,1.126,.262,.036,.136,'b87937',19,27)
    d.box(x+.275,-.292,1.149,.038,.042,.107,steel,19,27)
    # Wall pipe with short supported return beneath the box.
    a=x-2.498
    for p,q in [((a,-.132,2.894),(a,-.132,.563)),
                ((a,-.132,.563),(x-.112,-.132,.563)),
                ((x-.112,-.132,.563),(x-.112,-.132,.881)),
                ((x+.146,-.131,.837),(x+.146,-.131,-.193))]:
        s.tube(p,q,.049,'97713e',19,8,caps=True)
    s.box(a,-.116,2.884,.241,.199,.167,yellow,ENAMEL,31)
    for u,z in ((a,2.051),(a,.808),(x-1.016,.563)):
        d.box(u,-.063,z,.085,.162,.087,steel,19,59)
    # Small white wall light, backplate and bent bracket.
    u=L-1.538
    d.box(u,-.052,4.712,.167,.129,.248,steel,19,31)
    d.tube((u,-.091,4.873),(u,-.412,5.039),.031,steel,19,7)
    d.box(u,-.528,5.009,.341,.368,.088,'8e8971',19)
    d.box(u,-.531,4.966,.311,.324,.053,'d1c9b3',16)
    # Brick quoin with two stencilled oxide-red corner markers.
    s.box(L-.484,-.04,.684,.959,.104,14.52,'c9ae84',6,27)
    for u,z in ((L-.499,.978),(L-.129,.807)):
        d.panel(u,-.098,z,.196,.201,'9f4235',37)
    for z in (.674,3.479,6.322,9.178,12.024):
        d.box(L-.484,-.099,z,.966,.042,.059,'ba9d70',6,27)



def _nursery(s,d,b,H):
    """Double classroom strips and lower connecting spaces. The short end
    towards the western gate has three blue blank bays and a stair door."""
    rng=Random(b['id'])
    chalk='d6d7ce'
    blue='8eafc2'
    for k,L in _edges(s,d,b):
        _kerb(s,d,L,H,'655b55',.656,chalk,.198)
        if L<1.67:
            s.panel(L*.5,0,.656,L,H-.656,blue,5)
            continue
        # Keep the centreline used by courtyard_colliders at all five doors.
        entry=k in (0,6,12,14,20)
        n=max(1,round(L/(3.45 if entry else 3.235)))
        pitch=L/n
        stairs=k in (6,7,14,20)
        landing=_stair(s,d,L,k==7) if stairs else -30.
        door=n//2 if entry else -10
        board=k in (1,5,7,13,19,21)
        holes=[]
        # Projected concrete grid with a thin weathered drip below every
        # horizontal beam. The infills have their own setback and tint.
        for z,h in ((.632,.201),(3.759,.249),(6.814,.244),(7.597,.192)):
            s.box(L*.5,-.054,z,L,.194,h,chalk,5,59)
            d.box(L*.5,-.148,z+.013,L,.019,.022,'aaa99e',19,33)
        for j in range(n+1):
            u=j*pitch
            if abs(u-landing)<.555:continue
            s.box(u,-.051,.659,.237,.219,7.018,chalk,5,27)
            for z in (.851,4.026,7.059):
                d.panel(u,-.162,z,.236,.021,'96958b',5)
        for j in range(n):
            x=pitch*(j+.5)
            b0=x-pitch*.5+.112
            b1=x+pitch*.5-.112
            s.panel(x,-.026,7.083,pitch-.266,.456,_scale('7f9bab',rng.uniform(.935,1.044)),SKIN)
            if j==door:
                _door(s,d,x,0,school=True,main=(k==12))
                if k==6:_sign(s,d,x,-.118,3.233,1.65,.371,87)
            for lev in (0,1):
                z=1.272+lev*3.14
                restricted=lev and abs(x-landing)<pitch*.5+.505
                if j==door and not lev:continue
                # A few wall modules face the gate and play spaces with
                # solid pale blue concrete instead of classroom glazing.
                if board or restricted or (k in (9,17) and not lev):
                    face=_scale(blue,rng.uniform(.95,1.037))
                    _patch(s,b0,b1,z-.411,z+2.365,-.019,face,SKIN)
                    for y in (z-.328,z+2.271):
                        d.panel(x,-.026,y,pitch-.34,.021,'909c9e',19)
                    if not lev and k in (7,13) and j==0:
                        d.panel(x,-.028,z+.439,.774,.132,'718998',5)
                        for m in range(7):d.panel(x-.302+m*.1,-.034,z+.44,.022,.13,'526975',19)
                    continue
                w=pitch-.534
                h=2.085
                tile=rng.choice((37,43,49,55,61))
                holes.append((x-w*.5,z,x+w*.5,z+h))
                _window(s,d,x,z,w,h,tile,0,'d5d5ca','c3c2b5')
                for g in (-1,1):
                    u=x+g*(w*.5+.065)
                    s.box(u,-.034,z-.087,.129,.089,h+.177,'deded1',5,11)
                s.box(x,-.029,z+h,w+.212,.081,.105,chalk,5,27)
                s.panel(x,-.034,z-.126,w+.199,.125,'c4c6be',5)
        _wall(s,L,.656,H,'9db8c3',SKIN,holes)
        if k in (0,4,6,12,14,20,22):_drain(s,d,.128,H,.24)
        _classroom_roofs(s,d,k,L,H)
        if k in (3,11,15,23):
            _vent(s,d,L*.374,2.707,H,.106,.524)


def _relief(f,x,y,z,w,h,rise,colour):
    """Two successive profiles of a pressed balcony apron. Chamfered
    shoulders catch the sun and the shallow inner rebate goes into shade."""
    def profile(a,b,y0):
        a*=.5
        b*=.5
        m=min(.066,b*.53)
        return [(x+u,y0,z+v) for u,v in [(-a+m,-b),(a-m,-b),(a,-b+m),(a,b-m),
                                             (a-m,b),(-a+m,b),(-a,b-m),(-a,-b+m)]]
    rings=[profile(w,h,y),profile(w-.054,h-.054,y-rise),profile(w-.114,h-.114,y-rise),
           profile(w-.169,h-.169,y+.001)]
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        for j in range(8):
            q=(j+1)%8
            f.face([a[j],a[q],b[q],b[j]],_scale(colour,(.857,1.,.896)[i]),5)


def _loggia(s,d,x,w,rear,opened,rng):
    """Street stacks rise directly from the red plinth. Lighter glazed
    courtyard stacks span the ground-floor windows and start one level up."""
    pitch=2.848
    depth=1.182 if rear else 1.282
    front=-depth
    left,right=x-w*.5,x+w*.5
    datum=.71 if rear else .708
    start=1 if rear else 0
    H=datum+5*pitch
    slab=datum+start*pitch-.145
    warm='c9af7e'
    if not rear:
        s.box(x,front*.5,-1.18,w,depth,slab+1.18,'ad4936',5,11)
        for u in (left,right):
            s.box(u,front*.5,slab,.093,depth,H-slab,warm,6,27)
    else:
        s.box(x,front*.5,slab,w+.038,depth,.112,'a5a395',5,59)
    for lev in range(start,5):
        z=datum+pitch*lev
        open_air=rear and lev==2 and opened
        panel=rng.choice(('ddc5a0','dbbf97','dfc7a2','dbc19c')) if not rear else rng.choice(
                ('d1baa0','ccc0a5','b9af95','d8c19c','aea288'))
        # Edge folded off the old galvanized sill, then a recessed section of
        # glazing between the facing slab and the painted head of the next.
        s.box(x,front+.042,z-.143,w,.118,1.094,panel,5 if not rear else ZINC,63)
        s.box(x,front-.014,z-.151,w+.039,.174,.067,'95816a' if not rear else '99988d',19,59)
        s.box(x,front+.009,z+.921,w+.048,.208,.063,'cfc6ae',19,59)
        if not rear:
            s.panel(x,front-.023,z-.062,w-.08,.043,'a0644d',5)
            for sign in (-1,1):
                a=x+sign*w*.25
                _relief(d,a,front-.017,z+.418,w*.467,.833,.026,'e2ceab')
                _relief(d,a,front-.018,z+.418,w*.297,.416,.017,'d5b790')
                d.panel(a,front-.019,z+.289,w*.297-.174,.258,'d9bf9c',5)
            d.panel(x,front-.021,z+.82,w-.096,.029,'a8694c',5)
        lower=z+.98
        upper=z+pitch-.143
        if rear:
            for sign,u in ((-1,left),(1,right)):
                s.box(u,front*.5,z-.137,.109,depth,1.11,panel,ZINC,59)
                if not open_air:
                    s.face([(u,front+.01,lower),(u,0,lower),(u,0,upper),(u,front+.01,upper)],
                           rng.choice(('65727a','6a767c','556671')),14)
                    d.box(u,front*.5,lower,.051,.054,upper-lower,'c7c9bf',FRAME,11)
                    d.box(u,front*.5,upper-.059,.075,depth,.063,'d2cebd',FRAME,59)
            if open_air:
                s.box(x,front*.5,z-.139,w,depth,.111,'807a6c',5,63)
                for h in (1.059,1.205):
                    s.box(x,front+.07,z+h,w,.051,.045,IRON,19)
                    for u in (left,right):s.box(u,front*.5,z+h,.039,depth,.047,IRON,19)
                for j in range(6):
                    d.box(left+(j+.5)*w/6,front+.07,z+.847,.029,.023,.367,IRON,19,11)
                s.panel(x,-.015,z+.118,w*.524,2.229,WHITE,12,rng.choice((35,44,45,47)))
                _frame(d,x,-.052,z+.113,w*.53,2.24,.054,.078,IVORY)
                continue
        for side in (-1,1):
            # Both halves use the atlas family with three broad lights.
            # Occasional narrow two-light replacements survive in the court.
            centre=x+side*w*.25
            tile=rng.randint(32,63) if not rear or rng.random()<.44 else rng.randrange(32)
            trim='e0ddd1' if tile%17!=3 else '926f55'
            y=front+.048
            s.panel(centre,y,lower,w*.5,upper-lower,WHITE,12,tile)
            splits=(.333,.667) if tile>=32 else ((.58,) if tile%2==0 else (.427,))
            for u in splits:
                a=centre+(u-.5)*w*.5
                d.box(a,y-.045,lower,.068,.092,upper-lower,trim,FRAME,11)
            if tile%6==1:
                d.box(centre,y-.047,lower+.774*(upper-lower)-.021,w*.5,.089,.048,trim,FRAME,49)
            d.box(centre,y-.044,lower,w*.5,.109,.053,trim,FRAME,49)
            d.box(centre,y-.039,upper-.054,w*.5,.089,.055,trim,FRAME,49)
        for u in (left+.024,x,right-.024):
            s.box(u,front+.018,lower,.074,.118,upper-lower,'d6d6ca',FRAME,11)
        if rear:
            s.box(x,front*.5,upper,w+.03,depth,.103,'a49c8c',5,59)
    s.box(x,front*.5,H-.153,w+.156,depth+.219,.133,'888881',19)
    d.box(x,front-.111,H-.173,w+.139,.022,.062,'747570',19,59)


def _ac(s,d,x,z,depth=0):
    """External split unit at the brick pier shown in the street panorama."""
    w=.664 if depth else .789
    a=x-.109
    s.box(x,-depth-.214,z,w,.371,.519,'d2d0c1',FRAME,59)
    s.panel(x+w*.318,-depth-.401,z+.17,w*.218,.161,'455f81',FRAME)
    d.tube((a,-depth-.397,z+.258),(a,-depth-.418,z+.258),.204,'686e66',19,14,caps=True)
    for j in range(-4,5):
        d.box(a,-depth-.425,z+.253+j*.043,.397-.04*abs(j),.02,.011,'afb1a5',FRAME,49)
    for k in (-1,1):
        d.box(x+k*w*.339,-depth-.188,z-.057,.047,.427,.064,'858b86',19,59)
        d.box(x+k*w*.339,-depth-.037,z-.42,.057,.093,.417,'8c9089',19,59)
    d.tube((x+w*.466,-depth-.253,z+.228),(x+w*.559,-depth-.086,z+.18),.026,'c5c5bc',FRAME,5)
    d.tube((x+w*.559,-depth-.086,z+.18),(x+w*.423,-depth+.018,z-.195),.026,'c5c5bc',FRAME,5)


def _residence(s,d,b,H):
    rng=Random(b['id'])
    num=0
    for k,L in _edges(s,d,b):
        wall='cab184'
        _kerb(s,d,L,H,'ac4836',.715,'b59d75',.204)
        holes=[]
        def light(x,z,w,h):
            tile=rng.randrange(32)+(32 if w>1.78 else 0)
            tone='96775e' if tile%17==3 else rng.choice(('d9d9cc','e3dfd4','cac6ba'))
            _window(s,d,x,z,w,h,tile,0,tone,'bfac88')
            holes.append((x-w*.5,z,x+w*.5,z+h))
            s.panel(x,-.009,z+h+.016,w+.226,.139,'c1ab83',6)
        if k in (1,3,4,6):
            rear=k in (3,4)
            sections=round(L/18.27)
            pitch=L/sections
            for j in range(sections):
                x=(j+.5)*pitch
                if rear:
                    _door(s,d,x,num)
                    num+=1
                    for level in range(1,5):light(x,.95+level*2.848,1.278,1.441)
                    for sign in (-1,1):
                        bx=x+sign*pitch*.328
                        _loggia(s,d,bx,pitch*.269,True,j%2==1,rng)
                        light(bx,1.419,1.887,1.424)
                        for level in range(5):
                            light(x+sign*pitch*.143,1.412+level*2.848,1.295,1.423)
                    # Low heads over stair cores and paired vent stacks.
                    _hood(s,d,x,1.59,H,2.28,2.61,.91)
                    _vent(s,d,x-.62,2.15,H+.986,.126,.566)
                    for sign in (-1,1):_hood(s,d,x+sign*2.26,5.541,H,1.116,.894,.471)
                else:
                    # In the close 2025 view from the footpath the last
                    # window bank starts beyond a deep masonry return. A
                    # narrower face here leaves room for the condenser.
                    observed=k==6 and j==sections-1
                    partition=pitch*.011+.162
                    for sign in (-1,1):
                        inward=.621 if observed and sign<0 else 0.
                        end=pitch*.3225-inward
                        half=partition*.5
                        _loggia(s,d,x+sign*(end+half)*.5,end-half,False,False,rng)
                        if inward:
                            s.box(x-end-inward*.5,-.612,.573,inward+.003,1.255,14.382,wall,6,27)
                            s.box(x-end-inward*.5,-.618,-.4,inward+.007,1.265,.975,'a34b39',5,11)
                        # Small paired casements on the return beside the
                        # compressor are narrower than the room windows.
                        narrow=observed and sign<0
                        for level in range(5):
                            light(x+sign*pitch*(.388 if narrow else .407),
                                  1.463+level*2.848,.879 if narrow else 1.599,1.434)
                    # Narrow brick partition between the two front stacks.
                    s.box(x,-.655,.576,partition+.023,1.346,14.398,'c7ae82',6,27)
                    s.box(x,-.657,-.395,partition+.029,1.357,.977,'aa4f37',5,11)
                    if observed:
                        _ac(s,d,x-pitch*.3225+.309,2.817,1.2395)
                    elif (k==1 and j==1) or (k==6 and j==0):
                        _ac(s,d,x-pitch*.355,3.212 if k==1 else 6.031)
                    if j%2:_vent(s,d,x+.873,5.734,H,.089,.55)
                _drain(s,d,x-pitch*.484,H)
                if rear:
                    d.tube((x-pitch*.421,-.032,3.254),(x+pitch*.422,-.032,3.296),.018,'655d51',19,5)
                # Small ventilation grille and intermittent patch below grade.
                for sign in (-1,1):
                    u=x+sign*pitch*(.398 if not rear else .183)
                    s.panel(u,-.018,.247,.526,.283,'6d6256',19)
                    _frame(d,u,-.038,.224,.566,.323,.027,.061,'826150',19)
                    for m in range(-2,3):d.panel(u,-.052,.38+m*.049,.498,.021,'987355',19)
        elif L>9:
            _drain(s,d,.228,H)
            s.panel(L*.5,-.017,H-.847,L,.629,'cdb88f',6)
            if k==2:_sign(s,d,1.496,-.054,2.934,1.573,.39,86)
            if k==5:_gable24(s,d,L)
            if k==0:_ac(s,d,L*.514,2.819)
            # Changes in the bond extend around the outer corners.
            for rise in (3.541,6.388,9.235,12.083):
                s.panel(L*.5,-.008,rise,L,.083,'c0a478',6)
        _wall(s,L,.715,H,wall,6,holes)


def _label(s,d,x,y,z,text):
    """Narrow painted stencils for the two identifiers in the map tags."""
    w=.188*len(text)+.158
    s.box(x,(y-.017)*.5,z,w,-y+.019,.377,'d7d4be',ENAMEL,59)
    # Three rows of strokes in an original condensed industrial alphabet.
    segments=(((0,2),(1,2)),((1,2),(1,1)),((1,1),(1,0)),((0,0),(1,0)),
              ((0,0),(0,1)),((0,1),(0,2)),((0,1),(1,1)),((.5,2),(.5,0)))
    chars={'Т':'07','Г':'045','П':'01245','Р':'01546',
           '-':'6','4':'5612','6':'023456','8':'0123456','9':'012356'}
    for j,c in enumerate(text):
        u=x+.188*(j-(len(text)-1)*.5)
        for part in chars[c]:
            (a,h),(b,t)=segments[int(part)]
            s.panel(u+.059*(a+b-1),y-.021,z+.071+.115*min(t,h)-.012,
                    .118*abs(b-a)+.024,.115*abs(h-t)+.024,'3c484c',0)
    for q in (-1,1):
        d.tube((x+q*(w*.5-.047),y-.021,z+.189),(x+q*(w*.5-.047),y-.033,z+.189),
               .012,'777a6f',19,6,caps=True)


def _shutter(s,d,x,z,w,h,tone='878a85'):
    """A dark recess with a raised steel perimeter and individually folded blades."""
    s.box(x,-.011,z,w,.068,h,'3d4644',19,11)
    _frame(s,x,-.065,z-.029,w+.076,h+.058,.041,.088,tone,ENAMEL)
    n=max(3,round((h-.027)/.108))
    for j in range(n):
        zz=z+.019+j*(h-.034)/n
        d.face([(x-w*.49,-.119,zz),(x+w*.49,-.119,zz),
                (x+w*.49,-.055,zz+.075),(x-w*.49,-.055,zz+.075)],tone,19)
        d.panel(x,-.119,zz-.012,.98*w,.014,'757a74',19)
    if w>1.21:d.box(x,-.103,z,.041,.045,h,'636865',19,11)


def _steel(s,d,x,w,h,tone,power=False):
    """Metal leaf, rolled margin, fixed lintel and a small concrete threshold.
    All substantial parts stay within the collision radius of the old wall."""
    if power:import details
    z=.134
    s.box(x,-.077,-.272,w+.127,.327,z+.272,'89897e',5,27)
    s.box(x,-.025,z+h+.022,w+.462,.154,.172,'a39f91',5,59)
    s.box(x,-.039,z,w+.108,.149,h+.026,'343e3c',19,59)
    _frame(s,x,-.097,z-.021,w+.145,h+.079,.059,.098,'5e655f',ENAMEL)
    n=2 if w>1.45 else 1
    for j in range(n):
        cx=x+w*(j-.5*(n-1))/n
        shade=_scale(tone,1. if j==0 else .954)
        s.box(cx,-.119,z+.023,w/n-.014,.052,h-.037,shade,ENAMEL,27)
        if w>2.5:
            s.panel(cx,-.149,z+.094,w/n-.123,h-.185,shade,ZINC)
        _frame(d,cx,-.154,z+.056,w/n-.043,h-.111,.029,.024,shade,ENAMEL)
        d.panel(cx,-.169,z+.067,w/n-.061,.175,_scale(tone,.863),ENAMEL)
        u=x+(-1 if j==0 else 1)*w*.493
        for zz in (.289,h*.534,h-.338):
            d.box(u,-.163,z+zz-.026,.128,.034,.074,'686e68',ENAMEL,27)
            d.tube((u,-.187,z+zz-.055),(u,-.187,z+zz+.079),.022,'505955',19,6,caps=True)
        if power:
            details.warning(d,cx,-.168,z+1.541)
            d.panel(cx,-.171,z+1.92,.245,.117,'ccc8b7',ENAMEL)
            d.panel(cx,-.176,z+1.965,.183,.031,'49595e',0)
    if n==2:s.box(x,-.157,z+.01,.036,.041,h-.014,'49524f',ENAMEL,59)
    u=x+.093 if n==2 else x+w*.385
    s.box(u,-.174,z+.956,.096,.061,.195,'444c49',19,59)
    d.box(u+.047,-.212,z+1.064,.186,.054,.037,'8d8b80',19,59)
    d.tube((u,-.216,z+.987),(u,-.225,z+.987),.016,'292e30',19,6,caps=True)


def _light(s,d,x,z):
    s.box(x,-.073,z,.231,.132,.157,'65685f',19,59)
    d.box(x,-.13,z+.018,.176,.107,.117,'e3dcc2',16,59)
    for i in (-1,0,1):d.box(x+i*.056,-.188,z+.01,.011,.019,.131,'676a62',19,11)
    d.box(x,-.078,z+.147,.277,.244,.029,'747970',19,59)


def _repair(s,d,x,z,w,rng,c):
    """Shallow pointing patches with broken vertical edges. The shader supplies
    mortar, aggregate, streaking and the darker band at ground level."""
    for j in range(3):
        left=x-w*.5+.26*rng.randrange(0,2)
        right=x+w*.5-.13*rng.randrange(0,3)
        _patch(d,left,right,z+j*.166,z+(j+1)*.166,-.006,_scale(c,rng.uniform(.946,1.052)),6)


def _yard(s,d,b,H):
    """Lebedevskaya 26. The end in the two entrance views is the north
    return, higher than the long roof. See schools_evidence.md for the fit."""
    rng=Random(b['id'])
    for k,L in _edges(s,d,b):
        red='a9604b'
        _kerb(s,d,L,H,'70544a',.233,red,.125)
        _wall(s,L,.233,H,red,6)
        s.box(L*.5,-.041,H-.102,L+.052,.21,.121,'827872',5,59)
        if k==3:
            # Deep, dark coping with visible turns on the two parapet ends.
            s.box(L*.5,.09,H-.013,L+.102,.302,.792,red,6,27)
            s.box(L*.5,.087,H+.757,L+.283,.423,.071,'564e48',19,63)
            for j in range(5):
                x=L*(j+.5)/5
                d.box(x,-.123,H+.724,L/5-.016,.026,.067,'665f58',19,59)
            for x in (.041,L-.041):
                for j in range(4):
                    d.box(x,.012,H+.148+j*.156,.176 if j%2 else .143,
                          .236,.071,'8a4e3b' if j%2 else '9a553f',6,27)
            # Three grey covers below the brickwork, with a darker backing board.
            x=1.714
            s.box(x,-.058,.872,1.229,.142,.852,'737b79',CAST,59)
            for j in range(3):
                cx=x+(j-1)*.394
                s.box(cx,-.141,.914,.348,.131,.789,'909a99',CAST,59)
                d.box(cx,-.152,1.687,.362,.159,.052,'a5aca7',19,59)
                d.box(cx,-.212,.949,.318,.016,.06,'707877',19,59)
            _repair(s,d,L*.717,.344,1.26,rng,'9a5744')
        elif k==2:
            for j in range(5):
                x=(j+.5)*L/5
                _steel(s,d,x,3.083,2.37,('616a67','687773','776f60','61736e','5c6b6c')[j])
                if j%2==0:_light(s,d,x,2.755)
            for a in (.212,.604):_drain(s,d,L*a,H)
            # The two elongated roof features are about 10 and 6.5 m
            # from the high end in both 2016 and 2025.
            for u,v in ((L-10.05,2.09),(L-6.45,4.86)):
                _hood(s,d,u,v,H,.582,1.674,.431)
        else:
            if k==1:_steel(s,d,2.16,1.166,2.191,'66675e')
            for j in range(2 if k==1 else 4):
                _shutter(s,d,(j+.5)*L/(2 if k==1 else 4),2.419,1.119,.389,'817166')
            if k==0:
                for j in range(5):
                    _repair(s,d,(j+.5)*L/5,.336+(.166 if j==1 else 0),1.451,rng,'975847')
                _drain(s,d,L-.346,H)


def _transformer(s,d,b,H):
    """ТП-849. Use the corresponding numbered local TП-848 as a typology
    reference only. Three door widths face the Leskova service lane."""
    rng=Random(b['id'])
    for k,L in _edges(s,d,b):
        brick='c5bca7'
        _kerb(s,d,L,H,'817b70',.357,brick,.073)
        _wall(s,L,.357,H,brick,6)
        s.box(L*.5,-.026,H-.278,L+.096,.223,.188,'aaa498',5,59)
        for x in (.145,L-.145):s.box(x,-.031,.358,.287,.081,H-.646,brick,6,11)
        if k==2:
            for x,w,c in ((1.683,1.641,'889aa5'),(4.644,2.092,'95a6ad'),(7.801,1.835,'81939e')):
                _steel(s,d,x,w,2.407,c,True)
            _shutter(s,d,1.684,2.886,1.442,.557)
            _shutter(s,d,4.644,2.861,1.881,.653)
            _label(s,d,7.821,-.044,3.033,'ТП-849')
            _light(s,d,6.19,2.838)
            for x,z in ((2.962,2.907),(5.943,3.492)):
                d.tube((x,-.079,.215),(x,-.079,z),.033,'46463f',19,6)
                d.tube((x,-.079,z),(x+.427,-.079,z),.033,'46463f',19,6)
                d.tube((x+.427,-.079,z),(x+.427,-.079,H-.235),.033,'46463f',19,6)
        elif k in (0,3):
            for a in (.246,.754):_shutter(s,d,a*L,2.792,1.383,.674,'758282')
            _repair(s,d,L*.46,.484,1.874,rng,'bbb09b')
        else:
            _steel(s,d,L*.525,1.275,2.252,'778a92',True)
            _shutter(s,d,L*.525,2.826,1.194,.573)
            _vent(s,d,L*.52,2.107,H,.104,.472)


def _gas(s,d,b,H):
    """Low utility at the far corner of the courtyard, marked ГРП-68."""
    rng=Random(b['id'])
    pipe='caa04c'
    for k,L in _edges(s,d,b):
        _kerb(s,d,L,H,'837f76',.392,'c9c4af',.124)
        _wall(s,L,.392,H,'e1ded2',6)
        s.box(L*.5,-.021,H-.241,L+.025,.157,.197,'c6c0a9',5,59)
        if k==0:
            # Seen across the gate. The lane-facing wall has a single
            # dark upper rectangle. The steel access is on the far side.
            x=L*.571
            _shutter(s,d,x,1.719,1.67,1.324,'484a44')
            s.box(x,-.077,1.642,1.892,.199,.101,'8a887d',19,59)
            _label(s,d,x,-.049,1.164,'ГРП-68')
            _repair(s,d,L*.238,.697,1.615,rng,'d8d3bf')
            for u in (x-.578,x+.578):
                d.box(u,-.104,1.734,.041,.081,1.287,'5e5b53',19,11)
            _vent(s,d,L*.67,3.14,H,.128,.703)
            _vent(s,d,L*.72,1.51,H,.067,.448)
        elif k==2:
            _steel(s,d,L*.674,1.469,2.185,'7c7464')
            _light(s,d,L*.674,2.716)
            _shutter(s,d,L*.296,2.595,1.182,.724,'97876e')
        else:
            _repair(s,d,L*.482,1.161,2.377,rng,'d7d1bf')
            _shutter(s,d,L*.236,2.868,1.065,.566,'8d877b')
            _shutter(s,d,L*.741,2.841,1.064,.597,'928575')
            # Short runs of yellow exterior service pipe and weathered clamps.
            for a,c in [((.317,.029,.607),(.317,-.143,.607)),
                        ((.317,-.143,.607),(.317,-.143,1.899)),
                        ((.317,-.143,1.899),(L-.553,-.143,1.899)),
                        ((L-.553,-.143,1.899),(L-.553,.047,1.899))]:
                s.tube(a,c,.072,pipe,ENAMEL,8,caps=True)
            for u in (1.421,L*.501,L-1.04):
                d.tube((u-.017,-.143,1.899),(u+.017,-.143,1.899),.087,'6b6450',19,8)
                d.box(u,-.083,1.796,.063,.147,.167,'746953',19,11)
            for u in (1.981,2.041):
                d.tube((u,-.143,1.899),(u+.033,-.143,1.899),.105,pipe,ENAMEL,9,caps=True)


def _workshop(s,d,b,H):
    """The long brown-roofed block south of the two Leskova slabs.
    High windows, wide double leaves, vent screens and brick piers."""
    rng=Random(b['id'])
    for k,L in _edges(s,d,b):
        holes=[]
        _kerb(s,d,L,H,'7b7063',.469,'aa765b',.082)
        s.box(L*.5,-.015,H-.28,L+.16,.242,.197,'8e8171',5,59)
        brick='bb8d72'
        if k in (1,3):
            for j in range(6):
                x=(j+.5)*L/6
                if k==3 and j in (0,4):
                    _steel(s,d,x,2.947 if j==0 else 2.236,2.81,'6c7570' if j==0 else '7d7f77')
                    _light(s,d,x,3.311)
                elif k==1 and j in (1,4):
                    _shutter(s,d,x,2.056,2.433,.951,'776b60')
                else:
                    w,h,z=2.406,1.279,1.826
                    holes.append((x-w*.5,z,x+w*.5,z+h))
                    _window(s,d,x,z,w,h,rng.choice((37,43,55,61)),0,'bdb8a7','98826e')
                    for q in range(-4,5):
                        d.box(x+.26*q,-.045,z-.034,.015,.018,h+.068,'65655e',19,11)
                    for t in (z+.257,z+h-.256):
                        d.box(x,-.052,t,w+.064,.029,.021,'646557',19,49)
                if j:
                    s.box(j*L/6,-.055,.483,.316,.163,H-.777,'b5886d',6,11)
            for a in (.013,.987):_drain(s,d,L*a,H)
            # The 2021 and 2025 views show a continuous brown roof
            # across the centre. No large row of rooftop plant is visible.
        elif k==0:
            _steel(s,d,L*.325,1.385,2.267,'666f6e')
            _light(s,d,L*.325,2.852)
            _shutter(s,d,L*.75,2.169,2.73,.945,'8d8a7b')
        else:
            _shutter(s,d,L*.224,2.344,1.534,.85,'84766b')
            _shutter(s,d,L*.769,2.359,1.517,.816,'847265')
            for i in (1,2):_vent(s,d,L*.584,1.954+i*.651,H,.105,.556)
            _repair(s,d,L*.447,.829,2.876,rng,'ab826a')
        _wall(s,L,.469,H,brick,6,holes)


def _small_block(s,d,b,H):
    # Keep the original deck, and share the built volumes with the browser.
    from leskova23a import build
    build(s,d,b,H,True)


def retrofit(b,p,uv,col,norm,offsets,starts,tri,base,kit):
    """Rebuild the seven facades and preserve each raw deck exactly.

    Ordinary models still go through the supplied base path if the module
    is called independently on a wider selection.
    """
    if b['id'] not in IDS:return base(b,p,uv,col,norm,offsets,starts,tri)
    s,d=kit['Form'](),kit['Form']()
    H=_deck(s,b,p,col,norm,offsets,starts,tri)
    models={95867592:_transformer,95867595:_nursery,95867617:_workshop,95867666:_yard,
            95867673:_residence,109830384:_gas,432077750:_small_block}
    models[b['id']](s,d,b,H)
    return s,d
