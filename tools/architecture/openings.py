"""Resolve real window returns in the brick courtyard shells.

The source model has continuous wall planes, a dark rectangle and glazing
6 cm proud of the brick. Intersect the rectangular wall and accent planes
with each existing window, keep its UVs and close the opening with a jamb,
head, sill and pane. Projecting loggias keep their original surfaces.
"""
import math
import numpy as np

DEPTH=.171


def subtract(rect,hole):
    x,y,X,Y=rect
    a,b,A,B=hole
    l,r=max(x,a),min(X,A)
    lo,hi=max(y,b),min(Y,B)
    if l>=r or lo>=hi:
        yield rect
        return
    if y<lo-.0002:yield x,y,X,lo
    if hi<Y-.0002:yield x,hi,X,Y
    if x<l-.0002:yield x,lo,l,hi
    if r<X-.0002:yield r,lo,X,hi


def rectangles(v,uv,holes):
    """Subtract in the plane, preserving the original directions and UVs."""
    w=math.dist(v[0],v[1])
    h=v[3,2]-v[0,2]
    parts=[(0.,0.,w,h)]
    for hole in sorted(holes,key=lambda b:b[1]):
        parts=[child for b in parts for child in subtract(b,hole)]
    def position(q,x,y):return q[0]+(q[1]-q[0])*(x/w)+(q[3]-q[0])*(y/h)
    for a,b,A,B in parts:
        def quad(q):
            return np.asarray([position(q,x,y) for x,y in ((a,b),(A,b),(A,B),(a,B))])
        yield quad(v),quad(uv)


def cut(s,p,col,offsets):
    """Find apertures that overlap a full wall module. Work with all
    layers of a plane, including facing brick and repairs around a stair.
    """
    start=offsets[:-1]
    first=col[start]
    kinds=first[:,3]
    edge=p[start+1]-p[start]
    height=p[start+2,2]-p[start,2]
    width=np.linalg.norm(edge[:,:2],axis=1)
    vertical=(np.diff(offsets)==4)&(np.abs(edge[:,2])<.0002)&(height>.21)&(width>.115)
    window=vertical&(kinds==12)&np.roll((kinds==5)&(first[:,0]==100)&(first[:,1]==96),1)
    panels=np.flatnonzero(vertical&np.isin(kinds,[5,6])&(first[:,0]!=100))
    wall=p[start[panels]]
    tangent=edge[panels,:2]/width[panels,None]
    inward=tangent[:,::-1]*[-1.,1.]
    cuts={}
    s.openings=[]
    # Positions for glazing and backing move together. The recess closes
    # every cut back to the original structural plane.
    for face in np.flatnonzero(window):
        i=int(start[face])
        a=p[i].copy()
        w,h=width[face],height[face]
        axis=edge[face,:2]/w
        delta=a-wall
        inside=-np.sum(delta[:,:2]*inward,axis=1)
        u=np.sum(delta[:,:2]*tangent,axis=1)
        v=delta[:,2]
        match=(tangent@axis>.999999)&(inside>.004)&(inside<DEPTH-.008)
        match&=(u<width[panels]-.002)&(u+w>.002)&(v<height[panels]-.002)&(v+h>.002)
        whole=match&(u>=-.001)&(v>=-.001)&(u+w<=width[panels]+.001)&(v+h<=height[panels]+.001)
        if not whole.any():continue
        for j in np.flatnonzero(match):
            cuts.setdefault(panels[j],[]).append((u[j],v[j],u[j]+w,v[j]+h))
        s.frame(*a[:2],math.atan2(axis[1],axis[0]),a[2])
        s.openings.append((a,axis,w,h))
        sill='b3b1a4'
        s.face([(0,0,0),(0,DEPTH,0),(0,DEPTH,h),(0,0,h)],'aba99f',5)
        s.face([(w,DEPTH,0),(w,0,0),(w,0,h),(w,DEPTH,h)],'b6b4aa',5)
        s.face([(0,0,h),(0,DEPTH,h),(w,DEPTH,h),(w,0,h)],'989588',5)
        s.face([(-.016,-.119,-.011),(w+.016,-.119,-.011),(w,DEPTH,0),(0,DEPTH,0)],sill,19)
        for f in (face-1,face):
            p[start[f]:offsets[f+1],:2]+=DEPTH*np.asarray([-axis[1],axis[0]])
    return cuts


def splay(b,p,offsets):
    """One outside light of each avenue loggia turns back to the wall.
    Return two subfaces only where a source polygon crosses a fold.
    """
    a,e=b['outline'][:2]
    length=math.dist(a,e)
    direction=(np.asarray(e)-a)/length
    transform=np.array([[direction[0],-direction[1]],[direction[1],direction[0]]])
    q=(p[:,:2]-a)@transform
    x,y=q.T
    first=offsets[:-1]
    folds={}
    for sign in (1,-1):
        u=(x if sign==1 else length-x)-length*.234
        projection=length*.149
        hinge=projection*.2
        test=(u>=-.046)&(u<=projection+.046)&(y>-.698)&(y<.061)
        included=np.logical_and.reduceat(test,first)&(np.minimum.reduceat(y,first)<-.388)
        ends=np.minimum.reduceat(u,first)<hinge
        for f in np.flatnonzero(included&ends):
            dist=u[first[f]:offsets[f+1]]-hinge
            dist[abs(dist)<.0001]=0
            folds[f]=dist

    def reshape(index,v,t):
        distances=folds[index]
        source=np.column_stack((v,t,distances))
        faces=[]
        if min(distances)<-.0002 and max(distances)>.0002:
            for side in (-1,1):
                vertices=[]
                previous=source[-1]
                for cur in source:
                    if previous[-1]*cur[-1]<0:
                        vertices.append(previous+(cur-previous)*(-previous[-1]/(cur[-1]-previous[-1])))
                    if side*cur[-1]>=0:vertices.append(cur)
                    previous=cur
                if len(vertices)>=3:faces.append(np.asarray(vertices))
        else:faces.append(source)
        for q in faces:
            depth=(q[:,:2]-a)@transform[:,1]
            retract=.413*np.clip(-q[:,-1]/hinge,0,1)*np.clip(-depth/.46,0,1)
            q[:,:2]+=retract[:,None]*transform[:,1]
            yield q[:,:3],q[:,3:5].astype('<f4')
    return folds,reshape
