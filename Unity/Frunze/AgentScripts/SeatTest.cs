using System;
using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using UnityEngine;
using Frunze;
using static UnityEngine.Mathf;
using Obj=UnityEngine.Object;

// Pipeline test in Play mode. Check the actual skinned vertices on a turn,
// on a grade, in both directions, up to the handoff to an instanced mesh.
public static class SeatTest
{
    const BindingFlags I=BindingFlags.Instance|BindingFlags.Public|BindingFlags.NonPublic;
    const BindingFlags S=BindingFlags.Static|BindingFlags.Public|BindingFlags.NonPublic;
    static Type GameType(string name)=>typeof(District).Assembly.GetType("Frunze."+name,true);
    static object Get(object o,string name)=>o.GetType().GetField(name,I)?.GetValue(o)
        ??o.GetType().GetProperty(name,I)?.GetValue(o);
    static void Check(bool ok,string why)
    {
        if(!ok)throw new InvalidOperationException(why);
    }
    public static object Rig()
    {
        var district=Obj.FindAnyObjectByType<District>();
        district.ReadSurvey();
        var builder=GameType("ResidentMesh");
        var rigType=GameType("ResidentRig");
        var rider=GameType("Residents+Walker");
        var coach=GameType("BusBody");
        var patch=GameType("TransitRiders");
        using var supportingPlane=(IDisposable)Activator.CreateInstance(patch,new object[]{district});
        const float yaw=56.65f;
        var floor=new Vector3(4,3.2f,-2);
        var grade=Quaternion.Euler(0,yaw,0)*Quaternion.Euler(.7f,0,-1.1f);
        var normal=grade*Vector3.up;
        var slope=new Vector2(-normal.x,-normal.z)/normal.y;
        var surface=patch.GetMethod("StepPlane",I).Invoke(supportingPlane,new object[]{Survey.Plan(floor),floor.y,slope});
        var rig=Activator.CreateInstance(rigType,new object[]{surface,district.surfaces});
        var show=rigType.GetMethod("Show");
        var sit=rigType.GetMethod("Settle");
        var actorBody=(SkinnedMeshRenderer)Get(rig,"body");
        // BakeMesh includes the resident scale. Restore just the pose.
        var root=actorBody.transform;
        Vector3 World(Vector3 p)=>root.position+root.rotation*p;
        var sample=new Mesh();
        var points=new List<Vector3>();
        int frames=0;
        float low=100,high=-100,headStep=0,seam=0,step=0;
        var byStyle=new List<string>();
        try
        {
            for(int style=0;style<6;style++)
            {
                var skin=Activator.CreateInstance(builder,new object[]{style,true});
                var mesh=(Mesh)builder.GetMethod("Create").Invoke(skin,null);
                try
                {
                    var bind=mesh.vertices;
                    var weights=mesh.boneWeights;
                    var pose=(Matrix4x4[])builder.GetMethod("SeatPose",S).Invoke(null,new object[]{style,false});
                    var inputs=new List<int>();
                    for(int i=0;i<bind.Length;i++)if(bind[i].y<.032f)inputs.Add(i);
                    Check(inputs.Count>12,"No shoe vertices");
                    float size=(float)builder.GetMethod("Size",S).Invoke(null,new object[]{style});
                    int slot=style&1;
                    Vector3 Mark(string name)=>(Vector3)coach.GetMethod(name,S).Invoke(null,new object[]{slot});
                    var aisle=Mark("Aisle");
                    var hip=floor+grade*(Mark("Seat")-aisle);
                    var actor=Activator.CreateInstance(rider);
                    void Set(string key,object value)=>rider.GetField(key).SetValue(actor,value);
                    Set("scale",size);Set("yaw",yaw);Set("facing",yaw);Set("model",style);
                    var head=actorBody.bones[2];
                    Vector3 prev=default;
                    float top=-100,bottom=100;
                    for(int frame=0;frame<=168;frame++)
                    {
                        float t=1-Abs(frame-84)/84f;
                        Set("clock",1+frame/60f);
                        show.Invoke(rig,new object[]{mesh,actor,floor,0f,0f});
                        sit.Invoke(rig,new object[]{actor,t,hip,grade});
                        actorBody.BakeMesh(sample);
                        sample.GetVertices(points);
                        float sole=100,other=100;
                        foreach(int i in inputs)
                        {
                            var p=World(points[i]);
                            var gap=Vector3.Dot(p-floor,normal);
                            if(bind[i].z<0)sole=Min(sole,gap);
                            else other=Min(other,gap);
                        }
                        float contact=Min(sole,other);
                        top=Max(top,contact);bottom=Min(bottom,contact);
                        step=Max(step,Max(sole,other));
                        var point=head.TransformPoint(new Vector3(.02f,1.642f,0));
                        if(frame>0)headStep=Max(headStep,Vector3.Distance(prev,point));
                        prev=point;
                        if(t==1)for(int k=0;k<bind.Length;k++)
                        {
                            var w=weights[k];
                            var a=pose[w.boneIndex0].MultiplyPoint3x4(bind[k])*w.weight0;
                            var b=pose[w.boneIndex1].MultiplyPoint3x4(bind[k])*w.weight1;
                            var goal=hip+grade*((a+b)*size);
                            seam=Max(seam,Vector3.Distance(World(points[k]),goal));
                        }
                        frames++;
                    }
                    high=Max(high,top);low=Min(low,bottom);
                    byStyle.Add($"{style}: {bottom*1000:F2}/{top*1000:F2}");
                }
                finally{Obj.Destroy(mesh);}
            }
            Check(low>-.004f && high<.006f && step>.045f,$"Contact lost {low} to {high}, step {step}");
            Check(headStep<.04f,$"Head moved {headStep} m in one frame");
            Check(seam<.0005f,$"Static and moving passenger mismatch {seam}");
            return new {frames,low,high,step,seam,headStep,byStyle};
        }
        finally{rigType.GetMethod("Dispose").Invoke(rig,null);Obj.Destroy(sample);}
    }

    // Follow a service without changing the player's journey. Slots 0 and 1
    // are the boarding passengers, 2 and 3 their outgoing counterparts.
    public static object Aisle()
    {
        var district=Obj.FindAnyObjectByType<District>();
        district.ReadSurvey();
        var type=GameType("Traffic");
        var model=GameType("BusBody");
        Vector3 Mark(int slot)=>(Vector3)model.GetMethod("Seat",S).Invoke(null,new object[]{slot});
        int boarded=0,alighted=0,legs=0;
        float worst=0,clearance=100,panel=100,seatError=0;
        foreach(int hz in new[]{15,30,60,120})
        {
            using var flow=(IDisposable)Activator.CreateInstance(type,new object[]{district});
            var run=(Action<Vector2,float,float>)type.GetMethod("Advance",I)
                .CreateDelegate(typeof(Action<Vector2,float,float>),flow);
            var stops=(IList)Get(flow,"stops");
            var previous=new Vector2[stops.Count,4];
            var poses=new bool[stops.Count,4];
            var moved=new bool[stops.Count,4];
            var modelIds=new int[stops.Count,4];
            var seat=new int[stops.Count,2];
            for(int n=0;n<76*hz;n++)
            {
                run(district.Data.landmarks[0].Point,10,1f/hz);
                for(int k=0;k<stops.Count;k++)
                {
                    var stop=stops[k];
                    var bus=Get(stop,"vehicle");
                    if(bus==null)continue;
                    var onboard=(int[])Get(bus,"onboard");
                    float offset=(float)Get(stop,"offset");
                    var gate=(bool[])Get(stop,"active");
                    for(int slot=0;slot<2;slot++)
                    {
                        if(!gate[slot])
                        {
                            seat[k,slot]=onboard[slot];
                            poses[k,slot]=poses[k,slot+2]=moved[k,slot]=moved[k,slot+2]=false;
                            continue;
                        }
                        for(int key=slot;key<4;key+=2)
                        {
                            var group=(Array)Get(stop,key>=2?"spare":"passengers");
                            var rider=group.GetValue(slot);
                            var w=Get(rider,"walker");
                            int id=(int)Get(w,"model");
                            var local=(Vector2)Get(rider,"local");
                            var c=new Vector2(local.x+1.9f,offset-local.y);
                            float progress=(float)Get(rider,"seatPhase");
                            bool visible=(bool)Get(rider,"visible");
                            bool away=key>=2;
                            var target=Mark(slot);
                            float err=Vector2.Distance(c,new Vector2(target.x,target.z));
                            if(!poses[k,key])
                            {
                                if(away)
                                {
                                    Check(progress>.91f && id==seat[k,slot],"Incorrect rising passenger");
                                    seatError=Max(err,seatError);
                                    alighted++;
                                }
                                else Check(c.y< -1.55f,"Skipped the platform");
                                modelIds[k,key]=id;
                                poses[k,key]=true;
                                legs++;
                            }
                            else
                            {
                                worst=Max(worst,Vector2.Distance(c,previous[k,key])*hz);
                                Check(modelIds[k,key]==id,"Passenger changed on the way to a seat");
                            }
                            previous[k,key]=c;
                            if(c.y> -1.23f)
                            {
                                var driver=new Vector2(3.584f,Max(c.y,0));
                                panel=Min(panel,Vector2.Distance(driver,c));
                                for(int i=0;i<7;i++)
                                {
                                    float x=-4.124f+1.318f*i;
                                    if(i!=6)clearance=Min(clearance,Vector2.Distance(c,new Vector2(i==5?1.873f:x,.497f)));
                                    if(Abs(x+.35f)>.848f)
                                        clearance=Min(clearance,Vector2.Distance(c,new Vector2(i==5?2.078f:i==6?3.061f:x,-.497f)));
                                }
                            }
                            if(away || visible || moved[k,key])continue;
                            Check(progress==1 && id==onboard[slot],"Lost passenger at seat handoff");
                            seatError=Max(err,seatError);
                            moved[k,key]=true;
                            boarded++;
                        }
                    }
                }
            }
        }
        Check(boarded>=40 && alighted>=40 && legs==2*alighted,"Too few complete exchanges");
        Check(worst<1.82f,$"Passenger position jumped at {worst} m/s");
        Check(panel>.248f && clearance>.273f,$"Cabin path crosses screen or rails {panel}, {clearance}");
        Check(seatError<.012f,$"Unexpected step from a seat {seatError}");
        return new {legs,boarded,alighted,worst,clearance,panel,seatError};
    }
}
