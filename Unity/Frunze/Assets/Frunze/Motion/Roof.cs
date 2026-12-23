using System.Collections.Generic;
using UnityEngine;

namespace Frunze
{
    /// <summary>Vertical span of modelled surfaces. Allows walking below an awning
    /// and landing above it, including split-height blocks and roof parapets.</summary>
    internal sealed class Roof
    {
        struct Face
        {
            public Vector3 a,u,v;
            public float inverse;
        }
        const float Grid=4;
        readonly Dictionary<int,List<Face>> cells=new Dictionary<int,List<Face>>();
        readonly float deck, fallback;
        public readonly Rect area;
        static int Key(int x,int y) => x*4096+y;

        public Roof(MeshCatalog.Part part,float baseHeight,float walkDeck)
        {
            var mesh=part.mesh;
            var vertices=mesh.vertices;
            var indices=mesh.triangles;
            var bounds=mesh.bounds;
            area=Rect.MinMaxRect(bounds.min.x+part.anchor.x,bounds.min.z+part.anchor.z,
                                 bounds.max.x+part.anchor.x,bounds.max.z+part.anchor.z);
            // A kiosk or covered stall can be shorter than the clearance
            // used for normal façades. Keep its real top and parapet faces.
            float top=bounds.max.y+part.anchor.y;
            // A raised entrance deck is already represented by tread solids.
            // Exclude the nosings from the overhead query, including at
            // Frunze 45 where the landing is above ordinary head height.
            deck=Mathf.Min(baseHeight+Mathf.Max(2.2f,walkDeck+.055f),top-.38f);
            float largest=0,level=Mathf.Min(baseHeight+2.5f,top);
            for(int i=0;i<indices.Length;i+=3)
            {
                var a=vertices[indices[i]]+part.anchor;
                var b=vertices[indices[i+1]]+part.anchor;
                var c=vertices[indices[i+2]]+part.anchor;
                var u=b-a;
                var v=c-a;
                float det=u.x*v.z-u.z*v.x;
                if(Mathf.Abs(det)<.007f || Mathf.Max(a.y,Mathf.Max(b.y,c.y))<deck) continue;
                if(Mathf.Abs(det)>largest)
                {
                    largest=Mathf.Abs(det);
                    level=(a.y+b.y+c.y)/3;
                }
                var face=new Face {a=a,u=u,v=v,inverse=1/det};
                var min=Vector3.Min(a,Vector3.Min(b,c))/Grid;
                var max=Vector3.Max(a,Vector3.Max(b,c))/Grid;
                for(int x=Mathf.FloorToInt(min.x);x<=max.x;x++)for(int y=Mathf.FloorToInt(min.z);y<=max.z;y++)
                {
                    int key=Key(x,y);
                    if(!cells.TryGetValue(key,out var bin)) cells[key]=bin=new List<Face>();
                    bin.Add(face);
                }
            }
            fallback=Mathf.Min(top,Mathf.Max(baseHeight+2.5f,level));
        }

        public bool Query(Vector2 point,out float low,out float high)
        {
            high=float.NegativeInfinity;
            low=float.PositiveInfinity;
            int key=Key(Mathf.FloorToInt(point.x/Grid),Mathf.FloorToInt(point.y/Grid));
            if(!cells.TryGetValue(key,out var faces)) return false;
            foreach(var f in faces)
            {
                float dx=point.x-f.a.x,dz=point.y-f.a.z;
                float b=(dx*f.v.z-dz*f.v.x)*f.inverse,c=(f.u.x*dz-f.u.z*dx)*f.inverse;
                if(b<-.00001f || c<-.00001f || b+c>1.00001f) continue;
                float y=f.a.y+b*f.u.y+c*f.v.y;
                low=Mathf.Min(low,y);
                high=Mathf.Max(high,y);
            }
            return low<=high;
        }

        public float Top(Vector2 p) => Query(p,out _,out var h) && h>=deck?h:fallback;
    }
}
