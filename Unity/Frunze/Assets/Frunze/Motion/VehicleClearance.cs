using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Frunze
{
    /// <summary>Planar body box. The mesh points along local X and the left doors
    /// face local Z. The mirrors and the rounded bumper tips are excluded.</summary>
    internal readonly struct VehicleHull
    {
        public readonly Vector2 center,forward,left;
        public readonly float length,width,reach;

        public VehicleHull(Vector2 p,float angle,float halfLength,float halfWidth)
        {
            center=p;
            forward=Survey.Direction(angle);
            left=new Vector2(-forward.y,forward.x);
            length=halfLength;
            width=halfWidth;
            reach=Sqrt(length*length+width*width);
        }

        public Vector2 ToLocal(Vector2 point)
        {
            var d=point-center;
            return new Vector2(Vector2.Dot(d,forward),Vector2.Dot(d,left));
        }

        public Vector2 Point(float x,float z)=>center+x*forward+z*left;

        public Vector2 Closest(Vector2 p)
        {
            var a=ToLocal(p);
            return Point(Clamp(a.x,-length,length),Clamp(a.y,-width,width));
        }
        public bool Near(Vector2 p,float radius) =>
            (p-center).sqrMagnitude<(reach+radius)*(reach+radius) && (p-Closest(p)).sqrMagnitude<radius*radius;

        public bool Touches(in VehicleHull b)
        {
            var d=b.center-center;
            if(d.sqrMagnitude>(reach+b.reach)*(reach+b.reach))return false;
            float c=Abs(Vector2.Dot(forward,b.forward)),s=Abs(Vector2.Dot(left,b.forward));
            return Abs(Vector2.Dot(d,forward))<length+c*b.length+s*b.width
                && Abs(Vector2.Dot(d,left))<width+c*b.width+s*b.length
                && Abs(Vector2.Dot(d,b.forward))<b.length+c*length+s*width
                && Abs(Vector2.Dot(d,b.left))<b.width+c*width+s*length;
        }

        // Separating axes of a segment and an oriented rectangle.
        public bool HitsEdge(Vector2 a,Vector2 b,float pad)
        {
            var u=ToLocal(a);
            var v=ToLocal(b);
            float l=length+pad,w=width+pad;
            if(Min(u.x,v.x)>l || Max(u.x,v.x)<-l || Min(u.y,v.y)>w || Max(u.y,v.y)<-w)return false;
            return Abs(u.x*v.y-u.y*v.x)<=l*Abs(v.y-u.y)+w*Abs(v.x-u.x)+.00001f;
        }

        public Vector2[] Outline()=>new[]{Point(-length,-width),Point(length,-width),Point(length,width),Point(-length,width)};
    }

    public sealed partial class ObstacleMap
    {
        internal readonly HashSet<Vector2[]> ParkedBodies=new();
        internal event System.Action<Vector2[],int> BayChanged;
        internal VehicleHull? Driver { get; set; }

        // The survey first supplies a standard parking rectangle. After
        // fitting the cars, later lookups find the actual footprint.
        internal Vector2[] Bay(Vector2 p)
        {
            foreach(var b in Near(p))
            {
                if(b.open || b.absolute || b.river || b.p.Length!=4 || (b.area.center-p).sqrMagnitude>.0001f)continue;
                if(ParkedBodies.Contains(b.p))return b.p;
                float a=(b.p[1]-b.p[0]).magnitude,c=(b.p[2]-b.p[1]).magnitude;
                if(Abs(Max(a,c)-4.55f)<.014f && Abs(Min(a,c)-1.83f)<.014f)return b.p;
            }
            return null;
        }

        internal void Vacate(Vector2 p,Vector2[] shape)
        {
            if(shape==null)return;
            Rect area=default;
            foreach(var b in Near(p))if(b.p==shape){area=b.area;break;}
            if(area.width<=0)return;
            if(ParkedBodies.Remove(shape))BayChanged?.Invoke(shape,-1);
            for(int i=Cell(area.xMin);i<=Cell(area.xMax);i++)
                for(int j=Cell(area.yMin);j<=Cell(area.yMax);j++)
                {
                    if(!cells.TryGetValue(Key(i,j),out var list))continue;
                    for(int k=list.Count-1;k>=0;k--)if(list[k].p==shape)list.RemoveAt(k);
                }
        }

        internal Vector2[] Park(in VehicleHull hull,float height)
        {
            var shape=hull.Outline();
            Add(shape,height:height);
            ParkedBodies.Add(shape);
            BayChanged?.Invoke(shape,1);
            return shape;
        }

        internal bool Drivable(in VehicleHull car,out bool edge)
        {
            edge=!Inside(car.center);
            if(edge)return false;
            var p=car.center;
            float radius=car.reach;
            for(int i=Cell(p.x-radius);i<=Cell(p.x+radius);i++)
                for(int j=Cell(p.y-radius);j<=Cell(p.y+radius);j++)
                {
                    if(!cells.TryGetValue(Key(i,j),out var list))continue;
                    foreach(var block in list)
                    {
                        var a=block.area;
                        if(p.x+radius<a.xMin || p.x-radius>a.xMax || p.y+radius<a.yMin || p.y-radius>a.yMax)continue;
                        // Each block is indexed in every tile it crosses. Only
                        // test the first shared tile, including long boundaries.
                        if(i!=Cell(Max(a.xMin,p.x-radius)) || j!=Cell(Max(a.yMin,p.y-radius)))continue;
                        if(!block.open && block.p.Length>2 && MapGeometry.Inside(p,block.p))return false;
                        for(int k=0;k<block.Edges;k++)
                            if(car.HitsEdge(block.p[k],block.p[(k+1)%block.p.Length],block.radius))
                            {
                                edge=block.border;
                                return false;
                            }
                    }
                }
            return true;
        }

        // Camera collision is a ray through the district's wall, roof and
        // street-furniture layers. A camera may cross the survey rim or water.
        internal float CameraFloor(Vector2 p)
        {
            float floor=ground.Feet(p)+.3f;
            foreach(var b in Near(p))
            {
                if(b.border || b.river || !b.area.Contains(p) || !Overlaps(p,b,-.14f))continue;
                floor=Max(floor,Ceiling(b,p)+.18f);
            }
            return floor;
        }

        internal bool CameraClear(Vector3 at)
        {
            Vector2 p=Survey.Plan(at);
            return at.y>=CameraFloor(p) && !Clearance(p,at.y-.12f).blocked;
        }
    }
}
