using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using Frunze;
using UnityEngine;
using static UnityEngine.Mathf;

// Fresh Play Mode. Give the simulated driver the same controls as a gamepad.
// Read the same departure routes that drivers see on the minimap.
public static class RoadTest
{
    const BindingFlags Bind=BindingFlags.Public|BindingFlags.NonPublic|BindingFlags.Instance;
    static object Get(object target,string key)=>target.GetType().GetField(key,Bind)?.GetValue(target)
        ?? target.GetType().GetProperty(key,Bind)?.GetValue(target);
    static object Do(object target,string key,params object[] args)=>target.GetType().GetMethod(key,Bind).Invoke(target,args);
    static void Check(bool ok,string issue)
    {
        if(!ok)throw new InvalidOperationException(issue);
    }
    static Vector2 Dir(double radians)=>new((float)Math.Cos(radians),(float)Math.Sin(radians));
    static float Angle(Driving d)=>(90-d.Heading)*Deg2Rad;

    // Fixtures use positive angles towards the north from east. Each digit
    // encodes one rear-axle arc. 0..4 are forward, 5..9 reverse. Within each
    // group the five choices are right, half right, straight, half left, left.
    sealed class Route
    {
        public readonly int id;
        public readonly string model,orders;
        public readonly Vector2 origin,target;
        public readonly float axle,step,start,end;
        public Route(Survey.Departure plan,int index)
        {
            id=index;model=plan.model;
            origin=plan.origin;start=plan.angle;
            target=plan.target;end=plan.end;
            axle=plan.axle;step=plan.step;orders=plan.orders;
        }
    }

    // Follow one arc at parking speeds. Correct small integration errors at
    // the rear axle, without setters on the vehicle, its pose or its velocity.
    static void Follow(Driving d,Route r,ref int arcs,ref float worst)
    {
        var rear=r.origin-Dir(r.start)*r.axle;
        double angle=r.start;
        double limit=Math.Tan(.601)/(2*r.axle);
        Vector2 Actual()=>d.Position-Dir(Angle(d))*r.axle;
        int piece=0;
        foreach(char digit in r.orders)
        {
            int code=digit-'0',sign=code>=5?-1:1;
            if(piece<r.orders.Length-3 && (!d.Departure.Active || d.Departure.Reverse!=(sign<0)))
                throw new InvalidOperationException($"Guide at bay {r.id}, arc {piece}, reverse {d.Departure.Reverse}, expected {sign<0}");
            double curve=(code%5-2)*limit*.5;
            float length=sign*r.step;
            Vector2 axis=Dir(angle);
            var diff=Actual()-rear;
            float side=axis.x*diff.y-axis.y*diff.x;
            float turnError=DeltaAngle((float)angle*Rad2Deg,90-d.Heading)*Deg2Rad;
            double correction=1.35*turnError/length+.84*side/(length*length);
            float wheel=Clamp((float)(-Math.Atan((curve-correction)*2*r.axle)/.623),-1,1);
            d.Advance(.81f,new Vector2(wheel,0),false,true);
            double delta=curve*length;
            rear+=Dir(angle+delta*.5)*(float)(curve==0?length:2*Math.Sin(.5*delta)/curve);
            angle+=delta;
            axis=Dir(angle);
            int n=0;
            while(true)
            {
                float left=sign*Vector2.Dot(rear-Actual(),axis);
                float speed=Abs(d.Speed);
                if(left<.0018f || left<=speed*speed/27.5f)break;
                float dt=Min(.175f,Max(.006f,(left-.001f)/Max(.36f,speed+.04f)));
                float gas;
                if(left>.30f)gas=speed<.6f?.71f:speed<.98f?.19f:0;
                else if(left>.105f)gas=speed<.51f?.18f:0;
                else gas=speed<.27f?.108f:0;
                d.Advance(dt,new Vector2(wheel,gas*sign),false,false);
                if(d.Blocked || ++n>55)
                    throw new InvalidOperationException($"Bay {r.id}, arc {piece}, {d.Position:F3}, blocked {d.Blocked}, left {left:F3}, speed {speed:F3}");
            }
            d.Advance(.125f,new Vector2(wheel,0),false,true);
            if(d.Blocked || d.Speed!=0)throw new InvalidOperationException($"Stopping in bay {r.id}, arc {piece}");
            float error=(d.Position-rear-axis*r.axle).magnitude;
            if(error>.085f)throw new InvalidOperationException($"Bay {r.id}, arc {piece}, error {error:F4} at {d.Position:F3}, correction {correction:F4}");
            worst=Max(worst,error);
            arcs++;piece++;
        }
        Check((d.Position-r.target).magnitude<.10f,"Wrong endpoint "+r.id);
        Check(Abs(DeltaAngle(r.end*Rad2Deg,90-d.Heading))<1.5f,"Wrong heading "+r.id);
    }
    static float Avenue(Driving d,Survey survey)
    {
        float best=float.PositiveInfinity;
        foreach(var lane in survey.routes)
        for(int i=1;i<lane.p.Length;i++)
        {
            var start=lane.p[i-1];
            var v=lane.p[i]-start;
            if(v.sqrMagnitude<.0001f || Vector2.Dot(v.normalized,Dir(Angle(d)))<.99f)continue;
            var nearest=start+Clamp01(Vector2.Dot(d.Position-start,v)/v.sqrMagnitude)*v;
            best=Min(best,(d.Position-nearest).magnitude);
        }
        return best;
    }

    static object RunSet(IEnumerable<int> indices)
    {
        Check(Application.isPlaying,"Run in Play Mode");
        var game=UnityEngine.Object.FindAnyObjectByType<Journey>();
        var drive=game.Drive;
        var actor=game.Player;
        game.VisitMap("drive");
        var fleet=Get(drive,"fleet");
        // Exiting appends to the parked list. Match by original local
        // coordinates so a previous check can have changed the list order.
        Vector2Int Bay(Vector2 p)=>Vector2Int.RoundToInt(p*100);
        var cars=((IList)Get(fleet,"stalls")).Cast<object>().ToDictionary(c=>Bay((Vector2)Get(c,"point")));
        var plans=game.district.Data.departures.Select((s,i)=>new Route(s,i)).ToArray();
        Check(cars.Count==500 && plans.Length==cars.Count,"Missing roads or cars");
        int reached=0,arcs=0;
        double metres=0;
        float worst=0,maxLane=0;
        bool people=game.street.people,traffic=game.street.traffic,sound=game.sound,mini=game.minimap;
        var time=System.Diagnostics.Stopwatch.StartNew();
        try
        {
            game.street.people=game.street.traffic=game.sound=false;
            game.minimap=true;
            Do(fleet,"TrafficSnapshot",actor.Point);
            foreach(int index in indices)
            {
                var r=plans[index];
                var car=cars[Bay(r.origin)];
                var delta=(Vector2)Get(car,"point")-r.origin;
                Check(index==r.id && delta.sqrMagnitude<.0001f,"Wrong starting bay "+index);
                var args=new object[]{car,null,0f,1.02f};
                Check((bool)Do(fleet,"StepOut",args),"No access "+index);
                Check(actor.Travel((Vector2)args[1],(float)args[2]),"No approach "+index);
                Check(drive.Interact() && actor.InVehicle && ReferenceEquals(Get(fleet,"seat"),car) && drive.Model==r.model,"Pickup "+index);
                try
                {
                    game.ContextAction();
                    Check(drive.Departure.Active && drive.Departure.Points.Count==r.orders.Length+1,"Missing guide "+index);
                    Follow(drive,r,ref arcs,ref worst);
                    Check(!drive.Departure.Active && drive.Departure.Finished,"No arrival "+index);
                    var lane=Avenue(drive,game.district.Data);
                    Check(lane<1.05f && drive.Position.y> -171,"Missed the avenue "+index+" by "+lane);
                    maxLane=Max(maxLane,lane);
                    metres+=r.orders.Length*(double)r.step;
                    reached++;
                }
                finally
                {
                    drive.Recover();
                    Check(!drive.Blocked && (drive.Position-r.origin).sqrMagnitude<.0001f,"Return "+index);
                    Check(drive.Interact() && !actor.InVehicle && !drive.Active,"Exit "+index);
                }
            }
        }
        finally
        {
            game.street.people=people;
            game.street.traffic=traffic;
            game.sound=sound;
            game.minimap=mini;
        }
        return new {reached,arcs,metres,worst,maxLane,seconds=time.Elapsed.TotalSeconds};
    }
    // The user-facing shortcuts use the usual "find a free step-out spot"
    // code. Run after the ordinary traffic and residents have started.
    public static object Shortcuts()
    {
        var j=UnityEngine.Object.FindAnyObjectByType<Journey>();
        var d=j.Drive;
        Check(j.minimap && j.street.people && j.street.traffic,"Start with default map, pedestrians and traffic");
        float length=0;
        void Start(string name,Vector2 expected)
        {
            j.VisitMap(name);
            Check(d.Available && d.Interact() && d.CanGuide && !d.Departure.Active,"Shortcut "+name);
            Check((d.Position-expected).sqrMagnitude<.001f,"Wrong vehicle on "+name+" at "+d.Position);
            j.ContextAction();
            Check(d.Departure.Active,"No departure on "+name);
            j.ContextAction();
            Check(!d.Departure.Active,"Cannot hide guide");
            j.ContextAction();
        }
        Start("shinko",new Vector2(452.70f,-235.30f));
        float workshop=d.Departure.Remaining;
        j.Pin(j.district.Data.landmarks[0].Point,"Avenue");
        Check(j.Guide.Active && !d.Departure.Active && !d.CanGuide,"A pin must take priority");
        j.ClearPin();
        Check(d.Interact() && !d.Active,"Failed to leave the workshop car");
        Start("lot",new Vector2(5.208f,46.835f));
        length=d.Departure.Remaining;
        var origin=d.Position;
        float threshold=40.37f;
        for(int i=0;i<480 && (d.Position-origin).magnitude<threshold+3;i++)
        {
            d.Advance(1f/60,new Vector2(0,1),false,false);
            Check(!d.Blocked && d.Departure.Active,"Stopped at the gate");
        }
        float distance=(d.Position-origin).magnitude;
        Check(distance>threshold+2 && d.Departure.Remaining<length-40 && d.CanGuide,"Gate crossing");
        d.Recover();
        Check(Abs(length-d.Departure.Remaining)<.04f,"Recovery did not restart guidance");
        j.ClearPin();
        Check(!d.Departure.Active && d.Interact() && !d.Active,"Exit the crossover");
        return new {workshop,lot=length,crossed=distance,obstacles=j.street.PropsVisible};
    }

    public static object Sample()=>RunSet(new[]{86,162,189,374,460,362,207,266,446,0});
    public static object Run()=>RunSet(Enumerable.Range(0,500));
    public static object First()=>RunSet(Enumerable.Range(0,250));
    public static object Last()=>RunSet(Enumerable.Range(250,250));
}

