using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using static UnityEngine.Mathf;

namespace Frunze
{
    /// <summary>
    /// Project the existing street fittings onto a single ground-light field.
    /// R,G hold warm and neutral irradiance. B,A hold its incoming horizontal
    /// direction, so a wall facing away from the street stays in shadow.
    /// Nothing is saved to the scene and no light needs a shadow camera.
    /// </summary>
    internal sealed class StreetLights
    {
        const int Size=1536;
        const float Span=1152;
        const float Step=Span/Size;
        static readonly int Field=Shader.PropertyToID("_FrunzePools");
        static readonly int Porches=Shader.PropertyToID("_FrunzeEntries");
        readonly Texture2D pools,porches;
        readonly Mesh optics;
        readonly Material material;
        readonly GameObject holder;
        public int LampCount {get;private set;}

        public StreetLights(District district)
        {
            var map=new Color32[Size*Size];
            var points=new List<Vector3>(1200);
            var colors=new List<Color32>(1200);
            var corners=new List<Vector2>(1200);
            var faces=new List<int>(1800);
            void Lamp(Vector3 position,Color32 color)
            {
                int i=points.Count;
                for(int v=0;v<4;v++)
                {
                    points.Add(position);
                    colors.Add(color);
                    corners.Add(new Vector2((v==1||v==2)?1:-1,(v>=2)?1:-1));
                }
                faces.Add(i);faces.Add(i+1);faces.Add(i+2);
                faces.Add(i);faces.Add(i+2);faces.Add(i+3);
                LampCount++;
            }
            var ground=district.Terrain;
            foreach(var group in district.Data.groups)
            {
                bool avenue=group.key=="Twin light",lot=group.key=="Lot light";
                if(group.key=="Dyadkovo stop"||group.key=="Leskova stop")
                {
                    foreach(var stop in group.items)
                        Pool(map,stop.Point,4.2f,.28f,.19f);
                    continue;
                }
                if(!avenue && !lot && group.key!="Lamp")continue;
                foreach(var item in group.items)
                {
                    Vector2 foot=item.Point;
                    float baseHeight=ground.Ground(foot)+Max(0,ground.Kerb(foot)-.06f);
                    float height=(avenue||lot?10.3f:6.7f)+.314f;
                    var reach=Survey.Direction(item.yaw)*(avenue?3.85f:1.35f)*item.scale.x;
                    // These offsets are relative to the underside of the fittings
                    // modelled in tools/props.py. Twin poles have two real heads.
                    for(int side=1;side>=(avenue||lot?-1:1);side-=2)
                    {
                        Vector2 position=foot+reach*side;
                        float kelvin=lot?.08f:avenue?.6f:.87f+.12f*Sin(foot.x*.24f);
                        var color=Color.Lerp(new Color(.92f,.96f,1),new Color(1,.69f,.38f),kelvin);
                        Lamp(Survey.World(position,baseHeight+height*item.scale.y),color);
                        Pool(map,position,avenue?13.8f:lot?11.5f:8.85f,avenue?.69f:lot?.56f:.93f,kelvin);
                    }
                }
            }
            var buildings=district.GetComponent<Architecture.BuildingLight>();
            porches=Entrances(buildings?buildings.fittings:null);
            Shader.SetGlobalTexture(Porches,porches);
            pools=new Texture2D(Size,Size,TextureFormat.RGBA32,false,true) {
                name="Street lamp irradiance",wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Bilinear,
                hideFlags=HideFlags.DontSave
            };
            pools.SetPixelData(map,0);
            pools.Apply(false,true);
            Shader.SetGlobalTexture(Field,pools);
            optics=new Mesh {name="Street lamp lenses",hideFlags=HideFlags.DontSave};
            optics.SetVertices(points);
            optics.SetColors(colors);
            optics.SetUVs(0,corners);
            optics.SetTriangles(faces,0);
            optics.bounds=new Bounds(Vector3.zero,new Vector3(Span+16,180,Span+16));
            optics.UploadMeshData(true);
            material=new Material(Resources.Load<Shader>("Frunze/LampGlass")) {
                name="Lamp glass",hideFlags=HideFlags.DontSave
            };
            holder=new GameObject("Street lamp lenses",typeof(MeshFilter),typeof(MeshRenderer));
            holder.hideFlags=HideFlags.DontSave;
            holder.transform.SetParent(district.transform,true);
            holder.GetComponent<MeshFilter>().sharedMesh=optics;
            var renderer=holder.GetComponent<MeshRenderer>();
            renderer.sharedMaterial=material;
            renderer.shadowCastingMode=ShadowCastingMode.Off;
            renderer.receiveShadows=false;
            renderer.lightProbeUsage=LightProbeUsage.Off;
            renderer.reflectionProbeUsage=ReflectionProbeUsage.Off;
            renderer.motionVectorGenerationMode=MotionVectorGenerationMode.ForceNoMotion;
        }

        // Smaller lights need their own height cue. Pack their position
        // relative to the sample into RGB and the falloff into A.
        static Texture2D Entrances(Vector4[] lamps)
        {
            const int size=1024;
            const float span=1024;
            var image=new Texture2D(size,size,TextureFormat.RGBA32,false,true) {
                name="Shop and entrance lights",hideFlags=HideFlags.DontSave,
                wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Bilinear
            };
            var map=new Color32[size*size];
            if(lamps!=null)foreach(var v in lamps)
            {
                int ix=FloorToInt(v.x+size*.5f),iy=FloorToInt(v.y+size*.5f);
                for(int y=Max(0,iy-9);y<Min(size,iy+10);y++)
                for(int x=Max(0,ix-9);x<Min(size,ix+10);x++)
                {
                    float u=v.x+span*.5f-x-.5f,w=v.y+span*.5f-y-.5f;
                    float d2=u*u+w*w;
                    if(d2>81)continue;
                    float spread=v.w<1?18:8.5f;
                    float power=Clamp01(1.54f-.019f*d2)*v.w/(1+d2/spread);
                    int i=y*size+x;
                    Color old=map[i];
                    float total=old.a+power;
                    var value=new Color(.5f+u/18,.5f+w/18,v.z/8f,0);
                    Color next=Color.Lerp(old,value,power/Max(.0001f,total));
                    next.a=Min(1,total);
                    map[i]=next;
                }
            }
            image.SetPixelData(map,0);
            image.Apply(false,true);
            return image;
        }

        static void Pool(Color32[] map,Vector2 position,float radius,float strength,float warm)
        {
            const float unit=1.65f/255;
            int x0=Max(0,FloorToInt((position.x-radius*2)/Step+Size*.5f));
            int y0=Max(0,FloorToInt((position.y-radius*2)/Step+Size*.5f));
            int x1=Min(Size,CeilToInt((position.x+radius*2)/Step+Size*.5f));
            int y1=Min(Size,CeilToInt((position.y+radius*2)/Step+Size*.5f));
            for(int y=y0;y<y1;y++)
            for(int x=x0;x<x1;x++)
            {
                float u=(position.x-(x+.5f-Size*.5f)*Step)/radius;
                float v=(position.y-(y+.5f-Size*.5f)*Step)/radius;
                float d2=u*u+v*v;
                if(d2>=4)continue;
                float a=1/(1+1.37f*d2),skirt=Clamp01(1.68f-.42f*d2);
                float illuminance=strength*skirt*a*Sqrt(a);
                int j=y*Size+x;
                Color32 s=map[j];
                float before=(s.r+s.g)*unit,inv=1/(before+illuminance);
                float incoming=illuminance/Sqrt(.51f+d2);
                float m=(s.b-127.5f)*before;
                float n=(s.a-127.5f)*before;
                map[j]=new Color32(
                    (byte)Min(255,s.r+RoundToInt(warm*illuminance/unit)),
                    (byte)Min(255,s.g+RoundToInt((1-warm)*illuminance/unit)),
                    (byte)Clamp(RoundToInt(127.5f+(m+127.5f*u*incoming)*inv),0,255),
                    (byte)Clamp(RoundToInt(127.5f+(n+127.5f*v*incoming)*inv),0,255));
            }
        }
        public void Switch(bool on)
        {
            if(holder.activeSelf!=on)holder.SetActive(on);
        }
        public void Dispose()
        {
            Shader.SetGlobalTexture(Field,null);
            Shader.SetGlobalTexture(Porches,null);
            Object.Destroy(porches);
            Object.Destroy(holder);Object.Destroy(material);
            Object.Destroy(optics);Object.Destroy(pools);
        }
    }
}
