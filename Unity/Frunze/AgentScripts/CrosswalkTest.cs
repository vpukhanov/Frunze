using System;
using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using UnityEngine;
using Frunze;
using static UnityEngine.Mathf;

// Replay moving traffic and the crossing walkers on the same clock, without
// advancing the player's real trip. Check body envelopes, not just centres.
public static class CrosswalkTest
{
    const BindingFlags I=BindingFlags.Instance|BindingFlags.Public|BindingFlags.NonPublic;
    static object Get(object o,string key)=>o.GetType().GetField(key,I).GetValue(o);
    static object Property(object o,string key)=>o.GetType().GetProperty(key,I).GetValue(o);
    static void Assert(bool ok,string why)
    {
        if(!ok)throw new InvalidOperationException(why);
    }
    sealed class Sample
    {
        public object crossing,person;
        public Vector2 prior;
        public float waited,road,maxRoad,metres;
        public int entered;
    }
    static object Measure(District d,int hz,int seconds,int observer)
    {
        var assembly=typeof(District).Assembly;
        var tt=assembly.GetType("Frunze.Traffic",true);
        var rt=assembly.GetType("Frunze.Residents",true);
        using var flow=(IDisposable)Activator.CreateInstance(tt,new object[]{d});
        using var residents=(IDisposable)Activator.CreateInstance(rt,new object[]{d});
        rt.GetMethod("AtLights",I).Invoke(residents,new object[]{d.Data,flow});
        var step=(Action<Vector2,float,float>)tt.GetMethod("Advance",I)
            .CreateDelegate(typeof(Action<Vector2,float,float>),flow);
        var lights=(Func<Vector2,bool,Vector4>)tt.GetMethod("Lamps",I)
            .CreateDelegate(typeof(Func<Vector2,bool,Vector4>),flow);
        var cars=(IList)Get(flow,"cars");
        var paths=(IList)Get(residents,"paths");
        var walking=Get(residents,"movement");
        var move=walking.GetType().GetMethod("Advance",I);
        var samples=new List<Sample>();
        foreach(var walker in paths)
        {
            var crossing=Get(walker,"crossing");
            if(crossing==null)continue;
            samples.Add(new Sample{person=walker,crossing=crossing,prior=(Vector2)Get(walker,"position")});
        }
        Assert(samples.Count==6,"Incomplete crossing paths "+samples.Count);
        var point=cars[0].GetType().GetField("point",I);
        var axis=cars[0].GetType().GetField("axis",I);
        var width=cars[0].GetType().GetField("width",I);
        var half=cars[0].GetType().GetField("half",I);
        var position=paths[0].GetType().GetField("position",I);
        var spots=new Vector2[cars.Count];
        var along=new Vector2[cars.Count];
        var sides=new Vector2[cars.Count];
        for(int j=0;j<cars.Count;j++)
            sides[j]=new Vector2((float)half.GetValue(cars[j]),(float)width.GetValue(cars[j]));
        float dt=1f/hz;
        var eye=(observer==0?new Vector2(-58,284):new Vector2(157,-58));
        var args=new object[]{paths,eye,6f,dt};
        var pair=d.Data.crossings[0].p;
        Vector2 pause=(pair[2]+pair[3])*.5f;
        int entries=0,completions=0,hidden=0;
        float min=100,nearest=100,speed=0,bad=100000;
        for(int k=0;k<seconds*hz;k++)
        {
            // Spend eight seconds in the middle of the first crossing
            // during its first walk interval, then walk away.
            bool onRoad=observer==2 && k>=35*hz && k<43*hz;
            args[1]=onRoad?pause:eye;
            args[2]=onRoad?0f:6f;
            step((Vector2)args[1],(float)args[2],dt);
            if(observer==3 && k>=40*hz && k<60*hz)
            {
                if(k==40*hz)
                {
                    tt.GetField("WalkersVisible",I).SetValue(flow,false);
                    rt.GetMethod("Hide",I).Invoke(residents,null);
                    foreach(var s in samples)
                    {
                        if(s.road<=0)continue;
                        Assert(!(bool)Property(s.crossing,"Road"),"Hidden crossing lease");
                        var now=(Vector2)position.GetValue(s.person);
                        Assert((now-(Vector2)Property(s.crossing,"From")).sqrMagnitude<.01f,"Failed kerb reset");
                        s.prior=now;
                        s.road=0;
                        hidden++;
                    }
                    Assert(hidden>0 && ((IList)Get(flow,"walking")).Count==0,"No active crossings to interrupt");
                }
                continue;
            }
            if(observer==3 && k==60*hz)tt.GetField("WalkersVisible",I).SetValue(flow,true);
            move.Invoke(walking,args);
            for(int j=0;j<cars.Count;j++)
            {
                spots[j]=(Vector2)point.GetValue(cars[j]);
                along[j]=(Vector2)axis.GetValue(cars[j]);
            }
            foreach(var sample in samples)
            {
                var c=sample.crossing;
                var p=(Vector2)position.GetValue(sample.person);
                float delta=Vector2.Distance(p,sample.prior);
                if(onRoad)Assert((p-pause).sqrMagnitude>.52f*.52f,"Walked through the player");
                sample.metres+=delta;
                speed=Max(speed,delta/dt);
                sample.prior=p;
                if((bool)Property(c,"Waiting"))sample.waited+=dt;
                if((int)Get(c,"entered")!=sample.entered)
                {
                    Assert(lights(p,false).w==1,"Entered against the light at "+p);
                    sample.entered++;
                    entries++;
                }
                if((bool)Property(c,"Road"))
                {
                    sample.road+=dt;
                    sample.maxRoad=Max(sample.maxRoad,sample.road);
                }
                else if(sample.road>0){completions++;sample.road=0;}
                foreach(var other in samples)if(sample!=other)
                    nearest=Min(nearest,Vector2.Distance(p,other.prior));
                for(int j=0;j<cars.Count;j++)
                {
                    var diff=p-spots[j];
                    if(diff.sqrMagnitude>12*12)continue;
                    var f=along[j];
                    float u=Max(0,Abs(Vector2.Dot(f,diff))-sides[j].x);
                    float v=Max(0,Abs(diff.x*f.y-diff.y*f.x)-sides[j].y);
                    float gap=Sqrt(u*u+v*v);
                    if(gap<min){min=gap;bad=k*dt;}
                }
            }
        }
        var results=samples.ConvertAll(w=>new{calls=w.entered,finished=Get(w.crossing,"finished"),
            distance=Round(w.metres),waited=Round(w.waited),road=w.maxRoad});
        Assert(min>.54f && nearest>.61f && speed<2.6f,"Check crossings at "+bad+" gap "+min+" pair "+nearest+" speed "+speed);
        Assert(entries==completions+hidden,"A walker is still in a traffic lane");
        foreach(var w in samples)
        {
            Assert(w.entered>=seconds/54-(observer==2?1:0),"A crossing missed a cycle");
            Assert(w.maxRoad<15 && w.waited>10,"Waited in a traffic lane or stepped off before the light");
        }
        return new{hz,seconds,observer,entries,completions,hidden,min,at=bad,nearest,speed,results};
    }
    public static object Run()
    {
        var d=UnityEngine.Object.FindAnyObjectByType<District>();
        d.ReadSurvey();
        return new[]{Measure(d,15,216,0),Measure(d,60,162,1),Measure(d,30,162,2),Measure(d,30,162,3)};
    }
}
