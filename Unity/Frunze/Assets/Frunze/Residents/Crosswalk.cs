using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;
using Walker=Frunze.Residents.Walker;

namespace Frunze
{
    // Every surveyed walk has eight waypoints. Its outer legs follow
    // the pavements, 2–3 and 4–5 cross the two carriageways and 3–4 is
    // the refuge. A person waits independently at *each* kerb.
    internal sealed class Crosswalk
    {
        readonly Traffic flow;
        readonly Vector2[] route;
        readonly float pause,delay;
        int at,step;
        bool moving;
        public int entered,finished;
        public bool Road { get; private set; }
        public Vector2 From=>route[at];
        public Vector2 To=>route[at+step];
        public bool Waiting=>!moving && OnRoad;
        bool OnRoad=>Min(at,at+step)==2 || Min(at,at+step)==4;

        public Crosswalk(Traffic flow,Vector2[] path,int index)
        {
            this.flow=flow;
            route=path;
            pause=2.15f+Repeat(index*.846f,2.18f);
            delay=Repeat(index*.457f,.8f);
            step=index%2==0?1:-1;
            at=step<0?path.Length-1:0;
        }

        // Traffic keeps running when the people layer is switched off.
        // Never resume a paused crossing in a lane that has since gone green.
        public void Hide(Walker person)
        {
            if(!Road)return;
            flow.EndWalk(this);
            Road=moving=false;
            person.position=From;
            person.velocity=person.desired=Vector2.zero;
            person.blocked=0;
        }

        public void Plan(Walker person,FootTraffic space,bool observe,Vector2 eye)
        {
            var p=person.position;
            if(moving && (To-p).sqrMagnitude<.16f*.16f)
            {
                if(Road)
                {
                    Road=false;
                    flow.EndWalk(this);
                    finished++;
                }
                at+=step;
                moving=false;
                if(at==0 || at==route.Length-1)
                {
                    step=-step;
                    person.wait=pause;
                }
            }
            var delta=To-p;
            float distance=delta.magnitude;
            var forward=delta.normalized;
            var right=new Vector2(forward.y,-forward.x);
            if(!moving && person.wait<=0)
            {
                bool ready=true;
                if(OnRoad)
                {
                    ready=flow.PermitsCrossing(From,To,person.pace,delay);
                    if(ready)
                    {
                        // A player may have parked on the stripes. Leave a
                        // gap to the far kerb as well as the nearest lane.
                        for(int i=1;i<=32;i++)
                            if(!space.Open(Vector2.Lerp(From,To,i/32f))){ready=false;break;}
                    }
                    if(ready)
                    {
                        flow.StartWalk(this);
                        Road=true;
                        entered++;
                    }
                }
                moving=ready;
            }
            if(!moving)
            {
                person.desired=Vector2.zero;
                person.facing=Survey.Yaw(forward)+Sin(person.clock*1.57f)*19;
                return;
            }

            // Step around an observer who stops in the walking lane,
            // then steer toward the next kerb again.
            float offset=0;
            if(observe)
            {
                var q=eye-p;
                float along=Vector2.Dot(forward,q),side=Vector2.Dot(right,q);
                if(along>-.2f && along<1.86f && Abs(side)<1.08f)
                    offset=(side>.13f?-1:1)*1.65f*Clamp01((1.86f-along)/1.12f);
            }
            if(person.blocked>.16f)
            {
                offset=Sin(2.81f*person.blocked)>0?1.81f:-1.81f;
                if(!space.Open(p+right*Sign(offset)*.61f))offset=-offset;
            }
            var wish=(forward+right*offset).normalized;
            person.facing=Survey.Yaw(wish);
            float pace=Min(person.pace,Sqrt(5.6f*distance));
            person.desired=wish*pace;
        }
    }

    internal sealed partial class Traffic
    {
        readonly List<Crosswalk> walking=new(6);
        public bool WalkersVisible=true;
        public void StartWalk(Crosswalk person)=>walking.Add(person);
        public void EndWalk(Crosswalk person)=>walking.Remove(person);

        public bool PermitsCrossing(Vector2 a,Vector2 b,float pace,float hesitation)
        {
            // Do not start halfway through a flashing interval. Reserve
            // enough time for acceleration and the whole crossing.
            float t=Repeat(Clock+Shift(a),Cycle);
            if(t<SideStart+hesitation || t>=SideEnd-1 || t+(b-a).magnitude/pace>Cycle-1.9f)return false;
            // A vehicle can be beyond its own stop bar, clearing the far
            // zebra or waiting to pass a parked vehicle. Wait for the tail.
            var mid=(a+b)*.5f;
            foreach(var v in cars)
            {
                if(v.taken || (mid-v.point).sqrMagnitude>88*88)continue;
                if(!InCrossing(v,a,b,out float gap))continue;
                if(gap< -2*v.half-1.25f || gap>=Max(1.71f,v.speed*4.95f))continue;
                // An approaching car still upstream of the active red
                // will stop at its bar. Cars that have passed the bar,
                // including stragglers in the junction, must clear first.
                bool protectedByRed=false;
                foreach(var gate in v.path.gates)
                {
                    float margin=gate.line-v.s-v.half;
                    if(margin>=0 && margin<gap-1.7f && gate.Phase(Clock)>=AmberEnd)
                    {
                        protectedByRed=true;
                        break;
                    }
                }
                if(!protectedByRed)return false;
            }
            return true;
        }

        static bool InCrossing(Car v,Vector2 a,Vector2 b,out float gap)
        {
            var d=a-v.point;
            var e=b-v.point;
            gap=Min(Vector2.Dot(d,v.axis),Vector2.Dot(e,v.axis))-v.half;
            var side=new Vector2(v.axis.y,-v.axis.x);
            float x=Vector2.Dot(d,side),y=Vector2.Dot(e,side);
            return Min(x,y)<v.width+.4f && Max(x,y)>-v.width-.4f;
        }

        void YieldAtCrossing(Car v,ref float room,ref float goal)
        {
            if(!WalkersVisible || walking.Count==0)return;
            // Keep this occupied crossing clear even if the player delayed
            // someone on the road midway through the walk phase.
            foreach(var person in walking)
            {
                if((person.From-v.point).sqrMagnitude>82*82 ||
                   !InCrossing(v,person.From,person.To,out float gap) || gap<0)continue;
                float available=Max(0,gap-1.66f);
                room=Min(room,available);
                goal=Min(goal,Sqrt(6.28f*available));
            }
        }
    }
}
