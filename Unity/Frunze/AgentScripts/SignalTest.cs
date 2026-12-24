using System;
using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using Frunze;
using UnityEngine;
using static UnityEngine.Mathf;

// Run in Play mode. Each simulation has its own vehicles and clock.
public static class SignalTest
{
    const BindingFlags I=BindingFlags.Instance|BindingFlags.NonPublic|BindingFlags.Public;
    static object Get(object o,string name)=>o.GetType().GetField(name,I).GetValue(o);
    static T Bind<T>(object o,string name) where T:Delegate =>
        (T)o.GetType().GetMethod(name,I).CreateDelegate(typeof(T),o);
    static void Require(bool ok,string why)
    {
        if(!ok)throw new InvalidOperationException(why);
    }
    sealed class Approach
    {
        public float line;
        public Vector2 post;
        public object path;
        public bool red;
        public int green,amber,halted,coaches;
    }
    sealed class Sample
    {
        public object live;
        public bool coach;
        public Approach[] arms;
        public float half,nose,hold;
    }
    static object Measure(District d,int hz,int seconds)
    {
        var type=typeof(District).Assembly.GetType("Frunze.Traffic",true);
        using var flow=(IDisposable)Activator.CreateInstance(type,new object[]{d});
        var step=Bind<Action<Vector2,float,float>>(flow,"Advance");
        var lamps=Bind<Func<Vector2,bool,Vector4>>(flow,"Lamps");
        var poles=Array.Find(d.Data.groups,g=>g.key=="Signal").items;
        Require(poles.Length==6,"Count the signal arms");
        var cars=(IList)Get(flow,"cars");
        var samples=new List<Sample>();
        var approaches=new List<Approach>();
        foreach(var path in (IList)Get(flow,"routes"))
        {
            var at=Bind<Func<float,Vector2>>(path,"At");
            var arms=new List<Approach>();
            foreach(var gate in (IList)Get(path,"gates"))
            {
                var a=new Approach{path=path,line=(float)Get(gate,"line")};
                float best=1000;
                foreach(var p in poles)
                {
                    var diff=p.Point-at(a.line);
                    if(diff.sqrMagnitude>=best)continue;
                    best=diff.sqrMagnitude;
                    a.post=p.Point;
                }
                Require(best>5*5 && best<10*10,"Line to upright "+Sqrt(best));
                arms.Add(a);
                approaches.Add(a);
            }
            Require(arms.Count==2,"Missing signal control on a carriageway");
            foreach(var car in cars)
            {
                if(!ReferenceEquals(path,Get(car,"path")))continue;
                float half=(float)Get(car,"half");
                samples.Add(new Sample{live=car,coach=(int)Get(car,"type")==3,
                    half=half,nose=half+(float)Get(car,"s"),arms=arms.ToArray()});
            }
        }
        Require(approaches.Count==4 && samples.Count==60,"Lane inventory");
        var sField=cars[0].GetType().GetField("s",I);
        var vField=cars[0].GetType().GetField("speed",I);
        int green=0,amber=0,red=0,prepare=0,walk=0,passed=0,halted=0,coaches=0;
        float maxHold=0;
        for(int k=0;k<seconds*hz;k++)
        {
            float dt=1f/hz;
            step(Vector2.zero,40,dt);
            foreach(var a in approaches)
            {
                var code=lamps(a.post,false);
                var side=lamps(a.post,true);
                Require(code.z==0 || code.x+code.y+code.w==0,"Conflicting green");
                Require(code.x==1 || code.w==0,"Walk before red");
                Require(side.x==1 || side.w==0,"Walk before side red");
                Require(code.x==1 || side.x==1,"Conflicting directions");
                Require(code.z==0 || side.z==0,"Both roads moving");
                a.red=code.x==1;
                if(code.w==1)walk++;
                if(code.z==1)green++;
                else if(a.red && code.y==1)prepare++;
                else if(a.red)red++;
                else if(code.y==1)amber++;
                else throw new InvalidOperationException("Dark signal");
            }
            foreach(var sample in samples)
            {
                var nose=(float)sField.GetValue(sample.live)+sample.half;
                float speed=(float)vField.GetValue(sample.live);
                if(speed<.04f)
                {
                    sample.hold+=dt;
                    maxHold=Max(maxHold,sample.hold);
                }
                else sample.hold=0;
                foreach(var gate in sample.arms)
                {
                    if(sample.nose<gate.line && nose>=gate.line)
                    {
                        Require(!gate.red,"Crossed a red at "+gate.post+" frame "+k+" @ "+hz);
                        if(lamps(gate.post,false).z==1)gate.green++;
                        else gate.amber++;
                        passed++;
                    }
                    if(gate.red && sample.hold>=.5f && sample.hold-dt<.5f &&
                       nose>gate.line-.43f && nose<gate.line-.2f)
                    {
                        gate.halted++;
                        halted++;
                        if(sample.coach)
                        {
                            gate.coaches++;
                            coaches++;
                        }
                    }
                }
                sample.nose=nose;
            }
        }
        foreach(var a in approaches)
        {
            Require(a.green>=3 && a.halted>0,"No queue or release at "+a.post);
            var phase=lamps(a.post,false);
            step(Vector2.zero,40,0);
            Require(lamps(a.post,false)==phase,"Changed on pause");
        }
        Require(green>0 && amber>0 && red>0 && prepare>0 && walk>0,"Missing lamp phase");
        Require(halted>0 && coaches>0 && passed>60 && maxHold<32,"Traffic stalled "+maxHold);
        return new{hz,seconds,passed,halted,coaches,maxHold,arms=approaches.ConvertAll(a=>
            new{line=a.line,green=a.green,amber=a.amber,halted=a.halted,coaches=a.coaches})};
    }

    public static object Run()
    {
        var d=UnityEngine.Object.FindAnyObjectByType<District>();
        d.ReadSurvey();
        return new[]{Measure(d,15,216),Measure(d,30,108),Measure(d,60,108),Measure(d,120,108)};
    }
}
