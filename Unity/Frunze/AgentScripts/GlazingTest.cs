// Run GlazingTest.Run from the saved Frunze scene in Edit mode.
// Exercises both meanings of finish bytes 96–100 on the GPU.
using System;
using System.Linq;
using UnityEngine;
using UnityEditor;
using UnityEngine.SceneManagement;
using Frunze;
using Object=UnityEngine.Object;

public static class GlazingTest
{
    const int Width=1574, Height=1080;
    static void Require(bool value,string why)
    {
        if(!value)throw new InvalidOperationException(why);
    }

    static object Windows(Camera camera,Color32[] pixels,Address building)
    {
        var mesh=building.GetComponent<MeshFilter>().sharedMesh;
        var paint=mesh.colors32;
        var v=mesh.vertices;
        var triangles=mesh.triangles;
        var normal=mesh.normals;
        int samples=0,white=0;
        for(int i=0;i<triangles.Length;i+=3)
        {
            int a=triangles[i],b=triangles[i+1],c=triangles[i+2];
            if(paint[a].a!=98)continue; // opaque residential glass, station 17
            var t=building.transform;
            var center=t.TransformPoint((v[a]+v[b]+v[c])/3);
            if(Vector3.Dot(t.TransformDirection(normal[a]),camera.transform.position-center)<=0)continue;
            var p=camera.WorldToViewportPoint(center);
            if(p.z<0 || p.x<.002f || p.x>.998f || p.y<.002f || p.y>.998f)continue;
            var col=pixels[(int)(p.x*Width)+Width*(int)(p.y*Height)];
            int low=Math.Min(col.r,Math.Min(col.g,col.b)), high=Math.Max(col.r,Math.Max(col.g,col.b));
            if(low>=166 && high-low<12)white++;
            samples++;
        }
        Require(samples>100,building.address+" insufficient coverage "+samples);
        Require(white<samples*.2f,building.address+" flat white window samples "+white+"/"+samples);
        return new{building.address,samples,white};
    }

    // A foreground test card uses the real district material and its _Paint
    // property. Sample each lamp with the phase on and off, including walk.
    static int Signals(Camera camera,District district,Func<Color32[]> capture)
    {
        var card=new GameObject("Signal material check"){hideFlags=HideFlags.HideAndDontSave};
        var mesh=new Mesh{hideFlags=HideFlags.HideAndDontSave};
        try
        {
            camera.transform.SetPositionAndRotation(new Vector3(0,375,0),Quaternion.identity);
            card.transform.position=camera.transform.position+Vector3.forward*6;
            var v=new Vector3[20];
            var c=new Color32[20];
            var indices=new int[30];
            for(int i=0;i<5;i++)
            {
                var middle=Vector3.right*(i-2)*1.5f;
                int n=i*4;
                v[n]=middle+new Vector3(-.5f,-.5f,0);
                v[n+1]=middle+new Vector3(-.5f,.5f,0);
                v[n+2]=middle+new Vector3(.5f,.5f,0);
                v[n+3]=middle+new Vector3(.5f,-.5f,0);
                for(int j=0;j<4;j++)c[n+j]=new Color32((byte)(i==2||i==4?5:255),
                    (byte)(i==0||i==3?5:210),5,(byte)(96+i));
                Array.Copy(new[]{n,n+1,n+2,n,n+2,n+3},0,indices,6*i,6);
            }
            mesh.vertices=v;mesh.colors32=c;mesh.triangles=indices;mesh.RecalculateNormals();
            card.AddComponent<MeshFilter>().sharedMesh=mesh;
            var renderer=card.AddComponent<MeshRenderer>();
            renderer.sharedMaterial=district.surfaces;
            var props=new MaterialPropertyBlock();
            int[] Frame(Vector4 phase)
            {
                props.SetVector("_Paint",phase);
                renderer.SetPropertyBlock(props);
                var pixels=capture();
                return Enumerable.Range(0,5).Select(i=>{
                    var p=camera.WorldToViewportPoint(card.transform.position+Vector3.right*(i-2)*1.5f);
                    var lamp=pixels[(int)(p.x*Width)+Width*(int)(p.y*Height)];
                    return Math.Max((int)lamp.r,lamp.g);
                }).ToArray();
            }
            var red=Frame(new Vector4(1,0,0,1));
            var amber=Frame(new Vector4(0,1,0,0));
            var green=Frame(new Vector4(0,0,1,0));
            var contrasts=new[]{red[0]-green[0],amber[1]-red[1],green[2]-red[2],green[3]-red[3],red[4]-green[4]};
            Require(contrasts.Min()>60,"Signal phase contrast "+string.Join(",",contrasts));
            return contrasts.Min();
        }
        finally { Object.DestroyImmediate(card);Object.DestroyImmediate(mesh); }
    }

    public static object Run()
    {
        var scene=SceneManager.GetActiveScene();
        Require(!EditorApplication.isPlaying && !scene.isDirty && scene.name=="Frunze","Save Frunze in Edit mode first");
        var district=Object.FindAnyObjectByType<District>();
        var camera=Camera.main;
        var old=camera.targetTexture;
        var prev=RenderTexture.active;
        var pos=camera.transform.position;
        var rot=camera.transform.rotation;
        var fov=camera.fieldOfView;
        var target=new RenderTexture(Width,Height,24);
        var screen=new Texture2D(Width,Height,TextureFormat.RGB24,false);
        Color32[] Capture()
        {
            camera.Render();
            RenderTexture.active=target;
            screen.ReadPixels(new Rect(0,0,Width,Height),0,0,false);
            RenderTexture.active=prev;
            return screen.GetPixels32();
        }
        try
        {
            camera.targetTexture=target;
            camera.fieldOfView=66;
            camera.aspect=(float)Width/Height;
            camera.transform.SetPositionAndRotation(new Vector3(365.059f,43.594f,-142.193f),Quaternion.Euler(28.077f,321.227f,0));
            var image=Capture();
            var buildings=district.GetComponentsInChildren<Address>(true).ToDictionary(a=>a.wayId);
            return new{ilyinskaya=Windows(camera,image,buildings[94511642]),
                frunze=Windows(camera,image,buildings[95867660]),signalContrast=Signals(camera,district,Capture)};
        }
        finally
        {
            camera.targetTexture=old;
            camera.fieldOfView=fov;
            camera.transform.SetPositionAndRotation(pos,rot);
            camera.ResetAspect();
            RenderTexture.active=prev;
            target.Release();
            Object.DestroyImmediate(target);
            Object.DestroyImmediate(screen);
        }
    }
}
