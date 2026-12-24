"""Leskova 21 from the flower shop. See flower_backdrop_references.md.

Register before courtyard_blocks in tools/bake.py. Both callbacks are loaded
before a mesh is made. The near survey and the collision ring remain shared.
"""


def backdrop_building(b):
    if b.get('id')!=169317900:
        return None
    from math import atan2, dist
    from random import Random

    # Work in the existing survey's wall axes. Front is local -y. The tower
    # is already a detailed asset, so preserve its windows and roof equipment
    # and change only the inner court, high above the player.
    outline=b['outline']
    source=courtyard_building(b)
    f=Form()
    axes={}
    for k in (11,13,15,16,18):
        a,e=outline[k],outline[(k+1)%len(outline)]
        w=dist(a,e)
        axes[k]=(a,(e[0]-a[0])/w,(e[1]-a[1])/w,w)

    def local(k,x,y,z):
        (ax,ay),u,v,_=axes[k]
        return ((x-ax)*u+(y-ay)*v,(y-ay)*u-(x-ax)*v)

    def inside(k,verts,start,end,depth):
        for pt in verts:
            x,y=local(k,*pt)
            if not (start<x<end and -depth<y<.022):
                return False
        return True

    rust=('bf745e','c87d66','bf755e','c77960')
    cream=('e0d9c3','dfd6bd','d8ceb5','dbcdb4')
    floors=17
    pitch=2.954
    frame_h=.63
    centre=axes[18][3]*.875
    for ids,ink,tag in zip(source.faces,source.colors,source.tags):
        vertices=[source.verts[j] for j in ids]
        low=min(pt[2] for pt in vertices)
        high=max(pt[2] for pt in vertices)
        if low>3.38:
            # The third stack is by the recess on wall 18. The old second
            # stack at its opposite end belongs to wall 15 above the canopy.
            if inside(18,vertices,centre-2.19,centre+2.19,1.42):
                continue
            # Retain all three ground-floor lights, including the one used
            # for the detailed entrance. The upper floors get balcony doors.
            if inside(15,vertices,1.24,7.39,.24) and high<50.81:
                continue
            if tag==6 and abs(high-low-1.122)<.001:
                if (inside(11,vertices,6.58,13.56,1.36) or
                        inside(18,vertices,6.02,10.789,1.36)):
                    level=round((low+.13-frame_h)/pitch)
                    ink=(rust if level>=8 else cream)[level%4]
            if tag==19 and abs(high-low-.069)<.001 and (
                    inside(11,vertices,6.58,13.56,1.36) or
                    inside(18,vertices,6.02,10.789,1.36)):
                ink='a35640'

        if tag==6 and high-low>52 and len(ids)==4:
            k=next((i for i in axes if dist(vertices[0][:2],outline[i])<.002),None)
            if k is not None:
                # Put seams between storeys. Each window still lies entirely
                # on a planar brick face for the architecture opening pass.
                (ax,ay),u,v,w=axes[k]
                f.frame(ax,ay,atan2(v,u))
                for z,t,c in ((low,30.17,'dac383'),(30.17,50.848,'e2dbcb'),
                              (50.848,high,'d3b366')):
                    f.panel(w*.5,0,z,w,t-z,c,6)
                f.frame()
                continue
        f.face(vertices,ink,tag,[source.uv[j] for j in ids])

    # Keep the middle bay inside its own 8.64 m wall. The neighbouring white
    # loggia on wall 16 remains in place. The first slab starts at +3.434 m.
    (ax,ay),u,v,L=axes[15]
    f.frame(ax,ay,atan2(v,u))
    palette=[(rust if level>=8 else cream)[level%4] for level in range(floors)]
    ct_bay(f,Random(169317900),L*.5,5.86,floors,pitch,palette,1.23,'arc',
           first=1,glass_sides=True,openings=(2,3,5,6,9,10,13,14,16))
    f.box(L*.5,-.41,50.924,5.86,.819,1.87,'d3b366',6,27)
    f.frame()
    return f
