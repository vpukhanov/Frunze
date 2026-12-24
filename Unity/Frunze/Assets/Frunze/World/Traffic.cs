using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Frunze
{
    /// <summary>Stable vehicle slots on the surveyed carriageways. Only the active
    /// members of a lane participate in its circular car-following chain.</summary>
    internal sealed partial class Traffic : System.IDisposable
    {
        static readonly string[] Types={"Estate","Liftback","SUV","Bus","City","Courier","Saloon","Wagon","Distant car","Distant wagon"};
        static readonly int[] Tones={0xb3baca,0x262d38,0x3b4041,0xbebeb8,0xf1f0e8,0x873c2f,0xeceae2,0x49627a};
        static readonly int[] Models={1,4,2,0,6,1,7,5,1};
        const int PerLane=10, Bus=3;
        internal const float LaneWidth=3.41f;
        const float BusAcceleration=1.48f,BerthDeceleration=1.55f;

        internal sealed class Path
        {
            readonly Vector2[] points;
            readonly float[] lengths;
            public readonly List<TransitStop> stops=new();
            public readonly List<Gate> gates=new(2);
            public readonly List<TransitLane.Block> blocks=new(8);
            public float Length=>lengths[lengths.Length-1];

            public Path(Vector2[] p)
            {
                points=p;
                lengths=new float[p.Length];
                for(int j=1;j<p.Length;j++)lengths[j]=lengths[j-1]+(p[j]-p[j-1]).magnitude;
            }

            public Vector2 At(float d)
            {
                int a=0,b=points.Length-1;
                while(b>a+1)
                {
                    int m=(a+b)/2;
                    if(lengths[m]<=d)a=m;else b=m;
                }
                return Vector2.Lerp(points[a],points[b],InverseLerp(lengths[a],lengths[b],d));
            }

            public Vector2 Axis(float s)=>(At(s+1.64f)-At(s-1.64f)).normalized;

            public float Project(Vector2 p)
            {
                float near=float.PositiveInfinity,result=0;
                for(int i=1;i<points.Length;i++)
                {
                    var v=points[i]-points[i-1];
                    var k=Clamp01(Vector2.Dot(p-points[i-1],v)/Max(.001f,v.sqrMagnitude));
                    var sq=(points[i-1]+v*k-p).sqrMagnitude;
                    if(sq>=near)continue;
                    near=sq;
                    result=Lerp(lengths[i-1],lengths[i],k);
                }
                return result;
            }
        }

        internal sealed class Car
        {
            public int lane,type,target,serial;
            public Path path;
            public float s,initial,cruise,speed,reverse,half,width,yaw,advance,planned;
            public Vector2 point,axis;
            public Vector4 color;
            public Car next,previous;
            public bool taken,braking;
            public float remaining;
            public int signal;
            public readonly int[] onboard=new int[2];
            public TransitLane pass;
            public Gate held;
            public bool IsBus=>type==Bus;
            public TransitStop Berth=>target<0?null:path.stops[target];
            public bool Servicing=>Berth!=null && Berth.vehicle==this;

            public void NextStop()
            {
                float last=Berth.s;
                target=(target+1)%path.stops.Count;
                float distance=Repeat(Berth.s-last,path.Length);
                remaining+=distance<.01f?path.Length:distance;
            }
        }

        readonly List<Car> cars=new(60);
        readonly List<Path> routes=new();
        readonly List<TransitStop> stops=new();
        readonly StreetBatch[] batches=new StreetBatch[Types.Length];
        readonly Pavement road;
        readonly Journey journey;
        readonly TransitRiders riders;
        readonly BusPlatform platforms;
        readonly List<PlatformDisplay> displays;
        float startTime;
        internal VehicleView nearVehicles;
        float elapsed;
        bool disposed,hidden,show=true,firstWalk;
        readonly List<Car> passing=new(12),requests=new(8);
        Vector2? driver;
        Vector2 driverAxis;
        float driverLength,driverWidth;
        List<(Vector2 point,float yaw,float halfLength,float halfWidth)> parked;

        public bool OnPlatform(Vector2 point)=>platforms.Contains(point);
        public int VehicleCount=>cars.Count;
        public IReadOnlyList<TransitStop> Stops=>stops;

        // Keep only the two passenger slots with a borrowed bus. The original
        // lane and its neighbours can be discarded if the survey is refreshed.
        public Car DetachedBus(int index)
        {
            var service=new Car{type=Bus,target=-1,taken=true};
            for(int i=0;i<2;i++)service.onboard[i]=cars[index].onboard[i];
            return service;
        }
        public int PassengersVisible=>riders.Visible;
        public bool ShowPassengers
        {
            get=>show;
            set{show=value;if(!show)riders.Hide();}
        }

        public Traffic(District district)
        {
            district.ReadSurvey();
            road=district.Terrain;
            journey=Application.isPlaying?Object.FindAnyObjectByType<Journey>():null;
            firstWalk=journey && journey.district==district && !journey.Started;
            riders=new TransitRiders(district);
            var sizes=new Vector2[Types.Length];
            for(int i=0;i<Types.Length;i++)
            {
                var mesh=district.street.Get(Types[i]);
                batches[i]=new StreetBatch(mesh,true,false,32);
                var b=mesh.bounds;
                sizes[i]=new Vector2(b.extents.x+Abs(b.center.x),b.extents.z+Abs(b.center.z));
            }
            var data=district.Data;
            foreach(var line in data.routes)
            {
                if(line.p.Length<2)continue;
                var path=new Path(line.p);
                if(path.Length>=24)routes.Add(path);
            }
            foreach(var group in data.groups)
                if(group.key=="Dyadkovo stop" || group.key=="Leskova stop")
                    foreach(var shelter in group.items)
                    {
                        var stop=TransitStop.Locate(data,routes,shelter,stops.Count);
                        if(stop==null)continue;
                        stop.Name=group.key=="Leskova stop"?"Leskova":"Dyadkovo";
                        stops.Add(stop);
                    }

            foreach(var group in data.groups)
                if(group.key=="Signal")AttachSignals(group);
            platforms=new BusPlatform(stops,road);
            displays=PlatformDisplay.Locate(stops,district);
            foreach(var path in routes)
            {
                path.stops.Sort((a,b)=>a.s.CompareTo(b.s));
                // Start a bus near the first boarding platform in travel
                // order on *both* approaches. Near the opening landmark
                // leave time for a short walk from the starting position.
                float origin=0;
                if(path.stops.Count>0)
                {
                    var first=path.stops[0];
                    bool near=data.landmarks.Length>0 &&
                        (first.shelter-data.landmarks[0].Point).sqrMagnitude<40*40;
                    origin=first.s-(near?26:48);
                }
                for(int n=0;n<3;n++)
                {
                    int first=cars.Count;
                    int count=Min(PerLane,Max(1,FloorToInt(path.Length/26)));
                    for(int j=0;j<count;j++)
                    {
                        int k=j+cars.Count;
                        int type=n==0 && j%2==0?Bus:Models[(k+n)%Models.Length];
                        int rgb=type==5?0xebede7:Tones[(k*3+n*5)%Tones.Length];
                        float offset=n==0?origin:path.Length*(n*.041f+.011f*Sin(j*3.13f+n*8));
                        var v=new Car
                        {
                            serial=cars.Count,lane=n,type=type,path=path,half=sizes[type].x,width=sizes[type].y,
                            initial=Repeat(offset+j*path.Length/count,path.Length),
                            cruise=type==Bus?9.25f:10.3f+n*1.56f,
                            color=new Survey.Item{tint=rgb}.Color
                        };
                        cars.Add(v);
                    }
                    for(int j=0;j<count;j++)
                    {
                        var car=cars[first+j];
                        car.next=cars[first+(j+1)%count];
                        car.next.previous=car;
                    }
                }
            }
            StartService();
        }

        void StartService()
        {
            startTime=elapsed;
            signalTime=0;
            requested=null;
            foreach(var stop in stops)stop.Reset();
            foreach(var v in cars)
            {
                v.s=v.initial;
                v.pass=default;
                v.held=null;
                v.pass.room=float.PositiveInfinity;
                v.speed=v.cruise;
                v.reverse=0;
                v.braking=false;
                v.target=-1;
                if(v.IsBus)
                {
                    v.onboard[0]=(v.serial/2+2)%6;
                    v.onboard[1]=(v.serial/2+5)%6;
                    float best=float.PositiveInfinity;
                    for(int i=0;i<v.path.stops.Count;i++)
                    {
                        float d=Repeat(v.path.stops[i].s-v.s,v.path.Length);
                        if(d>=best)continue;
                        best=d;v.target=i;
                    }
                    v.remaining=best;
                    if(v.target>=0)
                    {
                        v.speed=Min(v.speed,Sqrt(2*BerthDeceleration*best));
                        if(best<v.path.Length/5)
                        {
                            v.onboard[0]=v.Berth.LocalStyle(5);
                            v.onboard[1]=v.Berth.LocalStyle(2);
                        }
                    }
                }
                Place(v);
            }
        }

        public bool TryGetVehicle(int index,out string key,out Vector2 point,out float yaw,out Vector4 color,out float speed)
        {
            key=null;point=default;yaw=speed=0;color=default;
            if(disposed || (uint)index>=(uint)cars.Count || cars[index].taken)return false;
            var v=cars[index];
            key=Types[v.type];point=v.point;yaw=v.yaw;color=v.color;speed=v.speed-v.reverse;
            return true;
        }

        public bool TakeVehicle(int index)
        {
            if(disposed || (uint)index>=(uint)cars.Count || cars[index].taken)return false;
            var v=cars[index];
            firstWalk=false;
            if(v.Servicing && v.Berth.Busy)return false;
            if(v.Servicing)v.Berth.Release(true);
            v.previous.next=v.next;
            v.next.previous=v.previous;
            v.next=v.previous=v;
            v.taken=true;
            requested=null;
            return true;
        }

        // Rectangular footprint of the occupied vehicle, in plan metres.
        public void SetDriver(Vector2? point,float yaw,float halfLength,float halfWidth)
        {
            driver=point;
            driverAxis=Survey.Direction(yaw);
            driverLength=Max(0,halfLength);
            driverWidth=Max(0,halfWidth);
        }

        public void SetParked(List<(Vector2 point,float yaw,float halfLength,float halfWidth)> parked)
        {
            this.parked=parked;
        }

        public bool PassengerNear(Vector2 point,float radius)
        {
            if(disposed || hidden || !show || radius<0)return false;
            foreach(var stop in stops)
            {
                if((stop.shelter-point).sqrMagnitude>(radius+26)*(radius+26))continue;
                for(int i=0;i<TransitStop.RiderCount;i++)
                {
                    var r=stop.At(i);
                    if(r.visible && (point-r.walker.position).sqrMagnitude<=radius*radius)return true;
                }
            }
            return false;
        }

        internal static void Lane(Car v,float s,out float offset,out float slope,out int signal)
        {
            offset=LaneWidth*(1-v.lane);
            slope=0;
            signal=0;
            if(v.IsBus)
            {
                // A smooth bend into and out of the bay. Align the chassis with
                // the tangent of that bend even while travelling up a slope.
                foreach(var stop in v.path.stops)
                {
                    float d=s-stop.s;
                    if(d<-35 || d>26)continue;
                    float u=InverseLerp(-28,-2,d),w=InverseLerp(2,24,d);
                    float amount=stop.offset-LaneWidth;
                    offset+=amount*(SmoothStep(0,1,u)-SmoothStep(0,1,w));
                    slope+=amount*6*(u*(1-u)/26-w*(1-w)/22);
                    signal=d<0?1:d>0?-1:v.Servicing && stop.Departing?-1:0;
                }
            }
        }

        static void Place(Car v)
        {
            Vector2 f=v.path.Axis(v.s);
            var right=new Vector2(f.y,-f.x);
            Lane(v,v.s,out float offset,out float slope,out v.signal);
            v.pass.Offset(v.s,ref offset,ref slope,ref v.signal);
            v.point=v.path.At(v.s)+right*offset;
            v.axis=(f+right*slope).normalized;
            v.yaw=Survey.Yaw(v.axis);
        }

        // Clearance in the direction of travel to an oriented obstacle.
        static float Ahead(Car v,Vector2 point,Vector2 axis,float halfLength,float halfWidth)
        {
            var delta=point-v.point;
            if(delta.sqrMagnitude>88*88)return float.PositiveInfinity;
            float ahead=Vector2.Dot(delta,v.axis);
            if(ahead<=0)return float.PositiveInfinity;
            float side=Abs(delta.x*v.axis.y-delta.y*v.axis.x);
            float c=Abs(Vector2.Dot(v.axis,axis));
            float s=Abs(v.axis.x*axis.y-v.axis.y*axis.x);
            float width=s*halfLength+c*halfWidth;
            if(side>=v.width+width+.19f)return float.PositiveInfinity;
            return ahead-v.half-c*halfLength-s*halfWidth;
        }

        static bool OnFootway(Car v,Vector2 eye)
        {
            // A bus turns toward the kerb. Extending that transient heading
            // would stop it for people already clear on the pavement.
            if(!v.IsBus || v.pass.active)return false;
            foreach(var stop in v.path.stops)
            {
                if(Abs(v.s-stop.s)>45)continue;
                var p=stop.Local(eye);
                if(Abs(p.x)<16 && p.y>=stop.kerb+.52f)return true;
            }
            return false;
        }

        void Follow(Car v,Car front,ref float room,ref float goal)
        {
            float gap=Repeat(front.s-v.s,v.path.Length)-front.half-v.half;
            float reserve=front.pass.backup;
            // Leave the first driver room to turn if the player gets out.
            // Cars further back can maintain an ordinary following distance.
            if(driver.HasValue)
            {
                float reach=Ahead(front,driver.Value,driverAxis,driverLength,driverWidth);
                reserve=Max(reserve,TransitLane.TurningRoom(front)-reach);
            }
            FollowGap(v,front,gap-reserve,ref room,ref goal);
        }

        static void FollowGap(Car v,Car front,float gap,ref float room,ref float goal)
        {
            float available=Max(0,gap-1.95f);
            room=Min(room,available);
            // Account for reaction time and the leader's own stopping distance.
            float moving=Max(0,available-.83f*v.speed);
            goal=Min(goal,Sqrt(front.speed*front.speed+4.8f*moving));
            goal=Min(goal,.82f*front.speed+available*.92f);
        }

        static void StopAtBerth(Car v,float dt,ref float room,ref float goal)
        {
            if(v.Berth!=null)
            {
                float to=v.remaining;
                room=Min(room,to);
                // Target the speed at the *end* of the trapezoidal step.
                // This keeps the last centimetres at the same deceleration.
                goal=Min(goal,Max(0,Sqrt(2*BerthDeceleration*to)-BerthDeceleration*dt));
            }
        }

        static void Integrate(Car v,float room,float goal,float dt,bool hail)
        {
            float rate=goal<v.speed?hail?StopRate:4.1f:v.IsBus?BusAcceleration:2.22f;
            v.planned=MoveTowards(v.speed,goal,dt*rate);
            v.advance=(v.speed+v.planned)*.5f*dt;
            if(v.advance>=room){v.advance=room;v.planned=0;}
        }

        void Plan(Car v,Vector2 eye,float agl,float dt)
        {
            v.advance=0;
            if(v.Servicing){v.planned=0;return;}
            float room=v.pass.room,goal=Min(v.cruise,Sqrt(6.4f*room));
            ObserveSignals(v,Clock,dt,ref room,ref goal);
            YieldAtCrossing(v,ref room,ref goal);
            if(v.pass.active && v.pass.tight)goal=Min(goal,4.2f);
            if(v.next!=v)Follow(v,v.next,ref room,ref goal);
            if(passing.Count>0)
                foreach(var other in v.pass.active?cars:passing)
                {
                    if(other==v || other.taken || other.path!=v.path || other.lane==v.lane)continue;
                    if(v.pass.active?v.pass.Shares(other):other.pass.Shares(v))Follow(v,other,ref room,ref goal);
                }
            // If a stationary vehicle has been waiting for a gap, hold
            // approaching traffic back. Cars already alongside finish first.
            foreach(var waiting in requests)
            {
                if(waiting.path!=v.path || waiting.lane==v.lane ||
                   (waiting.pass.request & (1<<v.lane))==0)continue;
                float gap=waiting.s-v.s-waiting.half-v.half;
                if(gap<4.7f || gap>68)continue;
                float line=Max(0,gap-5.15f);
                room=Min(room,line);
                goal=Min(goal,Sqrt(5.9f*line));
            }
            StopAtBerth(v,dt,ref room,ref goal);
            if(driver.HasValue || agl<3.5f && !OnFootway(v,eye))
            {
                float gap=driver.HasValue?
                    Ahead(v,driver.Value,driverAxis,driverLength,driverWidth)-(v.IsBus?4.1f:2.56f):
                    Ahead(v,eye,v.axis,.40f,.38f)-1.14f;
                float safe=Max(0,gap);
                room=Min(room,safe);
                goal=Min(goal,Sqrt(6.8f*safe));
            }
            // Keep following-distance, berth and pedestrian constraints when
            // the player signals from the pavement.
            if(v==requested)
            {
                room=Min(room,stoppingDistance);
                goal=Min(goal,Max(0,Sqrt(2*StopRate*stoppingDistance)-StopRate*dt));
            }
            Integrate(v,room,goal,dt,v==requested);
            if(v.pass.Backing)
            {
                Vector2 tail=v.point-v.axis*(v.half+1.4f);
                bool clear=driver.HasValue?(driver.Value-tail).sqrMagnitude>(driverLength+2)*(driverLength+2):
                    agl>3.5f || (eye-tail).sqrMagnitude>9;
                v.planned=0;
                v.advance=clear?-v.pass.Reverse(v,cars,.98f*dt):0;
            }
        }

        internal void Advance(Vector2 eye,float agl,float dt)
        {
            if(disposed || dt<=0)return;
            int steps=Max(1,CeilToInt(dt/.05f));
            float step=dt/steps;
            foreach(var path in routes)
            {
                path.blocks.Clear();
                if(parked==null)continue;
                foreach(var item in parked)
                {
                    var block=new TransitLane.Block(path,item);
                    if(Abs(block.lateral)<12)path.blocks.Add(block);
                }
            }
            var space=new TransitSpace(eye,agl,driver,driverAxis,driverLength,driverWidth,parked,
                journey?journey.Player?.Obstacles:null);
            // People at a manually served stop must be able to walk through
            // the bus doors. At every other stop the driver remains solid.
            var aboard=new TransitSpace(eye,10,null,driverAxis,0,0,parked,journey?journey.Player?.Obstacles:null);
            for(int i=0;i<steps;i++)
            {
                elapsed+=step;
                signalTime+=step;
                if(requested!=null && (elapsed>=releaseAt || requested.taken || requested.Servicing || driver.HasValue))
                    requested=null;
                foreach(var stop in stops)stop.Advance(step,stop.DriverService?aboard:space);
                passing.Clear();
                requests.Clear();
                foreach(var car in cars)
                {
                    if(car.taken)continue;
                    car.pass.Consider(car,cars,step);
                    if(car.pass.active)passing.Add(car);
                    else if(car.pass.request!=0 && car.pass.delay>.52f)requests.Add(car);
                }
                if(parked!=null && parked.Count!=0)
                    foreach(var car in cars)
                        if(!car.taken && car.pass.Backing)car.pass.MakeRoom(car);
                // Evaluate all accelerations before any vehicle moves.
                foreach(var car in cars)if(!car.taken)Plan(car,eye,agl,step);
                foreach(var car in cars)
                {
                    if(car.taken)continue;
                    var stop=car.Berth;
                    car.braking=car.Servicing || car.planned<car.speed-.15f*step || car.planned<.3f;
                    if(car==requested)stoppingDistance=Max(0,stoppingDistance-car.advance);
                    car.speed=car.planned;
                    car.reverse=Max(0,-car.advance/step);
                    car.s=Repeat(car.s+car.advance,car.path.Length);
                    if(stop==null){Place(car);continue;}
                    car.remaining=Max(0,car.remaining-car.advance);
                    if(stop.vehicle==null && car.remaining<=.78f*step*step && car.speed==0)
                    {
                        car.s=stop.s;car.speed=car.remaining=0;
                        stop.Arrive(car);
                    }
                    Place(car);
                }
            }
        }

        int passengerFrame=-1;
        internal float NearestArrival(TransitStop origin)
        {
            float best=origin.path.Length;
            foreach(var c in cars)
            {
                if(c.path!=origin.path || c.taken || !c.IsBus)continue;
                if(c.Servicing && c.Berth==origin && origin.Departing)continue;
                if(c.Berth==origin)best=Min(best,c.remaining);
                else best=Min(best,Repeat(origin.s-c.s,c.path.Length));
            }
            return best;
        }

        internal bool HasService(TransitStop start,TransitStop end,out TransitStop blocked)
        {
            blocked=null;
            foreach(var c in cars)
            {
                if(c.path!=start.path || c.taken || !c.IsBus)continue;
                if(parked==null || parked.Count==0)return true;
                // Screen only the two platforms, using the current parked
                // footprints even on the frame the player hands back a car.
                foreach(var car in parked)
                {
                    if((car.point-start.Parking).sqrMagnitude>52*52 &&
                       (car.point-end.Parking).sqrMagnitude>52*52)continue;
                    var b=new TransitLane.Block(c.path,car);
                    if(TransitLane.Bypasses(c,start,b))blocked=start;
                    else if(TransitLane.Bypasses(c,end,b))blocked=end;
                    if(blocked!=null)break;
                }
                return true;
            }
            return false;
        }

        internal void StepWithPassenger(Car bus,float dt)
        {
            passengerFrame=Time.frameCount;
            // An observer aboard a bus is not a pedestrian in its path.
            Advance(bus.point,10,dt);
        }

        public int Draw(Vector2 eye,float agl,float dt,Material material)
        {
            if(disposed)return 0;
            hidden=false;
            bool live=Application.isPlaying;
            if(dt>0 && firstWalk && journey && journey.Started)
            {
                // The welcome panorama can run for minutes. Its cut to street
                // level starts the timetable independently of time on the menu.
                firstWalk=false;
                StartService();
            }
            if(live)platforms.Show(material);
            if(passengerFrame!=Time.frameCount)Advance(eye,agl,dt);
            foreach(var batch in batches)batch.Clear();
            int count=0;
            float radius=agl>26?520:330;
            Car riding=journey?journey.Trip?.Coach:null;
            foreach(var v in cars)
            {
                if(v.taken)continue;
                var delta=eye-v.point;
                float dist=delta.sqrMagnitude;
                if(dist>radius*radius)continue;
                if(v!=riding && !driver.HasValue && agl<3.25f && Abs(Vector2.Dot(delta,v.axis))<v.half-.13f &&
                   Abs(delta.x*v.axis.y-delta.y*v.axis.x)<v.width-.24f)continue;
                var p=Survey.World(v.point,road.Ground(v.point)+.004f);
                var rot=road.Grade(v.point,v.yaw);
                var spec=VehicleSpec.Of(Types[v.type]);
                var pose=Matrix4x4.TRS(p,rot,Vector3.one);
                nearVehicles?.Beams?.Add(spec,pose,v.braking,false,false);
                if(nearVehicles!=null && dist<98*98)
                {
                    nearVehicles.Cabin(spec,pose,v.serial,dist,true,v,v.Servicing?v.Berth:null);
                    if(v.IsBus)nearVehicles.Contact(spec,pose,dist);
                    else if(spec.radius>.1f)
                    {
                        var tint=v.color;
                        tint.w=(v.serial+67)%128;
                        var motor=new Vector4(-Repeat(v.s/spec.radius,2*PI),0,spec.radius,v.braking?1:.5f);
                        if(nearVehicles.Add(spec,pose,tint,motor,dist,speed:v.speed)){count++;continue;}
                    }
                }
                if(live && v.IsBus && nearVehicles!=null && dist<BusBody.DetailRange*BusBody.DetailRange)
                {
                    nearVehicles.Coach.Add(v,p,rot,elapsed,v==riding);
                }
                else
                {
                    int k=v.type;
                    if(!v.IsBus && dist>74*74)k=(k==0||k==2||k==5||k==7)?9:8;
                    batches[k].Add(pose,v.color);
                }
                count++;
            }
            foreach(var batch in batches)batch.Submit(material);
            if(live && nearVehicles!=null)
                foreach(var display in displays)
                    display.Show(this,eye,elapsed-startTime,journey?journey.district.LocalMinutes:14*60,nearVehicles.Signage);
            if(show && live)riders.Draw(stops,eye,agl,material);
            else riders.Hide();
            return count;
        }

        public void Hide(){hidden=true;riders.Hide();}

        public void Dispose()
        {
            if(disposed)return;
            disposed=true;
            riders.Dispose();
            platforms.Dispose();
            foreach(var display in displays)display.Dispose();
        }
    }
}
