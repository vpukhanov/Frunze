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
public static class FleetTest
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

    // Test a slow exit with increasingly tight manoeuvres. Every successful
    // run must clear the bay by eight metres without touching a collider.
    // Failed attempts reset using the same recovery action as the player.
    public static object PullAway()
    {
        var j=Game();
        j.VisitMap("drive");
        var drive=j.Drive;
        var actor=j.Player;
        var fleet=Get(drive,"fleet");
        var cars=((IList)Get(fleet,"stalls")).Cast<object>().ToArray();
        int straight=0,turn=0,shunt=0,exited=0;
        int sensed=0;
        var blocked=new List<string>();
        bool people=j.street.people,traffic=j.street.traffic,sound=j.sound;
        try
        {
            j.street.people=j.street.traffic=j.sound=false;
            Do(fleet,"TrafficSnapshot",actor.Point);
            foreach(var car in cars)
            {
                var p=(Vector2)Get(car,"point");
                var name=Get(Get(car,"spec"),"key")+" at "+p.ToString("F3");
                var args=new object[]{car,null,0f,1.02f};
                Check((bool)Do(fleet,"StepOut",args),"No approach to "+name);
                Check(actor.Travel((Vector2)args[1],(float)args[2]),"Cannot stand beside "+name);
                Check(drive.Interact() && actor.InVehicle && ReferenceEquals(Get(fleet,"seat"),car),"Wrong pickup "+name);
                bool seenRange=false;
                bool Finish(bool ok)
                {
                    drive.Recover();
                    Check(drive.Active && drive.Speed==0 && (drive.Position-p).sqrMagnitude<.0001f,"Recovery "+name);
                    return ok;
                }
                bool Roll(float sign,float steer,float start)
                {
                    for(int i=0;i<120;i++)
                    {
                        bool turnNow=(drive.Position-p).sqrMagnitude>start*start;
                        drive.Advance(1f/30,new Vector2(turnNow?steer:0,sign),false,false);
                        if(drive.Blocked)break;
                        if(drive.NearObstacle)seenRange=true;
                        if((drive.Position-p).sqrMagnitude>=64)return Finish(true);
                    }
                    return Finish(false);
                }
                bool OneTurn()
                {
                    foreach(float start in new[]{1.75f,2.5f,3.5f,.8f,0f,4.5f})
                        foreach(float steer in new[]{-1f,1f,-.65f,.65f})
                            if(Roll(1,steer,start) || Roll(-1,steer,start))return true;
                    return false;
                }
                bool ThreePoint(float sign,float bend,float start,float first,float back,float end)
                {
                    for(int leg=0;leg<3;leg++)
                    {
                        float wheel=leg==1?-bend:leg==2?end*bend:bend;
                        float gas=leg==1?-sign:sign;
                        float distance=leg==0?first:back;
                        var initial=drive.Odometer;
                        for(int k=0;k<95;k++)
                        {
                            float moved=drive.Odometer-initial;
                            float steer=leg==0 && moved<start?0:wheel;
                            bool brake=leg<2 && moved+drive.Speed*drive.Speed/27.5f>distance;
                            drive.Advance(.05f,new Vector2(steer,gas),false,brake);
                            if(drive.Blocked)return Finish(false);
                            if(drive.NearObstacle)seenRange=true;
                            if((drive.Position-p).sqrMagnitude>=64)return Finish(true);
                            if(brake && drive.Speed==0)break;
                        }
                    }
                    return Finish(false);
                }
                bool Shift()
                {
                    foreach(float end in new[]{1f,0f})
                    foreach(float start in new[]{2.4f,1.5f,3.25f,0f,3.75f,.6f})
                    foreach(float bend in new[]{1f,-1f})
                    foreach(float first in new[]{5f,4f,3.5f,3f,2.5f,2f,1.4f,1f,3.7f,3.25f,4.25f,4.75f,4.45f})
                    foreach(float back in new[]{2f,3f,1f,4.3f,1.6f,2.5f,1.75f,2.3f,2.75f,3.6f})
                        if(ThreePoint(1,bend,start,first,back,end) || ThreePoint(-1,bend,start,first,back,end))return true;
                    return false;
                }
                if(Roll(1,0,0) || Roll(-1,0,0))straight++;
                else if(OneTurn())turn++;
                else if(Shift())shunt++;
                else blocked.Add(name);
                if(seenRange)sensed++;
                Check(drive.Interact() && !actor.InVehicle && !drive.Active,"Exit failed "+name);
                exited++;
            }
        }
        finally
        {
            j.street.people=people;
            j.street.traffic=traffic;
            j.sound=sound;
        }
        Check(sensed>0,"Parking sensor did not register an obstacle");
        Check(blocked.Count==0,"No clear manoeuvre at "+string.Join(", ",blocked));
        return new{total=cars.Length,exited,straight,turn,shunt,sensed};
    }

    // Exercise all road actors through the same call, approach and handoff
    // used in play. Reclaim each test parking spot after the driver gets out,
    // so the rest of the run does not turn all six lanes into a car park.
    public static object TrafficKeys()
    {
        var j=Game();
        var p=j.Player;
        var d=j.Drive;
        var fleet=Get(d,"fleet");
        var flow=Get(j.street,"flow");
        var cars=(IList)Get(flow,"cars");
        var parked=(IList)Get(fleet,"stalls");
        var tick=(Action<Vector2,float,float>)flow.GetType().GetMethod("Advance",Bind)
            .CreateDelegate(typeof(Action<Vector2,float,float>),flow);
        var models=new HashSet<string>();
        var misses=new List<string>();
        int buses=0,taken=0;
        float furthest=0,longest=0,shortest=float.MaxValue;
        bool people=j.street.people,traffic=j.street.traffic,sound=j.sound;
        j.Restart();
        try
        {
            j.street.traffic=true;
            j.sound=false;
            j.street.people=false;
            Do(flow,"StartService");
            foreach(var car in cars)
            {
                int i=(int)Get(car,"serial");
                bool bus=(bool)Get(car,"IsBus");
                string key="none";
                Check(!(bool)Get(car,"taken"),"Enter a fresh Play Mode to test all traffic.");
                int calls=0,stops=0;
                for(int attempt=0;attempt<520;attempt++)
                {
                    tick(new Vector2(0,0),25,.25f);
                    var q=(Vector2)Get(car,"point");
                    var f=(Vector2)Get(car,"axis");
                    if(!p.Obstacles.Inside(q) || (float)Get(car,"speed")<4)continue;
                    if(bus && (float)Get(car,"remaining")<62)continue;
                    var curb=new Vector2(f.y,-f.x);
                    // Aim closer in a queue so the next vehicle is not
                    // between the observer and the desired car.
                    float ahead=attempt%4==0?22:attempt%4==1?13:attempt%4==2?6:3.4f;
                    var spot=q+f*ahead+curb*2.94f;
                    if(!p.Obstacles.Inside(spot) || !p.Obstacles.Clear(spot,.28f))continue;
                    if(!p.Travel(spot,Survey.Yaw(q-spot)+90,-4))continue;
                    d.Search();
                    if(!d.Available || d.Offer!=Pickup.FlagDown || (int)Get(fleet,"flowIndex")!=i)continue;
                    key=d.Model;
                    if(!d.Interact())continue;
                    calls++;
                    int k=0;
                    for(;k<220;k++)
                    {
                        tick(p.Point,0,1f/30);
                        if((float)Get(car,"speed")<.05f)break;
                    }
                    if(k>=220 || (bool)Get(car,"Servicing"))continue;
                    stops++;
                    var at=(Vector2)Get(car,"point");
                    var front=(Vector2)Get(car,"axis");
                    var right=new Vector2(front.y,-front.x);
                    bool aboard=false;
                    foreach(float side in new[]{1f,-1f})
                    {
                        var door=at+right*(side*(bus?2.24f:1.93f))+front*(bus?3.8f:.36f);
                        if(!p.Obstacles.Clear(door,.2f) || !p.Travel(door,Survey.Yaw(at-door)+90,-5))continue;
                        d.Search();
                        if(d.Offer!=Pickup.Ready || (int)Get(fleet,"flowIndex")!=i)continue;
                        aboard=d.Interact();
                        if(aboard)break;
                    }
                    if(!aboard)continue;
                    Check((bool)Get(car,"taken") && d.Active && d.Bus==bus && d.Model==key,"Different vehicle after calling "+i);
                    longest=Max(longest,k/30f);
                    furthest=Max(furthest,Vector2.Distance(at,spot));
                    break;
                }
                if(!d.Active){misses.Add($"{i} {key} calls {calls} stops {stops}");continue;}
                var start=d.Position;
                for(int k=0;k<180;k++)
                {
                    tick(d.Position,0,1f/60);
                    d.Advance(1f/60,Vector2.up,false,false);
                    if((d.Position-start).sqrMagnitude>=6.25f)break;
                }
                float travel=Vector2.Distance(start,d.Position);
                if(travel<1)misses.Add($"{i} {key} stuck at {start}");
                shortest=Min(shortest,travel);
                for(int k=0;k<150 && Abs(d.Speed)>.02f;k++)
                {
                    tick(d.Position,0,1f/60);
                    d.Advance(1f/60,Vector2.zero,false,true);
                }
                Check(d.Interact() && !d.Active,"Could not get out of "+key+" at "+d.Position);
                var testCar=parked[parked.Count-1];
                var point=(Vector2)Get(testCar,"point");
                Do(p.Obstacles,"Vacate",point,Get(testCar,"obstacle"));
                parked.RemoveAt(parked.Count-1);
                Do(fleet,"UpdateStops");
                models.Add(key);
                taken++;
                if(bus)buses++;
            }
            for(int k=0;k<120;k++)tick(p.Point,0,1f/30);
        }
        finally
        {
            j.street.people=people;
            j.street.traffic=traffic;
            j.sound=sound;
        }
        Check(taken==cars.Count && misses.Count==0,"Traffic pickup failed: "+string.Join(", ",misses));
        return new{taken,buses,models=models.OrderBy(x=>x).ToArray(),longest,furthest,shortest};
    }

    // Estimate travel at constant steering lock, then crawl until the
    // first blocked integration step. Compare travel of the rear axle,
    // not the longer arc traced by the middle of the car.
    public static object Ranging()
    {
        var j=Game();
        j.VisitMap("drive");
        var d=j.Drive;
        var p=j.Player;
        var fleet=Get(d,"fleet");
        var cars=((IList)Get(fleet,"stalls")).Cast<object>().ToArray();
        int checks=0,unseen=0,straight=0,corner=0,reverse=0,late=0;
        var errors=new List<float>();
        string worst="",absent="";
        float largest=0;
        bool people=j.street.people,traffic=j.street.traffic,sound=j.sound;
        try
        {
            j.street.people=j.street.traffic=j.sound=false;
            Do(fleet,"TrafficSnapshot",p.Point);
            foreach(var car in cars)
            {
                var origin=(Vector2)Get(car,"point");
                var args=new object[]{car,null,0f,1.02f};
                Check((bool)Do(fleet,"StepOut",args),"Approach");
                Check(p.Travel((Vector2)args[1],(float)args[2]) && d.Interact(),"Entry");
                var axle=(float)Get(Get(car,"spec"),"axle")*((Vector3)Get(car,"scale")).x;
                Vector2 Rear()=>d.Position-axle*Survey.Direction(d.Heading-90);
                foreach(float sign in new[]{1f,-1f})
                foreach(float steer in new[]{0f,-1f,1f})
                {
                    d.Recover();
                    // Steer while stationary. Engage gear before sampling.
                    for(int k=0;k<20;k++)d.Advance(.0333f,new Vector2(steer,0),false,true);
                    d.Advance(.001f,new Vector2(steer,sign*.1f),false,false);
                    for(int k=0;k<4;k++)d.Advance(.0333f,new Vector2(steer,0),false,true);
                    float predicted=d.ParkingClearance;
                    checks++;
                    bool measured=d.NearObstacle;
                    float distance=0;
                    for(int k=0;k<420 && !d.Blocked;k++)
                    {
                        var previous=Rear();
                        d.Advance(1f/60,new Vector2(steer,sign*(Abs(d.Speed)<.48f?.6f:0f)),false,false);
                        distance+=Vector2.Distance(previous,Rear());
                        if(distance>2.6f)break;
                    }
                    if(!measured)
                    {
                        if(d.Blocked && distance<2.55f){unseen++;absent+=$"{origin} steer {steer} gear {sign} actual {distance:F3}, ";}
                        continue;
                    }
                    float error=Abs(distance-predicted);
                    if(error>largest)
                    {
                        largest=error;
                        worst=$"{origin} steer {steer} gear {sign} estimated {predicted} measured {distance}";
                    }
                    errors.Add(error);
                    if(steer!=0)corner++;else straight++;
                    if(sign<0)reverse++;
                    if(!d.Blocked && predicted<2.55f)late++;
                }
                d.Recover();
                Check(d.Interact() && !d.Active,"Exit");
            }
        }
        finally
        {
            j.street.people=people;
            j.street.traffic=traffic;
            j.sound=sound;
        }
        Check(unseen==0 && late==0 && largest<.05f && errors.Count>100,
            $"Unexpected parking reading. Missed {unseen}: {absent}. False alerts {late}. Largest error {largest}: {worst}");
        errors.Sort();
        return new{checks,straight,corner,reverse,late,unseen,absent,largest,worst,median=errors[errors.Count/2],p95=errors[errors.Count*95/100]};
    }
}
