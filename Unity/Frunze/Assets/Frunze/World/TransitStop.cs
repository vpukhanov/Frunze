using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;
using Walker=Frunze.Residents.Walker;

namespace Frunze
{
    /// <summary>One service point surveyed from a shelter and the adjacent lane.
    /// Local coordinates run along the avenue and outward to its right kerb.</summary>
    internal sealed class TransitStop
    {
        const float Setback=1.9f;
        const float Entry=BusBody.Entry-Setback,Exit=BusBody.Exit-Setback;
        public readonly Traffic.Path path;
        public string Name { get; internal set; }
        public readonly float s,offset,kerb;
        public readonly Vector2 shelter,forward,right;
        readonly Vector2 center;
        readonly int number;
        public Traffic.Car vehicle;
        // Keep the first exchange visually distinct from the bystander
        // already placed by Residents at this particular shelter.
        public int LocalStyle(int slot)=>(6-number%6+slot)%6;
        public float opening;
        public Vector2 Parking=>World(new Vector2(-Setback,offset));
        public bool Seated(int i)=>!active[i] || !passengers[i].visible;
        public bool DriverService=>vehicle!=null && vehicle.taken;
        public bool platform;
        public bool Departing=>closing>=0;
        public int arrivals,departures,boarded,alighted;
        float elapsed,closing,held;
        const float MinimumTransfer=7.4f,CloseAndLeave=1.75f;
        internal const float NominalDwell=MinimumTransfer+CloseAndLeave;
        internal float SecondsToLeave=>closing>=0?Max(0,CloseAndLeave-closing):
            Max(0,MinimumTransfer-elapsed)+CloseAndLeave;
        public const int RiderCount=6;
        readonly Rider[] spare=new Rider[2],approaching=new Rider[2];
        readonly Track[] incoming=new Track[2],queueing=new Track[2];
        readonly Track[] boarding=new Track[2],leaving=new Track[2];
        public readonly Rider[] passengers=new Rider[2];
        readonly bool[] active=new bool[2];

        public static TransitStop Locate(Survey data,List<Traffic.Path> paths,Survey.Item shelter,int id)
        {
            Traffic.Path nearest=null;
            float best=20*20,along=0;
            foreach(var path in paths)
            {
                float u=path.Project(shelter.Point);
                var f=path.Axis(u);
                var v=shelter.Point-path.At(u);
                if(v.sqrMagnitude>=best || v.x*f.y-v.y*f.x<6)continue;
                if(u<18 || u>path.Length-18)continue;
                best=v.sqrMagnitude;
                nearest=path;
                along=u;
            }
            if(nearest==null)return null;

            // The Dyadkovo platform at the start has a wider carriageway.
            // Use the local mapped width instead of assuming all stops match.
            float width=10.9f;
            var projected=nearest.At(along);
            best=4*4;
            foreach(var road in data.roads)
            {
                if(road.width<9)continue;
                for(int i=1;i<road.p.Length;i++)
                {
                    float d=MapGeometry.DistanceVector(projected,road.p[i-1],road.p[i]).sqrMagnitude;
                    if(d>=best)continue;
                    best=d;width=road.width;
                }
            }
            foreach(var stop in nearest.stops)if(Abs(stop.s+Setback-along)<14)return null;
            var result=new TransitStop(id,nearest,along,shelter.Point,width);
            nearest.stops.Add(result);
            return result;
        }

        TransitStop(int id,Traffic.Path route,float u,Vector2 point,float width)
        {
            number=id;
            path=route;
            s=u-Setback;
            forward=path.Axis(s);
            right=new Vector2(forward.y,-forward.x);
            center=path.At(s)+forward*Setback;
            shelter=point;
            // The northbound Leskova bay has deeper paving between the
            // kerb and the glass. Bend only the back of the return loop.
            float extra=Max(0,Vector2.Dot(point-center,right)-10.65f);
            kerb=Clamp(.5f*width,5,7.1f);
            offset=kerb-1.53f;
            // The next two commuters approach from further down the avenue.
            // Arrivals head in the opposite direction, then circulate along
            // the pavement behind the shelter before a future connection.
            for(int i=0;i<2;i++)
            {
                passengers[i]=new Rider();
                spare[i]=new Rider();
                approaching[i]=new Rider();
                var queue=new Vector2(Entry+1.63f*i,8.72f-.2f*i);
                var toward=new Vector2(6.21f+2.3f*i,8.72f+.64f*i);
                incoming[i]=new Track(new Vector2(19+3.7f*i,9.34f+.92f*i),
                    new Vector2(12+2*i,9.02f+.64f*i),toward);
                queueing[i]=new Track(toward,new Vector2(4.18f+1.9f*i,7.41f+.12f*i),queue);
                // Pass to the right of the driver's screen. Use the roots
                // of the seat animations for both ends of the aisle walk.
                var stand=Cabin(BusBody.Aisle(i));
                boarding[i]=new Track(queue,
                    new Vector2(Entry,kerb+.67f),new Vector2(Entry,offset+.46f),
                    new Vector2(Entry-.19f,offset+.292f),new Vector2(1.56f,offset+.291f),
                    new Vector2(1.046f,offset+.013f),stand);
                leaving[i]=new Track(stand,
                    new Vector2(Exit+(i==0?-.09f:.094f),offset+.025f),new Vector2(Exit,offset+.59f),
                    new Vector2(Exit,kerb+.61f),new Vector2(-2.95f,8.04f),
                    new Vector2(-5.24f-.55f*i,8.23f+.26f*i),new Vector2(-13.32f-i,9.38f),
                    new Vector2(-16.21f-1.83f*i,9.46f),new Vector2(-17.42f-1.83f*i,10.39f),
                    new Vector2(-16.42f-1.83f*i,11.31f),new Vector2(-8.75f,11.36f+.19f*i+.4f*extra),
                    new Vector2(-5.55f,12.67f+.49f*i+extra),new Vector2(-2,12.79f+.54f*i+extra),
                    new Vector2(5.15f,12.79f+.53f*i+extra),new Vector2(9.26f+1.64f*i,11.58f+.11f*i+.44f*extra),
                    new Vector2(11.92f+1.96f*i,10.84f),new Vector2(11.77f+1.96f*i,9.27f),
                    new Vector2(9.82f+1.97f*i,8.44f+.65f*i),
                    new Vector2(8.47f+1.94f*i,7.91f+1.08f*i),toward);
            }
        }

        Vector2 Cabin(Vector3 mark)=>new(mark.x-Setback,offset-mark.z);
        public Vector2 World(Vector2 p)=>center+forward*p.x+right*p.y;
        public Vector2 Local(Vector2 p)=>new(Vector2.Dot(p-center,forward),Vector2.Dot(p-center,right));

        public void Reset()
        {
            vehicle=null;
            closing=-1;
            opening=elapsed=0;
            arrivals=departures=boarded=alighted=0;
            for(int i=0;i<2;i++)
            {
                active[i]=false;
                var a=passengers[i];
                a.Set(this,LocalStyle(i*3+1),boarding[i].At(0),i*.82f+number);
                a.waiting=true;
                spare[i].visible=false;
                var c=approaching[i];
                c.Set(this,LocalStyle(i*3+3),incoming[i].At(0),3.2f+.46f*i+number);
                c.Follow(incoming[i],1.24f-.04f*i);
                c.walker.facing=c.walker.yaw=Survey.Yaw(-forward);
            }
        }

        public void Arrive(Traffic.Car car)
        {
            vehicle=car;
            elapsed=opening=held=0;
            closing=-1;
            arrivals++;
            for(int i=0;i<2;i++)active[i]=false;
        }

        // Protect only a transfer in progress. The driver can claim a bus
        // immediately on arrival or after the last passenger clears the steps.
        public bool Busy
        {
            get
            {
                for(int i=0;i<2;i++)
                    if(active[i] && (passengers[i].visible || spare[i].local.y<kerb+.4f))return true;
                return false;
            }
        }

        // People may be sitting down as the doors close. Protect the
        // doorway throughout and keep the brake set until the final seat.
        bool Crossing
        {
            get
            {
                for(int i=0;i<2;i++)
                    if(active[i] && (passengers[i].local.y>offset+.45f ||
                       spare[i].local.y<kerb+.4f))return true;
                return false;
            }
        }

        public void Release(bool taken)
        {
            for(int i=0;i<2;i++)
            {
                if(!active[i])continue;
                (passengers[i],spare[i],approaching[i])=(approaching[i],passengers[i],spare[i]);
                passengers[i].Join(queueing[i]);
                active[i]=false;
            }
            if(!taken)
            {
                if(!vehicle.taken)vehicle.NextStop();
                departures++;
            }
            vehicle=null;
            elapsed=opening=held=0;
            closing=-1;
        }

        bool Clear(int slot,in TransitSpace space)
        {
            if(space.DoorBlocked(this,Entry,Exit))return false;
            if(!space.Vehicles)return true;
            // Clear the landing and both streams of people before dispatch.
            float entrance=boarding[slot].DistanceAt(kerb-.19f);
            float exit=leaving[slot].DistanceAt(kerb-.19f);
            for(float d=0;d<5;d+=.45f)
                if(space.Blocked(World(boarding[slot].At(Max(0,entrance-d))),.5f) ||
                   space.Blocked(World(leaving[slot].At(exit+d)),.5f))return false;
            return true;
        }

        public void Advance(float dt,in TransitSpace space)
        {
            if(vehicle!=null && elapsed==0 && !Clear(0,space) && !Clear(1,space))
            {
                held+=dt;
                if(held>3.5f)Release(false);
            }
            else if(vehicle!=null)
            {
                elapsed+=dt;
                if(closing<0)
                {
                    opening=SmoothStep(0,1,(elapsed-.42f)/.82f);
                    // The two riders rise together. Their seats are at
                    // different distances from the middle door. Stagger
                    // the front queue and let them use the vacated seats.
                    for(int i=0;i<2;i++)
                    {
                        if(active[i] || elapsed<.85f || elapsed>4.7f)continue;
                        if(i==1 && (arrivals+number)%3==0)continue;
                        var outgoing=passengers[i];
                        if(!outgoing.waiting || !Clear(i,space))continue;
                        active[i]=true;
                        var alighter=spare[i];
                        alighter.Set(this,vehicle.onboard[i],leaving[i].At(0),1.41f*arrivals+i);
                        alighter.walker.facing=alighter.walker.yaw=Survey.Yaw(forward);
                        alighter.Transfer(this,leaving[i],1.39f-.055f*i,i,false);
                        outgoing.Transfer(this,boarding[i],1.54f,i,true);
                        vehicle.onboard[i]=outgoing.walker.model;
                    }
                    if(elapsed>=MinimumTransfer && !Crossing)closing=0;
                }
                else
                {
                    closing+=dt;
                    opening=SmoothStep(1,0,(closing-.4f)/.84f);
                    if(closing>=CloseAndLeave && !Busy)Release(false);
                }
            }

            for(int i=0;i<2;i++)
            {
                approaching[i].Update(this,dt,space);
                var a=passengers[i];
                bool exchange=active[i];
                a.Update(this,dt,space);
                if(!exchange)continue;
                var b=spare[i];
                bool inside=b.local.y<kerb+.25f;
                b.Update(this,dt,space);
                if(inside && b.local.y>=kerb+.25f)alighted++;
                if(a.visible && a.seatPhase>=1)
                {
                    a.visible=false;
                    boarded++;
                }
            }
        }

        public Rider At(int n)=>n<2?passengers[n]:n<4?spare[n-2]:approaching[n-4];

        // Rounded corners with a cumulative distance table. The animated
        // stride is driven by real metres travelled, not the time on a spline.
        internal sealed class Track
        {
            readonly Vector2[] p;
            readonly float[] d;
            public float Length=>d[d.Length-1];
            public Track(params Vector2[] points)
            {
                var samples=new List<Vector2>{points[0]};
                for(int k=1;k<points.Length-1;k++)
                {
                    var v=points[k];
                    var from=Vector2.MoveTowards(v,points[k-1],Min(.85f,(points[k-1]-v).magnitude*.43f));
                    var to=Vector2.MoveTowards(v,points[k+1],Min(.85f,(points[k+1]-v).magnitude*.43f));
                    for(int j=0;j<=5;j++)
                    {
                        float t=j*.2f;
                        samples.Add(Vector2.Lerp(Vector2.Lerp(from,v,t),Vector2.Lerp(v,to,t),t));
                    }
                }
                samples.Add(points[points.Length-1]);
                p=samples.ToArray();
                d=new float[p.Length];
                for(int j=1;j<d.Length;j++)d[j]=d[j-1]+Vector2.Distance(p[j-1],p[j]);
            }

            public float DistanceAt(float lateral)
            {
                for(int j=1;j<p.Length;j++)
                    if((p[j].y-lateral)*(p[j-1].y-lateral)<=0)
                        return Lerp(d[j-1],d[j],InverseLerp(p[j-1].y,p[j].y,lateral));
                return 0;
            }

            public Vector2 At(float u)
            {
                int a=0,b=d.Length-1;
                while(b-a>1)
                {
                    int m=(a+b)/2;
                    if(d[m]<=u)a=m;else b=m;
                }
                return Vector2.Lerp(p[a],p[b],InverseLerp(d[a],d[b],u));
            }
        }

        internal sealed class Rider
        {
            const float Sidestep=1.38f;
            public float seatPhase;
            public int seat;
            bool entering;
            float hold;
            public readonly Walker walker=new();
            public Vector2 local;
            public bool visible,waiting;
            float distance,speed,pace,sill;
            Vector2 dodge;
            Track track,next;

            public void Set(TransitStop stop,int id,Vector2 point,float time)
            {
                visible=true;
                waiting=false;
                track=next=null;
                pace=speed=distance=0;
                sill=-1;
                local=point;
                dodge=Vector2.zero;
                walker.position=stop.World(point);
                walker.model=id;
                seatPhase=hold=0;
                entering=false;
                walker.scale=ResidentMesh.Size(id);
                walker.clock=time;
                walker.motion=walker.look=walker.turn=walker.direction=0;
                walker.cycle=Repeat(.17f*time,1);
                walker.yaw=walker.facing=Survey.Yaw(-stop.right-stop.forward*.38f);
                walker.footing=default;
            }

            public void Follow(Track line,float rate)
            {
                track=line;
                next=null;
                distance=0;
                pace=rate;
                sill=-1;
                waiting=false;
            }

            public void Transfer(TransitStop stop,Track line,float rate,int slot,bool boarding)
            {
                Follow(line,rate);
                seat=slot;
                entering=boarding;
                hold=slot*(boarding?1.58f:.22f);
                seatPhase=boarding?0:1;
                if(!boarding)
                {
                    local=stop.Cabin(BusBody.Seat(seat));
                    walker.position=stop.World(local);
                }
                // Centre the double-support phase over the 25 cm gap. The
                // first footprint is on the kerb, the next on the low floor
                // or vice versa. The shoe centre is 60 mm ahead of the ankle.
                sill=line.DistanceAt(stop.kerb-.123f);
            }

            public void Join(Track line)
            {
                if(waiting)Follow(line,1.19f);
                else next=line;
            }

            public void Update(TransitStop stop,float dt,in TransitSpace space)
            {
                if(!visible)return;
                var w=walker;
                w.clock+=dt;
                var last=w.position;
                if(hold>0)
                {
                    hold=Max(0,hold-dt);
                    w.motion=0;
                    return;
                }
                bool turnAtSeat=entering && waiting;
                if((turnAtSeat && Abs(DeltaAngle(w.yaw,Survey.Yaw(stop.forward)))<1) ||
                   (!entering && seatPhase>0))
                {
                    seatPhase=MoveTowards(seatPhase,entering?1:0,dt/Sidestep);
                    float side=SmoothStep(0,1,seatPhase/.71f);
                    float bend=SmoothStep(0,1,(seatPhase-.36f)/.64f);
                    var a=stop.Cabin(BusBody.Aisle(seat));
                    var b=stop.Cabin(BusBody.Seat(seat));
                    local=new Vector2(Lerp(a.x,b.x,bend),Lerp(a.y,b.y,side));
                    w.position=stop.World(local);
                    w.motion=w.turn=w.direction=0;
                    w.facing=w.yaw=Survey.Yaw(stop.forward);
                    w.look=MoveTowards(w.look,0,dt*92);
                    return;
                }
                if(!waiting)
                {
                    float rate=pace*(local.y<stop.kerb+.45f?.92f:1);
                    speed=MoveTowards(speed,Min(rate,Sqrt(4.5f*(track.Length-distance))),3.3f*dt);
                    distance=Min(track.Length,distance+speed*dt);
                    local=track.At(distance);
                    if(track.Length-distance<.008f)
                    {
                        if(next!=null)Follow(next,1.19f);
                        else {speed=0;waiting=true;}
                    }
                }
                var p=stop.World(local);
                Vector2 heading=entering && (waiting || distance>track.Length-.26f)?stop.forward:
                    waiting?-stop.right-stop.forward*.36f:
                    stop.World(track.At(distance+.24f))-stop.World(track.At(distance-.08f));
                float margin=Vector2.Dot(heading,stop.right)>0?.09f:.50f;
                var goal=local.y>stop.kerb+margin?space.Separate(stop,this,p,dodge,heading):Vector2.zero;
                dodge=Vector2.MoveTowards(dodge,goal,dt*1.68f);
                w.position=p+dodge;
                var change=w.position-last;
                float step=change.magnitude;
                w.facing=Survey.Yaw(heading);
                float old=w.yaw;
                w.yaw=MoveTowardsAngle(w.yaw,w.facing,dt*210);
                w.motion=MoveTowards(w.motion,Clamp01(step/(dt*1.24f)),dt*6);
                w.turn=Clamp01(Abs(DeltaAngle(old,w.yaw))/(dt*210))*(1-w.motion);
                w.direction=step>.001f?Clamp(DeltaAngle(w.yaw,Survey.Yaw(change)),-84,84):0;
                if(sill>=0 && distance<sill+1)
                {
                    float phase=(distance-sill+.06f*w.scale)/(ResidentRig.StrideLength(0)*w.scale);
                    w.cycle=Repeat(phase+.5f*(w.model%2),1);
                }
                else w.cycle=Repeat(w.cycle+Max(step/(ResidentRig.StrideLength(w.direction)*w.scale),w.turn*dt),1);
                float glance=waiting?-26+9*Sin(1.18f*w.clock):4*Sin(w.clock);
                if((space.eye-w.position).sqrMagnitude<7 && space.agl<1.7f)
                    glance=Clamp(DeltaAngle(w.yaw,Survey.Yaw(space.eye-w.position)),-37,37);
                w.look=MoveTowards(w.look,glance,dt*92);
            }
        }
    }
}
