using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using static UnityEngine.Mathf;

namespace Frunze
{
    /// <summary>Recessed arrival screen on a powered shelter. Reuse the
    /// vehicle display atlas and update only UVs. No individual dot meshes,
    /// canvases, camera, extra textures, wall clock or network requests.</summary>
    internal sealed class PlatformDisplay : System.IDisposable
    {
        // 24 × 32 glyph cells start at (784,258) in tools/bus_panels.py.
        const string Letters=" 0123456789:~-М.УЯРОСЛАВКДЬПЗТИЕГЖНФЫБХЦЧЪЙ";
        const int Width=18,Clock=Width*2,Count=Clock+5;
        readonly TransitStop station;
        readonly Matrix4x4 pose;
        readonly char[] text=new char[Count];
        readonly Vector2[] uv=new Vector2[4*Count];
        Mesh mesh;
        bool dirty;
        float stamp=-1;
        internal PlatformDisplay(TransitStop stop,Matrix4x4 matrix)
        {
            station=stop;
            pose=matrix;
        }

        void Create()
        {
            var vertices=new Vector3[Count*4];
            var normals=new Vector3[Count*4];
            var indices=new int[Count*6];
            var finish=new Color32[Count*4];
            for(int i=0;i<Count;i++)
            {
                bool clock=i>=Clock;
                float w=clock?.077f:.0563f;
                float h=clock?.1f:.109f;
                float x=clock?1.834f+(i-Clock-2)*w:1.5f+(i%Width-8.5f)*w;
                float y=clock?2.4195f:i>=Width?2.06f:2.2f;
                int v=4*i,k=6*i;
                for(int j=0;j<4;j++)
                {
                    vertices[v+j]=new Vector3(x+(j==0||j==3?-.5f:.5f)*w,y+(j<2?-.5f:.5f)*h,.742f);
                    normals[v+j]=Vector3.back;
                    finish[v+j]=new Color32(255,255,255,100);
                }
                indices[k]=indices[k+3]=v;
                indices[k+1]=indices[k+5]=v+2;
                indices[k+2]=v+1;
                indices[k+4]=v+3;
            }
            mesh=new Mesh{name=station.Name+" · Arrivals",hideFlags=HideFlags.DontSave};
            mesh.MarkDynamic();
            mesh.vertices=vertices;
            mesh.normals=normals;
            mesh.colors32=finish;
            mesh.triangles=indices;
            Write(0,Width,station.forward.y<0?"49 УЛ.ЯРОСЛАВСКАЯ":"49 15-Й МИКРОРАЙОН");
        }

        void Set(int i,char ch)
        {
            if(text[i]==ch)return;
            text[i]=ch;
            dirty=true;
            int k=Max(0,Letters.IndexOf(ch));
            float x=(784.5f+24*(k%10))/1024f,y=1-(258.5f+32*(k/10))/512f;
            uv[i*4]=new Vector2(x,y-31f/512);
            uv[i*4+1]=new Vector2(x+23f/1024,y-31f/512);
            uv[i*4+2]=new Vector2(x+23f/1024,y);
            uv[i*4+3]=new Vector2(x,y);
        }
        void Write(int offset,int length,string word)
        {
            int first=(length-word.Length)/2;
            for(int i=0;i<length;i++)Set(i+offset,i>=first && i-first<word.Length?word[i-first]:' ');
        }
        void Number(int index,int places,int n,bool pad=false)
        {
            for(int j=places-1;j>=0;j--,n/=10)
                Set(index+j,n!=0 || pad || j==places-1?(char)('0'+n%10):' ');
        }
        void Update(Traffic.Arrival bus,int minutes)
        {
            int h=minutes/60%24;
            Number(Clock,2,h,true);
            Set(Clock+2,':');
            Number(Clock+3,2,minutes%60,true);
            if(bus.state==Traffic.Phase.Running)
            {
                //  ПРИБ.~ 24 С   199 М
                const string label="ПРИБ.~";
                for(int i=0;i<label.Length;i++)Set(Width+i,label[i]);
                Number(Width+6,3,Min(999,bus.seconds));
                Set(Width+9,' ');
                Set(Width+10,'С');
                Set(Width+11,' ');
                Number(Width+12,4,RoundToInt(bus.metres));
                Set(Width+16,' ');
                Set(Width+17,'М');
            }
            else Write(Width,Width,bus.state switch
            {
                Traffic.Phase.Ready=>"ПРИБЫТИЕ",
                Traffic.Phase.Boarding=>"ПОСАДКА",
                Traffic.Phase.Closing=>"ОТПРАВЛЕНИЕ",
                Traffic.Phase.Delayed=>"ЗАДЕРЖКА",
                Traffic.Phase.Diverted=>"ОБЪЕЗД",
                _=>"НЕТ РЕЙСОВ"
            });
            if(!dirty)return;
            mesh.SetUVs(0,uv);
            dirty=false;
        }

        public void Show(Traffic flow,Vector2 eye,float seconds,int period,Material material)
        {
            if((eye-station.shelter).sqrMagnitude>55*55)return;
            if(!mesh)Create();
            if(stamp<0 || seconds<stamp || seconds-stamp>=.2f)
            {
                stamp=seconds;
                int start=period==0?9:period==1?14:18;
                Update(flow.Forecast(station),60*start+FloorToInt(seconds/60));
            }
            var settings=new RenderParams(material)
            {
                shadowCastingMode=ShadowCastingMode.Off,receiveShadows=false,
                lightProbeUsage=LightProbeUsage.Off,reflectionProbeUsage=ReflectionProbeUsage.Off,
                motionVectorMode=MotionVectorGenerationMode.ForceNoMotion,renderingLayerMask=1
            };
            Graphics.RenderMesh(settings,mesh,0,pose);
        }

        public void Dispose()
        {
            if(!mesh)return;
            if(Application.isPlaying)Object.Destroy(mesh);
            else Object.DestroyImmediate(mesh);
            mesh=null;
        }

        // The overlay inherits the exact position and height of the street
        // mesh. Avoid hardcoded coordinates or a dependency on survey order.
        public static List<PlatformDisplay> Locate(List<TransitStop> stops,District district)
        {
            var displays=new List<PlatformDisplay>(2);
            var field=district.Terrain;
            foreach(var group in district.Data.groups)
            {
                if(group.key!="Dyadkovo LED" && group.key!="Leskova LED")continue;
                foreach(var row in group.items)
                foreach(var s in stops)
                {
                    var p=row.Point;
                    if((s.shelter-p).sqrMagnitude>.01f)continue;
                    float z=field.Ground(p)+Max(0,field.Kerb(p)-.06f);
                    var model=Matrix4x4.TRS(Survey.World(p,z),Quaternion.Euler(0,row.yaw,0),row.scale);
                    displays.Add(new PlatformDisplay(s,model));
                    break;
                }
            }
            return displays;
        }
    }
}
