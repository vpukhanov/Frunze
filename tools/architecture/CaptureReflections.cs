// Optional offline regeneration of the reflections. Use an isolated Frunze
// copy with a clean installed scene. The only images are renders of the game.
using System.IO;
using System.Linq;
using System.Threading.Tasks;
using UnityEngine;
using UnityEditor;
using UnityEngine.SceneManagement;
using UnityEngine.Rendering.Universal;
using Frunze;
using Frunze.Architecture;

public static class CaptureReflections
{
    // East / height / north. Keep index order aligned with the glass shader.
    static readonly Vector3[] Stations = {
        new(249,8,-133), new(297,8,-105), new(324,9,-148), new(313,7,-40),
        new(344,9,-92), new(317,9,22), new(357,9,-7), new(220,8,-69),
        new(57,3.1f,-1), new(-22,3.3f,-13), new(110,3.4f,-61), new(91,3.3f,-46),
        new(90,3.4f,-76), new(146,3.4f,-115), new(140,4,-94), new(47,3.3f,-242)
    };

    // Forward directions of the eight main shop elevations. The panorama
    // devotes more pixels to the facing street and the horizon, while still
    // wrapping through 360 degrees. See Glazing.hlsl for the inverse.
    static readonly float[] Bearing = {60,143.4f,90,0,180,90,54.9f,57.5f};
    // The first eight positions sample the avenue every 80 m of northing.
    // The last four are local views from service yards and courtyards.
    static Vector3[] StreetStations(District district)
    {
        district.ReadSurvey();
        var p=new Vector3[12];
        for(int i=0;i<p.Length;i++)
        {
            float y=-240+i*80;
            var q=i switch {
                8=>new Vector2(55,-221),
                9=>new Vector2(61,12),
                10=>new Vector2(281,-103),
                11=>new Vector2(178,168),
                _=>new Vector2(128.1f-.641f*y,y)};
            p[i]=Survey.World(q,district.Terrain.Feet(q)+2.02f);
        }
        return p;
    }

    static Color32[] Panorama(Color32[][] cube,int side,float bearing,int Width,int Height)
    {
        const int samples=3;
        var map=new Color32[Width*Height];
        var slope=new float[Height*samples];
        for(int i=0;i<slope.Length;i++){
            float v=(i+.5f)/slope.Length-.5f;
            slope[i]=v/(1.45f-1.35f*Mathf.Abs(v));
        }
        int Index(float v)=>Mathf.Clamp((int)(side*(.5f+.5f*v)),0,side-1);
        var face=new int[samples];
        var column=new int[samples];
        var scale=new float[samples];
        for(int x=0;x<Width;x++){
            for(int i=0;i<samples;i++){
                float target=((x+(i+.5f)/samples)/Width-.5f)*2*Mathf.PI;
                float t=target;
                for(int j=0;j<6;j++)
                    t-=(t+.6f*Mathf.Sin(t)-target)/(1+.6f*Mathf.Cos(t));
                t+=bearing*Mathf.Deg2Rad;
                float east=Mathf.Sin(t), north=Mathf.Cos(t);
                bool ew=Mathf.Abs(east)>Mathf.Abs(north);
                face[i]=ew?(east>0?1:3):(north>0?0:2);
                scale[i]=1/Mathf.Max(Mathf.Abs(north),Mathf.Abs(east));
                column[i]=Index(ew?-north/east:east/north);
            }
            for(int y=0;y<Height;y++){
                int red=0,green=0,blue=0,alpha=0;
                for(int i=0;i<samples;i++)for(int j=0;j<samples;j++){
                    int row=Index(slope[y*samples+j]*scale[i]);
                    var c=cube[face[i]][row*side+column[i]];
                    red+=c.r;
                    green+=c.g;
                    blue+=c.b;
                    alpha+=c.a;
                }
                const int n=samples*samples;
                map[y*Width+x]=new Color32((byte)((red+n/2)/n),(byte)((green+n/2)/n),
                    (byte)((blue+n/2)/n),(byte)((alpha+n/2)/n));
            }
        }
        return map;
    }

    public static Task<object> Bake()=>Capture(false);
    public static Task<object> Shops()=>Capture(true);

    public static Task<object> Vehicles()=>Capture(true,true);

    static async Task<object> Capture(bool shops,bool trafficGlass=false)
    {
        var scene = SceneManager.GetActiveScene();
        if (scene.path!="Assets/Scenes/Frunze.unity" || scene.isDirty ||
            EditorApplication.isPlayingOrWillChangePlaymode)
            throw new System.InvalidOperationException("Open the saved Frunze scene in Edit mode.");
        var city = Object.FindAnyObjectByType<StreetLife>();
        var installed = city.GetComponent<BuildingLight>().envelope;
        var glass = city.GetComponent<BuildingLight>().storefront;
        var windows = city.GetComponentsInChildren<MeshRenderer>(true)
            .Where(r=>r.sharedMaterial==glass && r.enabled).ToArray();
        var renderers = city.GetComponentsInChildren<MeshRenderer>(true)
            .Where(r=>r.sharedMaterial==installed).ToArray();
        if (renderers.Length==0)
            throw new System.InvalidOperationException("Run InstallArchitecture.Apply first.");
        var preview = city.preview;
        var observer = city.observer;
        var people = city.people;
        var traffic = city.traffic;
        var ground = city.groundCover;
        var active = RenderTexture.active;
        var stations=trafficGlass?StreetStations(city.GetComponent<District>()):Stations.Skip(shops?8:0).Take(8).ToArray();
        int side=trafficGlass?576:shops?768:192;
        int width=trafficGlass?768:shops?1024:side,height=trafficGlass?132:shops?176:side;
        var cube=new Color32[4][];
        var strip=shops?new Texture2D(width,height,TextureFormat.RGBA32,false):null;
        var target = new RenderTexture(side,side,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
        var texture = new Texture2D(side,side,TextureFormat.RGBA32,false);
        var camera = new GameObject("Reflection camera").AddComponent<Camera>();
        camera.gameObject.hideFlags = HideFlags.HideAndDontSave;
        var material = new Material(installed);
        using var store = new MemoryStream();
        using var file = new BinaryWriter(store);
        try
        {
            // Disable local reflections while baking them to avoid feedback.
            material.SetFloat("_Detail",0);
            foreach(var renderer in renderers)renderer.sharedMaterial=material;
            foreach(var renderer in windows)renderer.enabled=false;
            camera.CopyFrom(Camera.main);
            camera.enabled=false;
            city.people = city.traffic = city.groundCover = false;
            city.preview = true;
            city.observer = camera;
            camera.GetUniversalAdditionalCameraData().renderPostProcessing = false;
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = Color.magenta;
            camera.fieldOfView = 90;
            camera.aspect = 1;
            camera.targetTexture = target;
            file.Write(1);
            // A frlayers asset contains at most 32 surfaces. The materials
            // use separate arrays so each collection can be recaptured alone.
            file.Write(shops?stations.Length:32);
            int station=0;
            foreach (var origin in stations)
            for(int face=0;face<4;face++)
            {
                camera.transform.SetPositionAndRotation(origin, Quaternion.Euler(0,90*face,0));
                // Instanced street objects are submitted for the current
                // frame. Let the Editor clear the previous face's batches.
                await Task.Yield();
                camera.Render();
                RenderTexture.active = target;
                texture.ReadPixels(new Rect(0,0,side,side),0,0);
                RenderTexture.active = active;
                var pixels = texture.GetPixels32();
                // Premultiplied alpha stores scene coverage. Sky remains dynamic.
                for(int i=0;i<pixels.Length;i++)
                {
                    var p=pixels[i];
                    pixels[i] = p.r>235 && p.b>235 && p.g<20
                        ? new Color32(0,0,0,0) : new Color32(p.r,p.g,p.b,255);
                }
                if(shops){
                    cube[face]=pixels;
                    if(face<3)continue;
                    strip.SetPixels32(Panorama(cube,side,trafficGlass?57.3f:Bearing[station],width,height));
                    station++;
                }else{
                    texture.SetPixels32(pixels);
                }
                var result=shops?strip:texture;
                result.Apply();
                byte[] png=result.EncodeToPNG();
                file.Write(png.Length);
                file.Write(png);
            }
        }
        finally
        {
            RenderTexture.active = active;
            camera.targetTexture = null;
            city.observer = observer;
            city.preview = preview;
            city.people = people;
            city.traffic = traffic;
            city.groundCover = ground;
            foreach(var renderer in renderers)renderer.sharedMaterial=installed;
            foreach(var renderer in windows)renderer.enabled=true;
            target.Release();
            Object.DestroyImmediate(target);
            Object.DestroyImmediate(texture);
            if(strip)Object.DestroyImmediate(strip);
            Object.DestroyImmediate(camera.gameObject);
            Object.DestroyImmediate(material);
        }
        file.Flush();
        string path=trafficGlass?"Assets/Frunze/Rendering/Resources/Frunze/Lanes.frlayers":
            "Assets/Frunze/Architecture/"+(shops?"Shopfront":"Reflections")+".frlayers";
        File.WriteAllBytes(path,store.ToArray());
        return new {views=stations.Length*4,layers=shops?stations.Length:32,path,width,height,bytes=store.Length};
    }
}
