using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using static UnityEngine.Mathf;

namespace Frunze
{
    /// <summary>Infill the grass verge between a narrow carriageway and its
    /// shelter. Keep the original paved apron at the starting stop intact.</summary>
    internal sealed class BusPlatform : System.IDisposable
    {
        const float First=-8.55f,Last=5.18f,Edge=8.17f;
        readonly List<TransitStop> sites=new();
        readonly Pavement ground;
        Mesh deck;
        MeshRenderer display;

        public BusPlatform(List<TransitStop> stops,Pavement field)
        {
            ground=field;
            foreach(var stop in stops)
            {
                if(stop.kerb>Edge-1.2f || field.Sample(stop.World(new Vector2(0,stop.kerb+.87f))).g==0)continue;
                stop.platform=true;
                sites.Add(stop);
            }
        }

        public bool Contains(Vector2 point)
        {
            foreach(var stop in sites)
            {
                if((point-stop.shelter).sqrMagnitude>11*11)continue;
                var p=stop.Local(point);
                if(p.x>=First-.1f && p.x<=Last+.1f && p.y>=stop.kerb-.1f && p.y<=Edge+.1f)return true;
            }
            return false;
        }

        public static bool Supports(TransitStop s,Vector2 p)=>
            s.platform && p.x>=First && p.x<=Last && p.y>=s.kerb && p.y<Edge;

        // The verge is 70 mm high. Ease up onto the 128 mm pavement.
        public static float Height(float lateral)=>SmoothStep(.079f,.133f,InverseLerp(7.13f,7.63f,lateral));

        public void Show(Material material)
        {
            if(display || sites.Count==0)return;
            var p=new List<Vector3>();
            var colors=new List<Color32>();
            var uv=new List<Vector2>();
            var indices=new List<int>();
            void Quad(Vector3 a,Vector3 b,Vector3 c,Vector3 d,Color32 color)
            {
                int i=p.Count;
                p.Add(a);p.Add(b);p.Add(c);p.Add(d);
                for(int j=0;j<4;j++){colors.Add(color);uv.Add(Vector2.zero);}
                indices.Add(i);indices.Add(i+1);indices.Add(i+2);
                indices.Add(i);indices.Add(i+2);indices.Add(i+3);
            }
            var paving=new Color32(255,255,255,2);
            var fascia=new Color32(158,151,140,0);
            var band=new Color32(218,177,83,0);
            foreach(var stop in sites)
            {
                Vector3 Corner(float x,float t,float h=0)
                {
                    var q=stop.World(new Vector2(x,t));
                    return Survey.World(q,ground.Ground(q)+Height(t)+h);
                }
                float start=stop.kerb;
                float[] strips={start,start+.17f,start+.33f,6.45f,7.13f,7.38f,7.63f,Edge};
                for(int j=0;j<18;j++)
                {
                    float a=Lerp(First,Last,j/18f),b=Lerp(First,Last,(j+1)/18f);
                    for(int k=1;k<strips.Length;k++)
                    {
                        float l=strips[k-1],r=strips[k];
                        Quad(Corner(a,l),Corner(b,l),Corner(b,r),Corner(a,r),k==2?band:paving);
                        if(j==0)Quad(Corner(a,l),Corner(a,r),Corner(a,r,-.1f),Corner(a,l,-.1f),fascia);
                        if(j==17)Quad(Corner(b,r),Corner(b,l),Corner(b,l,-.1f),Corner(b,r,-.1f),fascia);
                    }
                    Quad(Corner(b,start),Corner(a,start),Corner(a,start,-.11f),Corner(b,start,-.11f),fascia);
                }
            }
            deck=new Mesh{name="Boarding aprons",hideFlags=HideFlags.DontSave};
            deck.SetVertices(p);deck.SetColors(colors);deck.SetUVs(0,uv);
            deck.SetTriangles(indices,0);
            deck.RecalculateNormals();
            deck.UploadMeshData(true);
            // Static scenery stays visible even when the player hides traffic.
            var obj=new GameObject("Boarding aprons"){hideFlags=HideFlags.HideAndDontSave};
            obj.AddComponent<MeshFilter>().sharedMesh=deck;
            display=obj.AddComponent<MeshRenderer>();
            display.sharedMaterial=material;
            display.shadowCastingMode=ShadowCastingMode.Off;
            display.lightProbeUsage=LightProbeUsage.Off;
            display.reflectionProbeUsage=ReflectionProbeUsage.Off;
        }

        public void Dispose()
        {
            if(display)
            {
                display.enabled=false;
                Object.Destroy(display.gameObject);
            }
            if(deck)Object.Destroy(deck);
        }
    }
}
