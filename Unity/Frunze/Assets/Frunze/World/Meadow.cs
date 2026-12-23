using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Frunze
{
    /// <summary>Small, reusable patches. Grass stays planted when the camera moves.</summary>
    internal sealed class Meadow
    {
        const int Step=6, Radius=3, Side=2*Radius+1;
        readonly District district;
        readonly System.Func<Vector2,bool> paved;
        readonly List<Vector3> vertex=new List<Vector3>(18000),normal=new List<Vector3>(18000);
        readonly List<Vector2> uv=new List<Vector2>(18000);
        readonly List<Color32> colors=new List<Color32>(18000);
        readonly List<int> index=new List<int>(18000);
        readonly Mesh[] tiles=new Mesh[Side*Side];
        readonly Vector2Int[] current=new Vector2Int[Side*Side];
        uint seed;
        float Next()
        {
            seed=unchecked(1664525u*seed+1013904223u);
            return (seed>>8)*(1f/16777216);
        }

        public Meadow(District d,System.Func<Vector2,bool> paved=null)
        {
            district=d;
            this.paved=paved;
        }

        void Populate(Mesh tile,int x,int y)
        {
            vertex.Clear();
            normal.Clear();
            uv.Clear();
            colors.Clear();
            index.Clear();
            var field=district.Terrain;
            var samples=field.ReadBatch();
            for(int i=x;i<x+Step;i++) for(int j=y;j<y+Step;j++)
            {
                var center=new Vector2(i+.5f,j+.5f);
                Color32 sample=samples.Read(center);
                bool wild=MapGeometry.Inside(center,district.Data.coop.p);
                if(!wild && sample.g==0) continue;
                seed=unchecked((uint)((i+7777)*65537 ^ (j-1243)*319311));
                float group=.5f+.22f*Mathf.Cos(i*.8f+j*.76f)+.23f*Mathf.Sin(i*2.3f-j*.19f);
                int density=wild?46:(int)(14+32*group);
                float extent=wild?2.7f:sample.r<205 && sample.g>15 ? 2.49f:1.07f;
                for(int g=0;g<density;g++)
                {
                    Vector2 p=new Vector2(i+Next(),j+Next());
                    if(samples.Read(p).g==0 || paved?.Invoke(p)==true) continue;
                    float k=Next();
                    float h=(.044f+.126f*k*k)*extent*(.832f+.29f*Mathf.Sin(p.x*1.22f+p.y*.84f)+.23f*Mathf.Sin(2.7f*p.y-p.x*.73f));
                    float b=Next(),a=Next()*2*Mathf.PI,width=(.8f+Next()*.62f)*(wild?1.5f:1);
                    Color32 tint=new Color32((byte)((wild?74:96)+57*b+25*group),(byte)(105+54*b+17*group),(byte)(36+40*b),17);
                    var root=Survey.World(p,field.Ground(p)+.056f);
                    for (int blade=0;blade<3;blade++)
                    {
                        float c=Mathf.Cos(a),s=Mathf.Sin(a);
                        float w=width*(blade==0?.013f:blade==1?.01f:.012f);
                        float length=h*(blade==0?.87f:blade==1?1:.64f);
                        var side=new Vector3(-s*w,0,c*w);
                        int first=vertex.Count;
                        vertex.Add(root-side);
                        vertex.Add(root+side);
                        vertex.Add(root+new Vector3(c*.048f*width,length,s*.048f*width));
                        for(int q=0;q<3;q++) {
                            colors.Add(tint);
                            normal.Add(Vector3.up);
                            index.Add(first+q);
                        }
                        uv.Add(Vector2.zero); uv.Add(Vector2.right); uv.Add(Vector2.up);
                        a+=2.094395f;
                    }
                }
            }
            tile.Clear();
            if(vertex.Count==0) return;
            tile.SetVertices(vertex);
            tile.SetColors(colors);
            tile.SetNormals(normal);
            tile.SetUVs(0,uv);
            tile.SetIndices(index,MeshTopology.Triangles,0,true);
        }

        public int Draw(Vector2 p,Material material)
        {
            var anchor=new Vector2Int(Mathf.FloorToInt(p.x/Step),Mathf.FloorToInt(p.y/Step));
            var settings=new RenderParams(material) {receiveShadows=true,shadowCastingMode=ShadowCastingMode.Off,lightProbeUsage=LightProbeUsage.Off};
            int count=0;
            for(int i=-Radius;i<=Radius;i++)for(int j=-Radius;j<=Radius;j++)
            {
                if(i*i+j*j>14) continue;
                var loc=anchor+new Vector2Int(i,j);
                int id=((loc.y%Side+Side)%Side)*Side+((loc.x%Side+Side)%Side);
                var tile=tiles[id];
                if(!tile || current[id]!=loc)
                {
                    if(!tile)
                    {
                        tile=tiles[id]=new Mesh{name="Roadside meadow",hideFlags=HideFlags.HideAndDontSave};
                        tile.MarkDynamic();
                    }
                    current[id]=loc;
                    Populate(tile,loc.x*Step,loc.y*Step);
                }
                if(tile.vertexCount==0) continue;
                count+=tile.vertexCount/9;
                settings.worldBounds=tile.bounds;
                Graphics.RenderMesh(settings,tile,0,Matrix4x4.identity);
            }
            return count;
        }

        public void Dispose()
        {
            foreach(var tile in tiles) if(tile)
            {
                if(Application.isPlaying)Object.Destroy(tile);
                else Object.DestroyImmediate(tile);
            }
        }
    }
}
