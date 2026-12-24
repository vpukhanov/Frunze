using System;
using UnityEngine;
using Frunze;

// Walk the surveyed approaches under live Explorer collision and support.
// No Play mode, editor transforms or saved player state are needed.
public static class LeskovaTest
{
    static void Check(bool ok,string why)
    {
        if(!ok)throw new InvalidOperationException(why);
    }

    public static object Run()
    {
        var d=UnityEngine.Object.FindAnyObjectByType<District>();
        var p=new Explorer(d);
        var start=new Vector2(-33.407f,347.887f);
        var axis=(new Vector2(-26.079f,336.694f)-start).normalized;
        var normal=new Vector2(-axis.y,axis.x);
        Vector2 At(float u,float v)=>start+axis*u+normal*v;
        float highestDrift=0;
        int routes=0,frames=0;
        var values=new System.Collections.Generic.List<string>();
        foreach(int hz in new[]{24,30,60,90,144})
        foreach(bool run in new[]{false,true})
        {
            float dt=1f/hz;
            void Walk(string name,Vector2 a,Vector2 dir,float to,float expected)
            {
                Check(p.Travel(a,Mathf.Atan2(dir.x,dir.y)*Mathf.Rad2Deg) && Vector2.Distance(p.Point,a)<.01f,
                      "Blocked start "+name+" "+p.Point);
                float distance=0,peak=0;
                for(int i=0;i<hz*5;i++)
                {
                    var old=p.Feet;
                    p.Advance(dt,Vector2.up,run,0);
                    distance=Vector2.Dot(p.Point-a,dir);
                    highestDrift=Mathf.Max(highestDrift,(p.Point-a-dir*distance).magnitude);
                    peak=Mathf.Max(peak,p.Feet-old);
                    frames++;
                    if(distance>to-.15f)break;
                }
                string result=$"{name} {hz} run={run} reached {distance:F3} / {to:F3} feet {p.Feet:F3} rise {peak:F3}";
                if(hz==60)values.Add(result);
                Check(distance>=to-.15f && distance<to+.33f,result);
                Check(Mathf.Abs(p.Feet-expected)<.05f && peak<.191f,result);
                routes++;
            }
            // Reach the same landing head on and from the side ramp.
            Walk("steps",At(12.093f,-5.43f),normal,5.09f,1.541f);
            Walk("ramp",At(4.80f,-.585f),(axis+.024f*normal).normalized,7.29f,1.541f);

            var corner=new Vector2(-69.305f,379.842f);
            var along=(corner-new Vector2(-89.605f,411.491f)).normalized;
            var into=new Vector2(-along.y,along.x);
            Walk("doors",corner-along*2.21f-into*4.38f,into,5.34f,1.897f);
        }
        Check(highestDrift<.116f,"Sideways drift "+highestDrift);
        return new {routes,frames,highestDrift,values};
    }
}
