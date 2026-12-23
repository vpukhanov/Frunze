// Optional Play mode visual and movement check for an isolated project.
// Run after the scene installer and ArchitectureTest.Run. Uses the live
// materials, real player movement and the game camera. Restores the camera,
// every renderer and both lighting controls even if an assertion fails.
using System;
using System.IO;
using System.Linq;
using System.Threading.Tasks;
using System.Collections.Generic;
using UnityEngine;
using Frunze;
using Frunze.Architecture;

public static class ShopProof
{
    static void Require(bool ok,string label)
    {
        if(!ok)throw new InvalidOperationException("Commercial building check failed for "+label);
    }

    public static async Task<object> Run()
    {
        Require(Application.isPlaying,"Play mode");
        var district=UnityEngine.Object.FindAnyObjectByType<District>();
        var player=new Explorer(district);
        var map=player.Obstacles;
        int sun=district.afternoon;
        bool fine=district.surfaces.GetFloat("_Detail")>1.5f;
        var camera=Camera.main;
        var old=camera.targetTexture;
        var position=camera.transform.position;
        var rotation=camera.transform.rotation;
        var angle=camera.fieldOfView;
        var active=RenderTexture.active;
        const int w=1152,h=720;
        var target=new RenderTexture(w,h,24);
        var read=new Texture2D(w,h,TextureFormat.RGB24,false);
        const string folder="ShopProof";
        Directory.CreateDirectory(folder);
        var ways=district.GetComponentsInChildren<Address>(true).ToDictionary(a=>a.wayId);
        var checks=new List<object>();
        int modes=0;
        try{
            void Advance(float seconds,float forward=0)
            {
                for(int i=0;i<Mathf.RoundToInt(seconds*60);i++)
                    player.Advance(1f/60,new Vector2(0,forward),false,0);
            }

            void Flight(int way,Vector2 start,Vector2 roof)
            {
                var dir=roof-start;
                Require(player.Travel(start,Mathf.Atan2(dir.x,dir.y)*Mathf.Rad2Deg,0,27),way+" flight");
                Require((player.Point-start).magnitude<.03f && player.Altitude>26.8f,way+" launch");
                Advance(dir.magnitude/9.5f,1);
                Advance(1);
                Require((player.Point-roof).magnitude<.175f,way+" arrival");
                player.TogglePack();
                Advance(5);
                var top=map.RoofTop(way,player.Point);
                Require(player.OnGround && Mathf.Abs(player.Feet-top)<.01f,way+" landing");
                checks.Add(new{way,landing=top});
            }

            void View(int way,string name,float east,float north,float heading,float pitch)
            {
                var start=new Vector2(east,north);
                Require(player.Travel(start,heading,pitch) && player.OnGround,way+" street");
                Require((player.Point-start).magnitude<.03f,way+" clear view");
                var address=ways[way];
                var glass=address.transform.Find("Exterior glazing").GetComponent<MeshRenderer>();
                var fabric=address.GetComponent<MeshRenderer>().sharedMaterial;
                var pane=glass.sharedMaterial;
                foreach(var mat in new[]{fabric,pane}){
                    Require(mat.GetVector("_Solar")==district.surfaces.GetVector("_Solar"),way+" sun");
                    foreach(var property in new[]{"_Detail","_Haze","_Warmth"})
                        Require(Mathf.Abs(mat.GetFloat(property)-district.surfaces.GetFloat(property))<.0001f,
                            way+" "+property);
                }
                bool visible=glass.enabled;
                var p=camera.transform.position;
                var r=camera.transform.rotation;
                try{
                    camera.targetTexture=target;
                    camera.fieldOfView=62;
                    camera.transform.SetPositionAndRotation(player.Eye,player.Aim);
                    Color32[] Frame(bool show)
                    {
                        glass.enabled=show;
                        camera.Render();
                        RenderTexture.active=target;
                        read.ReadPixels(new Rect(0,0,w,h),0,0,false);
                        RenderTexture.active=active;
                        return read.GetPixels32();
                    }
                    var normal=Frame(visible);
                    if(district.afternoon==1 && pane.GetFloat("_Detail")>1.5f)
                        File.WriteAllBytes(Path.Combine(folder,name+"-after.jpg"),read.EncodeToJPG(94));
                    var hidden=Frame(false);
                    int pixels=0;
                    for(int i=0;i<normal.Length;i++){
                        int diff=Math.Abs(normal[i].r-hidden[i].r)+Math.Abs(normal[i].g-hidden[i].g)+
                            Math.Abs(normal[i].b-hidden[i].b);
                        if(diff>12)pixels++;
                    }
                    Require(pixels>250,name+" visible glass");
                    checks.Add(new{way,name,pixels});
                }finally{
                    glass.enabled=visible;
                    camera.fieldOfView=angle;
                    camera.targetTexture=old;
                    camera.transform.SetPositionAndRotation(p,r);
                }
            }
            Flight(118481774,new Vector2(60,-10),new Vector2(47.2f,-6.3f));
            Flight(364446968,new Vector2(-22,-18),new Vector2(-31.77f,-5.58f));
            Flight(481261831,new Vector2(45,-244),new Vector2(0,-277));
            Flight(894952980,new Vector2(111,-63),new Vector2(86,-57));
            Flight(1495438872,new Vector2(149,-116),new Vector2(127,-109.7f));
            for(int i=0;i<3;i++)foreach(bool detail in new[]{false,true}){
                district.SetSun(i);
                district.Detail(detail);
                await Task.Yield();
                await Task.Yield();
                View(481261831,"doors",45,-244,237,7);
                if(detail && i==1){
                    View(118481774,"axle",55,-2,248,2);
                    View(364446968,"rollup",-29,-16,339,2);
                    View(894952980,"seating",104,-57,266,0);
                    View(1495438872,"petals",133.592f,-98.007f,224,2);
                }
                modes++;
            }
        }finally{
            district.SetSun(sun);
            district.Detail(fine);
            camera.targetTexture=old;
            camera.fieldOfView=angle;
            camera.transform.SetPositionAndRotation(position,rotation);
            RenderTexture.active=active;
            target.Release();
            UnityEngine.Object.Destroy(read);
            UnityEngine.Object.Destroy(target);
        }
        return new {modes,w,h,folder,checks};
    }
}
