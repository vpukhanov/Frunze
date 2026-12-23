using System;
using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using Frunze;
using UnityEngine;
using static UnityEngine.Mathf;

// Pipeline script. Exercise private copies of the live timetable, leaving the
// player's vehicles, journey, camera, people, materials and scene untouched.
public static class TransitTest
{
    const BindingFlags I=BindingFlags.Instance|BindingFlags.NonPublic|BindingFlags.Public;
    static object Field(object owner,string name)=>owner.GetType().GetField(name,I).GetValue(owner);
    static float Value(object owner,string name)=>(float)Field(owner,name);
    static int Count(object owner,string name)=>(int)Field(owner,name);
    static T Bind<T>(object owner,string name) where T:Delegate=>
        (T)owner.GetType().GetMethod(name,I).CreateDelegate(typeof(T),owner);
    static void Check(bool ok,string message)
    {
        if(!ok)throw new InvalidOperationException(message);
    }

    delegate bool Vehicle(int index,out string key,out Vector2 point,out float yaw,out Vector4 color,out float speed);
    sealed class Runway : IDisposable
    {
        public readonly IDisposable flow;
        public readonly Action<Vector2,float,float> tick;
        public readonly Action<Vector2?,float,float,float> driver;
        public readonly Func<int,bool> take;
        public readonly Func<Vector2,float,bool> near;
        public readonly Vehicle read;
        public readonly IList cars,stops;
        public readonly object start;
        public readonly Vector2 eye;
        public readonly List<(Vector2 point,float yaw,float halfLength,float halfWidth)> parked=new();

        public Runway(District district)
        {
            var type=typeof(District).Assembly.GetType("Frunze.Traffic",true);
            flow=(IDisposable)Activator.CreateInstance(type,new object[]{district});
            tick=Bind<Action<Vector2,float,float>>(flow,"Advance");
            driver=Bind<Action<Vector2?,float,float,float>>(flow,"SetDriver");
            take=Bind<Func<int,bool>>(flow,"TakeVehicle");
            near=Bind<Func<Vector2,float,bool>>(flow,"PassengerNear");
            read=Bind<Vehicle>(flow,"TryGetVehicle");
            Bind<Action<List<(Vector2,float,float,float)>>>(flow,"SetParked")(parked);
            cars=(IList)Field(flow,"cars");stops=(IList)Field(flow,"stops");
            eye=district.Data.landmarks[0].Point;
            Check(stops.Count==4,"Expected two surveyed platforms in each direction");
            Check(cars.Count==(int)type.GetProperty("VehicleCount").GetValue(flow),"Unstable indices");
            foreach(var stop in stops)
                if(((Vector2)Field(stop,"shelter")-eye).sqrMagnitude<40*40)start=stop;
            Check(start!=null,"Missing starting platform");
        }
        public void Step(float dt)=>tick(eye,0,dt);
        public void Dispose()=>flow.Dispose();
    }

    static object Service(District district,ObstacleMap obstacles)
    {
        using var sim=new Runway(district);
        var stops=sim.stops;
        var since=new float[stops.Count];
        var arrived=new int[stops.Count];
        var departed=new int[stops.Count];
        var at=new Func<int,object>[stops.Count];
        var points=new Vector2[6];
        var visible=new bool[6];
        for(int i=0;i<stops.Count;i++)at[i]=Bind<Func<int,object>>(stops[i],"At");
        float first=0,maxInterval=0,minDwell=100,maxDwell=0,riderGap=100,bumperGap=100;
        int samples=0,entered=0,exited=0;
        const float dt=.1f;
        for(int frame=1;frame<=3600;frame++)
        {
            float t=frame*dt;
            sim.Step(dt);
            for(int i=0;i<stops.Count;i++)
            {
                var stop=stops[i];
                var bus=Field(stop,"vehicle");
                if(Count(stop,"arrivals")!=arrived[i])
                {
                    if(arrived[i]++>0)maxInterval=Max(maxInterval,t-since[i]);
                    if(first==0 && stop==sim.start)first=t;
                    since[i]=t;
                }
                if(Count(stop,"departures")!=departed[i])
                {
                    departed[i]++;
                    minDwell=Min(minDwell,t-since[i]);maxDwell=Max(maxDwell,t-since[i]);
                    Check(Value(stop,"opening")==0 && bus==null,"Drove off with a door open");
                }
                if(bus!=null)
                {
                    Check(Value(bus,"speed")==0 && Abs(Value(bus,"s")-Value(stop,"s"))<.005f,"Missed berth");
                    Check(Vector2.Dot((Vector2)Field(bus,"axis"),(Vector2)Field(stop,"forward"))>.998f,"Bus at angle");
                }
                for(int j=0;j<6;j++)
                {
                    var r=at[i](j);
                    visible[j]=(bool)Field(r,"visible");
                    if(!visible[j])continue;
                    var p=points[j]=(Vector2)Field(Field(r,"walker"),"position");
                    Check(obstacles.Clear(p),"Passenger met a mapped obstruction");
                    samples++;
                    for(int k=0;k<j;k++)
                        if(visible[k])riderGap=Min(riderGap,Vector2.Distance(p,points[k]));
                    var local=(Vector2)Field(r,"local");
                    float sill=local.y-Value(stop,"kerb");
                    if(sill<-.39f || sill>-.16f)continue;
                    Check(bus!=null && Value(stop,"opening")>.97f,"Crossed a closed door");
                    Check(Abs(local.x-(j<2?2.515f:-2.25f))<.22f,"Missed the door");
                    if(j<2)entered++;else exited++;
                }
            }
            // Survey distance around each carriageway is measured in metres.
            foreach(var v in sim.cars)
            {
                var front=Field(v,"next");
                float distance=Value(front,"s")-Value(v,"s");
                if(distance<0)
                {
                    var path=Field(v,"path");
                    distance+=(float)path.GetType().GetProperty("Length").GetValue(path);
                }
                bumperGap=Min(bumperGap,distance-Value(v,"half")-Value(front,"half"));
            }
        }
        Check(first>=4 && first<=8,"First approach outside the opening walk");
        Check(maxInterval<60 && minDwell>=8.9f && maxDwell<12,"Service stalled or rushed");
        Check(riderGap>.63f && bumperGap>1.9f && entered>0 && exited>0,"Missing transfer or clearance");
        var board=new int[stops.Count];var alight=new int[stops.Count];
        for(int i=0;i<stops.Count;i++)
        {
            board[i]=Count(stops[i],"boarded");alight[i]=Count(stops[i],"alighted");
            Check(departed[i]>=5 && board[i]>=departed[i] && alight[i]>=departed[i],"Incomplete cycles");
        }
        return new {seconds=360,first,arrived,departed,board,alight,maxInterval,minDwell,maxDwell,
            samples,riderGap,bumperGap};
    }

    static object Handoff(District d)
    {
        using var sim=new Runway(d);
        sim.Step(8.8f);
        var berth=sim.start;
        int id=Count(Field(berth,"vehicle"),"serial");
        Check(sim.read(id,out string model,out _,out _,out _,out float speed) && model=="Bus" && speed==0,"Bus lookup");
        var rider=Bind<Func<int,object>>(berth,"At")(2);
        var point=(Vector2)Field(Field(rider,"walker"),"position");
        Check(sim.near(point,.04f),"Missing passenger collision");
        var show=sim.flow.GetType().GetProperty("ShowPassengers");
        show.SetValue(sim.flow,false);
        Check(!sim.near(point,.04f),"Invisible passenger collider");
        show.SetValue(sim.flow,true);
        float elapsed=Value(berth,"elapsed");
        sim.Step(0);
        Check(Value(berth,"elapsed")==elapsed && sim.near(point,.04f),"Paused exchange moved");
        Check(!sim.take(id),"Bus taken during transfer");
        sim.Step(4.7f);
        Check(sim.take(id) && !sim.take(id) && !sim.read(id,out _,out _,out _,out _,out _),"Duplicate bus");
        Check(Field(berth,"vehicle")==null && Value(berth,"opening")==0,"Orphaned stop");
        Check(sim.take(15) && !sim.take(-1) && !sim.take(sim.cars.Count),"Bad vehicle index");
        foreach(var car in sim.cars)if(!(bool)Field(car,"taken"))
            Check(!(bool)Field(Field(car,"next"),"taken"),"Follower points to a removed vehicle");
        sim.Step(38);
        Check(Count(berth,"arrivals")>=2,"Taking a bus stranded the next passengers");
        Bind<Action>(sim.flow,"Hide")();
        sim.Dispose();
        Check(!sim.read(0,out _,out _,out _,out _,out _) && !sim.take(0),"Disposed traffic active");
        return new {bus=id,car=15};
    }

    static object Driver(District d)
    {
        using var sim=new Runway(d);
        Check(sim.read(15,out string key,out Vector2 p,out float yaw,out _,out _),"Missing driver target");
        var axis=Survey.Direction(yaw);
        Vector2 block=p+axis*27;
        sim.driver(block,yaw,2.2f,1.1f);
        sim.tick(block-axis*12,5,7);
        sim.read(15,out _,out var stopped,out _,out _,out float speed);
        float clearance=Vector2.Dot(block-stopped,axis)-2.2f-Value(sim.cars[15],"half");
        Check(speed==0 && clearance>.8f,"Did not yield to the player vehicle");
        sim.driver(null,0,0,0);
        sim.Step(2);
        sim.read(15,out _,out _,out _,out _,out float resumed);
        Check(resumed>3,"Did not resume after the car moved");
        return new {key,clearance,resumed};
    }

    static object Parking(District d,bool onWalk)
    {
        using var sim=new Runway(d);
        var berth=sim.start;
        var world=Bind<Func<Vector2,Vector2>>(berth,"World");
        var axis=(Vector2)Field(berth,"forward");
        var right=(Vector2)Field(berth,"right");
        var pos=world(onWalk?new Vector2(2.515f,8.72f):new Vector2(-1.9f,Value(berth,"offset")));
        sim.parked.Add((pos,Survey.Yaw(axis),2.24f,1.05f));
        float nearest=100;
        int changes=0;
        for(int i=0;i<400;i++)
        {
            sim.Step(.1f);
            if(((IList)Field(sim.flow,"passing")).Count>0)changes++;
            foreach(var car in sim.cars)
            {
                var v=(Vector2)Field(car,"point")-pos;
                if(v.sqrMagnitude>14*14)continue;
                var f=(Vector2)Field(car,"axis");
                float c=Abs(Vector2.Dot(f,axis)),s=Abs(Vector2.Dot(f,right));
                float l=Value(car,"half"),w=Value(car,"width");
                float gap=Max(Abs(Vector2.Dot(v,axis))-2.24f-c*l-s*w,
                              Abs(Vector2.Dot(v,right))-1.05f-s*l-c*w);
                nearest=Min(nearest,gap);
            }
        }
        Check(nearest>0 && Count(berth,"boarded")==0 && Count(berth,"alighted")==0,"Blocked transfer");
        if(!onWalk)Check(changes>0 && Count(berth,"arrivals")==0,"Did not bypass blocked stand");
        else Check(Count(berth,"arrivals")>0 && Count(berth,"departures")>0,"Blocked doors stalled the bus");
        sim.parked.Clear();
        sim.Step(95);
        Check(Count(berth,"boarded")>0 && Count(berth,"alighted")>0,"Stop did not recover");
        return new {onWalk,nearest,changes};
    }

    public static object Run()
    {
        var d=UnityEngine.Object.FindAnyObjectByType<District>();
        d.ReadSurvey();
        var j=UnityEngine.Object.FindAnyObjectByType<Journey>();
        var obstacles=j && j.Player!=null?j.Player.Obstacles:new ObstacleMap(d);
        return new {service=Service(d,obstacles),handoff=Handoff(d),driver=Driver(d),
            road=Parking(d,false),footway=Parking(d,true)};
    }
}
