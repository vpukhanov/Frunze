// Run ArchitectureTest.Run in the open Frunze scene, in Edit or Play mode.
// ArchitectureTest.Shaders compiles the native and browser shader variants
// without switching the active build target or building a player.
using System;
using System.Globalization;
using System.Linq;
using UnityEngine;
using UnityEditor;
using UnityEditor.Rendering;
using Frunze;
using Frunze.Architecture;

public static class ArchitectureTest
{
    const string Base = "Assets/Frunze/";
    static void Check(bool ok, string message)
    {
        if(!ok) throw new InvalidOperationException("Architecture check failed for "+message);
    }
    static MeshCatalog Catalog(string path) =>
        AssetDatabase.LoadAssetAtPath<MeshCatalog>(Base+path);

    public static object Run()
    {
        var d=UnityEngine.Object.FindAnyObjectByType<District>();
        Check(d && d.architecture && d.GetComponents<BuildingLight>().Length==1,"district catalog or lighting");
        var source=Catalog("Survey/Architecture.frmesh").entries.ToDictionary(m=>m.key);
        var anchors=AssetDatabase.LoadAssetAtPath<TextAsset>(Base+"Architecture/Anchors.csv")
            .text.Trim().Split('\n').Skip(1).Select(s=>s.Split(','))
            .ToDictionary(row=>row[0],row=>new Vector3(float.Parse(row[1],CultureInfo.InvariantCulture),
                float.Parse(row[2],CultureInfo.InvariantCulture),float.Parse(row[3],CultureInfo.InvariantCulture)));
        var envelopes=Catalog("Architecture/Envelopes.frmesh").entries.ToDictionary(m=>m.key);
        var fittings=Catalog("Architecture/Joinery.frmesh").entries.ToDictionary(m=>m.key);
        var fronts=Catalog("Architecture/Storefronts.frmesh").entries.ToDictionary(m=>m.key);
        // Additional architecture batches may add ways and optional details.
        // Protect reviewed buildings while leaving room for the next survey.
        foreach(var key in new[]{94511642,94511646,95867619,95867635,95867646,95867660,
                95867668,103101946,938592047,938592048,938592049,118481774,
                364446968,481261831,894952980,1495438872,94511643,95867575,95867592,
                95867595,95867597,95867607,95867617,95867625,95867627,95867655,
                95867666,95867670,95867673,99779099,109830384,109972592,169317900,
                432077750,920041902})
            Check(envelopes.ContainsKey(key.ToString()) && fittings.ContainsKey(key.ToString()),key+" remodel");
        foreach(var key in new[]{118481774,364446968,481261831,894952980,1495438872,95867607,95867627,99779099,95867655})
            Check(fronts.ContainsKey(key.ToString()),key+" missing storefront");
        var addresses=d.GetComponentsInChildren<Address>(true).ToDictionary(a=>a.wayId.ToString());
        var catalog=d.architecture.entries.ToDictionary(m=>m.key);
        var map=new ObstacleMap(d);
        var data=d.Data.buildings.ToDictionary(a=>a.id.ToString());
        Check(catalog.Count==source.Count && data.Count==source.Count && addresses.Count==source.Count,"source, survey and scene counts");
        int shells=0,trimmed=0,solid=0,triangles=0,extras=0;
        int glazed=0,glassTriangles=0;
        Material fabric=null,glass=null;
        foreach(var pair in source)
        {
            var key=pair.Key;
            var part=catalog[key];
            var go=addresses[key];
            var filter=go.GetComponent<MeshFilter>();
            var renderer=go.GetComponent<MeshRenderer>();
            if(!fabric) fabric=renderer.sharedMaterial;
            Check(renderer.sharedMaterial==fabric && fabric.shader.name=="Frunze/Architecture",key+" material");
            Check(part.mesh==filter.sharedMesh && (part.anchor-go.transform.localPosition).sqrMagnitude<1e-7f,key+" geometry or pivot");
            if(envelopes.TryGetValue(key,out var sh)){
                Check(part.mesh==sh.mesh,key+" envelope");
                var delta=pair.Value.anchor-anchors[key];
                Check((part.anchor-sh.anchor-delta).sqrMagnitude<1e-7f,key+" survey offset");
                shells++;
            }else{
                Check(part.mesh==pair.Value.mesh && part.anchor==pair.Value.anchor,key+" original mesh");
            }
            triangles+=(int)(part.mesh.GetIndexCount(0)/3);
            var collider=go.GetComponent<MeshCollider>();
            if(data[key].near){
                Check(collider && collider.enabled && collider.sharedMesh==part.mesh,key+" collider");
                solid++;
            }
            if(fronts.TryGetValue(key,out var front)){
                var child=go.transform.Find("Exterior glazing");
                Check(go.GetComponentsInChildren<MeshRenderer>(true).Count(g=>g.name=="Exterior glazing")==1,key+" duplicate glass");
                Check(child && child.gameObject.activeSelf && child.GetComponent<MeshFilter>().sharedMesh==front.mesh,key+" panes");
                Check(!child.GetComponent<Collider>(),key+" glass collider");
                var pane=child.GetComponent<MeshRenderer>();
                if(!glass)glass=pane.sharedMaterial;
                Check(glass && pane.sharedMaterial==glass && glass.shader.name=="Frunze/Storefront",key+" glazing material");
                Check(pane.enabled && pane.shadowCastingMode==UnityEngine.Rendering.ShadowCastingMode.Off,key+" transparent shadows");
                Check((child.localPosition-(front.anchor-envelopes[key].anchor)).sqrMagnitude<1e-7f,key+" glazing position");
                glassTriangles+=(int)(front.mesh.GetIndexCount(0)/3);
                glazed++;
            }
            if(fittings.TryGetValue(key,out var extra)){
                Check(go.GetComponentsInChildren<LODGroup>(true).Count(g=>g.name=="Joinery and fittings")==1,key+" duplicate fittings");
                var child=go.transform.Find("Joinery and fittings");
                Check(child && child.gameObject.activeSelf && child.GetComponent<MeshFilter>().sharedMesh==extra.mesh,key+" joinery");
                Check(child.GetComponent<MeshRenderer>().sharedMaterial==fabric,key+" joinery material");
                Check(child.GetComponent<LODGroup>() && !child.GetComponent<Collider>(),key+" close detail");
                var expected=extra.anchor-envelopes[key].anchor;
                Check((child.localPosition-expected).sqrMagnitude<1e-7f,key+" joinery position");
                trimmed++;
                extras+=(int)(extra.mesh.GetIndexCount(0)/3);
            }
        }
        Check(shells==envelopes.Count && shells==anchors.Count && trimmed==fittings.Count && glazed==fronts.Count,"installed counts");
        Check(glass && !ShaderUtil.ShaderHasError(glass.shader),"glass shader");
        var light=d.GetComponent<BuildingLight>();
        Check(light.envelope && light.storefront && light.envelope.shader==fabric.shader && light.storefront.shader==glass.shader,"lighting bindings");
        Check(glass.GetTexture("_Views") && glass.GetTexture("_Views")!=fabric.GetTexture("_Views"),"street reflections");
        foreach(var name in new[]{"_Horizon","_Layers"})
            Check(glass.GetTexture(name)==fabric.GetTexture(name),"glass "+name);
        Check(glass.GetVector("_Solar")==fabric.GetVector("_Solar"),"glass lighting");
        foreach(var name in new[]{"_Detail","_Haze","_Warmth"})
            Check(Mathf.Abs(glass.GetFloat(name)-fabric.GetFloat(name))<.001f,"glass "+name);
        foreach (string name in new[]{"_Panels","_Rooms","_Views","_Deck","_Field","_Elevation","_Horizon","_Layers","_Grain","_Signs"})
            Check(fabric.GetTexture(name),"texture "+name);
        Check(fabric.GetVector("_Solar")==d.surfaces.GetVector("_Solar"),"sun direction");
        Check(Mathf.Abs(fabric.GetFloat("_Detail")-d.surfaces.GetFloat("_Detail"))<.001f,"detail selector");
        Check(!ShaderUtil.ShaderHasError(fabric.shader),"URP compiler");
        // Compare the movement system with Unity's actual MeshCollider.
        Physics.SyncTransforms();
        int landings=0;
        float Roof(int key, float x,float z)
        {
            string id=key.ToString();
            var collider=addresses[id].GetComponent<MeshCollider>();
            var offset=source[id].anchor-anchors[id];
            x+=offset.x;
            z+=offset.z;
            var p=new Vector2(x,z);
            float top=map.RoofTop(key,p);
            Check(collider.Raycast(new Ray(new Vector3(x,90,z),Vector3.down),out var hit,120),key+" deck ray");
            Check(Mathf.Abs(hit.point.y-top)<.012f,key+" game "+top+" and collider height "+hit.point.y);
            landings++;
            return top;
        }
        float split=Roof(95867660,304,-140)-Roof(95867660,276,-112);
        Check(Mathf.Abs(split-5.81f)<.025f,"Frunze 53 stepped roof");
        Roof(95867660,301.64f,-130.34f);
        Roof(95867619,273.60f,-56.91f);
        Roof(95867635,268.5f,-37.55f);
        Roof(94511642,330.8f,-73.2f);
        Roof(95867646,309.35f,-7.56f);
        Roof(95867668,366.9f,23.16f);
        Roof(118481774,47.2f,-6.3f);
        Roof(118481774,51.86f,-3.4f);
        Roof(364446968,-31.77f,-5.58f);
        Roof(894952980,86,-57);
        Roof(894952980,101.43f,-61.77f);
        float clinic=Roof(1495438872,127,-109.7f);
        float stair=Roof(1495438872,127.4f,-112.2f);
        Check(stair>clinic+1.2f,"Frunze 56Г upper landing");
        Roof(1495438872,134.52f,-112.4f);
        // The loading yard cuts into the former rectangular perimeter. In
        // the market's local plan u runs along the façade, v into the shop.
        const int market=481261831;
        var marketOffset=Survey.Plan(source["481261831"].anchor-anchors["481261831"]);
        var along=new Vector2(-51.84f,81.301f).normalized;
        Vector2 Plan(float u,float v)=>new Vector2(62.693f,-289.975f)+along*u+new Vector2(-along.y,along.x)*v;
        float Landing(float u,float v)
        {
            var point=Plan(u,v);
            return Roof(market,point.x,point.y);
        }
        Roof(market,0,-277);
        Roof(market,37.44f,-249.01f);
        float hall=Landing(41.88f,21.82f);
        Check(Mathf.Abs(hall-Landing(73.11f,4f)-5.246f)<.025f,"Лента lower frontage");
        Check(Mathf.Abs(hall-Landing(11.61f,86.8f)-5.80f)<.025f,"Лента rear annex");
        Check(Landing(44.23f,75.07f)>hall+2 && Landing(58.27f,74.41f)>hall+2,"Лента plant");
        int apron=0;
        for(int i=0;i<105;i++)for(int j=0;j<18;j++)
        {
            var p=Plan(15.63f+i*.48f,83.389f+j*.48f)+marketOffset;
            Check(map.Clear(p,.024f)&&!map.RoofSpan(market,p,out _,out _),"Loading yard blocked at "+p);
            apron++;
        }
        foreach(float station in new[]{5.62f,12.18f,18.74f,31.37f,37.93f,44.49f})
        {
            var near=Plan(66.22f-station,82.48f)+marketOffset;
            var far=Plan(66.22f-station,83.269f)+marketOffset;
            Check(!map.Clear(near)&&map.Clear(far),"Dock edge at "+station);
        }
        // Interior points of each additional footprint, away from boundary walls.
        Roof(94511643,37.08f,261.34f);
        Roof(94511646,205.15f,20.05f);
        Roof(95867575,91.09f,325.86f);
        Roof(95867592,86.16f,281.11f);
        Roof(95867595,165.67f,229.76f);
        Roof(95867597,65.95f,324.30f);
        Roof(95867607,452.95f,-223.76f);
        Roof(95867617,114.49f,292.41f);
        Roof(95867625,393.77f,-187.53f);
        Roof(95867627,260.13f,411.96f);
        Roof(95867655,237.80f,155.77f);
        Roof(95867666,132.30f,211.63f);
        Roof(95867670,108.67f,171.83f);
        Roof(95867673,248.74f,285.19f);
        Roof(99779099,4.14f,288.80f);
        Roof(103101946,421.57f,47.41f);
        Roof(109830384,235.95f,368.81f);
        Roof(109972592,266.93f,357.08f);
        Roof(169317900,221.31f,392.89f);
        Roof(432077750,138.72f,311.27f);
        Roof(920041902,-137.45f,163.00f);
        Roof(938592047,243.95f,-109.23f);
        Roof(938592048,240.76f,-103.19f);
        Roof(938592049,237.41f,-97.74f);
        var canopy=new Vector2(51.86f,-3.4f)+Survey.Plan(source["118481774"].anchor-anchors["118481774"]);
        float feet=d.Terrain.Feet(canopy);
        var clear=map.Clearance(canopy,feet);
        Check(!clear.blocked && clear.ceiling-feet>=2.22f && clear.ceiling-feet<4.8f,"workshop canopy clearance");
        return new{playing=Application.isPlaying, buildings=source.Count,shells,trimmed,glazed,solid,triangles,extras,glassTriangles,
            headroom=clear.ceiling-feet,
            landings,apron,split,detail=fabric.GetFloat("_Detail"),sun=d.afternoon,deck=((Texture2D)fabric.GetTexture("_Deck")).format.ToString()};
    }

    // Measured bottom step centres for checking how a fresh terrain bake
    // meets the frontages. Coordinates and heights use the district datum.
    public static object Entries()
    {
        var d=UnityEngine.Object.FindAnyObjectByType<District>();
        d.ReadSurvey();
        var result=new System.Collections.Generic.List<object>();
        foreach(var part in d.architecture.entries){
            var tags=part.mesh.colors32;
            if(!tags.Any(c=>c.a==35)) continue;
            var p=part.mesh.vertices;
            for(int i=0;i<p.Length-3;i++){
                if(tags[i].a!=35)continue;
                var across=p[i+1]-p[i];
                if(Mathf.Abs(across.y)>.001f || Mathf.Abs(across.magnitude-1.615f)>.16f) continue;
                if(Mathf.Abs(p[i+2].y-p[i].y-2.11f)>.025f) continue;
                var front=Vector3.Cross(across,Vector3.down).normalized;
                var door=part.anchor+p[i]+.5f*across;
                bool avenue=across.magnitude>1.6f;
                var step=door+front*(avenue?1.37f:1.342f);
                float level=door.y-(avenue?.494f:.319f);
                float apron=d.Terrain.Feet(Survey.Plan(step+.05f*front));
                float mm(float v)=>Mathf.Round(v*1000)*.001f;
                result.Add(new {way=part.key,east=mm(step.x),north=mm(step.z),
                    outEast=mm(front.x),outNorth=mm(front.z),tread=mm(level),rise=mm(level-apron)});
            }
        }
        return result;
    }

    // Rise from the walkable surface immediately outside each entrance.
    // Follow survey coordinates and levels if a future terrain pass moves a site.
    public static object Shops()
    {
        var d=UnityEngine.Object.FindAnyObjectByType<District>();
        var map=new ObstacleMap(d);
        var data=d.Data.buildings.ToDictionary(b=>b.id);
        var result=new System.Collections.Generic.List<object>();
        void Door(int way,int edge,float along,float outside,float level)
        {
            var b=data[way];
            var ring=b.outline.p;
            var a=ring[edge];
            var axis=(ring[(edge+1)%ring.Length]-a).normalized;
            var front=new Vector2(axis.y,-axis.x);
            var p=a+axis*along+front*outside;
            var tread=b.baseHeight+level;
            float ground=d.Terrain.Feet(p);
            float mm(float v)=>Mathf.Round(v*1000)*.001f;
            bool clear=map.Clear(p+front*.75f,0,ground);
            result.Add(new{way,east=mm(p.x),north=mm(p.y),tread=mm(tread),rise=mm(tread-ground),
                clear});
        }
        Door(95867627,0,26.208f,.24f,.173f);
        Door(95867627,0,14.077f,.24f,.173f);
        Door(95867607,2,6.095f,1.31f,.081f);
        Door(118481774,3,15.218f,.108f,.081f);
        Door(118481774,3,2.664f,.196f,.087f);
        foreach(var x in new[]{2.994f,7.845f,12.708f,17.598f})Door(364446968,0,x,.25f,.098f);
        Door(894952980,1,6.23f,1.36f,.168f);
        Door(894952980,0,9.163f,.367f,.145f);
        Door(894952980,0,21.035f,.386f,.177f);
        Door(1495438872,1,3.959f,.36f,.239f);
        Door(1495438872,1,10.705f,.36f,.239f);
        Door(1495438872,3,2.2775f,.31f,.234f);
        Door(1495438872,5,2.628f,.36f,.239f);
        Door(1495438872,6,4.76f,.36f,.219f);
        Door(1495438872,8,6.627f,.327f,.169f);
        foreach(var x in new[]{41.349f,44.924f,55.073f})Door(481261831,2,x,1.584f,.179f);
        return result;
    }

    public static object Shaders()
    {
        int count=0,textures=0,bytes=0;
        foreach(var name in new[]{"Envelope","Storefront"}){
            var shader=AssetDatabase.LoadAssetAtPath<Shader>(Base+"Architecture/"+name+".shader");
            Check(shader && !ShaderUtil.ShaderHasError(shader),name+" imported shader");
            var pass=ShaderUtil.GetShaderData(shader).GetSubshader(0).GetPass(0);
            void Compile(ShaderCompilerPlatform platform,BuildTarget target,ShaderType stage,string[] keys)
            {
                var info=pass.CompileVariant(stage,keys,platform,target);
                string messages=string.Join("\n",info.Messages.Select(m=>m.message));
                Check(info.Success && info.ShaderData.Length>0,name+" "+platform+" "+stage+" "+string.Join(" ",keys)+" "+messages);
                textures=Math.Max(textures,info.TextureBindings.Length);
                bytes=Math.Max(bytes,info.ShaderData.Length);
                count++;
            }
            foreach(var keys in new[]{
                Array.Empty<string>(),
                new[]{"_MAIN_LIGHT_SHADOWS"},
                new[]{"_MAIN_LIGHT_SHADOWS_CASCADE","_SHADOWS_SOFT"},
                new[]{"_MAIN_LIGHT_SHADOWS_CASCADE","_SHADOWS_SOFT_LOW","INSTANCING_ON"},
                new[]{"_MAIN_LIGHT_SHADOWS_CASCADE","_SHADOWS_SOFT_HIGH"}})
            {
                // GLES links the vertex and fragment programs together.
                Compile(ShaderCompilerPlatform.GLES3x,BuildTarget.WebGL,ShaderType.Vertex,keys);
                Compile(ShaderCompilerPlatform.Metal,BuildTarget.StandaloneOSX,ShaderType.Vertex,keys);
                Compile(ShaderCompilerPlatform.Metal,BuildTarget.StandaloneOSX,ShaderType.Fragment,keys);
            }
        }
        Check(textures<=16,"texture limit");
        return new{compiled=count,maxTextureBindings=textures,maxBytes=bytes};
    }
}
