using UnityEngine;
using static UnityEngine.Mathf;

namespace Frunze
{
    internal enum Visit { Home, Work, Shop, Bus, School, Gate, Look, Play, Bench }

    internal readonly struct ResidentPlace
    {
        public readonly Visit kind;
        public readonly Vector2 point;
        public readonly float yaw,seatTop;
        public ResidentPlace(Visit kind,Vector2 point,float yaw,float seatTop=float.NaN)
        {
            this.kind=kind;this.point=point;this.yaw=yaw;this.seatTop=seatTop;
        }
    }

    /// <summary>One trip between measured entrances or surveyed facilities.
    /// Arc length belongs to the traveller, so companions share a route but
    /// can walk different distances around an obstacle or through a turn.</summary>
    internal sealed class ResidentRoute
    {
        public readonly ResidentPlace a,b;
        readonly Vector2[] points;
        readonly float[] metres;
        public float Length=>metres[metres.Length-1];

        public ResidentRoute(ResidentPlace a,ResidentPlace b,params Vector2[] path)
        {
            this.a=a;this.b=b;
            points=new Vector2[path.Length+2];
            points[0]=a.point;
            path.CopyTo(points,1);
            points[points.Length-1]=b.point;
            metres=new float[points.Length];
            for(int i=1;i<points.Length;i++)
                metres[i]=metres[i-1]+Vector2.Distance(points[i],points[i-1]);
        }

        int Segment(float s)
        {
            int lo=0,hi=points.Length-1;
            while(hi>lo+1)
            {
                int mid=(lo+hi)/2;
                if(s<metres[mid])hi=mid;else lo=mid;
            }
            return lo;
        }

        public Vector2 At(float s)
        {
            int i=Segment(s);
            return Vector2.Lerp(points[i],points[i+1],InverseLerp(metres[i],metres[i+1],s));
        }

        public Vector2 Tangent(float s)=>(At(s+.58f)-At(s-.58f)).normalized;

        public float Locate(Vector2 p,float prior)
        {
            float min=float.PositiveInfinity,result=prior;
            int k=Segment(prior);
            for(int i=Max(0,k-2);i<=Min(points.Length-2,k+2);i++)
            {
                var edge=points[i+1]-points[i];
                float t=Clamp01(Vector2.Dot(p-points[i],edge)/Max(.001f,edge.sqrMagnitude));
                float d=(p-(points[i]+edge*t)).sqrMagnitude;
                if(d>=min)continue;
                float s=Lerp(metres[i],metres[i+1],t);
                if(Abs(s-prior)>3.75f)continue;
                min=d;
                result=s;
            }
            return result;
        }
    }
}
