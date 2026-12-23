using System;
using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using UnityEngine;
using Frunze;
using static UnityEngine.Mathf;

// Run from the Pipeline in Play Mode. Simulates a private population without
// touching the active scene, camera, player, settings, traffic or the current run.
public static class ResidentsTest
{
    const BindingFlags Fields=BindingFlags.Instance|BindingFlags.Public|BindingFlags.NonPublic;
    static object Field(object target,string key)=>target.GetType().GetField(key,Fields).GetValue(target);
    static Vector2 Point(object walker)=>(Vector2)Field(walker,"position");
    static void Check(bool pass,string message)
    {
        if(!pass)throw new InvalidOperationException(message);
    }

    public static object Run()
    {
        var district=UnityEngine.Object.FindAnyObjectByType<District>();
        var type=typeof(District).Assembly.GetType("Frunze.Residents",true);
        using var population=(IDisposable)Activator.CreateInstance(type,new object[]{district});
        var people=(IList)Field(population,"paths");
        var movement=Field(population,"movement");
        var tick=movement.GetType().GetMethod("Advance");
        var obstacles=(ObstacleMap)Field(movement,"obstacles");
        var clear=movement.GetType().GetMethod("Clear",Fields);
        int n=people.Count;
        int idle=0;
        var points=new Vector2[n];
        var travelled=new float[n];
        var fixedPose=new bool[n];
        float nearest=1000,player=1000;
        for(int i=0;i<n;i++)
        {
            points[i]=Point(people[i]);
            fixedPose[i]=(bool)Field(people[i],"idle");
            if(fixedPose[i])idle++;
        }
        var bridge=Array.Find(district.Data.landmarks,p=>p.name=="Dunayka bridge");
        var court=bridge==null?new Vector2(311,-58.1f):new Vector2(323,-57.2f);
        var avenue=new Vector2(163.7f,-20.8f);
        int samples=0,stuck=0;
        int courtCount=0;
        for(int i=0;i<n;i++)if((points[i]-court).sqrMagnitude<20*20)courtCount++;
        Check(courtCount>=4 && Field(people[0],"partner")==people[1],"Missing courtyard group");
        int checkedPaths=0;
        void Simulate(Vector2 eye,int steps)
        {
            const float dt=.05f;
            var args=new object[]{people,eye,0f,dt};
            var active=new List<int>();
            for(int i=0;i<n;i++)
            {
                travelled[i]=0;
                if((points[i]-eye).sqrMagnitude<125*125)active.Add(i);
            }
            for(int j=0;j<steps;j++)
            {
                tick.Invoke(movement,args);
                foreach(int i in active)
                {
                    Vector2 p=Point(people[i]);
                    float step=Vector2.Distance(p,points[i]);
                    if(step>=.12f)throw new InvalidOperationException("Jump at "+p);
                    travelled[i]+=step;
                    points[i]=p;
                    if(j%6==0)
                    {
                        Check(obstacles.Inside(p) && (bool)clear.Invoke(movement,new object[]{p}),"Blocked "+p);
                        samples++;
                    }
                    player=Min(player,Vector2.Distance(p,eye));
                }
                foreach(int i in active)foreach(int k in active)if(k>i)
                    nearest=Min(nearest,Vector2.Distance(points[i],points[k]));
            }
            foreach(int i in active)
            {
                if(fixedPose[i])continue;
                checkedPaths++;
                if(travelled[i]<steps*dt*.33f)stuck++;
            }
            for(int i=0;i<n;i++)points[i]=Point(people[i]);
        }
        Simulate(court,1800);
        Simulate(avenue,1800);
        if(bridge!=null)
        {
            Check((Point(people[4])-bridge.Point).sqrMagnitude<30*30,"No walker at bridge");
            Simulate(bridge.Point,1800);
            var street=Array.Find(district.Data.landmarks,p=>p.name=="Yaroslavskaya Street");
            if(street!=null)Simulate(street.Point,1800);
        }
        Check(nearest>=.68f && player>=.63f,"Standing clearance");
        Check(stuck==0,"Walker did not make progress");

        // Approach the two speakers and both walkers, from behind and head-on.
        float passing=100;
        int encounters=0;
        void Approach(int path,int first,int last,int frames,float start,float[] offsets)
        {
            foreach(float speed in new[]{0f,1.4f,2.05f,5.95f})
            foreach(float side in offsets)
            {
                using var test=(IDisposable)Activator.CreateInstance(type,new object[]{district});
                var group=(IList)Field(test,"paths");
                var mover=Field(test,"movement");
                var a=(Vector2)Field(group[path],"goal");
                var b=(Vector2)Field(group[path],"home");
                var dir=(b-a).normalized;
                var right=new Vector2(dir.y,-dir.x);
                for(int i=0;i<frames;i++)
                {
                    var eye=a+dir*(speed==0?start:1+speed*i/60)+right*side;
                    tick.Invoke(mover,new object[]{group,eye,0f,1/60f});
                    for(int j=first;j<=last;j++)passing=Min(passing,Vector2.Distance(eye,Point(group[j])));
                }
                encounters++;
            }
        }
        Approach(2,0,3,600,7,new[]{0,.45f,.91f,-.45f});
        if(bridge!=null)Approach(4,4,4,1350,16,new[]{0,.3f,-.3f});
        Check(passing>=.6f,"Player overlap");
        return new {population=n,idle,courtCount,samples,checkedPaths,nearest,player,stuck,encounters,passing};
    }
}
