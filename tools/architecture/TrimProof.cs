// Optional Play mode diagnostic for a clean scratch copy. Render the same
// frame three ways. Near the building the normal frame should match forced
// LOD 0. Far away it should match a frame with the fittings hidden.
// Keep the rest of the game and lighting fixed during all three draws.
using System;
using System.Linq;
using UnityEngine;
using Frunze;
public static class TrimProof
{
    public static object Run()
    {
        if(!Application.isPlaying)throw new InvalidOperationException("Play required");
        var d=UnityEngine.Object.FindAnyObjectByType<District>();
        var part=d.GetComponentsInChildren<Address>(true).Single(a=>a.wayId==95867660);
        var lod=part.transform.Find("Joinery and fittings").GetComponent<LODGroup>();
        var camera=Camera.main;
        var renderer=lod.GetComponent<MeshRenderer>();
        var previous=renderer.enabled;
        var old=camera.targetTexture;
        var oldFrame=camera.transform.position;
        var oldRot=camera.transform.rotation;
        var active=RenderTexture.active;
        var target=new RenderTexture(960,600,24);
        var reader=new Texture2D(960,600,TextureFormat.RGB24,false);
        try {
            camera.targetTexture=target;
            const int Auto=-1, On=0, Off=-2;
            Color32[] Frame(int mode)
            {
                lod.ForceLOD(mode==On?On:Auto);
                renderer.enabled=mode!=Off;
                camera.Render();
                RenderTexture.active=target;
                reader.ReadPixels(new Rect(0,0,960,600),0,0,false);
                var data=reader.GetPixels32();
                RenderTexture.active=active;
                return data;
            }
            int Diff(Color32[] a,Color32[] b)
            {
                // Ignore differences of at most two code values per channel on average.
                int n=0;
                for(int i=0;i<a.Length;i++)
                    if(Math.Abs((int)a[i].r-b[i].r)+Math.Abs((int)a[i].g-b[i].g)+Math.Abs((int)a[i].b-b[i].b)>6) n++;
                return n;
            }
            object Sample(float distance)
            {
                var centre=renderer.bounds.center;
                var pos=centre+(new Vector3(-.49f,.58f,-.65f)).normalized*distance;
                camera.transform.SetPositionAndRotation(pos,Quaternion.LookRotation(centre-pos));
                Frame(Auto);
                var normal=Frame(Auto);
                var forced=Frame(On);
                var hidden=Frame(Off);
                return new{distance,normalAndOff=Diff(normal,hidden),normalAndForced=Diff(normal,forced),forcedAndOff=Diff(forced,hidden)};
            }
            return new {playing=Application.isPlaying,lodBias=QualitySettings.lodBias,size=lod.size,near=Sample(37),far=Sample(295)};
        } finally {
            lod.ForceLOD(-1);
            renderer.enabled=previous;
            camera.targetTexture=old;
            camera.transform.SetPositionAndRotation(oldFrame,oldRot);
            RenderTexture.active=active;
            target.Release();
            UnityEngine.Object.Destroy(reader);
            UnityEngine.Object.Destroy(target);
        }
    }
}
