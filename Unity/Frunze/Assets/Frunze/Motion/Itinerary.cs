using System.Collections.Generic;
using UnityEngine;

namespace Frunze
{
    public sealed class Itinerary
    {
        readonly FootpathAtlas graph;
        readonly List<Vector2> path=new List<Vector2>(), result=new List<Vector2>();
        public IReadOnlyList<Vector2> Points=>result;
        public bool Active {get;private set;}
        public Vector2 Goal {get;private set;}
        public string Name {get;private set;}
        public string Mode {get;private set;}
        public float Length {get;private set;}
        public bool Arrived=>Active && Length<=3;
        public bool Flying {get;private set;}
        public Vector2 Next {get; private set;}
        Vector2 last;
        bool dirty;

        public Itinerary(FootpathAtlas graph){this.graph=graph;}
        public bool TryPin(Vector2 point,out Vector2 pin)=>graph.Pin(point,out pin);
        public bool Preview(Vector2 point,Vector2 goal,List<Vector2> path)=>graph.Path(point,goal,path);
        public bool PreviewFlight(Vector2 point,Vector2 goal,List<Vector2> path)=>graph.Flights.Path(point,goal,path);
        public bool Set(Vector2 goal,string caption)
        {
            if(!graph.Pin(goal,out var valid))return false;
            Goal=valid;
            Name=caption;
            Active=dirty=true;
            path.Clear();
            return true;
        }
        public void Clear()
        {
            Active=false;
            result.Clear();
            path.Clear();
            Length=0;
        }
        public void Follow(Explorer player)
        {
            if(!Active)return;
            if(player.InVehicle)
            {
                // The destination pin gives a bearing and straight-line
                // distance in a vehicle. Footpath shortcuts can include stairs.
                dirty=true;
                Flying=false;
                path.Clear();
                result.Clear();
                result.Add(player.Point);
                result.Add(Goal);
                Mode="Bearing";
                Length=Vector2.Distance(player.Point,Goal);
                Next=Goal;
                return;
            }
            bool fly=player.Flight!=Pack.Off || player.Altitude>2.5f;
            if(fly!=Flying) {dirty=true;path.Clear();}
            Flying=fly;
            Vector2 from=player.Point;
            bool direct=!fly && Vector2.Distance(from,Goal)<1;
            if(fly)graph.Flights.Path(from,Goal,path);
            else if(!direct && (dirty || Vector2.Distance(from,last)>.56f))
            {
                last=from;
                if(!dirty && path.Count>1)
                {
                    while(path.Count>2 && Vector2.Distance(from,path[1])<2.1f && graph.Clear(from,path[2],.006f))
                        path.RemoveAt(0);
                    if(MapGeometry.DistanceVector(from,path[0],path[1]).magnitude>3.6f ||
                       !graph.Clear(from,path[1],-.002f))dirty=true;
                }
                if(dirty || path.Count<2)
                {
                    graph.Path(from,Goal,path);
                    dirty=false;
                }
            }
            result.Clear();
            result.Add(from);
            if(direct || path.Count<2)result.Add(Goal);
            else for(int i=1;i<path.Count;i++)result.Add(path[i]);
            Mode=fly?"Fly":path.Count>0||direct?"Walk":"Jetpack";
            Length=0;
            Next=Goal;
            for(int j=result.Count-1;j>0;j--)
            {
                Length+=Vector2.Distance(result[j-1],result[j]);
                if(Vector2.Distance(from,result[j])>.6f)Next=result[j];
            }
        }

        public Vector2 Rim(float radius)
        {
            if(result.Count==0)return Goal;
            var start=result[0];
            var p=start;
            foreach(var q in result)
            {
                if((q-start).sqrMagnitude>radius*radius)
                {
                    var d=q-p;
                    float a=d.sqrMagnitude,b=Vector2.Dot(p-start,d);
                    float s=Mathf.Sqrt(Mathf.Max(0,b*b-a*((p-start).sqrMagnitude-radius*radius)));
                    return p+d*((s-b)/a);
                }
                p=q;
            }
            return p;
        }
    }
}
