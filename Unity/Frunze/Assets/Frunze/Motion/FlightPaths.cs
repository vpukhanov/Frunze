using System.Collections.Generic;
using UnityEngine;

namespace Frunze
{
    /// <summary>Plan turns around re-entrant district corners. The jetpack can
    /// climb above obstacles but never through the edge of the surveyed area.</summary>
    internal sealed class FlightPaths
    {
        readonly Vector2[] border, nodes;
        readonly float[] costs;
        readonly int[] prev;
        readonly bool[] closed;
        const float clearance=ObstacleMap.Radius-.003f;
        static float Cross(Vector2 a,Vector2 b)=>a.x*b.y-a.y*b.x;

        public FlightPaths(Vector2[] outline)
        {
            border=outline;
            var candidates=new List<Vector2>{default,default};
            float orientation=0;
            for(int i=0;i<border.Length;i++)orientation+=Cross(border[i],border[(i+1)%border.Length]);
            for(int i=0;i<border.Length;i++)
            {
                var corner=border[i];
                var a=(corner-border[(i+border.Length-1)%border.Length]).normalized;
                var b=(border[(i+1)%border.Length]-corner).normalized;
                if(Cross(a,b)*orientation>=0)continue;
                // Stay several metres inside the turn to allow for boost inertia.
                var dir=(a+b).normalized*Mathf.Sign(orientation);
                var turn=corner+new Vector2(-dir.y,dir.x)*4.5f;
                if(MapGeometry.Inside(turn,border) && Visible(turn,turn))candidates.Add(turn);
            }
            nodes=candidates.ToArray();
            costs=new float[nodes.Length];
            prev=new int[nodes.Length];
            closed=new bool[nodes.Length];
        }

        bool Visible(Vector2 a,Vector2 b)
        {
            for(int i=0,j=border.Length-1;i<border.Length;j=i++)
            {
                var p=border[j];var q=border[i];
                if(Cross(b-a,p-a)*Cross(b-a,q-a)<0 && Cross(q-p,a-p)*Cross(q-p,b-p)<0)return false;
                // All endpoints are already inside. Only the route can approach
                // a border vertex more closely than either of its endpoints.
                if(MapGeometry.DistanceVector(q,a,b).sqrMagnitude<clearance*clearance)return false;
            }
            return true;
        }

        // Output is a polyline including both endpoints, with no per-frame allocations.
        public bool Path(Vector2 a,Vector2 b,List<Vector2> result)
        {
            result.Clear();
            if(Visible(a,b)){result.Add(a);result.Add(b);return true;}
            nodes[0]=a;nodes[1]=b;
            for(int i=0;i<nodes.Length;i++){closed[i]=false;costs[i]=float.PositiveInfinity;}
            costs[0]=0;
            while(true)
            {
                int k=-1;
                float best=float.PositiveInfinity;
                for(int i=0;i<nodes.Length;i++)
                    if(!closed[i] && costs[i]<best){best=costs[i];k=i;}
                if(k<0)return false;
                if(k==1)break;
                closed[k]=true;
                for(int j=1;j<nodes.Length;j++)
                {
                    if(closed[j])continue;
                    float d=best+Vector2.Distance(nodes[k],nodes[j]);
                    if(d>=costs[j] || !Visible(nodes[k],nodes[j]))continue;
                    costs[j]=d;
                    prev[j]=k;
                }
            }
            for(int i=1;i!=0;i=prev[i])result.Add(nodes[i]);
            result.Add(a);
            result.Reverse();
            return true;
        }
    }
}
