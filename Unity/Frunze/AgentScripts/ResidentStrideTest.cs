using System;
using System.Reflection;
using Frunze;
using UnityEngine;
using static UnityEngine.Mathf;

// Play Mode only. Measure the actual skinned shoe against the sloped avenue,
// not just the target ankle trajectory. Temporary mesh and rig stay out of builds.
public static class ResidentStrideTest
{
    public static object Run()
    {
        if(!Application.isPlaying)throw new InvalidOperationException("Enter Play Mode first");
        var district=UnityEngine.Object.FindAnyObjectByType<District>();
        var assembly=typeof(District).Assembly;
        var builder=assembly.GetType("Frunze.ResidentMesh",true);
        var rigType=assembly.GetType("Frunze.ResidentRig",true);
        var skin=Activator.CreateInstance(builder,new object[]{0,true});
        var mesh=(Mesh)builder.GetMethod("Create").Invoke(skin,null);
        var rig=Activator.CreateInstance(rigType,new object[]{district.Terrain,district.surfaces});
        var sample=new Mesh();
        try
        {
            var field=rigType.GetField("body",BindingFlags.NonPublic|BindingFlags.Instance);
            var renderer=(SkinnedMeshRenderer)field.GetValue(rig);
            var show=rigType.GetMethod("Show");
            var walkerType=assembly.GetType("Frunze.Residents+Walker",true);
            var actor=Activator.CreateInstance(walkerType);
            walkerType.GetField("scale").SetValue(actor,1f);
            walkerType.GetField("yaw").SetValue(actor,56.65f);
            walkerType.GetField("motion").SetValue(actor,1f);
            var bind=mesh.vertices;
            float lowest=10,highestStance=-10,slip=0,clearance=0;
            Vector3 planted=Vector3.zero;
            for(int i=0;i<=100;i++)
            {
                float t=i/100f;
                var p=new Vector2(161.2f,-17)+Survey.Direction(56.65f)*(1.30f*t);
                var pos=Survey.World(p,district.Terrain.Feet(p)+.002f);
                walkerType.GetField("clock").SetValue(actor,t);
                walkerType.GetField("cycle").SetValue(actor,Repeat(t,1));
                show.Invoke(rig,new object[]{mesh,actor,pos,0f,0f});
                renderer.BakeMesh(sample);
                var vertices=sample.vertices;
                float height=100;
                Vector3 center=Vector3.zero;
                int n=0;
                for(int j=0;j<bind.Length;j++)
                {
                    if(bind[j].z>0||bind[j].y>.115f)continue;
                    var q=renderer.transform.TransformPoint(vertices[j]);
                    height=Min(height,q.y-district.Terrain.Feet(Survey.Plan(q)));
                    center+=q;
                    n++;
                }
                center/=n;
                if(i==12)planted=center;
                if(i>=12&&i<=38)slip=Max(slip,Vector3.Distance(center,planted));
                lowest=Min(lowest,height);
                if(i<=60)highestStance=Max(highestStance,height);
                else clearance=Max(clearance,height);
            }
            if(slip>.01f||highestStance>.015f||lowest<-.01f||clearance<.03f)
                throw new InvalidOperationException($"Sole clearance {lowest} to {highestStance}, swing {clearance}, slide {slip}");
            return new {lowest,highestStance,clearance,slip};
        }
        finally
        {
            rigType.GetMethod("Dispose").Invoke(rig,null);
            UnityEngine.Object.Destroy(mesh);
            UnityEngine.Object.Destroy(sample);
        }
    }
}
