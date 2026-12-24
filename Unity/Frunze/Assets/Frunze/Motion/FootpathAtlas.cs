using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace Frunze
{
    /// <summary>Weighted A* over the connected one-metre walking network.
    /// Costs and passable edges come from the shared Blender footprint bake.</summary>
    public sealed class FootpathAtlas
    {
        readonly ObstacleMap obstacles;
        internal FlightPaths Flights {get;}
        readonly int w,h,x0,y0;
        readonly int[] score,prev,where,rank,heap,offset;
        readonly byte[] cost,links,parked;
        int count;
        readonly List<int> trace=new List<int>();

        public FootpathAtlas(TextAsset input,ObstacleMap obstacles)
        {
            this.obstacles=obstacles;
            Flights=new FlightPaths(obstacles.Boundary);
            using var r=new BinaryReader(Survey.Open(input));
            w=r.ReadInt32(); h=r.ReadInt32(); x0=r.ReadInt32(); y0=r.ReadInt32();
            int n=checked(w*h);
            if(w<=0 || h<=0 || n>16777216)throw new InvalidDataException("Unexpected footpath grid size");
            cost=r.ReadBytes(n);
            links=r.ReadBytes(n);
            if(links.Length!=n)throw new InvalidDataException("Truncated footpath grid");
            offset=new[]{1,w,w+1,w-1,-1,-w,-w-1,1-w};
            score=new int[n];prev=new int[n];where=new int[n];rank=new int[n];heap=new int[n+1];
            parked=new byte[n];
            foreach(var bay in obstacles.ParkedBodies)Occupancy(bay,1);
            foreach(var item in CourtyardScene.Footprints)Occupancy(item.p,1);
            obstacles.BayChanged+=Occupancy;
        }

        // Occupancy counts, since neighbouring stalls can close the same
        // grid point. A move only touches two small transformed rectangles.
        void Occupancy(Vector2[] bay,int change)
        {
            Vector2 lo=bay[0],hi=lo;
            foreach(var p in bay){lo=Vector2.Min(lo,p);hi=Vector2.Max(hi,p);}
            const float r=.67f;
            int xa=Mathf.Max(0,Mathf.CeilToInt(lo.x-r-x0)),xb=Mathf.Min(w-1,Mathf.FloorToInt(hi.x+r-x0));
            int ya=Mathf.Max(0,Mathf.CeilToInt(lo.y-r-y0)),yb=Mathf.Min(h-1,Mathf.FloorToInt(hi.y+r-y0));
            for(int j=ya;j<=yb;j++)for(int i=xa;i<=xb;i++)
            {
                int k=i+w*j;
                if(cost[k]==0)continue;
                var p=Point(k);
                bool overlap=MapGeometry.Inside(p,bay);
                for(int edge=0;!overlap && edge<bay.Length;edge++)
                    overlap=MapGeometry.DistanceVector(p,bay[edge],bay[(edge+1)%bay.Length]).sqrMagnitude<r*r;
                if(overlap)parked[k]=checked((byte)(parked[k]+change));
            }
        }

        Vector2 Point(int i)=>new Vector2(x0+i%w,y0+i/w);
        int Index(Vector2 p)=>(Mathf.FloorToInt(p.y+.5f)-y0)*w+Mathf.FloorToInt(p.x+.5f)-x0;

        void Enqueue(int i)
        {
            int k=where[i]==0 ? ++count : where[i];
            while(k>1 && rank[heap[k>>1]]>rank[i])
            {
                int j=heap[k>>1];
                heap[k]=j; where[j]=k; k>>=1;
            }
            heap[k]=i;where[i]=k;
        }

        int Pop()
        {
            int first=heap[1],last=heap[count--],k=1;
            while(k*2<=count)
            {
                int next=k*2;
                if(next<count && rank[heap[next+1]]<rank[heap[next]])next++;
                if(rank[heap[next]]>=rank[last])break;
                int i=heap[next];
                heap[k]=i;where[i]=k;k=next;
            }
            heap[k]=last;where[last]=k;where[first]=-1;
            return first;
        }

        public bool Clear(Vector2 a,Vector2 b,float margin=.03f,float budget=float.PositiveInfinity)
        {
            float length=Vector2.Distance(a,b);
            if(length<.001f)return true;
            int parts=Mathf.CeilToInt(length/.22f);
            float total=0;
            for(int t=1;t<=parts;t++)
            {
                var p=Vector2.Lerp(a,b,(float)t/parts);
                if(!obstacles.Clear(p,margin))return false;
                if(!float.IsInfinity(budget))
                {
                    int i=Index(p);
                    total+=(i>=0 && i<cost.Length && cost[i]>0?cost[i]:19)*length/parts;
                    if(total>budget)return false;
                }
            }
            return true;
        }

        int Nearest(Vector2 p,int radius=60,bool visible=false)
        {
            int x=Mathf.FloorToInt(p.x+.5f)-x0,y=Mathf.FloorToInt(p.y+.5f)-y0;
            float best=float.PositiveInfinity;
            int result=-1;
            void Consider(int i,int j)
            {
                if(i<0 || j<0 || i>=w || j>=h)return;
                int id=j*w+i;
                if(cost[id]==0 || parked[id]!=0)return;
                var v=Point(id);
                float d=Vector2.Distance(p,v);
                if(d<best && (!visible || Clear(p,v,-.001f))){best=d;result=id;}
            }
            for(int d=0;d<=radius && d<best+1;d++)
            {
                for(int i=x-d;i<=x+d;i++){Consider(i,y-d);if(d>0)Consider(i,y+d);}
                for(int j=y-d+1;j<y+d;j++){Consider(x-d,j);Consider(x+d,j);}
            }
            return result;
        }

        public bool Pin(Vector2 p,out Vector2 pin)
        {
            int index=Nearest(p);
            pin=index<0?p:Point(index);
            return index>=0;
        }

        public bool Path(Vector2 from,Vector2 to,List<Vector2> points)
        {
            points.Clear();
            int start=Nearest(from,9,true),end=Nearest(to);
            if(start<0 || end<0)return false;
            int tx=end%w,ty=end/w;
            Array.Clear(where,0,where.Length);
            count=0;
            score[start]=rank[start]=0;
            prev[start]=-1;
            Enqueue(start);
            while(count!=0)
            {
                int k=Pop();
                if(k==end)break;
                for(int t=0;t<8;t++)if((links[k] & (1<<t))!=0)
                {
                    int i=k+offset[t];
                    if(where[i]<0 || cost[i]==0 || parked[i]!=0)continue;
                    if((t&2)!=0 && (parked[k+Math.Sign(offset[t])*w]!=0 || parked[i-Math.Sign(offset[t])*w]!=0))continue;
                    int candidate=score[k]+(cost[i]+cost[k])*((t&2)!=0?7:5);
                    if(where[i]>0 && candidate>=score[i])continue;
                    score[i]=candidate;
                    prev[i]=k;
                    int dx=Math.Abs(i%w-tx),dy=Math.Abs(i/w-ty);
                    rank[i]=candidate+100*Math.Max(dx,dy)+40*Math.Min(dx,dy);
                    Enqueue(i);
                }
            }
            if(where[end]!=-1)return false;
            trace.Clear();
            for(int i=end;i>=0;i=prev[i])trace.Add(i);
            trace.Reverse();
            points.Add(from);
            if(Vector2.Distance(from,Point(start))>.005f)points.Add(Point(start));
            // Preserve route costs and pedestrian clearance while removing
            // grid-shaped corners from each short section.
            for(int k=0;k<trace.Count-1;)
            {
                var a=Point(trace[k]);
                int j=Math.Min(trace.Count-1,k+21);
                for(;j>k+1;j--)
                {
                    float budget=(score[trace[j]]-score[trace[k]])*.108f+3;
                    if(Clear(a,Point(trace[j]),.054f,budget))break;
                }
                points.Add(Point(trace[j]));
                k=j;
            }
            return true;
        }
    }
}
