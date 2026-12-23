"""Bake contact between the surveyed roof planes and their equipment.

Preserving the original deck tessellation keeps the landing surfaces and
horizontal collision index stable. Pack only the upward membrane surfaces.
UVs also carry the scale needed to align felt rolls across triangle edges.
"""
import math
import struct
import zlib
import numpy as np
from mathutils import Vector

TAR, DECK = 34, 39
SIZE=2048
METRES=320   # keep in sync with Envelope.hlsl, 6.4 texels per metre
SCALE=SIZE/METRES

# Bottom left corner in virtual metres of each island. No wrap across levels.
ORIGINS={
    94511646: [(2,2)], 95867668: [(2,32)], 103101946: [(103,32)],
    94511642: [(2,62)], 95867646: [(52,62)], 95867660: [(2,82),(42,82),(87,82)],
    95867619: [(103,89)], 95867635: [(121,89)],
    938592047: [(2,105)], 938592048: [(13,105)], 938592049: [(22,105)]
}


def png(gray):
    """Store one linear channel. Blender's Python does not require Pillow."""
    def chunk(tag,body):
        return struct.pack('>I',len(body))+tag+body+struct.pack('>I',zlib.crc32(tag+body))
    rows=b''.join(b'\0'+row.tobytes() for row in gray[::-1])
    head=struct.pack('>2I5B',SIZE,SIZE,8,0,0,0,0)
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',head)+chunk(b'IDAT',zlib.compress(rows,9))+chunk(b'IEND',b'')


class Decks:
    def __init__(self):
        self.image=np.zeros((SIZE,SIZE),np.float32)
        self.claimed=np.zeros_like(self.image,bool)
        # Keep the first bake's coordinates so its pixels, roll joints and
        # AO are unchanged. Other horizontal decks are allocated on demand.
        self.boxes=[(0,0,1024,768)]

    def reserve(self,span):
        """Bottom-left first fit, including four texels of dilation and
        a guard pixel on every side for subpixel rounding. All coordinates
        here are pixels, independent of the building's position or pivot.
        """
        w,h=np.ceil(span*SCALE).astype(int)+10
        xs=sorted({1,*(x1 for _,_,x1,_ in self.boxes)})
        ys=sorted({1,*(y1 for _,_,_,y1 in self.boxes)})
        for y in ys:
            if y+h>=SIZE:break
            for x in xs:
                if x+w>=SIZE:break
                if any(x<r and x+w>l and y<t and y+h>b for l,b,r,t in self.boxes):continue
                self.boxes.append((x,y,x+w,y+h))
                return np.array((x+5,y+5))/SCALE
        raise ValueError(f'No space left in the {SIZE} px deck atlas for {w} x {h} px')

    def add(self,key,data,tree,rays):
        p,uv,col,n,tri=data
        active=(col[:,3]==TAR)&(n[:,2]>.999999)
        if key==94511646:active&=p[:,2]>20
        # Sloping roofs, upstands and small cappings keep their metric UVs.
        # The exported face loops do not share vertices across faces.
        if key not in ORIGINS:
            active[tri[np.ptp(p[tri,2],axis=1)>.00001].ravel()]=False
            if not active.any():return
        levels=np.unique(p[active,2])
        if key in ORIGINS:
            assert len(levels)==len(ORIGINS[key]),(key,levels)
        rays=max(6,min(32,rays//2))
        directions=[]
        for j in range(rays):
            r=math.sqrt((j+.5)/rays)
            phi=j*2.399963
            directions.append(Vector((r*math.cos(phi),r*math.sin(phi),math.sqrt(1-r*r))))
        def occlusion(pos):
            occ=0.
            pos=Vector(pos)
            pos.z+=.021
            for direction in directions:
                dist=tree.ray_cast(pos,direction,4.)[3]
                if dist is not None:occ+=(1.-.25*dist)/(1.+.42*dist)
            return 1.-.72*occ/rays
        for index,z in enumerate(levels):
            mask=active&(p[:,2]==z)
            origin=ORIGINS[key][index] if key in ORIGINS else self.reserve(np.ptp(uv[mask],axis=0))
            coords=(uv[mask]-uv[mask].min(axis=0)+origin)/METRES
            lower=np.floor(coords.min(axis=0)*SIZE).astype(int)-4
            upper=np.ceil(coords.max(axis=0)*SIZE).astype(int)+4
            assert np.min(lower)>0 and np.max(upper)<SIZE
            x,y=lower
            X,Y=upper
            if key in ORIGINS:assert X<=1024 and Y<=768,(key,X,Y)
            assert not self.claimed[y:Y,x:X].any(),(key,origin)
            self.claimed[y:Y,x:X]=True
            uv[mask]=coords
            col[mask,3]=DECK
            # Rasterize at texel centres in UV space, cast in building space.
            for indices in tri[mask[tri[:,0]]]:
                a,b,c=uv[indices]*SIZE-.5
                mat=np.stack((b-a,c-a),axis=1)
                if abs(np.linalg.det(mat))<1e-5:continue
                x0,y0=np.ceil(np.minimum.reduce((a,b,c))).astype(int)
                x1,y1=np.floor(np.maximum.reduce((a,b,c))).astype(int)
                yy,xx=np.mgrid[y0:y1+1,x0:x1+1]
                l,r=(np.linalg.inv(mat)@np.array([xx.ravel()-a[0],yy.ravel()-a[1]]))
                inside=(l>=0)&(r>=0)&(l+r<=1.)
                px=xx.ravel()[inside]
                py=yy.ravel()[inside]
                l,r=l[inside],r[inside]
                points=np.column_stack((1.-l-r,l,r))@p[indices]
                self.image[py,px]=list(map(occlusion,points.tolist()))

    def finish(self):
        image=self.image
        # Dilate the island edges before mip generation.
        for _ in range(4):
            total=np.zeros_like(image)
            count=np.zeros_like(image)
            for axis in (0,1):
                for step in (-1,1):
                    shift=np.roll(image,step,axis=axis)
                    total+=shift
                    count+=(shift!=0)
            image=np.where(image>0,image,total/np.maximum(1,count))
        return png(np.round(np.where(image>0,image,1.)*255).astype('uint8'))
