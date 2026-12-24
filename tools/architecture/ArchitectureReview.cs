// Use in a scratch copy after BuildWorld.Apply, InstallArchitecture.Apply
// and saving the scene. Captures the two sets of renderers back-to-back.
// The scene is not saved and the original transforms are restored.
using System.IO;
using System.Linq;
using System.Threading.Tasks;
using UnityEditor;
using UnityEngine;
using UnityEngine.SceneManagement;
using Frunze;
using Frunze.Architecture;

public static class ArchitectureReview
{
    // For the platform comparisons copy the 1.4.0 Survey/Architecture.frmesh
    // to Assets/BeforeLeskova.frmesh in this scratch project only.
    public static Task<object> Platforms()=>Review(false,platforms:true);
    public static Task<object> Tower()=>Review(false,areas:true,tower:true);
    public static Task<object> Areas()=>Review(false,false,true);
    public static Task<object> Pairs()=>Review(false);
    public static Task<object> Timings()=>Review(true);

    // Keep the rest of the map and the shared building finish identical
    // on both sides when comparing the second (commercial) pass.
    public static Task<object> Shops()=>Review(false,true);
    public static Task<object> ShopTimings()=>Review(true,true);

    static async Task<object> Review(bool timing,bool shops=false,bool areas=false,bool platforms=false,bool tower=false)
    {
        var scene=SceneManager.GetActiveScene();
        if(scene.path!="Assets/Scenes/Frunze.unity" || scene.isDirty ||
           EditorApplication.isPlayingOrWillChangePlaymode)
            throw new System.InvalidOperationException("Open the saved Frunze scene in Edit mode.");
        var d=Object.FindAnyObjectByType<District>();
        d.ReadSurvey();
        var source=AssetDatabase.LoadAssetAtPath<MeshCatalog>("Assets/Frunze/Survey/Architecture.frmesh")
            .entries.ToDictionary(p=>p.key);
        var fitted=d.architecture.entries.ToDictionary(p=>p.key);
        var baseline=platforms?AssetDatabase.LoadAssetAtPath<MeshCatalog>("Assets/BeforeLeskova.frmesh")
            .entries.ToDictionary(p=>p.key):source;
        var corner=new System.Collections.Generic.HashSet<string>{
            "169317857","95867642","94511645","94687310","837349635"};
        var material=d.GetComponent<BuildingLight>().envelope;
        var buildings=d.GetComponentsInChildren<Address>(true).ToDictionary(a=>a.wayId.ToString());
        var commercial=new System.Collections.Generic.HashSet<string>{
            "118481774","364446968","481261831","894952980","1495438872"};
        void Set(bool current)
        {
            foreach(var item in buildings)
            {
                if(platforms && !corner.Contains(item.Key))continue;
                var a=item.Value;
                bool keep=current || (shops && !commercial.Contains(item.Key));
                var part=(keep?fitted:baseline)[item.Key];
                a.transform.localPosition=part.anchor;
                a.GetComponent<MeshFilter>().sharedMesh=part.mesh;
                a.GetComponent<MeshRenderer>().sharedMaterial=(platforms || shops || current)?material:d.surfaces;
                var trim=a.transform.Find("Joinery and fittings");
                bool show=keep && part.mesh!=source[item.Key].mesh;
                if(trim) trim.gameObject.SetActive(show);
                var panes=a.transform.Find("Exterior glazing");
                if(panes) panes.gameObject.SetActive(show);
            }
        }
        var street=d.GetComponent<StreetLife>();
        bool preview=street.preview;
        var camera=Camera.main;
        var position=camera.transform.position;
        var rotation=camera.transform.rotation;
        var angle=camera.fieldOfView;
        var old=camera.targetTexture;
        var active=RenderTexture.active;
        const int w=1440,h=900;
        var target=new RenderTexture(w,h,24);
        var reader=new Texture2D(timing?1:w,timing?1:h,TextureFormat.RGB24,false);
        const string dir="ArchitectureReview";
        if(!timing){
            Directory.CreateDirectory(dir);
            // These are the same stops used by the player. Bake the extra
            // eye height here so the Blender library needs no terrain grid.
            var rows=BuildingView.All.Select(item=>{
                float eye=d.Terrain.Feet(new Vector2(item.x,item.z))+1.67f+item.lift;
                return System.FormattableString.Invariant(
                    $"{item.key},{item.x:R},{item.z:R},{eye:R},{item.heading:R},{item.pitch:R},{item.verticalFov:R}");
            });
            File.WriteAllLines(Path.Combine(dir,"poses.csv"),
                new[]{"key,east,north,eye,heading,pitch,verticalFov"}.Concat(rows));
        }
        var timings=new System.Collections.Generic.List<object>();
        int pairs=0;
        // Alternate order to reduce warm-cache bias. Synchronise each
        // render with a one-pixel read. This includes the driver and
        // readback costs, and excludes dynamic street submissions.
        void TimeView(string name)
        {
            const int n=24;
            var samples=new double[2][]{new double[n],new double[n]};
            var watch=new System.Diagnostics.Stopwatch();
            for(int block=-2;block<n/3;block++){
                foreach(bool current in new[]{block%2==0,block%2!=0}){
                    Set(current);
                    for(int i=-1;i<3;i++){
                        watch.Restart();
                        camera.Render();
                        RenderTexture.active=target;
                        reader.ReadPixels(new Rect(w/2,h/2,1,1),0,0,false);
                        RenderTexture.active=active;
                        watch.Stop();
                        if(block>=0 && i>=0) samples[current?1:0][block*3+i]=watch.Elapsed.TotalMilliseconds;
                    }
                }
            }
            double Median(double[] times){
                System.Array.Sort(times);
                return System.Math.Round((times[n/2-1]+times[n/2])*.5,3);
            }
            timings.Add(new {name,samples=n,sourceMs=Median(samples[0]),fittedMs=Median(samples[1])});
        }

        async Task View(string name,float x,float z,float heading,float pitch,float aboveGround=0,float? level=null,float verticalFov=62)
        {
            // Advance between viewpoints to clear the street preview's
            // instanced submissions. Set all camera fields after the tick.
            if(!timing){
                // Queue the editor player loop with the preview off. Let it
                // consume the previous camera's instanced submissions before
                // preparing a new distance band for this exact location.
                EditorApplication.QueuePlayerLoopUpdate();
                await Task.Yield();
                await Task.Yield();
            }
            camera.targetTexture=target;
            camera.fieldOfView=verticalFov;
            camera.transform.SetPositionAndRotation(new Vector3(x,level??(d.Terrain.Feet(new Vector2(x,z))+1.67f+aboveGround),z),
                Quaternion.Euler(-pitch,heading,0));
            if(timing){
                if(shops ? (name=="restaurant" || name=="clinicview" || name=="doors" ||
                            name=="four" || name=="tyres" || name=="racks") :
                           (name=="avenue" || name=="entry" || name=="court" || name=="lift" || name=="roofs"))
                    TimeView(name);
                return;
            }
            foreach(bool current in new[]{false,true}){
                Set(current);
                // Both renders run in this frame. A second set of instances
                // would double the opacity of the windows and tyre shadows.
                street.preview=preview && !current;
                try{camera.Render();}finally{street.preview=false;}
                RenderTexture.active=target;
                reader.ReadPixels(new Rect(0,0,w,h),0,0);
                reader.Apply();
                string path=name+(current?"-after":"-before")+".jpg";
                File.WriteAllBytes(Path.Combine(dir,path),reader.EncodeToJPG(91));
                RenderTexture.active=active;
            }
            pairs++;
        }
        try
        {
            if(timing)street.preview=false;
            else if(preview){street.preview=false;street.PreviewParkedCars(true);}
            var group=platforms?BuildingView.Group.Platform:areas?BuildingView.Group.North:shops?BuildingView.Group.Shops:BuildingView.Group.First;
            foreach(var item in BuildingView.All)
                if(item.group==group && (!tower || item.key=="base21" || item.key=="tall21"))await View(item.key,item.x,item.z,item.heading,item.pitch,item.lift,verticalFov:item.verticalFov);
            // Extra diagnostics without a stop in the public tour.
            if(group==BuildingView.Group.First)
            {
                await View("bank",373,-154,288,6,16);
                await View("roofs",337,-110,342,-21,46);
                await View("street",235,-149,44,14);
                await View("corner",267.966f,-201.472f,18.65f,13.52f);
            }
        }
        finally
        {
            if(!timing && preview)street.PreviewParkedCars(false);
            street.preview=preview;
            Set(true);
            camera.fieldOfView=angle;
            camera.targetTexture=old;
            camera.transform.SetPositionAndRotation(position,rotation);
            RenderTexture.active=active;
            target.Release();
            Object.DestroyImmediate(target);
            Object.DestroyImmediate(reader);
        }
        if(timing) return new {device=SystemInfo.graphicsDeviceName,w,h,timings};
        return new {pairs,dir,w,h};
    }
}
