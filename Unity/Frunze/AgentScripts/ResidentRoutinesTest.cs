using System;
using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using UnityEngine;
using Frunze;
using static UnityEngine.Mathf;

// Independent Play Mode replay. The live clock, camera, traffic and player
// are untouched. Run after the district and the parked fleet have loaded.
public static class ResidentRoutinesTest
{
    const BindingFlags I=BindingFlags.Instance|BindingFlags.Public|BindingFlags.NonPublic;
    static void Check(bool ok,string reason)
    {
        if(!ok)throw new InvalidOperationException(reason);
    }
    static object Read(object o,string field)=>o.GetType().GetField(field,I).GetValue(o);
    static T Bind<T>(object o,string key) where T:Delegate=>
        (T)o.GetType().GetMethod(key,I).CreateDelegate(typeof(T),o);

    // Bind the typed List<Walker> only once. The recorded section includes
    // the ordinary steering pass without per-call reflection or boxing.
    static Action<Vector2,float,float> Driver<T>(object movement,T walkers)
    {
        var tick=Bind<Action<T,Vector2,float,float>>(movement,"Advance");
        return (eye,height,dt)=>tick(walkers,eye,height,dt);
    }

    sealed class Sim:IDisposable
    {
        readonly object residents,traffic,schedule;
        readonly Action<Vector2,float,float,float> clock;
        public readonly Action<Vector2,float,float> move,flow;
        public readonly Func<Vector2,bool> clear;
        public readonly Func<Vector2,float,bool> aboard;
        public readonly Action hide;
        public readonly IList paths;
        public readonly FieldInfo position;
        public readonly Dictionary<object,string> labels=new();
        public int Period=>(int)Read(schedule,"period");
        public ObstacleMap UsePrivateObstacles(District district)
        {
            var space=Read(residents,"movement");
            var map=new ObstacleMap(district);
            space.GetType().GetField("obstacles",I).SetValue(space,map);
            Check(ReferenceEquals(map,Read(space,"obstacles")),"Missing private vehicle map");
            return map;
        }

        public Sim(District district)
        {
            var asm=typeof(District).Assembly;
            traffic=Activator.CreateInstance(asm.GetType("Frunze.Traffic",true),new object[]{district});
            residents=Activator.CreateInstance(asm.GetType("Frunze.Residents",true),new object[]{district});
            residents.GetType().GetMethod("AtLights",I).Invoke(residents,new[]{district.Data,traffic});
            var movement=Read(residents,"movement");
            paths=(IList)Read(residents,"paths");
            position=paths[0].GetType().GetField("position",I);
            schedule=Read(movement,"schedule");
            clock=Bind<Action<Vector2,float,float,float>>(schedule,"Synchronize");
            // Replay arbitrary hours without assigning District's read-only
            // clock. All other steering, timing and traffic remain live.
            movement.GetType().GetField("schedule",I).SetValue(movement,null);
            move=(Action<Vector2,float,float>)typeof(ResidentRoutinesTest)
                .GetMethod("Driver",BindingFlags.NonPublic|BindingFlags.Static)
                .MakeGenericMethod(paths.GetType()).Invoke(null,new[]{movement,paths});
            clear=Bind<Func<Vector2,bool>>(movement,"Clear");
            flow=Bind<Action<Vector2,float,float>>(traffic,"Advance");
            aboard=Bind<Func<Vector2,float,bool>>(traffic,"PassengerNear");
            hide=Bind<Action>(residents,"Hide");
            var map=asm.GetType("Frunze.ResidentMap",true);
            foreach(var field in map.GetFields(BindingFlags.Public|BindingFlags.Static))
                labels.Add(field.GetValue(null),field.Name);
        }

        public void At(float hour,Vector2 eye,float dt=1f/30)=>
            clock(eye,dt,hour,hour>=22 || hour<5?1:0);
        public Vector2 Point(object who)=>(Vector2)position.GetValue(who);
        public void Dispose(){((IDisposable)residents).Dispose();((IDisposable)traffic).Dispose();}
    }

    sealed class Sample
    {
        public readonly object actor,routine,partner;
        public readonly string name;
        public readonly int index;
        public Vector2 last;
        public float distance,maxGap;
        public int seat,holds,carry,phone,ball;
        public Sample(Sim sim,int id,object trip)
        {
            index=id;actor=sim.paths[id];routine=trip;
            name=sim.labels[Read(trip,"route")];
            partner=Read(trip,"companion");
            last=sim.Point(actor);
        }
    }

    static object PeriodRun(District d,int hour,int period,Vector2 view,int seconds,int hz=30)
    {
        using var sim=new Sim(d);
        // Set the clock out of range, as at a first visit to this street.
        var away=new Vector2(-900,-900);
        sim.At(hour,away);
        Check(sim.Period==period,"Unexpected daily profile at "+hour);
        var active=new List<Sample>();
        var paths=sim.paths;
        int pupils=0,crossings=0;
        for(int i=0;i<paths.Count;i++)
        {
            var trip=Read(paths[i],"routine");
            if(Read(paths[i],"crossing")!=null)crossings++;
            if(trip==null)continue;
            var row=new Sample(sim,i,trip);
            active.Add(row);
            if((int)Read(row.actor,"model")>=6)
            {
                pupils++;
                Check(row.partner!=null && (int)Read(row.partner,"model")<6,"Pupil without a guardian");
            }
        }
        bool night=period==3;
        Check(crossings==6,"A crossing was removed");
        Check(night?pupils==0 && paths.Count<38:pupils>=4 && paths.Count>63,"Incorrect time-dependent population");
        Check(active.Count>=(night?6:24),"Missing local trips");
        var people=new Vector2[paths.Count];
        var type=active[0].routine.GetType();
        var height=type.GetProperty("Height",I);
        var sign=type.GetField("sign",I);
        var seat=type.GetField("seat",I);
        var hand=type.GetField("hand",I);
        var bag=type.GetField("bag",I);
        var phone=type.GetField("phone",I);
        float gap=99,frame=0,widest=0;
        string worst="",slow="";
        int invalid=0,touches=0,steps=0;
        float dt=1f/hz;
        int sampleRate=Max(1,RoundToInt(hz*.2f));
        var timer=System.Diagnostics.Stopwatch.StartNew();
        for(int i=0;i<seconds*hz;i++)
        {
            sim.flow(view,0,dt);
            sim.move(view,0,dt);
            if(i%sampleRate!=0)continue;
            for(int k=0;k<people.Length;k++)people[k]=sim.Point(paths[k]);
            foreach(var s in active)
            {
                var r=s.routine;
                var p=people[s.index];
                float travelled=Vector2.Distance(p,s.last);
                s.distance+=travelled;s.last=p;
                if(travelled>frame){frame=travelled;slow=s.name;}
                if(!sim.clear(p))invalid++;
                if(sim.aboard(p,.6f))touches++;
                for(int j=0;j<people.Length;j++)if(j!=s.index)
                    gap=Min(gap,(p-people[j]).sqrMagnitude);
                if(s.partner!=null)
                {
                    var peer=Read(s.partner,"routine");
                    Check((int)sign.GetValue(r)==(int)sign.GetValue(peer),"Mismatched pair on "+s.name);
                    Check(ReferenceEquals(Read(r,"route"),Read(peer,"route")),"Different paths for a pair on "+s.name);
                    float dist=Vector2.Distance(sim.Point(s.partner),p);
                    if(dist>widest){widest=dist;worst=s.name;}
                    s.maxGap=Max(dist,s.maxGap);
                }
                if((float)seat.GetValue(r)>.99f)s.seat++;
                if((float)hand.GetValue(r)>.99f)s.holds++;
                if((float)bag.GetValue(r)>.99f)s.carry++;
                if((float)phone.GetValue(r)>.9f)s.phone++;
                if((float)height.GetValue(r)>.8f)s.ball++;
                steps++;
            }
        }
        timer.Stop();
        int arrivals=0,departures=0,connections=0,rested=0,held=0,threw=0,shopped=0,read=0,successful=0;
        float metres=0;
        var missing=new List<string>();
        foreach(var s in active)
        {
            int visits=(int)Read(s.routine,"visits");
            int leaves=(int)Read(s.routine,"leaves");
            arrivals+=visits;
            departures+=leaves;
            connections+=(int)Read(s.routine,"connections");
            if(visits>0 && leaves>0 && s.distance>seconds*.17f)successful++;
            else missing.Add(s.name);
            metres+=s.distance;
            if(s.seat>0)rested++;
            if(s.holds>0)held++;
            if(s.ball>0)threw++;
            if(s.carry>0)shopped++;
            if(s.phone>0)read++;
        }
        var prior=sim.Point(active[0].actor);
        int before=paths.Count;
        sim.At(night?8:23,view,0);
        sim.move(view,0,0);
        sim.hide();
        Check(sim.Period==period && paths.Count==before && sim.Point(active[0].actor)==prior,
            "A clock change while paused or hiding caused travel");
        Check(invalid==0,"Off a walkable surface at "+hour+" count "+invalid);
        Check(touches==0,"Passenger contact during a trip at "+hour);
        Check(gap>.65f*.65f,"Resident overlap at "+hour+" nearest "+Sqrt(gap));
        Check(widest<3.6f,"Companions split on "+worst+" by "+widest);
        Check(frame<.94f,"Unexpected position jump on "+slow+" of "+frame+" m");
        Check(successful==active.Count,"Inactive local journeys at "+hour+" on "+string.Join(",",missing));
        Check(night || held>0 && shopped>0,"Missing joint walks or errands");
        Check(period!=1 && period!=2 || rested>=4 && threw>=2,"No bench or ball activity");
        Check(read>0,"Missing wait at the platform or workplace");
        Check(connections>0,"Nobody continued beyond a waypoint");
        return new{hour,hz,count=paths.Count,crossings,routines=active.Count,pupils,successful,missing,
            arrivals,departures,connections,metres=Round(metres),rested,held,threw,shopped,read,steps,
            invalid,touches,minimum=Sqrt(gap),widest,worst,frame,ms=timer.ElapsedMilliseconds};
    }

    public static object Run()
    {
        var d=UnityEngine.Object.FindAnyObjectByType<District>();
        Check(Application.isPlaying && d && d.Terrain!=null,"Run in the loaded district in Play Mode");
        return new[]{
            PeriodRun(d,8,0,new Vector2(115,238),300),
            PeriodRun(d,14,1,new Vector2(334,-116),300),
            PeriodRun(d,19,2,new Vector2(208,104),300),
            PeriodRun(d,23,3,new Vector2(161,-14),300)
        };
    }

    public static object Rates()
    {
        var d=UnityEngine.Object.FindAnyObjectByType<District>();
        return new[]{
            PeriodRun(d,8,0,new Vector2(110,239),300,15),
            PeriodRun(d,14,1,new Vector2(309,-51),300,24),
            PeriodRun(d,19,2,new Vector2(161,-14),300,45),
            PeriodRun(d,19,2,new Vector2(334,-116),300,60),
            PeriodRun(d,8,0,new Vector2(150,195),300,90),
            PeriodRun(d,23,3,new Vector2(161,-14),300,120)
        };
    }

    static object Time(District d,int hour,Vector2 eye)
    {
        using var sim=new Sim(d);
        sim.At(hour,new Vector2(-900,-900));
        const float dt=1f/60;
        const int samples=7200;
        var timings=new long[samples];
        for(int i=0;i<360;i++)
        {
            sim.flow(eye,0,dt);
            sim.At(hour,eye,dt);
            sim.move(eye,0,dt);
        }
        long sum=0,bytes=0;
        for(int i=0;i<samples;i++)
        {
            sim.flow(eye,0,dt);
            long first=GC.GetAllocatedBytesForCurrentThread();
            long start=System.Diagnostics.Stopwatch.GetTimestamp();
            sim.At(hour,eye,dt);
            sim.move(eye,0,dt);
            long elapsed=System.Diagnostics.Stopwatch.GetTimestamp()-start;
            bytes+=GC.GetAllocatedBytesForCurrentThread()-first;
            timings[i]=elapsed;
            sum+=elapsed;
        }
        Array.Sort(timings);
        double ms=1000d/System.Diagnostics.Stopwatch.Frequency;
        return new{hour,count=sim.paths.Count,samples,meanMs=ms*sum/samples,p95Ms=ms*timings[samples*95/100],
                   p99Ms=ms*timings[samples*99/100],bytes};
    }

    public static object Performance()
    {
        var d=UnityEngine.Object.FindAnyObjectByType<District>();
        Check(Application.isPlaying && d && d.Terrain!=null,"Run after entering the district");
        return new[]{Time(d,8,new Vector2(115,238)),Time(d,14,new Vector2(334,-116)),
            Time(d,19,new Vector2(208,104)),Time(d,23,new Vector2(161,-14))};
    }

    // Exercise live time-prefixed links. Visibility rules for continuous motion
    // must not prevent a new shift from arriving on a camera cut.
    public static async System.Threading.Tasks.Task<object> Arrivals()
    {
        Check(Application.isPlaying,"Play Mode");
        var j=UnityEngine.Object.FindAnyObjectByType<Journey>();
        var labels=new Dictionary<object,string>();
        var map=typeof(District).Assembly.GetType("Frunze.ResidentMap",true);
        foreach(var field in map.GetFields(BindingFlags.Public|BindingFlags.Static))
            labels.Add(field.GetValue(null),field.Name);
        var samples=new List<object>();
        async System.Threading.Tasks.Task Visit(string destination,string expected)
        {
            j.VisitMap(destination);
            int frame=UnityEngine.Time.frameCount;
            while(UnityEngine.Time.frameCount-frame<6)await System.Threading.Tasks.Task.Yield();
            var actors=(IList)Read(Read(j.street,"locals"),"paths");
            int nearby=0,pupils=0;
            float closest=10000;
            foreach(var w in actors)
            {
                var trip=Read(w,"routine");
                if(trip==null)continue;
                float distance=((Vector2)Read(w,"position")-j.Player.Point).magnitude;
                if(distance<27)nearby++;
                if((int)Read(w,"model")>=6)pupils++;
                if(labels[Read(trip,"route")]==expected)closest=Min(closest,distance);
            }
            Check(j.district.LocalHour!=23 || pupils==0,"Night school group at "+destination);
            Check(closest<30,"Missing "+expected+" at "+destination+" · "+closest+" m");
            samples.Add(new{destination,actors=actors.Count,pupils,nearby,expected,closest});
        }
        await Visit("night-shelter","Avenue");
        await Visit("morning-gate","SchoolRun");
        await Visit("night-shelter","Avenue");
        await Visit("day-playground","Swings");
        await Visit("night-shelter","Avenue");
        await Visit("sunset-parcels","Collect");
        return samples;
    }

    public static object Return()
    {
        var d=UnityEngine.Object.FindAnyObjectByType<District>();
        using var sim=new Sim(d);
        var street=d.GetComponent<StreetLife>();
        var facing=street && street.observer?Survey.Plan(street.observer.transform.forward):Vector2.zero;
        var court=new Vector2(334,-116);
        var away=new Vector2(45,300);
        const float dt=.05f;
        int kept=0,added=0,removed=0,transitions=0;
        var snap=new Dictionary<object,Vector2>();
        var atHome=new HashSet<object>();
        var counts=new List<int>();
        bool Visible(Vector2 p,Vector2 eye)=>
            (p-eye).sqrMagnitude<145*145 && ((p-eye).sqrMagnitude<5*5 || Vector2.Dot(p-eye,facing)>-3.49f);
        foreach(var hour in new[]{14,19,23,8,14})
        {
            for(int i=0;i<360;i++)
            {
                var eye=i>=120 && i<260?away:court;
                snap.Clear();
                foreach(var w in sim.paths)snap.Add(w,sim.Point(w));
                sim.At(hour,eye,dt);
                foreach(var w in sim.paths)
                {
                    var p=sim.Point(w);
                    if(snap.TryGetValue(w,out var previous))
                    {
                        Check((p-previous).sqrMagnitude<1e-8f,"A clock change moved an existing resident");
                        if(Visible(p,eye))kept++;
                        snap.Remove(w);
                    }
                    else
                    {
                        Check(!Visible(p,eye),"A resident appeared in the shot");
                        added++;
                    }
                }
                foreach(var item in snap)
                {
                    Check(!Visible(item.Value,eye),"A resident disappeared in the shot");
                    removed++;
                }
                if(i==0)transitions++;
                sim.flow(eye,0,dt);sim.move(eye,0,dt);
                if(i==119)
                {
                    atHome.Clear();
                    foreach(var w in sim.paths)if((sim.Point(w)-court).sqrMagnitude<30*30)atHome.Add(w);
                }
            }
            if(hour==14)
            {
                int together=0;
                foreach(var w in atHome)if(sim.paths.Contains(w))together++;
                int back=0;
                foreach(var w in sim.paths)if((sim.Point(w)-court).sqrMagnitude<30*30)back++;
                Check(together==atHome.Count && back>=3,
                    $"The playground started with {atHome.Count}, kept {together} and had {back} residents on return");
            }
            if(hour==23)
            {
                foreach(var w in sim.paths)Check((int)Read(w,"model")<6,"A school walk stayed on at night");
                Check(sim.paths.Count<36,"Late crowd failed to thin after leaving the district");
            }
            counts.Add(sim.paths.Count);
        }
        Check(added>20 && removed>20,"No change of shift");
        return new{transitions,counts,added,removed,kept};
    }

    static object Bench(District district,string label)
    {
        using var sim=new Sim(district);
        sim.At(19,new Vector2(-900,-900));
        object w=null,r=null;
        foreach(var person in sim.paths)
        {
            var trip=Read(person,"routine");
            if(trip==null || sim.labels[Read(trip,"route")]!=label)continue;
            w=person;r=trip;break;
        }
        Check(w!=null,"No walking route to "+label);
        var asm=typeof(District).Assembly;
        var builder=asm.GetType("Frunze.ResidentMesh",true);
        var rigType=asm.GetType("Frunze.ResidentRig",true);
        var rig=Activator.CreateInstance(rigType,new object[]{district.Terrain,district.surfaces});
        var show=rigType.GetMethod("Show");
        var sit=rigType.GetMethod("Bench");
        var body=(SkinnedMeshRenderer)Read(rig,"body");
        var head=body.bones[2];
        var build=Activator.CreateInstance(builder,new[]{w.GetType().GetProperty("Outfit",I).GetValue(w),(object)true});
        var mesh=(Mesh)builder.GetMethod("Create").Invoke(build,null);
        var sample=new Mesh();
        try
        {
            var point=sim.Point(w);
            var terrain=district.Terrain;
            var end=Read(Read(r,"route"),"b");
            var target=(Vector2)Read(end,"point");
            var forward=Survey.Direction((float)Read(end,"yaw"));
            var eye=target+forward*3.7f;
            float top=(float)Read(end,"seatTop");
            var center=target-forward*.77f;
            if(float.IsNaN(top))top=terrain.Ground(center)+Max(0,terrain.Kerb(center)-.06f)+.542f;
            var bind=mesh.vertices;
            var feet=new List<int>();
            var seat=new List<int>();
            for(int i=0;i<bind.Length;i++)
            {
                if(bind[i].y<.007f)feet.Add(i);
                if(Abs(bind[i].y-.83f)<.002f && bind[i].x<=0 && Abs(bind[i].z)<.12f)seat.Add(i);
            }
            Check(feet.Count>12 && seat.Count>2,"Failed to locate shoe and trouser seams");
            var points=new List<Vector3>();
            var root=body.transform;
            Vector3 World(int i)=>root.position+root.rotation*points[i];
            int frames=0,settled=0;
            float minSole=99,maxSole=-99,maxStep=0,minHip=99,maxHip=-99,slide=0;
            var prior=Vector3.zero;
            var initial=Vector3.zero;
            bool finished=false;
            const float dt=1f/60;
            w.GetType().GetField("detail",I).SetValue(w,2);
            for(int i=0;i<65*60;i++)
            {
                sim.flow(eye,0,dt);sim.move(eye,0,dt);
                point=sim.Point(w);
                var pos=Survey.World(point,terrain.Feet(point)+.002f);
                show.Invoke(rig,new object[]{mesh,w,pos,0f,0f});
                float phase=(float)Read(r,"seat");
                if(phase>0)sit.Invoke(rig,new[]{w,r});
                var current=head.TransformPoint(new Vector3(.012f,1.63f,0));
                if(i>0 && (phase>0 || frames>0))maxStep=Max(maxStep,(current-prior).magnitude);
                prior=current;
                if(phase<=0)
                {
                    if(settled>0){finished=true;break;}
                    continue;
                }
                frames++;
                if(phase<.9999f || i%12!=0)continue;
                body.BakeMesh(sample);sample.GetVertices(points);
                if(settled==0)initial=World(feet[0]);
                slide=Max(slide,(initial-World(feet[0])).magnitude);
                float a=99,b=99;
                foreach(int k in feet)
                {
                    var p=World(k);
                    float gap=p.y-terrain.Feet(Survey.Plan(p));
                    if(bind[k].z<0)a=Min(a,gap);else b=Min(b,gap);
                }
                minSole=Min(minSole,Min(a,b));maxSole=Max(maxSole,Max(a,b));
                foreach(int k in seat)
                {
                    float gap=World(k).y-top;
                    minHip=Min(minHip,gap);maxHip=Max(maxHip,gap);
                }
                settled++;
            }
            Check(settled>=18 && finished,"Did not sit and stand at "+label);
            Check(minSole>-.012f && maxSole<.024f && slide<.027f,
                $"Foot support on {label} from {minSole} to {maxSole}, drift {slide}");
            Check(minHip>-.013f && maxHip<.014f,$"Seat fit at {label} from {minHip} to {maxHip}");
            Check(maxStep<.083f,$"Unsteady seat transition at {label}, head step {maxStep}");
            return new{label,frames,settled,minSole,maxSole,slide,minHip,maxHip,maxStep};
        }
        finally
        {
            UnityEngine.Object.Destroy(mesh);
            UnityEngine.Object.Destroy(sample);
            rigType.GetMethod("Dispose").Invoke(rig,null);
        }
    }

    public static object Benches()
    {
        var d=UnityEngine.Object.FindAnyObjectByType<District>();
        var rows=new List<object>();
        foreach(var label in new[]{"Overlook","Sandpit","Avenue","EastBench","ToPark","UnderTrees","Coffee"})
            rows.Add(Bench(d,label));
        return rows;
    }

    // Drop a car across a school route after the trip has begun. Use a new
    // obstacle index, separate from the one owned by the player's Journey.
    static object Blockade(District district,int mode)
    {
        using var sim=new Sim(district);
        var map=sim.UsePrivateObstacles(district);
        sim.At(8,new Vector2(-900,-900));
        var people=new List<object>();
        foreach(var person in sim.paths)
        {
            var trip=Read(person,"routine");
            if(trip!=null && sim.labels[Read(trip,"route")]=="Kindergarten")people.Add(person);
        }
        Check(people.Count==2,"Missing school pair");
        var routine=Read(people[0],"routine");
        var route=Read(routine,"route");
        var at=Bind<Func<float,Vector2>>(route,"At");
        float start=(float)Read(routine,"station");
        float t=start+6.4f;
        var spot=at(t);
        float angle=Survey.Yaw(at(t+.24f)-at(t-.24f));
        var hull=typeof(District).Assembly.GetType("Frunze.VehicleHull",true);
        var box=Activator.CreateInstance(hull,new object[]{spot,angle,2.15f,.9f});
        var closest=hull.GetMethod("Closest",I);
        var driver=typeof(ObstacleMap).GetProperty("Driver",I);
        object outline=null;
        float minimum=99,widest=0,recovery=0;
        var last=new[]{sim.Point(people[0]),sim.Point(people[1])};
        int changes=0,prev=1;
        const int hz=30;
        for(int i=0;i<205*hz;i++)
        {
            if(i==hz)
            {
                if(mode==1)driver.SetValue(map,box);
                if(mode==2)outline=typeof(ObstacleMap).GetMethod("Park",I).Invoke(map,new object[]{box,1.55f});
            }
            if(i==25*hz)
            {
                if(mode==1)driver.SetValue(map,null);
                if(mode==2)typeof(ObstacleMap).GetMethod("Vacate",I).Invoke(map,new[]{(object)spot,outline});
            }
            var view=mode==0 && i>=hz && i<25*hz?spot:new Vector2(109,244);
            sim.flow(view,0,1f/hz);sim.move(view,0,1f/hz);
            for(int j=0;j<2;j++)
            {
                var p=sim.Point(people[j]);
                if(i>=hz && i<25*hz)
                {
                    var q=mode==0?spot:(Vector2)closest.Invoke(box,new object[]{p});
                    minimum=Min(minimum,Vector2.Distance(p,q));
                }
                if(i>=25*hz)recovery+=Vector2.Distance(p,last[j]);
                last[j]=p;
                Check(sim.clear(p),"A walker entered the blocked area");
            }
            widest=Max(widest,Vector2.Distance(last[0],last[1]));
            int sign=(int)Read(routine,"sign");
            if(sign!=prev){changes++;prev=sign;}
        }
        Check(minimum>=(mode==0?.63f:mode==1?.42f:.36f) && minimum<4,$"Obstacle clearance {minimum} in mode {mode}");
        Check(widest<3.6f && recovery>130 && changes>=1,$"Pair stalled or split in mode {mode} gap {widest}, travel {recovery}");
        return new{mode,minimum,widest,recovery,changes};
    }

    public static object Obstacles()
    {
        var d=UnityEngine.Object.FindAnyObjectByType<District>();
        return new[]{Blockade(d,0),Blockade(d,1),Blockade(d,2)};
    }

    // Follow a visible family through the school gate. Even when a
    // night preset is selected halfway along the school access path,
    // they should take the same gate home and remain on their doorstep.
    public static object Home()
    {
        var d=UnityEngine.Object.FindAnyObjectByType<District>();
        using var sim=new Sim(d);
        // A replay opened in the evening can inherit the return journey.
        // Start away from the gate before the shift begins so this test
        // always follows the outbound trip first, whatever the live hour.
        var offstage=new Vector2(-900,-900);
        sim.At(23,offstage,1);
        sim.At(8,offstage,1);
        object child=null,trip=null;
        foreach(var w in sim.paths)
        {
            var t=Read(w,"routine");
            if(t==null || (int)Read(w,"model")<6 || sim.labels[Read(t,"route")]!="SchoolRun")continue;
            child=w;trip=t;
            break;
        }
        Check(child!=null,"No school walk to follow");
        var parent=Read(trip,"companion");
        var adult=Read(parent,"routine");
        var initial=Read(trip,"route");
        var home=(Vector2)Read(Read(initial,"a"),"point");
        float changed=-1,arrived=-1,widest=0;
        const float dt=1f/30;
        for(int i=0;i<240*30;i++)
        {
            if(changed<0 && sim.labels[Read(trip,"route")]=="AfterGate" && (float)Read(trip,"station")>9)
                changed=i*dt;
            // Keep the family in view even if the live review camera
            // happens to face the opposite direction. This replay camera
            // sits close enough to prevent retirement through culling.
            var eye=sim.Point(child)+new Vector2(3.8f,0);
            sim.At(changed>=0?23:8,eye,dt);
            sim.flow(eye,0,dt);sim.move(eye,0,dt);
            Check(sim.paths.Contains(child) && sim.paths.Contains(parent),"Group retired on camera");
            Check(ReferenceEquals(Read(adult,"route"),Read(trip,"route")),"Separated at the gate");
            widest=Max(widest,Vector2.Distance(sim.Point(child),sim.Point(parent)));
            if(changed<0 || !ReferenceEquals(Read(trip,"route"),initial))continue;
            if((bool)Read(trip,"resting") && (bool)Read(adult,"resting") &&
               Vector2.Distance(sim.Point(child),home)<2 && Vector2.Distance(sim.Point(parent),home)<2)
            {
                if(arrived<0)arrived=i*dt;
                if(i*dt-arrived>14)break;
            }
            else Check(arrived<0,"Walked back to school after dark");
        }
        Check(changed>=0 && arrived>changed,$"School walk failed · gate {changed} · return {arrived} · {sim.labels[Read(trip,"route")]}");
        Check(widest<=2.6f,"Lost the family on the way home");
        sim.At(23,new Vector2(-900,-900),1);
        Check(!sim.paths.Contains(child) && !sim.paths.Contains(parent),"Family remained on the street after the camera left");
        return new{changed,arrived,widest,legs=(int)Read(trip,"connections")};
    }
}
