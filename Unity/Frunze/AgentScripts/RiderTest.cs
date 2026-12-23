using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using Frunze;
using UnityEngine;
using static UnityEngine.Mathf;

// These checks intentionally move the test player. Run in a fresh Play Mode.
// Create the real four-stop timetable from the loaded scene.
// Drive the simulation at fixed intervals, then check the real player state.
public static class RiderTest
{
    const BindingFlags Bind=BindingFlags.Public|BindingFlags.NonPublic|BindingFlags.Instance;
    static object Get(object target,string key)=>target.GetType().GetField(key,Bind)?.GetValue(target)
        ?? target.GetType().GetProperty(key,Bind)?.GetValue(target);
    static object Do(object target,string key,params object[] args)=>target.GetType().GetMethod(key,Bind).Invoke(target,args);
    static void Check(bool ok,string problem)
    {
        if(!ok)throw new InvalidOperationException(problem);
    }
    static Journey Game()
    {
        Check(Application.isPlaying,"Enter Play Mode first");
        return UnityEngine.Object.FindAnyObjectByType<Journey>();
    }

    static Journey scene;
    static object flow;
    static object[] stops;
    static Action<Vector2,float,float> tick;
    static Action<float> ride;
    static Action refresh;
    static void Init()
    {
        scene=Game();
        Check(scene.street.traffic,"Enable traffic before running the test");
        flow=Get(scene.street,"flow");
        stops=((IList)Get(flow,"stops")).Cast<object>().ToArray();
        var trip=scene.Trip;
        tick=(Action<Vector2,float,float>)flow.GetType().GetMethod("Advance",Bind)
            .CreateDelegate(typeof(Action<Vector2,float,float>),flow);
        ride=(Action<float>)trip.GetType().GetMethod("Advance",Bind)
            .CreateDelegate(typeof(Action<float>),trip);
        refresh=(Action)trip.GetType().GetMethod("OnFoot",Bind)
            .CreateDelegate(typeof(Action),trip);
    }
    static void Start(int index)
    {
        scene.Restart();
        Do(flow,"StartService");
        var stop=stops[index];
        var point=(Vector2)Do(stop,"World",new Vector2(-6,(float)Get(stop,"kerb")+1.98f));
        scene.Travel(new Survey.Stop{x=point.x,y=point.y,heading=Survey.Yaw((Vector2)Get(stop,"forward"))+54,name="Platform"});
        if(!scene.Exploring || Vector2.Distance(scene.Player.Point,point)>.32f)
        {
            point=(Vector2)Do(stop,"World",new Vector2(3.3f,(float)Get(stop,"kerb")+1.74f));
            scene.Travel(new Survey.Stop{x=point.x,y=point.y,name="Platform"});
        }
        refresh();
    }
    static float Wait(float dt)
    {
        var trip=scene.Trip;
        Check(trip.Available,"No departure from "+scene.Player.Point);
        trip.Select();
        float time=0;
        while(!scene.Riding && time<90)
        {
            tick(scene.Player.Point,0,dt);
            refresh();
            time+=dt;
        }
        Check(scene.Riding && !scene.Driving && trip.Boarding && scene.Player.InVehicle,"Boarding failed");
        return time;
    }
    public static object Run()
    {
        Init();
        var j=scene;
        var t=j.Trip;
        var p=j.Player;
        var rows=new List<object>();
        bool sound=j.sound;
        try
        {
            j.sound=false;
            foreach(int hz in new[]{15,30,60,120})
            foreach(int platform in new[]{0,2})
            {
                float dt=1f/hz;
                int dest=platform==0?3:1;
                Start(platform);
                float wait=Wait(dt);
                float length=t.Length,time=0,peak=0,previous=t.Remaining,travel=0;
                var coach=Get(t,"Coach");
                var stop=stops[dest];
                Check(t.Name.Equals(Get(stop,"Name")),"Wrong direction");
                bool switched=false;
                while(t.Active && time<100)
                {
                    if(!switched && t.Remaining<length*.68f)
                    {
                        var pos=t.CameraPoint;
                        t.SwitchSeat();
                        Check(Vector3.Distance(pos,t.CameraPoint)>1.5f,"Seat change failed");
                        switched=true;
                    }
                    ride(dt);time+=dt;
                    if(!t.Active)break;
                    Check(t.Remaining<=previous+.02f && t.Remaining>=0,"Off route");
                    Check(p.Obstacles.Inside(p.Point),"Outside the district at "+p.Point);
                    Check(p.InVehicle && !j.Driving && !(bool)Get(coach,"taken"),"Took the wheel");
                    travel+=previous-t.Remaining;
                    previous=t.Remaining;
                    peak=Max(t.Speed,peak);
                }
                Check(!j.Riding && !p.InVehicle && !j.Driving && switched,"Did not arrive");
                Check(Abs(travel-length)<.1f && peak>1,"Incorrect passenger distance");
                var exit=(Vector2)Do(stop,"Local",p.Point);
                Check(exit.y>(float)Get(stop,"kerb")+.5f && Abs(exit.x)<11 && p.Obstacles.Clear(p.Point,.2f),"Unsafe arrival "+exit);
                Check(ReferenceEquals(Get(stop,"vehicle"),coach) && (float)Get(stop,"opening")>.95f,"Door is not open");
                for(int k=0;k<15*hz;k++)tick(p.Point,0,dt);
                Check(!ReferenceEquals(Get(stop,"vehicle"),coach) && !(bool)Get(coach,"taken"),"Bus did not continue its trip");
                rows.Add(new{hz,platform,wait,length,travel,time,peak,exit=p.Point.ToString("F2")});
            }
            return rows.ToArray();
        }
        finally { j.Restart(); j.sound=sound; }
    }
    public static object Interruptions()
    {
        Init();
        var j=scene;
        var t=j.Trip;
        var p=j.Player;
        bool sound=j.sound;
        try
        {
            j.sound=false;
            Start(1); Check(!t.Available,"No gap to the far edge");
            Start(3); Check(!t.Available,"No destination beyond this stop");
            Start(0); t.Select();
            Check(t.Waiting && !t.Active && t.Approach>0,"Expected an approaching bus");
            t.Select();
            Check(!t.Waiting && !p.InVehicle,"Didn't leave the queue");
            t.Select();
            p.TogglePack();refresh();
            Check(!t.Waiting && !t.Active && !t.Available,"Lifted off with a seat reserved");
            Start(0);t.Select();
            p.Travel(j.district.Data.landmarks[0]);refresh();
            Check(!t.Waiting && !t.Active,"Did not leave the platform");
            Start(0);Wait(.04f);t.Exit();
            Check(!t.Active && !p.InVehicle && p.Obstacles.Clear(p.Point,.2f),"Unable to step off before departure");
            Start(2);Wait(.04f);
            for(int k=0;k<14*25;k++)ride(.04f);
            var point=p.Point;
            var delta=t.Remaining;
            Check(t.Speed>1 && delta<t.Length,"No departure");
            t.Exit();Check(t.Active,"Exited a moving bus");
            j.Show(Page.Pause);
            Check(j.street.Frozen,"Traffic clock was not paused");
            t.Select();
            Check(t.Active && t.Remaining==delta && (point-p.Point).sqrMagnitude<.000001f,"Pose changed during pause");
            j.Back();
            Check(!j.Drive.Interact() && !j.Driving,"Took the wheel while riding");
            j.TogglePack();
            Check(p.Flight==Pack.Off && t.Active,"Flew out of the bus");
            j.street.traffic=false;ride(.02f);j.street.traffic=true;
            Check(!p.InVehicle && !t.Active && p.Obstacles.Clear(p.Point,.2f),"Stranded after hiding traffic");
            Start(0);Wait(.04f);
            j.VisitMap("drive");
            Check(!t.Active && !p.InVehicle && j.Drive.Available,"Car jump did not release the passenger");
            Start(0);Wait(.04f);
            j.GoToBuilding(0);
            Check(!t.Active && !p.InVehicle && j.Building==0,"Building jump did not release the passenger");
            Start(0);Wait(.04f);
            j.Welcome();
            Check(!t.Active && !p.InVehicle && !j.Started,"Returned to title aboard");
            return new{terminalStops=2,queueExits=3,earlyExit=true,pause=true,recoveries=4};
        }
        finally {j.street.traffic=true;j.Restart();j.sound=sound;}
    }
    // Run directly after DrivingTest.Bus. Its player-driven bus is parked
    // just beyond the shelter and obstructs the arc out of the platform.
    public static object Obstruction()
    {
        Init();
        Start(0);
        var trip=scene.Trip;
        var before=Get(flow,"parked") as IList;
        Check(before.Count==1 && trip.Available && trip.Blocked,"Expected a vehicle obstructing the departure");
        trip.Select();
        Check(!trip.Waiting && !trip.Active,"Queued for a stop with no service");
        var p=scene.Player;
        var arrivals=(int)Get(stops[0],"arrivals");
        for(int i=0;i<1800;i++)tick(p.Point,0,.05f);
        Check((int)Get(stops[0],"arrivals")==arrivals,"Blocked origin was served");
        Check((int)Get(stops[3],"arrivals")>0,"Diversion interrupted other stops");
        return new{blocked=trip.Blocked,localCalls=(int)Get(stops[0],"arrivals"),nextCalls=(int)Get(stops[3],"arrivals")};
    }

    public static object Board()
    {
        Init();
        Start(0);
        float wait=Wait(1/60f);
        return new{wait,where=scene.Trip.Name,remaining=scene.Trip.Remaining};
    }
}
