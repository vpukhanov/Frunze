using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using Frunze;
using UnityEngine;
using static UnityEngine.Mathf;

// These checks intentionally move the test player. Run in a fresh Play Mode.
// Only the public integration methods change the player's vehicle or pose.
public static class DrivingTest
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

    public static object Parking()
    {
        var j=Game();
        var d=j.district;
        var actor=new Explorer(d);
        var map=actor.Obstacles;
        var type=typeof(Explorer).Assembly.GetType("Frunze.VehicleFleet",true);
        var fleet=Activator.CreateInstance(type,new object[]{d,j.street,map});
        var cars=((IList)Get(fleet,"stalls")).Cast<object>().ToArray();
        int forward=0,both=0,reverse=0;
        var models=new HashSet<string>();
        bool was=j.street.people;
        j.street.people=false;
        try
        {
            foreach(var car in cars)
            {
                var p=(Vector2)Get(car,"point");
                var obstacle=Get(car,"obstacle");
                var hull=Get(car,"Hull");
                string key=(string)Get(Get(car,"spec"),"key");
                models.Add(key);
                string name=key+" "+p.ToString("F3");
                Check(map.Inside(p) && obstacle!=null,"Outside district or missing collider "+name);
                var args=new object[]{car,null,0f,1.02f};
                Check((bool)Do(fleet,"StepOut",args),"No approach to "+name);
                Check(actor.Travel((Vector2)args[1],(float)args[2]),"Invalid approach "+name);
                Do(fleet,"Probe",actor);
                Check((bool)Do(fleet,"Enter"),"Cannot enter "+name);
                Check(ReferenceEquals(Get(fleet,"seat"),car),"Picked a different vehicle near "+name+" actual "+Get(Get(fleet,"seat"),"point")+" at viewer "+actor.Point+" target was "+(Vector2)args[1]+" heading "+actor.Yaw+" vehicle "+Get(car,"yaw"));
                Check(map.Clear(p),"Vacated space still blocked at "+name);
                Check((bool)Do(map,"Drivable",hull,false),"Body overlaps street furniture "+name);
                var f=(Vector2)Get(hull,"forward");
                var yaw=(float)Get(car,"yaw");
                var length=(float)Get(hull,"length");
                var width=(float)Get(hull,"width");
                bool CanDrive(float sign)
                {
                    for(int i=1;i<=10;i++)
                    {
                        var test=Activator.CreateInstance(hull.GetType(),new object[]{p+sign*i*.1f*f,yaw,length,width});
                        if(!(bool)Do(map,"Drivable",test,false))return false;
                    }
                    return true;
                }
                bool a=CanDrive(1),b=CanDrive(-1);
                Check(a||b,"No manoeuvre for "+name);
                if(a && b)both++;else if(a)forward++;else reverse++;
                Check((bool)Do(fleet,"StepOut",args),"No exit "+name);
                Do(fleet,"Park");
                Check(!map.Clear(p),"No collider after parking "+name);
            }
        }
        finally {j.street.people=was;}
        Check(models.Count>=9,"A parked body style is missing");
        return new{total=cars.Length,models=models.OrderBy(x=>x).ToArray(),both,forward,reverse};
    }

    public static object Run()
    {
        var j=Game();
        var d=j.Drive;
        var p=j.Player;
        j.VisitMap("drive");
        Check(d.Available && !d.Active,"No car at Drive shortcut");
        Check(d.Interact(),"Enter");
        string model=d.Model;
        var original=p.Point;
        var start=p.Yaw;
        Check(p.InVehicle && p.Obstacles.Clear(original),"Driver handoff");
        void RunFor(int n,Vector2 input,bool brake=false,bool boost=false)
        {
            for(int i=0;i<n;i++)
            {
                d.Advance(1/60f,input,boost,brake);
                Check(float.IsFinite(p.Point.sqrMagnitude) && p.Obstacles.Inside(p.Point),"Escaped the map");
                if(!d.Active)break;
                Check(Abs(p.Feet-j.district.Terrain.Feet(p.Point))<.003f,"Height error");
            }
        }
        j.TogglePack();j.Jump();
        Check(p.Flight==Pack.Off && p.OnGround,"Driving uses flight controls");
        RunFor(134,Vector2.up,false,true);
        float speed=d.Speed;
        Check(speed>6 && Vector2.Distance(original,p.Point)>9,"Check the exit lane, v "+speed+" at "+p.Point);
        j.Show(Page.Map);
        Check(j.street.Frozen && d.Active,"Map must suspend motion");
        j.Pin(j.district.Data.landmarks[0].Point,"Avenue");
        Check(j.Guide.Mode=="Bearing" && j.Exploring,"Wrong map preview");
        d.ToggleCamera();
        d.Camera(.016f,true);
        Check(d.Hood && Vector3.Distance(d.CameraPoint,p.Eye)<3,"Camera switch");
        d.ToggleCamera();
        RunFor(18,new Vector2(.72f,.6f));
        float turned=DeltaAngle(start,p.Yaw);
        Check(turned>1,"Steering direction "+turned);
        RunFor(95,Vector2.zero,true);
        Check(d.Speed==0,"Brake");
        Vector2 stopped=p.Point;
        RunFor(44,Vector2.down);
        float backing=d.Speed;
        Check(backing<-.5f && d.Gear==-1,"Reverse");
        RunFor(50,Vector2.zero,true);
        Vector2 parked=p.Point;
        Check(d.Interact() && !d.Active && !p.InVehicle,"Dismount");
        Check(!p.Obstacles.Clear(parked) && p.Obstacles.Clear(p.Point) && p.Obstacles.Clear(original),"Ghost collider or trapped player");
        Check(d.Interact() && d.Model==model && Vector2.Distance(p.Point,parked)<.01f,"Re-entry");
        RunFor(35,Vector2.up);
        Check(d.Interact(),"Stop request");
        RunFor(120,Vector2.up);
        Check(!d.Active,"Automatic safe stop");
        j.VisitMap("drive");
        d.Interact();
        j.Restart();
        Check(!d.Active && !p.InVehicle && p.OnGround && !j.Guide.Active,"Reset");
        return new{model,speed,metres=Vector2.Distance(original,stopped),turned,backing,d.Odometer};
    }

    public static object Bus()
    {
        var j=Game();
        var d=j.Drive;
        j.Restart();
        j.street.traffic=j.street.people=true;
        var flow=Get(j.street,"flow");
        Do(flow,"StartService");
        var stops=(IList)Get(flow,"stops");
        var focus=stops.Cast<object>().OrderBy(s=>Vector2.Distance((Vector2)Get(s,"shelter"),j.Player.Point)).First();
        var tick=(Action<Vector2,float,float>)flow.GetType().GetMethod("Advance",Bind)
            .CreateDelegate(typeof(Action<Vector2,float,float>),flow);
        void Step()=>tick(j.Player.Point,0,.05f);
        int frames=0;
        while((int)Get(focus,"arrivals")==0 && frames++<280)Step();
        Check((int)Get(focus,"arrivals")==1,"Starting bus failed to stop");
        var car=Get(focus,"vehicle");
        var p=(Vector2)Get(car,"point");
        var f=(Vector2)Get(car,"axis");
        Vector2 across=new(f.y,-f.x);
        var entry=p+across*2.45f-f*2.3f;
        for(int i=0;i<46;i++)Step();
        Check(j.Player.Travel(entry,Survey.Yaw(-across)+90),"Cannot approach bus");
        d.Search();
        Check(d.Available && d.Model=="Bus","No bus prompt "+d.Model+" at "+j.Player.Point+" bus "+p);
        Check(!d.Interact() && !d.Active,"Took bus during boarding");
        int waited=0;
        while((bool)Get(focus,"Busy") && waited++<240)Step();
        Check((int)Get(focus,"alighted")>=1 && (int)Get(focus,"boarded")>=1,"Transfers incomplete");
        Check(d.Interact() && d.Bus && (bool)Get(car,"taken"),"Could not take over bus");
        for(int i=0;i<180;i++)
        {
            d.Advance(1/60f,Vector2.up,false,false);
            if(i%3==0)Step();
        }
        float metres=Vector2.Distance(p,j.Player.Point);
        Check(metres>6,"Stopped bus cannot leave the kerb "+metres);
        for(int i=0;i<75;i++)d.Advance(1/60f,Vector2.zero,false,true);
        Check(d.Interact() && !d.Active,"Could not get off");
        Check(d.Interact() && d.Bus,"Lost parked bus");
        j.Restart();
        return new{stops=stops.Count,arrival=frames*.05f,transfer=2.3f+waited*.05f,metres,
            boarded=(int)Get(focus,"boarded"),alighted=(int)Get(focus,"alighted")};
    }
}
