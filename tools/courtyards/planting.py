"""Low growth to complement the project's canopy and meadow.

The shrub masses use the project's branch atlas. Leaf ribbons, flowers and
root skirts are modelled individually. They never change the trunk survey.
"""
from math import sin, cos, pi, sqrt
from random import Random
from mathutils import Vector

def leaf_uv(n):
    x,y=n%2,n//2
    return [((x+u)*.5,(y+v)*.5)for u,v in [(.021,.021),(.979,.021),(.979,.979),(.021,.979)]]

def shrub(f,n):
    rng=Random(114+n)
    # Short, spreading privet, leggy spirea and dense broad-leaf shrub.
    a,b,h=[(.64,.54,.83),(.581,.52,.617),(.476,.446,.99)][n]
    for i in range(7):
        t=i*2.4
        v=Vector((a*.663*cos(t),b*.639*sin(t),h*rng.uniform(.515,.903)))
        f.tube((.063*cos(t),.063*sin(t),-.19),v,.013,'655844',8,4,.005)
    for i in range(23):
        t=i*2.3999
        z=.12+.848*i/22
        r=sqrt(max(0,1-((z-.481)*1.69)**2))
        u=.692*r*rng.uniform(.83,1.1)
        p=Vector((a*u*cos(t),b*u*sin(t),max(h*.279,z*h)))
        bend=rng.uniform(.016,.178)
        w=rng.uniform(.239,.408)
        right=Vector((-w*sin(t),w*cos(t),.044*sin(7.*t)))
        up=Vector((-bend*cos(t),-bend*sin(t),rng.uniform(.206,.335)))
        value=min(255,round(142+z*101+rng.uniform(-18,17)))
        rgb=(value,int(value*(.977 if n==1 else .934)),round(value*(.742 if n==0 else .862)))
        f.face([p-right-up,p+right-up,p+right+up,p-right+up],rgb,10,leaf_uv((i+n)%4))
    # Distinct younger leaves silhouette the crown close to the camera.
    for i in range(19):
        t=rng.random()*2*pi
        z=rng.uniform(.52,.97)
        p=Vector((a*.788*cos(t)*(1.2-z*.42),b*.754*sin(t)*(1.2-z*.42),z*h))
        u=Vector((.113*cos(t),.113*sin(t),.055*rng.random()))
        v=Vector((-.033*sin(t),.033*cos(t),.012))
        f.face([p,p+u*.48+v,p+u,p+u*.47-v],rng.choice(['678246','637d3a','769245','506939']),17,
               [(0,0),(.5,.5),(1,1),(.5,.5)])

def leaves(f,rng,count,base,reach,height):
    for i in range(count):
        u=rng.uniform(0,pi*2)
        a=Vector((cos(u),sin(u),0))
        w=rng.uniform(.005,.025)
        b=Vector((-sin(u)*w,cos(u)*w,0))
        c=Vector(base)+a*rng.uniform(.016,.106)
        h=height*rng.uniform(.493,1.1)
        r=reach*rng.uniform(.291,1.242)
        middle=c+a*(r*.378)+Vector((0,0,h*.73))
        tip=c+a*r+Vector((0,0,h))
        f.gradient([c-b*.47,c+b*.47,middle+b,middle-b],['44502e','44502e','7f9345','758f42'],17,
                   [(0,0),(1,0),(1,.5),(0,.5)])
        f.gradient([middle-b,middle+b,tip],['758f42','7f9345',rng.choice(['abb467','94a256','829245'])],17,
                   [(0,.5),(1,.5),(.5,1)])

def sedge(f):
    rng=Random(235)
    leaves(f,rng,13,(0,0,-.042),.199,.252)
    leaves(f,rng,7,(.11,.068,-.061),.124,.203)
    for i in range(3):
        x=rng.uniform(-.126,.149)
        y=rng.uniform(-.08,.096)
        z=rng.uniform(.183,.357)
        f.face([(0,0,-.044),(.006,0,-.044),(x+.004,y,z),(x,y,z)],'908957',17,[(0,0),(1,0),(1,1),(0,1)])
        f.face([(x-.008,y,z-.011),(x+.009,y,z-.009),(x+.014,y+.004,z+.083)],'aa9866',17,[(0,0),(1,0),(.5,1)])

def flowers(f,n):
    # A restrained perennial border. Short flowering heads in uneven clusters.
    rng=Random(921+n)
    leaves(f,rng,17,(0,0,-.041),.169,.243)
    bright=['d5cdad','cc8135','966285'][n]
    mid=['c2b678','c56527','b07c99'][n]
    for j in range([8,6,6][n]):
        a=j*2.4
        p=Vector((.128*cos(a),.157*sin(a),rng.uniform(.218,.385)))
        f.tube((0,0,-.039),p,.0036,'617336',17,3,.0024)
        axis=Vector((-.019*sin(a),.019*cos(a),.007))
        along=Vector((.023*cos(a),.023*sin(a),.019))
        f.face([p-axis,p+along,p+axis,p-along],bright,19)
        for k in range(6):
            v=2*pi*k/6
            e=Vector((cos(v),sin(v),rng.uniform(-.466,.533)))*(.034 if n==1 else .028)
            u=Vector((-sin(v),cos(v),.327))*.0123
            f.face([p,p+e*.76+u,p+e*1.19,p+e*.77-u],bright if k%2 else mid,19)
        f.tube(p,p+Vector((0,0,.011)),.011,'d9ac49'if n!=1 else '83441d',19,5,.0075,True)

def roots(f):
    rng=Random(119)
    # Small ridges continue out of the existing trunk into a dark root skirt.
    for i in range(7):
        t=i*2*pi/7+rng.uniform(-.22,.16)
        x,y=cos(t),sin(t)
        s=rng.uniform(.32,.695)
        a=Vector((x*.076,y*.076,.181))
        b=Vector((x*s*.54,y*s*.54,.043))
        c=Vector((x*s,y*s,-.053))
        f.tube(a,b,.059,'6c5d46',8,6,.049)
        f.tube(b,c,.05,'675441',8,6,.018,True)
    leaves(f,rng,10,(.139,-.06,-.041),.24,.207)
