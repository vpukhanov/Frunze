using System;
using System.Collections;
using System.Linq;
using System.Reflection;
using Frunze;
using UnityEngine;
using static UnityEngine.Mathf;

// Enter each car in Play Mode. A clear ray to the roof can hide an
// obstruction in front of the lower bumper, especially in fenced yards.
public static class ChaseTest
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

    public static object Run()
    {
        var j=Game();
        j.VisitMap("drive");
        var drive=j.Drive;
        var actor=j.Player;
        var fleet=Get(drive,"fleet");
        var cars=((IList)Get(fleet,"stalls")).Cast<object>().ToArray();
        Check(cars.Length==500,"Unexpected parked fleet");
        float fov=j.fieldOfView,worst=0;
        int views=0,points=0;
        var map=Get(drive,"map");
        var clear=(Func<Vector3,bool>)Delegate.CreateDelegate(typeof(Func<Vector3,bool>),map,"CameraClear");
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
                try
                {
                    float reach=(float)Get(Get(car,"spec"),"halfLength")*((Vector3)Get(car,"scale")).x;
                    var axis=Survey.Direction((float)Get(car,"yaw"))*reach;
                    Vector3 Bumper(Vector2 at)=>Survey.World(at,j.district.Terrain.Feet(at)+.4f);
                    var rear=Bumper(p-axis);
                    var front=Bumper(p+axis);
                    foreach(float angle in new[]{50f,66f,88f})
                    {
                        j.fieldOfView=angle;
                        drive.Camera(1f/60,true);
                        var cam=drive.CameraPoint;
                        Check((Survey.Plan(cam)-p).magnitude>reach+.35f,"Camera too close to "+name);
                        float Screen(Vector3 target)
                        {
                            var aim=Quaternion.Inverse(drive.CameraAim)*(target-cam);
                            return Atan2(Abs(aim.y),aim.z)*Rad2Deg;
                        }
                        float fraction=Max(Screen(rear),Screen(front))/drive.Fov;
                        worst=Max(worst,fraction);
                        Check(fraction<.45f,"Bumper cut off on "+name+" at "+angle+" deg");
                        for(int k=0;k<=96;k++)
                        {
                            var pt=Vector3.Lerp(rear,cam,k/96f);
                            if(!clear(pt))throw new InvalidOperationException("Obstructed rear view of "+name+" at "+pt.ToString("F2"));
                            points++;
                        }
                        views++;
                    }
                }
                finally
                {
                    Check(drive.Interact() && !actor.InVehicle && !drive.Active,"Exit failed "+name);
                }
            }
        }
        finally
        {
            j.fieldOfView=fov;
            j.street.people=people;
            j.street.traffic=traffic;
            j.sound=sound;
        }
        return new{total=cars.Length,views,points,worst};
    }
}
