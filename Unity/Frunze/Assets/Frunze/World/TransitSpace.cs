using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Frunze
{
    /// <summary>Snapshot of the player and parked traffic for pedestrian steering.
    /// The observer can be a chase camera, so keep the driver footprint separate.</summary>
    internal readonly struct TransitSpace
    {
        public readonly Vector2 eye;
        public readonly float agl;
        readonly Vector2? driver;
        readonly Vector2 axis;
        readonly float length,width;
        readonly List<(Vector2 point,float yaw,float halfLength,float halfWidth)> parked;
        readonly ObstacleMap obstacles;
        public bool Vehicles=>driver.HasValue || parked!=null && parked.Count>0;

        public TransitSpace(Vector2 eye,float agl,Vector2? driver,Vector2 axis,float length,float width,
                            List<(Vector2 point,float yaw,float halfLength,float halfWidth)> parked,ObstacleMap obstacles)
        {
            this.eye=eye;
            this.agl=agl;
            this.driver=driver;
            this.axis=axis;
            this.length=length;
            this.width=width;
            this.parked=parked;
            this.obstacles=obstacles;
        }

        static bool Inside(Vector2 d,Vector2 axis,float length,float width,float pad)
        {
            float x=Max(0,Abs(Vector2.Dot(d,axis))-length);
            float z=Max(0,Abs(d.x*axis.y-d.y*axis.x)-width);
            return x*x+z*z<pad*pad;
        }

        public bool Blocked(Vector2 p,float pad)
        {
            if(driver.HasValue && Inside(p-driver.Value,axis,length,width,pad))return true;
            if(parked!=null)
                foreach(var o in parked)
                    if((p-o.point).sqrMagnitude<11*11 &&
                       Inside(p-o.point,Survey.Direction(o.yaw),o.halfLength,o.halfWidth,pad))return true;
            return false;
        }

        public bool DoorBlocked(TransitStop stop,float entry,float exit)
        {
            if(driver.HasValue || agl>=1.7f)return false;
            var p=stop.Local(eye);
            return p.y<stop.kerb+.81f && p.y>stop.offset &&
                   Min(Abs(p.x-entry),Abs(p.x-exit))<.74f;
        }

        public Vector2 Separate(TransitStop stop,TransitStop.Rider r,Vector2 point,Vector2 previous,Vector2 heading)
        {
            Vector2 wish=Vector2.zero;
            if(!driver.HasValue && agl<1.7f && (point-eye).sqrMagnitude<4)
            {
                // Start the side step before reaching the observer. Keep the
                // chosen side until the shoulders have cleared, even on a bend.
                var tangent=heading.normalized;
                var across=new Vector2(tangent.y,-tangent.x);
                float along=Vector2.Dot(point-eye,tangent);
                float side=Vector2.Dot(point-eye,across);
                float prior=Vector2.Dot(previous,across);
                float sign=Abs(prior)>.14f?Sign(prior):Abs(side)>.11f?Sign(side):
                           Sign(Vector2.Dot(across,stop.forward+stop.right));
                float reach=SmoothStep(0,.94f,InverseLerp(1.74f,.34f,Abs(along)));
                wish=across*sign*Clamp(reach-side*sign,0,1.16f);
                Vector2 away=point+wish-eye;
                float d=away.magnitude;
                if(d<.82f)wish+=(d>.01f?away/d:stop.forward)*(.82f-d);
            }
            // A shorter line may have one passenger already waiting as the
            // next person arrives. Make room without pushing them into traffic.
            for(int i=0;i<TransitStop.RiderCount;i++)
            {
                var other=stop.At(i);
                if(r==other || !other.visible)continue;
                Vector2 d=point+wish-other.walker.position;
                if(d.sqrMagnitude>=.78f*.78f)continue;
                wish+=(d.sqrMagnitude>.0001f?d.normalized:stop.forward)*(.78f-d.magnitude);
            }
            var local=r.local;
            if(Abs(local.x)<4.7f)
            {
                float lateral=local.y+Vector2.Dot(wish,stop.right);
                float cap=local.y<10?Clamp(lateral,Min(local.y,stop.kerb+.47f),9.17f):Max(12.5f,lateral);
                wish+=stop.right*(cap-lateral);
            }
            if(!Vehicles || !Blocked(point+wish,.68f))return wish;

            // A driver can leave a vehicle across the footway. Try the two
            // sides first, then the ends. Prefer the side already in use.
            float best=float.PositiveInfinity;
            var result=previous;
            for(int i=0;i<8;i++)
            {
                Vector2 direction=Survey.Direction(i*45);
                var step=stop.forward*direction.x+stop.right*direction.y;
                for(float d=.48f;d<5.5f;d+=.46f)
                {
                    if(d>best || local.y+direction.y*d<stop.kerb+.44f)break;
                    var offset=step*d;
                    var candidate=point+offset;
                    if(Blocked(candidate,.52f) || obstacles!=null && !obstacles.Clear(candidate))continue;
                    float score=d+.7f*(offset-previous).magnitude;
                    if(score<best){best=score;result=offset;}
                    break;
                }
            }
            return result;
        }
    }
}
