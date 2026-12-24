using System;
using System.Reflection;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using Frunze;
using static UnityEngine.Mathf;

// This check owns its timetable. Run from Play mode using the same street kit
// as the web player. Forecasts use the clock at the time a rider sees them.
public static class ArrivalTest
{
    const BindingFlags I=BindingFlags.Public|BindingFlags.NonPublic|BindingFlags.Instance;
    static object Get(object obj,string name) =>
        obj.GetType().GetField(name,I)?.GetValue(obj) ?? obj.GetType().GetProperty(name,I)?.GetValue(obj);
    static void Require(bool ok,string message)
    {
        if(!ok)throw new InvalidOperationException(message);
    }

    public static object Run()
    {
        var d=UnityEngine.Object.FindAnyObjectByType<District>();
        d.ReadSurvey();
        var type=typeof(District).Assembly.GetType("Frunze.Traffic",true);
        using var service=(IDisposable)Activator.CreateInstance(type,new object[]{d});
        var stations=(IList)Get(service,"stops");
        var displays=(IList)Get(service,"displays");
        var buses=(IList)Get(service,"cars");
        Require(stations.Count==4 && displays.Count==2,"Display inventory changed");
        var advance=(Action<Vector2,float,float>)type.GetMethod("Advance",I)
            .CreateDelegate(typeof(Action<Vector2,float,float>),service);
        var forecast=type.GetMethod("Forecast",I);
        object Predict(object stop)=>forecast.Invoke(service,new[]{stop});
        string Phase(object stop)=>Get(Predict(stop),"state").ToString();
        foreach(var display in displays)
        {
            object stop=Get(display,"station");
            Require(((Vector2)Get(stop,"forward")).y<0,"Panel on wrong side of road");
            var pose=(Matrix4x4)Get(display,"pose");
            Require(Vector2.Distance((Vector2)Get(stop,"shelter"),Survey.Plan(pose.GetColumn(3)))<.001f,"Panel base");
        }
        var tickets=new List<(int station,float start,int seconds)>();
        var seen=new Dictionary<string,int>();
        var errors=new List<float>();
        var visits=new int[stations.Count];
        var reports=new float[stations.Count];
        var cases=new int[stations.Count];
        var max=new float[stations.Count];
        var early=0;
        for(int tick=0;tick<=3600;tick++)
        {
            float t=tick*.1f;
            if(tick>0)advance(d.Data.landmarks[0].Point,0,.1f);
            for(int i=0;i<stations.Count;i++)
            {
                var stop=stations[i];
                int total=(int)Get(stop,"arrivals");
                if(total>visits[i])
                {
                    visits[i]=total;
                    foreach(var sample in tickets)
                    {
                        if(sample.station!=i)continue;
                        float error=Abs(sample.start+sample.seconds-t);
                        if(sample.start+sample.seconds<t-5)early++;
                        errors.Add(error);
                        reports[i]+=error;
                        max[i]=Max(max[i],error);
                        cases[i]++;
                    }
                    tickets.RemoveAll(x=>x.station==i);
                }
                if(tick%5!=0)continue;
                object prediction=Predict(stop);
                string phase=Get(prediction,"state").ToString();
                if(!seen.ContainsKey(phase))seen[phase]=0;
                seen[phase]++;
                if(phase=="Running")
                {
                    float metres=(float)Get(prediction,"metres");
                    int seconds=(int)Get(prediction,"seconds");
                    Require(metres>=0 && metres<1600 && seconds>0 && seconds<350,"Arrival out of range");
                    tickets.Add((i,t,seconds));
                }
            }
        }
        foreach(string phase in new[]{"Running","Ready","Boarding","Closing"})
            Require(seen.ContainsKey(phase),"Missing phase "+phase);
        errors.Sort();
        Require(errors.Count>1300,"Too few completed forecasts");
        Require(errors[errors.Count*95/100]<2,"Unobstructed forecasts are out of sync");
        for(int i=0;i<stations.Count;i++)reports[i]/=Max(1,cases[i]);
        var parked=new List<(Vector2,float,float,float)>();
        var playerBay=stations[0];
        type.GetMethod("StartService",I).Invoke(service,null);
        parked.Add(((Vector2)Get(playerBay,"Parking"),Survey.Yaw((Vector2)Get(playerBay,"forward")),2.35f,.93f));
        type.GetMethod("SetParked",I).Invoke(service,new object[]{parked});
        Require(Phase(playerBay)=="Diverted","Parking did not divert arriving buses");
        parked.Clear();
        int taken=0;
        foreach(var car in buses)
        {
            if(!(bool)Get(car,"IsBus"))continue;
            bool ok=(bool)type.GetMethod("TakeVehicle",I).Invoke(service,new[]{Get(car,"serial")});
            if(ok)taken++;
        }
        foreach(var stop in stations)Require(Phase(stop)=="Suspended","Advertised service after fleet was taken");
        return new {screens=displays.Count,visits,seen,count=errors.Count,average=errors.Average(),
            median=errors[errors.Count/2],p95=errors[errors.Count*95/100],max,early,cases,reports,taken};
    }
}
