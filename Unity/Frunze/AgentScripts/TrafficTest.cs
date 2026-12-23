using System;
using System.Collections;
using System.Reflection;
using Frunze;
using UnityEngine;

// Exercise a second traffic simulation, leaving the player's run untouched.
// Kept outside Assets so the inspection code cannot ship in a player.
public static class TrafficTest
{
    static object Field(object o,string name) =>
        o.GetType().GetField(name,BindingFlags.Instance|BindingFlags.Public|BindingFlags.NonPublic).GetValue(o);
    static void Check(bool ok, string what)
    {
        if(!ok) throw new InvalidOperationException(what);
    }
    public static object Run()
    {
        var d=UnityEngine.Object.FindAnyObjectByType<District>();
        d.ReadSurvey();
        var type=typeof(District).Assembly.GetType("Frunze.Traffic",true);
        using var simulation=(IDisposable)Activator.CreateInstance(type,new object[]{d});
        var cars=(IList)Field(simulation,"cars");
        var method=type.GetMethod("Advance",BindingFlags.NonPublic|BindingFlags.Instance);
        var tick=(Action<Vector2,float,float>)method.CreateDelegate(typeof(Action<Vector2,float,float>),simulation);
        object Test(int index)
        {
            var car=cars[index];
            float before=(float)Field(car,"s");
            Vector2 axis=(Vector2)Field(car,"axis");
            float nose=(float)Field(car,"half");
            Vector2 p=(Vector2)Field(car,"point");
            Vector2 ahead=p+axis*(nose+2.3f);
            var q=d.Terrain.Grade(p,Survey.Yaw(axis));
            float rise=(d.Terrain.Ground(p+axis)-d.Terrain.Ground(p-axis))*.5f;
            var normal=q*Vector3.up;
            float error=Mathf.Abs(Vector3.Dot(normal,Survey.World(axis,rise)));
            Check(error<.001f && normal.y>.90f,"Vehicle does not follow the road");
            void Step(float agl)=>tick(ahead,agl,.075f);
            for(int j=0;j<8;j++)Step(0);
            float stopped=(float)Field(car,"speed");
            float gap=2.3f-((float)Field(car,"s")-before);
            Check(stopped<.01f && gap>.3f,"Pedestrian clearance");
            Step(5);
            float released=(float)Field(car,"speed");
            Check(released>.1f,"Vehicle did not resume when player flew away");
            return new {index,stopped,gap,released,error};
        }
        return new {vehicles=cars.Count,bus=Test(6),car=Test(15),opposite=Test(cars.Count-5)};
    }
}
