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
    public static Task<object> Areas()=>Review(false,false,true);
    public static Task<object> Pairs()=>Review(false);
    public static Task<object> Timings()=>Review(true);

    // Keep the rest of the map and the shared building finish identical
    // on both sides when comparing the second (commercial) pass.
    public static Task<object> Shops()=>Review(false,true);
    public static Task<object> ShopTimings()=>Review(true,true);

    static async Task<object> Review(bool timing,bool shops=false,bool areas=false)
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
        var material=d.GetComponent<BuildingLight>().envelope;
        var buildings=d.GetComponentsInChildren<Address>(true).ToDictionary(a=>a.wayId.ToString());
        var commercial=new System.Collections.Generic.HashSet<string>{
            "118481774","364446968","481261831","894952980","1495438872"};
        void Set(bool current)
        {
            foreach(var item in buildings)
            {
                var a=item.Value;
                bool keep=current || (shops && !commercial.Contains(item.Key));
                var part=(keep?fitted:source)[item.Key];
                a.transform.localPosition=part.anchor;
                a.GetComponent<MeshFilter>().sharedMesh=part.mesh;
                a.GetComponent<MeshRenderer>().sharedMaterial=(shops || current)?material:d.surfaces;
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
        if(!timing) Directory.CreateDirectory(dir);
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

        async Task View(string name,float x,float z,float heading,float pitch,float aboveGround=0,float? level=null)
        {
            // Advance between viewpoints to clear the street preview's
            // instanced submissions. Set all camera fields after the tick.
            if(!timing) await Task.Yield();
            camera.targetTexture=target;
            camera.fieldOfView=62;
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
                camera.Render();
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
            if(timing) street.preview=false;
            if(areas){
                await View("roza",-46.999f,293.186f,104.5f,-10.28f,0f,11.88f);
                await View("vestibule",-20.181f,288.5f,78.48f,7.08f,0f,2.348f);
                await View("pharmacy",-5.43f,254.546f,17.38f,8.09f,0f,2.728f);
                await View("rooftop45",-29.88f,251.87f,46.12f,-23.11f,0f,26.728f);
                await View("tower47",-5.9f,225.5f,45.12f,8.5f,0f,13.01f);
                await View("loggias",15.366f,260.506f,84.43f,13.81f,0f,1.919f);
                await View("entry47",50.273f,267.123f,258.3f,3.84f,0f,1.639f);
                await View("block49",7.743f,205.031f,101.16f,-4.3f,0f,23.2f);
                await View("balcony49",57.672f,194.979f,80.59f,14.66f,0f,4.336f);
                await View("door49",98.402f,191.653f,237.97f,8.09f,0f,2.056f);
                await View("ozon",205.244f,102.201f,20.37f,3.68f,0f,-0.415f);
                await View("wing49",205.907f,170.459f,65.31f,15.61f,0f,-0.515f);
                await View("long49",211.234f,61.166f,10.78f,2.86f,0f,12.51f);
                await View("entry51",206.53f,44.382f,257.59f,-0.12f,0f,0.393f);
                await View("south51",116.559f,75.216f,115.7f,8.5f,0f,0.693f);
                await View("garden99",130.89f,239.72f,72.7f,12.5f,0f,3.1f);
                await View("class99",151.86f,232.11f,151.8f,15.24f,0f,3.111f);
                await View("wing99",140.4f,217.16f,246.78f,-9.65f,0f,4.622f);
                await View("flat24",218.591f,294.824f,34.11f,8.12f,0f,2.79f);
                await View("entry24",251.351f,301.365f,254.07f,4.02f,0f,2.39f);
                await View("utility68",223.262f,366.594f,86.53f,-1.05f,0f,2.059f);
                await View("tp849",76.721f,277.079f,74.08f,-2.78f,0f,2.184f);
                await View("longroom",92.003f,310.358f,123.55f,-2.04f,0f,3.212f);
                await View("services",125.568f,299.317f,40.83f,3.64f,0f,3.092f);
                await View("east23",89f,378f,140.36f,12.41f,0f,4.662f);
                await View("entry23",101.573f,315.545f,315.04f,1.36f,0f,1.592f);
                await View("west23",52.323f,292.447f,340.62f,5.19f,0f,4.774f);
                await View("street23",26f,349f,138.53f,-0.9f,0f,19.1f);
                await View("tall21",165.7f,377.1f,49.18f,18.45f,0f,8.066f);
                await View("base21",214.515f,365.089f,312.93f,1.36f,0f,1.756f);
                await View("lane21",295.437f,377.465f,231.34f,12.13f,0f,3.908f);
                await View("lane25",269.85f,419.142f,228.74f,1.36f,0f,1.382f);
                await View("building",-225.74f,213.73f,134.2f,-9.6f,0f,20.6f);
                await View("skeleton",-196.76f,182.588f,137.11f,2.32f,0f,7.135f);
                await View("hut",-131.5f,159.6f,314.47f,-35.02f,0f,33.896f);
                await View("yard",448.36f,-235.08f,15.1f,2.55f,0f,-4.5f);
                await View("bay",446.891f,-230.26f,47.35f,1.72f,0f,-4.56f);
                await View("shinko",457.647f,-239.552f,352.31f,1.21f,0f,-4.504f);
                await View("pump",391.992f,-174.85f,171.79f,-3.12f,0f,-8.702f);
            }else if(shops){
                await View("restaurant",111,-63,282,7);
                await View("seating",104,-57,266,0);
                await View("dining",95,-75,315,3);
                await View("kitchen",59,-77,50,-20,13);
                await View("clinicview",152,-111,263,15);
                await View("label",138,-115,307,0);
                await View("petals",133.592f,-98.007f,224,2);
                await View("brickwork",112,-117,75,12);
                await View("cooling",123,-126,2,-15,14);
                await View("tyres",62,2,240,3);
                await View("tyres6",60,-10,300,3);
                await View("four",-19,-20,321,3);
                await View("reception",-17,5,237,5);
                await View("tram",76,-224,237,7);
                await View("doors",45,-244,237,7);
                await View("merchandise",40.638f,-250.956f,248,-1);
                await View("sign",61,-249,276,-5,12);
                await View("racks",-37,-337,34,-15,18);
            }else{
                await View("avenue",262,-117,110,14);
                await View("entry",268,-125,56,5);
                await View("tiles",247,-36,238,14);
                await View("masonry",295,-28,53,11);
                await View("court",350,24,107,18);
                await View("gable",292.5f,-99,58,12,11);
                await View("utilities",261,-64,63,2);
                await View("kiosks",234,-112,61,-9,2.3f);
                await View("balconies",317,-46,148,-12,34);
                await View("deck",282,-109,158,-6,33);
                await View("lift",330,-120,247,-23,48);
                await View("bank",373,-154,288,6,16);
                await View("roofs",337,-110,342,-21,46);
                await View("street",235,-149,44,14);
                await View("pickup",288,-150,16,5);
                await View("corner",267.966f,-201.472f,18.65f,13.52f);
                await View("parapet",418.5f,93.55f,197.2f,10);
            }
        }
        finally
        {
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
