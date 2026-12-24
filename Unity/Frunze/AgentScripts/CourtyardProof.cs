// Play-mode comparisons. Run from the Unity project's root with script run.
// Camera, observer, lighting and quality are restored even if a capture fails.
using System;
using System.IO;
using System.Collections.Generic;
using System.Threading.Tasks;
using UnityEngine;
using Frunze;

public static class CourtyardProof
{
    public static async Task<object> Run(string label="review")
    {
        if(!Application.isPlaying)throw new InvalidOperationException("Enter Play mode first.");
        if(label.Length==0 || System.Array.Exists(label.ToCharArray(),c=>!char.IsLetterOrDigit(c)&&c!='-'))
            throw new ArgumentException("Expected a simple folder name.");
        var district=UnityEngine.Object.FindAnyObjectByType<District>();
        var walker=new Explorer(district);
        var cam=Camera.main;
        var street=district.GetComponent<StreetLife>();
        var observer=street.observer;
        var probe=new GameObject("Temporary courtyard observer").AddComponent<Camera>();
        probe.enabled=false;
        probe.CopyFrom(cam);
        var active=RenderTexture.active;
        bool oldFine=street.fine, high=district.surfaces.GetFloat("_Detail")>1.5f;
        var dir=Path.Combine("CourtyardProof",label);
        Directory.CreateDirectory(dir);
        const int w=1344,h=840;
        var target=new RenderTexture(w,h,24);
        var read=new Texture2D(w,h,TextureFormat.RGB24,false);
        var checks=new List<object>();
        try
        {
            street.observer=probe;
            probe.targetTexture=target;
            probe.fieldOfView=61;
            probe.enabled=true;
            street.fine=true;
            district.Detail(true);
            async Task View(string name,float x,float y,float yaw,float pitch,float rise=0)
            {
                var start=new Vector2(x,y);
                if(!walker.Travel(start,yaw,pitch,rise))throw new InvalidOperationException(name+" is inaccessible.");
                probe.transform.SetPositionAndRotation(walker.Eye,walker.Aim);
                int frame=Time.frameCount;
                while(Time.frameCount-frame<3) await Task.Yield();
                RenderTexture.active=target;
                read.ReadPixels(new Rect(0,0,w,h),0,0,false);
                RenderTexture.active=active;
                File.WriteAllBytes(Path.Combine(dir,name+".png"),read.EncodeToPNG());
                checks.Add(new{name,offset=(start-walker.Point).magnitude,active=street.PropsVisible});
            }
            await View("ilyinskaya",331,-120,32,-2);
            await View("tower",327.5f,-112.3f,81,-2);
            await View("swings",343,-111,24,-3);
            await View("bench",345,-101.6f,311,-11);
            await View("footpath",327.2f,-124.5f,20,-3);
            await View("aerial",342,-137,346,-33,19);
            await View("frunze53",298,-117,158,-6);
            await View("canopy",314.7f,-67.9f,132,-1);
            await View("frunze51",233,61,303,-4);
            await View("east",313,24,38,0);
            await View("north",177,185,0,-1);
            await View("doors",220,154,120,-2);
            await View("green",220,79,151,-3);
            await View("entry51",215,30,234,-2);
            await View("path",247.3f,47,31,-7);
            await View("lawn",294.3f,29.8f,72,-4);
            await View("lane",280,-93,233,-8);
            await View("verge",268.22f,-124.66f,57,-3);
            await View("garden",222.25f,143.63f,111,-7);
            await View("steps",333.6f,-55.7f,153,-5);
            await View("stairs51",228.02f,12.16f,249,-6);
            await View("greenhouse",340,-98.4f,236,-4);
            await View("south-edge",345.0f,-119.2f,340,-1);
            await View("seat-end",341.7f,-101.64f,8,-14);
            await View("slide",328.8f,-115.32f,49,-1);
            await View("container",281.7f,-74.6f,321,-15);
            await View("pole",309.04f,-116.13f,69,-15);
            await View("seat53",301.34f,-122.03f,327,-18);
            await View("tree",353.59f,-105.74f,80,-13);
            await View("meadow",245.1f,45.49f,326,-8);
            street.fine=false;
            district.Detail(false);
            await View("mobile",330,-119,35,-2);
        } finally {
            street.fine=oldFine;
            district.Detail(high);
            street.observer=observer;
            probe.enabled=false;
            probe.targetTexture=null;
            RenderTexture.active=active;
            UnityEngine.Object.Destroy(probe.gameObject);
            target.Release();
            UnityEngine.Object.Destroy(target);
            UnityEngine.Object.Destroy(read);
        }
        return new{dir,w,h,checks};
    }
}
