using System;
using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using Frunze;
using UnityEngine;
using static UnityEngine.Mathf;

// Exercise the same feet during encounters, kerb steps and turns. The rigid
// shoe vertices are transformed by the actual animated foot joints. The
// separate straight-line test also verifies the skin via a baked mesh.
public static class ResidentFootworkTest
{
    static object Read(object item,string key)=>item.GetType().GetField(key,
        BindingFlags.Instance|BindingFlags.Public|BindingFlags.NonPublic).GetValue(item);

    public static object Run()=>Check(60);
    public static object Rates()=>new[]{Check(24),Check(30),Check(45),Check(60),Check(90),Check(120)};

    static object Check(int hz)
    {
        if(!Application.isPlaying)throw new InvalidOperationException("Enter Play Mode first");
        var district=UnityEngine.Object.FindAnyObjectByType<District>();
        var terrain=district.Terrain;
        bool expanded=Array.Exists(district.Data.landmarks,s=>s.name=="Dunayka bridge");
        var assembly=typeof(District).Assembly;
        var type=assembly.GetType("Frunze.Residents",true);
        var rigType=assembly.GetType("Frunze.ResidentRig",true);
        var rig=Activator.CreateInstance(rigType,new object[]{terrain,district.surfaces});
        var show=rigType.GetMethod("Show");
        var bones=(Transform[])Read(rig,"bones");
        var joints=assembly.GetType("Frunze.Joint",true);
        int foot=Convert.ToInt32(Enum.Parse(joints,"Foot"));
        int pelvis=Convert.ToInt32(Enum.Parse(joints,"Hips"));
        var builder=assembly.GetType("Frunze.ResidentMesh",true);
        var drift=new List<float>();
        float min=10,max=-10,maxRise=0;
        int frames=0;
        try
        {
            // Timesteps also exercise the changing support point during
            // lateral avoidance, where both feet used to slide over a kerb.
            // The first two people are in conversation, followed by the two
            // through walkers and, in the expansion, the bridge and drive.
            for(int index=2;index<(expanded?6:4);index++)
            {
                using var population=(IDisposable)Activator.CreateInstance(type,new object[]{district});
                var paths=(IList)Read(population,"paths");
                var mover=Read(population,"movement");
                var tick=mover.GetType().GetMethod("Advance");
                var w=paths[index];
                var start=(Vector2)Read(w,"position");
                var forward=Survey.Direction((float)Read(w,"yaw"));
                var skin=Activator.CreateInstance(builder,new object[]{(int)Read(w,"model"),true});
                var mesh=(Mesh)builder.GetMethod("Create").Invoke(skin,null);
                try
                {
                    var sole=new[]{new List<Vector3>(),new List<Vector3>()};
                    foreach(var v in mesh.vertices)if(v.y<.007f)sole[v.z<0?0:1].Add(v);
                    var planted=new Vector2[2];
                    var onGround=new bool[2];
                    float last=0;
                    for(int i=0;i<26*hz;i++)
                    {
                        var eye=expanded?new Vector2(324,-60.1f):new Vector2(311,-58.1f);
                        if(index==4)eye=start+forward*(11.2f-(float)i/hz);
                        if(index==5)eye=new Vector2(297,-65);
                        tick.Invoke(mover,new object[]{paths,eye,0f,1f/hz});
                        var p=(Vector2)Read(w,"position");
                        var pos=Survey.World(p,terrain.Feet(p)+.002f);
                        show.Invoke(rig,new object[]{mesh,w,pos,0f,0f});
                        float height=bones[pelvis].TransformPoint(0,.925f,0).y;
                        if(i!=0)maxRise=Max(maxRise,Abs(height-last));
                        last=height;
                        frames++;
                        for(int j=0;j<2;j++)
                        {
                            float t=Repeat((float)Read(w,"cycle")+j*.5f,1);
                            bool flat=t>.11f && t<.396f;
                            if(flat)
                            {
                                var joint=bones[foot+j];
                                var center=Survey.Plan(joint.TransformPoint(.06f,.001f,(2*j-1)*.089f));
                                if(!onGround[j])planted[j]=center;
                                drift.Add(Vector2.Distance(center,planted[j]));
                                float low=10;
                                foreach(var v in sole[j])
                                {
                                    var vertex=joint.TransformPoint(v);
                                    low=Min(low,vertex.y-terrain.Feet(Survey.Plan(vertex)));
                                }
                                min=Min(min,low);
                                max=Max(max,low);
                            }
                            onGround[j]=flat;
                        }
                    }
                }
                finally{UnityEngine.Object.Destroy(mesh);}
            }
        }
        finally{rigType.GetMethod("Dispose").Invoke(rig,null);}
        drift.Sort();
        float p95=drift[(int)(.95f*drift.Count)],worst=drift[drift.Count-1];
        if(min<-.012f || max>.03f || p95>.035f || (expanded && worst>.025f) || maxRise>1.5f/hz)
            throw new InvalidOperationException($"{hz} Hz support {min} to {max}, slide p95 {p95} max {worst}, vertical step {maxRise}");
        return new{hz,frames,contacts=drift.Count,min,max,p95,worst,maxRise};
    }
}
