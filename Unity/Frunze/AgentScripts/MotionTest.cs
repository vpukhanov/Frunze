using System;
using UnityEngine;
using Frunze;

public static class MotionTest
{
    static void Check(bool pass,string condition)
    {
        if(!pass)throw new InvalidOperationException("Check "+condition);
    }
    public static object Run()
    {
        var d=UnityEngine.Object.FindAnyObjectByType<District>();
        var p=new Explorer(d);
        var data=d.Data;
        var c=p.Obstacles;
        int steps=0,bumps=0;
        p.Step+=_=>steps++;
        p.Boundary+=()=>bumps++;
        void Tick(float t,float forward=0,bool boost=false,float lift=0)
        {
            for(int j=0;j<Mathf.RoundToInt(t*60);j++)p.Advance(1f/60,new Vector2(0,forward),boost,lift);
        }
        string State() => $"at {p.Point} height {p.Feet:F3}, speed {p.Speed:F3}, agl {p.Altitude:F3}, {p.Flight}";
        foreach(var site in data.landmarks)Check(p.Travel(site),site.name);
        foreach(var view in data.views)Check(p.Travel(view),view.name);
        p.Reset(data.landmarks[0]);
        Tick(1,1);
        float walk=p.Speed;
        Check(walk>2 && walk<2.13f && steps>0,"walk "+State());
        Tick(.7f,1,true);
        float run=p.Speed;
        Check(run>5.85f && run<6,"sprint "+State());
        Tick(.6f);
        p.Jump();Tick(.29f);
        Check(p.Altitude>.4f,"jump "+State());
        Tick(.65f);Check(p.OnGround && p.Altitude<.01f,"land "+State());
        p.TogglePack();Tick(1.8f);
        float hover=p.Altitude;
        Check(p.Flight==Pack.Hover && hover>3.5f && hover<4.5f,"hover "+State());
        p.TogglePack(); Tick(.1f);Check(p.Flight==Pack.Landing,"descent");
        p.TogglePack(); Tick(.1f);Check(p.Flight==Pack.Hover,"cancel descent");
        Tick(12,0,true,1);Check(Mathf.Abs(p.Altitude-195)<.001f,"flight ceiling "+State());
        Tick(1,1,true);
        float jet=p.Speed;
        Check(jet>33.8f&&jet<34.1f,"boost "+State());
        Tick(34,1,true);
        Check(c.Inside(p.Point) && bumps>0,"edge "+State());
        const int shop=481261831;
        p.Travel(data.landmarks[4]);
        p.TogglePack();
        Tick(1.55f,0,true,1);Tick(3,1,true);Tick(1.3f);
        p.TogglePack();Tick(4);
        float top=p.Altitude;
        Check(p.OnGround && top>7 && Mathf.Abs(p.Feet-c.RoofTop(shop,p.Point))<.002f,"Lenta roof "+State());
        var start=p.Point;Tick(1,1);Check((p.Point-start).magnitude>1,"roof movement "+State());
        p.TogglePack();Tick(1.4f,0,false,1);Tick(3,0,true,-1);Check(p.OnGround,"manual descent");
        Check(p.Travel(new Vector2(36.773f+4*.843f,-249.3245f+4*.538f),237.5f),"canopy arrival");
        Tick(1.39f,1);Tick(.65f);
        Check(c.RoofSpan(shop,p.Point,out var low,out var high),"canopy exists "+State());
        Check(Mathf.Abs(p.Feet-c.Support(p.Point))<.01f,"concrete step "+State());
        p.TogglePack();Tick(1.9f,0,false,1);
        Check(Mathf.Abs(p.Eye.y-(low-.17f))<.01f,"clearance "+State()+" expected "+(low-.17f));
        Tick(1.45f,-1);Tick(1.5f,0,false,1);Tick(.8f);
        Check(p.Feet>high,"canopy approach "+State());
        Tick(1.45f,1);Tick(.9f);
        p.TogglePack();Tick(3);
        float awning=p.Altitude;
        Check(p.OnGround && awning<7.1f && awning>5.5f && Mathf.Abs(p.Feet-c.RoofTop(shop,p.Point))<.01f,"on awning "+State());
        const int block=95867660;
        float split=c.RoofTop(block,new Vector2(304,-140))-c.RoofTop(block,new Vector2(276,-112));
        Check(Mathf.Abs(split-5.81f)<.025f,"Frunze 53 split "+split);
        p.Reset(data.landmarks[0]);
        Check(p.Distance==0 && p.OnGround,"restart");
        return new {walk,run,jet,hover,steps,bumps,top,awning,split,stops=data.landmarks.Length,views=data.views.Length};
    }
}
