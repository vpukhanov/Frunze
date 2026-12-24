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
        Check(d.Cabin && Vector3.Distance(d.CameraPoint,p.Eye)<3,"Driver camera");
        d.ToggleCamera();
        d.Camera(.016f,true);
        Check(d.Hood && !d.Cabin && Vector3.Distance(d.CameraPoint,p.Eye)<3,"Bonnet camera");
        d.ToggleCamera();
        Check(!d.Hood,"Follow camera");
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

    public static object Hail()
    {
        var j=Game();
        var p=j.Player;
        var d=j.Drive;
        j.Restart();
        j.street.traffic=true;
        var flow=Get(j.street,"flow");
        Do(flow,"StartService");
        var tick=(Action<Vector2,float,float>)flow.GetType().GetMethod("Advance",Bind)
            .CreateDelegate(typeof(Action<Vector2,float,float>),flow);
        var cars=(IList)Get(flow,"cars");
        int total=0,approaches=0;
        foreach(var car in cars)
        {
            if((bool)Get(car,"taken") || (bool)Get(car,"IsBus"))continue;
            int i=(int)Get(car,"serial");
            var q=(Vector2)Get(car,"point");
            var f=(Vector2)Get(car,"axis");
            Vector2 curb=new(f.y,-f.x);
            var spot=q+f*22+curb*2.93f;
            if(!p.Obstacles.Clear(spot,.2f) || !p.Obstacles.Inside(q))continue;
            if(!p.Travel(spot,Survey.Yaw(q-spot)+90,-3))continue;
            total++;
            d.Search();
            if(!d.Available || d.Offer!=Pickup.FlagDown || (int)Get(Get(d,"fleet"),"flowIndex")!=i)continue;
            approaches++;
            string model=d.Model;
            Check(d.Interact() && !d.Active,"Should only signal a moving vehicle");
            float gap=float.PositiveInfinity;
            var previous=Get(car,"previous");
            float length=(float)Get(Get(car,"path"),"Length");
            // Put the following vehicle one and a half seconds behind.
            // Test approach, braking and the steady hold as one sequence.
            float spacing=Max(16,(float)Get(car,"speed")*1.6f)+(float)Get(previous,"half")+(float)Get(car,"half");
            var slot=Repeat((float)Get(car,"s")-spacing,length);
            previous.GetType().GetField("s",Bind).SetValue(previous,slot);
            if((bool)Get(previous,"IsBus") && Get(previous,"Berth") is object berth)
                previous.GetType().GetField("remaining",Bind).SetValue(previous,Repeat((float)Get(berth,"s")-slot,length));
            flow.GetType().GetMethod("Place",BindingFlags.Static|BindingFlags.NonPublic).Invoke(null,new[]{previous});
            float stop=-1;
            for(int k=0;k<210;k++)
            {
                tick(p.Point,0,1f/30);
                gap=Min(gap,Repeat((float)Get(car,"s")-(float)Get(previous,"s"),length)-
                    (float)Get(car,"half")-(float)Get(previous,"half"));
                if((float)Get(car,"speed")<.05f && stop<0)stop=k/30f;
            }
            var at=(Vector2)Get(car,"point");
            Check(stop>0 && stop<6,"Did not stop in time");
            Check(gap>1.7f && gap<9,"Following traffic gap "+gap);
            Check((float)Get(car,"speed")<.05f,"Did not wait");
            p.Travel(p.Point,Survey.Yaw(at-p.Point)+90,-5);
            d.Search();
            Check(d.Offer==Pickup.Ready && d.Model==model && (int)Get(Get(d,"fleet"),"flowIndex")==i,
                "Out of reach "+i+" "+(at-p.Point)+" "+d.Offer);
            Check(d.Interact() && d.Active && (bool)Get(car,"taken"),"Could not enter after stopping");
            Vector2 original=d.Position;
            for(int k=0;k<90;k++)
            {
                tick(d.Position,0,1f/60);
                d.Advance(1f/60,Vector2.up,false,false);
            }
            float driven=Vector2.Distance(original,d.Position);
            Check(driven>1,"Traffic vehicle could not drive");
            d.Interact();
            for(int k=0;k<150 && d.Active;k++)
            {
                tick(d.Position,0,1f/60);
                d.Advance(1f/60,Vector2.zero,false,true);
            }
            Check(!d.Active,"Failed to dismount");
            return new{model,index=i,stop,gap,driven,stationaryDistance=Vector2.Distance(at,spot)};
        }
        throw new InvalidOperationException("No approaching vehicles from "+total+" positions, prompted "+approaches);
    }

    public static object Route()
    {
        var first=DriveService(false);
        var j=Game();
        var d=j.Drive;
        var flow=Get(j.street,"flow");
        var stops=(IList)Get(flow,"stops");
        var target=d.NextStop;
        var last=(Vector2)d.Position;
        var at=stops.Cast<object>().First(s=>Vector2.Distance((Vector2)Get(s,"Parking"),target)<1);
        var tick=(Action<Vector2,float,float>)flow.GetType().GetMethod("Advance",Bind)
            .CreateDelegate(typeof(Action<Vector2,float,float>),flow);
        const float dt=1f/60;
        bool second=false;
        int frame=0;
        float stopped=0,red=0,gap=float.PositiveInfinity;
        bool sawSignal=false,released=false;
        for(;frame<4800;frame++)
        {
            float remaining=Vector2.Distance(d.Position,target);
            float look=Survey.Yaw(target-d.Position)+90;
            float error=DeltaAngle(d.Heading,look);
            float turn=remaining<8?0:Clamp(error*.068f,-.4f,.4f);
            bool brake=remaining<4.1f+d.Speed*d.Speed/17.7f;
            if(d.Speed<.3f && !d.AtStop && remaining>4.1f)brake=false;
            var light=Get(d,"Approach");
            string aspect=Get(light,"aspect").ToString();
            if(aspect=="Red" || aspect=="Prepare" || aspect=="Amber")
            {
                sawSignal=true;
                float distance=(float)Get(light,"distance");
                if(distance<1.4f+d.Speed*d.Speed/20.8f)brake=true;
                if(distance<1.7f && d.Speed<.1f)
                {
                    red+=dt;
                    gap=Min(gap,distance);
                    if(aspect!="Amber")Check((int)Get(light,"seconds")>0,"Missing signal countdown");
                }
            }
            if(red>0 && aspect=="Green")released=true;
            d.Advance(dt,new Vector2(turn,brake?0:1),false,brake);
            tick(d.Position,0,dt);
            if(d.Serving)second=true;
            if(second && !d.Serving)break;
            if(d.Blocked)stopped+=dt;
            if(stopped>8 || remaining<.7f && !d.AtStop && !d.Serving)break;
        }
        var metres=Vector2.Distance(d.Position,last);
        Check(second && !d.Serving && metres>230,"Route terminated at "+d.Position+" remaining "+Vector2.Distance(target,d.Position)+" heading "+d.Heading+" held "+stopped+" at stop "+d.AtStop);
        Check((int)Get(at,"boarded")>0 && (int)Get(at,"alighted")>0,"Empty second stop");
        Check(sawSignal && red>0 && released && gap>.1f,"Signal stop and restart "+red+" s gap "+gap);
        return new{first,metres,seconds=frame*dt,stopped,red,gap,released,second=d.Position.ToString()};
    }

    public static object View()=>DriveService(true);
    public static object Service()=>DriveService(false);

    // Call in a freshly started scene. Use the same entry and brake inputs
    // as the player, then follow the handoff through both door animations.
    static object DriveService(bool capture)
    {
        var j=Game();
        var d=j.Drive;
        j.VisitMap("bus");
        j.street.traffic=j.street.people=true;
        var flow=Get(j.street,"flow");
        Do(flow,"StartService");
        var stops=(IList)Get(flow,"stops");
        var tick=(Action<Vector2,float,float>)flow.GetType().GetMethod("Advance",Bind)
            .CreateDelegate(typeof(Action<Vector2,float,float>),flow);
        var focus=stops.Cast<object>().OrderBy(s=>Vector2.Distance((Vector2)Get(s,"shelter"),j.Player.Point)).First();
        const float dt=1f/60;
        for(int k=0;k<600 && (int)Get(focus,"arrivals")==0;k++)tick(j.Player.Point,0,dt);
        Check((int)Get(focus,"arrivals")==1,"First bus");
        d.Search();
        Check(d.Available && d.Model=="Bus" && d.Offer==Pickup.Ready,"Offer at #bus is "+d.Model+" "+d.Offer);
        Check(d.Interact() && d.Bus,"Take the bus beside the platform");
        for(int k=0;k<110;k++)
        {
            d.Advance(dt,Vector2.zero,false,true);
            tick(d.Position,0,dt);
        }
        Check(d.Serving && !d.Aligning,"Holding the brake in a bay must open the doors "+d.AtStop);
        Check((bool)Get(focus,"DriverService"),"Service must own the berth");
        var at=d.Position;
        float open=0;
        int n=0;
        bool checkedExit=false;
        for(;d.Serving && n<760;n++)
        {
            tick(d.Position,0,dt);
            open=Max(open,d.Doors);
            d.Advance(dt,Vector2.up,true,false);
            if(n==120)
            {
                if(capture)
                {
                    j.street.Frozen=true;
                    return new{d.Model,d.Serving,d.Doors,d.AtStop,d.On,d.Off};
                }
                Check(!d.Interact() && d.Active,"Exit during transfers");
                checkedExit=true;
            }
            Check(d.Position==at,"Bus moved while passengers were crossing");
        }
        Check(checkedExit && !d.Serving && d.Doors==0 && open>.999f,"Full door cycle");
        int on=(int)Get(focus,"boarded"),off=(int)Get(focus,"alighted");
        Check(on>0 && off>0,"Passenger counts "+on+" on, "+off+" off");
        var target=d.NextStop;
        Check(d.HasStop && d.StopDistance>100,"Advance to next stop");
        for(int k=0;k<130;k++)
        {
            tick(d.Position,0,dt);
            d.Advance(dt,Vector2.up,false,false);
        }
        float moved=Vector2.Distance(at,d.Position);
        Check(moved>2 && !d.Serving,"Leaving the stop "+moved);
        return new{on,off,seconds=1.833f+n*dt,moved,target=target.ToString()};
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
        Check(!d.Interact() && !d.Active && d.Reserved,"Took bus during boarding");
        Check(!d.Interact() && !d.Active && !d.Reserved,"Cannot cancel seat reservation");
        int waited=0;
        while((bool)Get(focus,"Busy") && waited++<240)Step();
        Check((int)Get(focus,"alighted")>=1 && (int)Get(focus,"boarded")>=1,"Transfers incomplete");
        int fleetId=((int)Get(car,"serial")+67)%128;
        int DriverId()=>(int)((Vector4)Get(Get(d,"Car"),"tint")).w;
        Check(d.Interact() && d.Bus && (bool)Get(car,"taken"),"Could not take over bus");
        Check(DriverId()==fleetId,"Fleet number changed on takeover");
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
        Check(DriverId()==fleetId,"Fleet number changed on re-entry");
        j.Restart();
        return new{fleetNumber=49000+fleetId,stops=stops.Count,arrival=frames*.05f,transfer=2.3f+waited*.05f,metres,
            boarded=(int)Get(focus,"boarded"),alighted=(int)Get(focus,"alighted")};
    }
}
