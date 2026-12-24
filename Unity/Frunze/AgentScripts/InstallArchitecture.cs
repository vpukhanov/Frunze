// Run InstallArchitecture.Apply in Edit mode after BuildWorld.Apply.
// Updates its own material and catalog, and the open scene's building links.
// The caller saves the scene after review.
using System;
using System.Globalization;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEditor;
using UnityEditor.SceneManagement;
using Frunze;
using Frunze.Architecture;

public static class InstallArchitecture
{
    const string Folder="Assets/Frunze/Architecture/";
    const string Trim="Joinery and fittings";
    const string Glass="Exterior glazing";
    // CSV keeps this AgentScript independent of Unity's domain-registered
    // serialization types. Newly added ways need no row in this file.
    sealed class Anchor
    {
        public readonly int id;
        public readonly Vector3 position;
        readonly int vertices,indices;
        readonly uint finish,layout;
        readonly Vector3 size,shape;

        public Anchor(string row)
        {
            var fields=row.Split(',');
            float Read(int i)=>float.Parse(fields[i],CultureInfo.InvariantCulture);
            Vector3 Vector(int i)=>new Vector3(Read(i),Read(i+1),Read(i+2));
            id=int.Parse(fields[0]);
            position=Vector(1);
            vertices=int.Parse(fields[4]);
            indices=int.Parse(fields[5]);
            size=Vector(6);
            finish=uint.Parse(fields[9]);
            shape=Vector(10);
            layout=uint.Parse(fields[13]);
        }

        // Source positions are already relative to the importer's local
        // pivot. Allow roundoff in a coordinate change, preserve edits.
        public bool Matches(Mesh mesh)
        {
            if(mesh.vertexCount!=vertices || mesh.GetIndexCount(0)!=indices ||
               Vector3.Distance(mesh.bounds.size,size)>.003f) return false;
            uint signature=2166136261;
            foreach(var c in mesh.colors32){
                uint value=(uint)(c.r | c.g<<8 | c.b<<16 | c.a<<24);
                signature=unchecked((signature^value)*16777619);
            }
            if(signature!=finish) return false;
            uint topology=2166136261;
            foreach(var t in mesh.uv){
                topology=unchecked((topology^(uint)BitConverter.SingleToInt32Bits(t.x))*16777619);
                topology=unchecked((topology^(uint)BitConverter.SingleToInt32Bits(t.y))*16777619);
            }
            foreach(var i in mesh.GetIndices(0))
                topology=unchecked((topology^(uint)i)*16777619);
            if(topology!=layout)return false;
            var points=mesh.vertices;
            double x=0,y=0,z=0;
            for(int i=0;i<points.Length;i++){
                double weight=((i*13+7)%67-33)/33.0;
                x+=points[i].x*weight;
                y+=points[i].y*weight;
                z+=points[i].z*weight;
            }
            return Vector3.Distance(new Vector3((float)x,(float)y,(float)z),shape)<.025f;
        }
    }

    static T Load<T>(string name) where T:UnityEngine.Object =>
        AssetDatabase.LoadAssetAtPath<T>(Folder+name) ?? throw new InvalidOperationException("Missing "+name);

    static Texture2D Atlas(string name, bool singleChannel)
    {
        var importer=(TextureImporter)AssetImporter.GetAtPath(Folder+name);
        var type=singleChannel?TextureImporterType.SingleChannel:TextureImporterType.Default;
        if(importer.textureType!=type || importer.sRGBTexture || !importer.mipmapEnabled ||
           importer.wrapMode!=TextureWrapMode.Clamp || importer.filterMode!=FilterMode.Trilinear){
            importer.textureType=type;
            if(singleChannel){
                var settings=new TextureImporterSettings();
                importer.ReadTextureSettings(settings);
                settings.singleChannelComponent=TextureImporterSingleChannelComponent.Red;
                importer.SetTextureSettings(settings);
            }
            importer.sRGBTexture=false;
            importer.mipmapEnabled=true;
            importer.wrapMode=TextureWrapMode.Clamp;
            importer.filterMode=FilterMode.Trilinear;
            importer.textureCompression=singleChannel?TextureImporterCompression.Uncompressed:TextureImporterCompression.CompressedHQ;
            importer.SaveAndReimport();
        }
        return Load<Texture2D>(name);
    }

    static Material Finish(District d)
    {
        var shader=Load<Shader>("Envelope.shader");
        if (ShaderUtil.ShaderHasError(shader)) throw new InvalidOperationException("Architecture shader errors");
        string path=Folder+"Building fabric.mat";
        var mat=AssetDatabase.LoadAssetAtPath<Material>(path);
        if(!mat){
            mat=new Material(shader);
            AssetDatabase.CreateAsset(mat,path);
        }
        mat.shader=shader;
        foreach (var key in new[]{"_Layers","_Grain","_Horizon","_Branches","_Field","_Elevation","_Signs","_Windows"})
            mat.SetTexture(key,d.surfaces.GetTexture(key));
        foreach (var key in new[]{"_Solar","_ElevationUV","_Paint","_Gait"})
            mat.SetVector(key,d.surfaces.GetVector(key));
        foreach (var key in new[]{"_Warmth","_Haze","_Detail"})
            mat.SetFloat(key,d.surfaces.GetFloat(key));
        mat.enableInstancing=true;
        mat.SetTexture("_Rooms",Atlas("Curtains.png",false));
        mat.SetTexture("_Deck",Atlas("Deck.png",true));
        mat.SetTexture("_Panels",Atlas("Panels.png",false));
        mat.SetTexture("_Views",Load<Texture2DArray>("Reflections.frlayers"));
        if (!mat.GetTexture("_Views") || !mat.GetTexture("_Rooms")) throw new InvalidOperationException("Missing glass textures");
        EditorUtility.SetDirty(mat);
        return mat;
    }

    static Material Windows(Material source)
    {
        var shader=Load<Shader>("Storefront.shader");
        if (ShaderUtil.ShaderHasError(shader)) throw new InvalidOperationException("Storefront shader errors");
        string path=Folder+"Street glass.mat";
        var mat=AssetDatabase.LoadAssetAtPath<Material>(path);
        if(!mat){
            mat=new Material(shader);
            AssetDatabase.CreateAsset(mat,path);
        }
        mat.shader=shader;
        mat.enableInstancing=true;
        mat.SetTexture("_Views",Load<Texture2DArray>("Shopfront.frlayers"));
        foreach (var key in new[]{"_Layers","_Horizon"})
            mat.SetTexture(key,source.GetTexture(key));
        foreach (var key in new[]{"_Solar","_Paint","_Gait"})
            mat.SetVector(key,source.GetVector(key));
        foreach (var key in new[]{"_Warmth","_Haze","_Detail"})
            mat.SetFloat(key,source.GetFloat(key));
        EditorUtility.SetDirty(mat);
        return mat;
    }

    public static object Apply()
    {
        // Always start with the current survey, including newly added ways.
        // Never mutate a catalog imported from Blender.
        var source=AssetDatabase.LoadAssetAtPath<MeshCatalog>("Assets/Frunze/Survey/Architecture.frmesh");
        if(!source) throw new InvalidOperationException("Missing Survey/Architecture.frmesh");
        return Install((MeshCatalog.Part[])source.entries.Clone());
    }

    static object Install(MeshCatalog.Part[] parts)
    {
        var scene=UnityEngine.SceneManagement.SceneManager.GetActiveScene();
        if (EditorApplication.isPlayingOrWillChangePlaymode || scene.path!="Assets/Scenes/Frunze.unity")
            throw new InvalidOperationException("Open Frunze in Edit mode.");
        var district=scene.GetRootGameObjects().Select(o=>o.GetComponent<District>()).Single(d=>d);
        var addresses=district.GetComponentsInChildren<Address>(true).ToDictionary(a=>a.wayId);
        var replacements=Load<MeshCatalog>("Envelopes.frmesh").entries.ToDictionary(m=>m.key);
        var extras=Load<MeshCatalog>("Joinery.frmesh").entries.ToDictionary(m=>m.key);
        var frontages=Load<MeshCatalog>("Storefronts.frmesh").entries.ToDictionary(m=>m.key);
        var baseline=Load<TextAsset>("Anchors.csv").text.Trim().Split('\n')
            .Skip(1).Select(row=>new Anchor(row)).ToDictionary(a=>a.id);
        if (parts.Any(p=>!addresses.ContainsKey(int.Parse(p.key))))
            throw new InvalidOperationException("Run BuildWorld.Apply first to create the missing Address nodes.");
        var material=Finish(district);
        var glass=Windows(material);
        int upgraded=0,trimmed=0,glazed=0,addedTriangles=0;
        for(int i=0;i<parts.Length;i++){
            var original=parts[i];
            var id=int.Parse(original.key);
            var a=addresses[id];
            var child=a.transform.Find(Trim);
            var panes=a.transform.Find(Glass);
            bool activeTrim=false, activeGlass=false;
            if(replacements.TryGetValue(original.key,out var envelope)){
                var index=baseline[id];
                if(!index.Matches(original.mesh)){
                    Debug.LogWarning("Changed source mesh "+id+" retained. Re-bake the architecture pass to update its trim.");
                }else{
                    var offset=original.anchor-index.position;
                    envelope.anchor+=offset;
                    parts[i]=envelope;
                    addedTriangles+=(int)(envelope.mesh.GetIndexCount(0)/3)-(int)(original.mesh.GetIndexCount(0)/3);
                    upgraded++;
                    if(frontages.TryGetValue(original.key,out var windows)){
                        if(!panes){
                            panes=new GameObject(Glass,typeof(MeshFilter),typeof(MeshRenderer)).transform;
                            panes.SetParent(a.transform,false);
                        }
                        panes.gameObject.SetActive(true);
                        activeGlass=true;
                        panes.localPosition=windows.anchor+offset-envelope.anchor;
                        panes.GetComponent<MeshFilter>().sharedMesh=windows.mesh;
                        var r=panes.GetComponent<MeshRenderer>();
                        r.sharedMaterial=glass;
                        r.shadowCastingMode=ShadowCastingMode.Off;
                        r.receiveShadows=true;
                        r.lightProbeUsage=LightProbeUsage.Off;
                        r.reflectionProbeUsage=ReflectionProbeUsage.Off;
                        glazed++;
                    }
                    if(extras.TryGetValue(original.key,out var work)){
                        if(!child){
                            child=new GameObject(Trim,typeof(MeshFilter),typeof(MeshRenderer),typeof(LODGroup)).transform;
                            child.SetParent(a.transform,false);
                        }
                        child.gameObject.SetActive(true);
                        activeTrim=true;
                        child.localPosition=work.anchor+offset-envelope.anchor;
                        child.GetComponent<MeshFilter>().sharedMesh=work.mesh;
                        var r=child.GetComponent<MeshRenderer>();
                        r.sharedMaterial=material;
                        r.shadowCastingMode=ShadowCastingMode.Off;
                        r.receiveShadows=true;
                        r.lightProbeUsage=LightProbeUsage.Off;
                        r.reflectionProbeUsage=ReflectionProbeUsage.Off;
                        var lod=child.GetComponent<LODGroup>();
                        lod.SetLODs(new[]{new LOD(.4f,new Renderer[]{r})});
                        lod.RecalculateBounds();
                        lod.size=Mathf.Clamp(lod.size,32,80);
                        trimmed++;
                    }
                }
            }
            if(panes && !activeGlass)panes.gameObject.SetActive(false);
            if(child && !activeTrim)child.gameObject.SetActive(false);
            a.transform.localPosition=parts[i].anchor;
            a.GetComponent<MeshRenderer>().sharedMaterial=material;
            a.GetComponent<MeshFilter>().sharedMesh=parts[i].mesh;
            var collider=a.GetComponent<MeshCollider>();
            if(collider && collider.sharedMesh!=parts[i].mesh) collider.sharedMesh=parts[i].mesh;
        }
        string path=Folder+"Building catalog.asset";
        var installed=AssetDatabase.LoadAssetAtPath<MeshCatalog>(path);
        if(!installed){
            installed=ScriptableObject.CreateInstance<MeshCatalog>();
            AssetDatabase.CreateAsset(installed,path);
        }
        installed.entries=parts;
        EditorUtility.SetDirty(installed);
        district.architecture=installed;
        var lighting=district.GetComponent<BuildingLight>();
        if(!lighting) lighting=district.gameObject.AddComponent<BuildingLight>();
        lighting.envelope=material;
        lighting.storefront=glass;
        int fittings=Frunze.Editor.LightSurvey.Bake(lighting);
        EditorUtility.SetDirty(lighting);
        EditorUtility.SetDirty(district);
        AssetDatabase.SaveAssetIfDirty(material);
        AssetDatabase.SaveAssetIfDirty(glass);
        AssetDatabase.SaveAssetIfDirty(installed);
        EditorSceneManager.MarkSceneDirty(scene);
        return new{buildings=parts.Length,upgraded,trimmed,glazed,addedTriangles,fittings};
    }
}
