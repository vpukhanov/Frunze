// Place the Blender and terrain subassets in a new Frunze scene.
// Existing OSM IDs and hierarchy nodes are reused on subsequent runs.
using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine.SceneManagement;
using Frunze;

public static class BuildWorld
{
    const string Base = "Assets/Frunze/";
    const string Art = Base+"Rendering/";
    static T Asset<T>(string name) where T:UnityEngine.Object
    {
        T result=AssetDatabase.LoadAssetAtPath<T>(Base+"Survey/"+name);
        if(!result) throw new InvalidOperationException("Missing survey input "+name);
        return result;
    }
    static GameObject Child(Transform parent, string name)
    {
        var t=parent ? parent.Find(name) : GameObject.Find(name)?.transform;
        if(t) return t.gameObject;
        var go=new GameObject(name);
        go.transform.SetParent(parent,false);
        return go;
    }
    static T Ensure<T>(GameObject go) where T:Component
    {
        if(go.TryGetComponent<T>(out var c))return c;
        return go.AddComponent<T>();
    }
    static Material Surface(string name,string shaderName)
    {
        string path=Art+name+".mat";
        var mat=AssetDatabase.LoadAssetAtPath<Material>(path);
        Shader shader=Shader.Find(shaderName);
        if(!shader || !shader.isSupported || ShaderUtil.ShaderHasError(shader))
            throw new InvalidOperationException("Check shader "+shaderName);
        if(!mat){
            mat=new Material(shader);
            AssetDatabase.CreateAsset(mat,path);
        }
        mat.shader=shader;
        mat.SetTexture("_Horizon",Asset<Texture2D>("sky.jpg"));
        if(shaderName=="Frunze/District")
        {
            mat.SetTexture("_Layers",Asset<Texture2DArray>("Albedo.frlayers"));
            mat.SetTexture("_Grain",Asset<Texture2DArray>("Normals.frlayers"));
            mat.SetTexture("_Field",Asset<Texture2D>("field.png"));
            mat.SetTexture("_Windows",Asset<Texture2D>("windows.jpg"));
            mat.SetTexture("_Signs",Asset<Texture2D>("signs.png"));
            mat.SetTexture("_Branches",Asset<Texture2D>("branches.png"));
            mat.SetTexture("_Elevation",Asset<Texture2D>("elevation.png"));
            mat.SetVector("_Paint",Vector4.one);
            mat.SetVector("_Gait",Vector4.zero);
            mat.enableInstancing = true;
        }
        EditorUtility.SetDirty(mat);
        return mat;
    }
    static void Draw(GameObject go,MeshCatalog.Part part,Material mat,bool casts,bool physics)
    {
        var tf=go.transform;
        tf.localPosition=part.anchor;
        var filter=Ensure<MeshFilter>(go);
        var r=Ensure<MeshRenderer>(go);
        r.sharedMaterial=mat;
        r.shadowCastingMode=casts?ShadowCastingMode.TwoSided:ShadowCastingMode.Off;
        r.receiveShadows=true;
        r.lightProbeUsage=LightProbeUsage.Off;
        r.reflectionProbeUsage=ReflectionProbeUsage.Off;
        filter.sharedMesh=part.mesh;
        if (physics) Ensure<MeshCollider>(go).sharedMesh=part.mesh;
    }
    public static object Apply()
    {
        Scene scene=SceneManager.GetActiveScene();
        if(scene.path!="Assets/Scenes/Frunze.unity" || EditorApplication.isPlaying) throw new InvalidOperationException("Open Frunze in Edit mode.");
        var d=Ensure<District>(Child(null,"Frunze • Yaroslavl"));
        var root=d.transform;
        var a=Child(root,"01   Geography").transform;
        var b=Child(root,"02   Buildings").transform;
        var within=Child(b,"Survey area").transform;
        var distant=Child(b,"Surrounding streets").transform;
        var c=Child(root,"03   Infrastructure").transform;
        d.district=Asset<TextAsset>("District.bytes");
        d.footpaths=Asset<TextAsset>("Footpaths.bytes");
        d.field=Asset<Texture2D>("field.png");
        d.map=Asset<Texture2D>("plan.png");
        d.architecture=Asset<MeshCatalog>("Architecture.frmesh");
        d.ground=Asset<MeshCatalog>("Ground.frmesh");
        d.street=Asset<MeshCatalog>("Street.frmesh");
        var survey=Survey.Read(d.district);
        var pavement=new Pavement(survey.relief,d.field);
        var grid=survey.relief;
        var info=survey.buildings.ToDictionary(s=>s.id,s=>s);
        d.sunlight=RenderSettings.sun;
        d.surfaces=Surface("Avenue materials","Frunze/District");
        d.markings=Surface("Road paint","Frunze/District");
        d.markings.SetFloat("_DepthOffset",-1);
        d.markings.SetFloat("_DepthUnits",-2);
        d.markings.renderQueue=2001;
        foreach(var mat in new[]{d.surfaces,d.markings})
            mat.SetVector("_ElevationUV",new Vector4(1f/(grid.n*grid.step),(grid.offset/(float)grid.step+.5f)/grid.n,0,0));
        d.sky=Surface("Yaroslavl Sky","Frunze/Avenue Sky");
        RenderSettings.skybox=d.sky;
        d.SetSun(1);
        int added=0;
        var existing=b.GetComponentsInChildren<Address>(true).ToDictionary(v=>v.wayId,v=>v.gameObject);
        // Former single-storey lots replaced by the two new blocks across Ilyinsky Lane.
        // Retire only our generated placeholders. Preserve unrecognised scene edits.
        int retired=0;
        foreach(var id in new[]{110242163,1148487779,305704254,1148487789,95867586})
        {
            if(info.ContainsKey(id) || !existing.TryGetValue(id,out var old))continue;
            var address=old.GetComponent<Address>();
            if(old.transform.childCount!=0 || old.transform.parent!=(address.detailed?within:distant) ||
               old.name!=address.address.Replace('/','⁄').Trim()+"   ·   "+id ||
               old.GetComponents<Component>().Any(o=>!(o is Transform || o is MeshFilter || o is MeshRenderer || o is Address || o is MeshCollider)))
                throw new InvalidOperationException("Migrate custom scene content before retiring "+old.name);
            Undo.DestroyObjectImmediate(old);
            existing.Remove(id);
            retired++;
        }
        foreach(var item in d.architecture.entries)
        {
            int way=int.Parse(item.key);
            var data=info[way];
            string label=data.title.Replace('/','⁄').Trim()+"   ·   "+way;
            if(!existing.TryGetValue(way,out var go)){
                go=Child(data.near?within:distant,label);
                added++;
            }
            var parent=data.near?within:distant;
            if(go.transform.parent!=parent)go.transform.SetParent(parent,false);
            go.name=label;
            var address=Ensure<Address>(go);
            address.wayId=way;
            address.levels=data.levels;
            address.address=data.title;
            address.detailed=data.near;
            Draw(go,item,d.surfaces,true,data.near);
        }
        foreach(var item in d.ground.entries)
        {
            var mark=item.key=="Markings";
            Draw(Child(a,item.key),item,mark?d.markings:d.surfaces,false,!mark);
        }
        Draw(Child(c,"Trolley and power lines"),d.street.entries.Single(i=>i.key=="Wires"),d.surfaces,true,false);
        // Decorative context has no physics or selectable address. Grouping
        // whole blocks lets Unity cull the far side of the survey per view.
        var rim=Child(distant,"District beyond the walk").transform;
        foreach(var item in d.street.entries)
            if(item.key.StartsWith("District beyond ",System.StringComparison.Ordinal))
                Draw(Child(rim,item.key),item,d.surfaces,false,false);
        var start=survey.landmarks[0];
        var pos=Survey.World(start.Point,pavement.Feet(start.Point)+1.67f);
        Camera.main.transform.SetPositionAndRotation(pos,Quaternion.Euler(-start.pitch,start.heading,0));
        EditorUtility.SetDirty(d);
        EditorSceneManager.MarkSceneDirty(scene);
        AssetDatabase.SaveAssets();
        if(!EditorSceneManager.SaveScene(scene))throw new Exception("Scene save failed");
        return new {added,retired,detail=within.childCount,context=distant.childCount,colliders=root.GetComponentsInChildren<MeshCollider>().Length,grid=grid.n,eye=pos.y,scene=scene.path};
    }
}
