using System;
using System.Linq;
using UnityEngine;
using UnityEditor;
using UnityEditor.Rendering;
using Frunze;

public static class DaylightTest
{
    static void Check(bool ok,string why)
    {
        if(!ok)throw new InvalidOperationException("District light check failed at "+why);
    }

    public static object Shaders()
    {
        int engine=0,web=0,textures=0,bytes=0;
        foreach(string file in new[]{"District","YaroslavlSky","Resources/Frunze/LampGlass",
                                      "Resources/Frunze/Bodywork","Resources/Frunze/Cabin"})
        {
            var shader=AssetDatabase.LoadAssetAtPath<Shader>("Assets/Frunze/Rendering/"+file+".shader");
            Check(shader && !ShaderUtil.ShaderHasError(shader),file+" import");
            var pass=ShaderUtil.GetShaderData(shader).GetSubshader(0).GetPass(0);
            void Compile(ShaderCompilerPlatform compiler,BuildTarget target,ShaderType stage,string[] keys)
            {
                var result=pass.CompileVariant(stage,keys,compiler,target);
                Check(result.Success && result.ShaderData.Length>0,file+" "+compiler+" "+stage+" "+string.Join(" ",keys)
                        +" "+string.Join(" ",result.Messages.Select(m=>m.message)));
                if(target==BuildTarget.WebGL)web++;else engine++;
                textures=Math.Max(textures,result.TextureBindings.Length);
                bytes=Math.Max(bytes,result.ShaderData.Length);
            }
            foreach(var keys in new[]{Array.Empty<string>(),new[]{"_MAIN_LIGHT_SHADOWS","INSTANCING_ON"},
                new[]{"_MAIN_LIGHT_SHADOWS_CASCADE","_SHADOWS_SOFT_HIGH","INSTANCING_ON"}})
            {
                Compile(ShaderCompilerPlatform.GLES3x,BuildTarget.WebGL,ShaderType.Vertex,keys);
                Compile(ShaderCompilerPlatform.Metal,BuildTarget.StandaloneOSX,ShaderType.Vertex,keys);
                Compile(ShaderCompilerPlatform.Metal,BuildTarget.StandaloneOSX,ShaderType.Fragment,keys);
                if(file=="YaroslavlSky" || file.EndsWith("LampGlass"))break;
            }
        }
        Check(textures<=16,"WebGL texture unit budget");
        return new{web,engine,textures,bytes};
    }

    // Sample the same linear light fields that the street and mirror cameras use.
    // An empty, parked car must not project the player's beams.
    public static async System.Threading.Tasks.Task<object> Motors()
    {
        Check(Application.isPlaying,"Play mode");
        var g=UnityEngine.Object.FindAnyObjectByType<Journey>();
        var d=g.district;
        async System.Threading.Tasks.Task Frames(int count=4)
        {
            int start=Time.frameCount;
            while(Time.frameCount-start<count)await System.Threading.Tasks.Task.Yield();
        }
        g.VisitMap("night-lot");
        await Frames();
        g.Drive.Search();
        g.Interact();
        await Frames();
        Check(g.Driving && d.Night>.99f,"night drive");
        var field=Shader.GetGlobalTexture("_FrunzeBeams") as Texture2D;
        Check(field && field.isReadable && g.street.NightVehicles>0,"headlight field");
        var p=g.Drive.Position;
        float heading=g.Drive.Heading*Mathf.Deg2Rad;
        Vector2 f=new(Mathf.Sin(heading),Mathf.Cos(heading)),r=new(f.y,-f.x);
        Color Probe(float forward,float right=0)
        {
            var a=Shader.GetGlobalVector("_FrunzeBeamWindow");
            Vector2 point=p+f*forward+r*right;
            return field.GetPixelBilinear((point.x-a.x)*a.z,(point.y-a.y)*a.z);
        }
        float near=Probe(6,.7f).r,far=Probe(20,.7f).r,outside=Probe(6,5).r,tail=Probe(-3,.7f).g;
        Check(near>.35f && near>far && near>outside+.23f && tail>.045f,
            $"beam distance and tails {near} {far} {outside} {tail}");
        for(int i=0;i<3;i++)
        {
            g.Drive.ToggleCamera();
            await Frames();
            Check(Mathf.Abs(Probe(6,.7f).r-near)<.05f,"lamp tied to camera");
        }
        d.SetSun(1);
        await Frames();
        Check(!d.LampsOn && g.street.NightVehicles==0,"headlamps out");
        g.VisitMap("night-shelter");
        await Frames(10);
        Check(!g.Driving && g.street.NightVehicles>0 && field==Shader.GetGlobalTexture("_FrunzeBeams"),"traffic reuse");
        int vehicles=g.street.NightVehicles;
        // The bus moves through this stop. Give the service time to arrive.
        float start=Time.realtimeSinceStartup;
        byte saloon=0;
        while(Time.realtimeSinceStartup-start<14f && saloon<120)
        {
            await Frames(6);
            var px=field.GetRawTextureData<Color32>();
            for(int i=0;i<px.Length;i++)
                if(px[i].b>saloon)saloon=px[i].b;
        }
        Check(saloon>120,"saloon light");
        g.VisitMap("day-playground");
        await Frames();
        Check(!d.LampsOn && g.street.NightVehicles==0,"daylight on foot");
        return new{near,far,outside,tail,saloon,vehicles};
    }

    public static object Run()
    {
        Check(Application.isPlaying,"Play mode");
        var ui=UnityEngine.Object.FindAnyObjectByType<FrunzeHud>();
        var g=ui.game;
        var district=g.district;
        g.VisitMap("night-windows");
        Check(district.LocalMinutes==1380 && district.Night>.99f,"23:00");
        Check(Mathf.Abs(g.Player.Altitude-49.4f)<1f,"reproduction position");
        int expected=district.Data.groups.Sum(s=>(s.key=="Lamp"?1:s.key=="Twin light"||s.key=="Lot light"?2:0)*s.items.Length);
        Check(expected>200 && district.LampCount==expected,"street lamps");
        var field=Shader.GetGlobalTexture("_FrunzePools");
        Check(field && field.width>1024,"pools");
        int samples=0;
        float maxDelta=0,prev=district.Night,stepColor=0,stepAngle=0,stepPower=0;
        var key=district.sunlight;
        var color=key.color;
        var axis=key.transform.forward;
        float power=key.intensity;
        district.Cycle=true;
        for(int t=0;t<1440;t++)
        {
            district.AdvanceClock(1);
            Check(district.LocalMinutes==(1381+t)%1440,"clock roll over "+t);
            Check(Mathf.Approximately(Shader.GetGlobalFloat("_FrunzeNight"),district.Night),"shader phase");
            Check(district.Night>=0 && district.Night<=1,"brightness");
            var d=district.surfaces.GetVector("_Solar");
            Check(float.IsFinite(d.x) && d.y>.02f && Mathf.Abs(d.magnitude-1)<.002f,"direction");
            Check((d-district.sky.GetVector("_Solar")).magnitude<1e-5f,"reflection direction");
            maxDelta=Mathf.Max(maxDelta,Mathf.Abs(prev-district.Night));
            prev=district.Night;
            stepColor=Mathf.Max(stepColor,((Vector4)key.color-(Vector4)color).magnitude);
            stepAngle=Mathf.Max(stepAngle,Vector3.Angle(axis,key.transform.forward));
            stepPower=Mathf.Max(stepPower,Mathf.Abs(key.intensity-power));
            axis=key.transform.forward;color=key.color;power=key.intensity;
            samples++;
        }
        Check(maxDelta<.011f && stepColor<.01f && stepPower<.011f && stepAngle<3.8f,
            $"transition {maxDelta} · colour {stepColor} · power {stepPower} · degrees {stepAngle}");
        Check(field==Shader.GetGlobalTexture("_FrunzePools"),"reuse");
        g.Show(Page.Settings);
        ui.Dispatch(Command.Cycle);
        district.AdvanceClock(135);
        Check(!district.Cycle && district.LocalMinutes==1380,"fixed time");
        foreach(int slot in new[]{0,1,2,3})
        {
            ui.Dispatch(Command.Light,slot);
            int min=new[]{8,14,19,23}[slot]*60;
            Check(district.LocalMinutes==min && (int)ui.timeSlider.value==min/5,"preset "+slot);
            Check(ui.clock.text==(min/60).ToString("00")+":00","HUD time");
        }
        ui.timeSlider.value=249;
        Check(district.LocalMinutes==1245 && ui.localTime.text=="20:45","slider");
        ui.Dispatch(Command.Light,1);
        Check(district.Night==0 && Shader.GetGlobalVector("_FrunzeClock").x==0,"daylight reset");
        g.VisitMap("night-windows");
        return new {samples, maxDelta, stepColor,stepAngle,stepPower, expected, lamps=district.LampCount, time=district.LocalHour,
                    illumination=district.Night,area=field.width+"x"+field.height};
    }
}
