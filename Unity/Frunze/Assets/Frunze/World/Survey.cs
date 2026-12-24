using System;
using System.IO;
using System.IO.Compression;
using System.Text;
using UnityEngine;

namespace Frunze
{
    /// <summary>Geographic contract shared with the web game and the Blender bake.</summary>
    [Serializable] public sealed class Survey
    {
        public double lat, lon;
        public Vector2 scale;
        public Grid relief;
        public Shape bounds, coop;
        public Shape[] routes, walks, crossings, roads, solids, walls, channels;
        public Building[] buildings;
        public Group[] groups;
        public Stop[] landmarks, views;
        [NonSerialized] Stop[] destinations;
        public Stop[] Destinations=>destinations??=Outings.With(landmarks);
        public Departure[] departures;

        [Serializable] public class Departure
        {
            public Vector2 origin,target;
            public float angle,axle,step,end;
            public string model,orders;
        }

        [Serializable] public class Grid
        {
            public int n, step, offset, datum;
            public int[] mm;
            // Same diagonal as the triangles in Ground.frmesh. The elevation
            // texture is a low-precision copy for shading only.
            public float Ground(Vector2 p)
            {
                float x = Mathf.Clamp((p.x+offset)/step, 0, n-1);
                float y = Mathf.Clamp((p.y+offset)/step, 0, n-1);
                int i = Mathf.Min(n-2,(int)x), j = Mathf.Min(n-2,(int)y), k = i+j*n;
                float u=x-i, v=y-j;
                return .001f*((1-Mathf.Max(u,v))*mm[k] + Mathf.Abs(u-v)*mm[k+(u>v?1:n)] + Mathf.Min(u,v)*mm[k+n+1]);
            }
        }
        [Serializable] public class Shape
        {
            public Vector2[] p;
            public int building;
            public float height,width;
            public string label;
        }
        [Serializable] public class Building
        {
            public int id, levels;
            public string title;
            public bool near;
            public float baseHeight,walkDeck;
            public Shape outline;
            public Shape[] holes;
        }
        [Serializable] public class Group
        {
            public string key;
            public Item[] items;
        }
        [Serializable] public struct Item
        {
            public float x, y, yaw;
            public Vector3 scale;
            public int tint;
            public Vector2 Point => new Vector2(x,y);
            public Vector4 Color => new Vector4((tint>>16)/255f, ((tint>>8)&255)/255f, (tint&255)/255f, 1);
        }
        [Serializable] public class Stop
        {
            public string name, label, icon, detail, url, provider, kind;
            public int year;
            public float x, y, pitch, heading, agl;
            public Vector2 Point => new Vector2(x,y);
        }

        public static GZipStream Open(TextAsset file)
        {
            return new GZipStream(new MemoryStream(file.bytes,false), CompressionMode.Decompress);
        }

        public static Survey Read(TextAsset file)
        {
            using var gzip = Open(file);
            using var reader = new StreamReader(gzip,Encoding.UTF8);
            var s = JsonUtility.FromJson<Survey>(reader.ReadToEnd());
            if (s == null || s.relief.mm.Length != s.relief.n*s.relief.n || s.bounds.p.Length<3)
                throw new InvalidDataException("District survey is incomplete");
            return s;
        }

        public Vector2 ToMetres(double latitude, double longitude) =>
            new Vector2((float)((longitude-lon)*scale.x), (float)((latitude-lat)*scale.y));
        public double Latitude(Vector2 p) => lat + (double)p.y/scale.y;
        public double Longitude(Vector2 p) => lon + (double)p.x/scale.x;

        public static Vector3 World(Vector2 p, float height) => new Vector3(p.x,height,p.y);
        public static Vector2 Plan(Vector3 p) => new Vector2(p.x,p.z);
        public static Vector2 Direction(float yaw)
        {
            float angle = yaw*Mathf.Deg2Rad;
            return new Vector2(Mathf.Cos(angle),-Mathf.Sin(angle));
        }
        public static float Yaw(Vector2 v) => -Mathf.Atan2(v.y,v.x)*Mathf.Rad2Deg;
    }

    public sealed class Pavement
    {
        readonly Texture2D field;
        readonly Survey.Grid grid;

        // Texture2D owns this memory and reimport can replace it. A batch
        // is a stack-only borrow for one synchronous loop (e.g. a grass tile).
        public readonly ref struct Samples
        {
            readonly int n;
            readonly Unity.Collections.NativeArray<Color32> mask;
            public Samples(Texture2D field)
            {
                n=field.width;
                mask=field.GetPixelData<Color32>(0);
            }
            public Color32 Read(Vector2 p)
            {
                int x=Mathf.Clamp(Mathf.FloorToInt(n*(.5f+p.x/1120)),0,n-1);
                int y=Mathf.Clamp(Mathf.FloorToInt(n*(.5f-p.y/1120)),0,n-1);
                return mask[x+n*(n-1-y)];
            }
        }

        public Pavement(Survey.Grid grid, Texture2D field)
        {
            this.grid = grid;
            this.field = field;
            if (field.height!=field.width || field.format!=TextureFormat.RGBA32 || !field.isReadable)
                throw new InvalidDataException("Import field.png with the uncompressed RGBA survey preset");
        }
        public Samples ReadBatch()=>new Samples(field);
        public Color32 Sample(Vector2 p)=>ReadBatch().Read(p);
        public float Ground(Vector2 p) => grid.Ground(p);
        public float Kerb(Vector2 p) => Sample(p).b*.000502f;
        public float Feet(Vector2 p) => Ground(p) + Kerb(p);
        public Quaternion Grade(Vector2 p, float yaw)
        {
            var forward = Survey.Direction(yaw);
            var left = new Vector2(-forward.y,forward.x);
            float a = .5f*(Ground(p+forward)-Ground(p-forward));
            float b = .5f*(Ground(p+left)-Ground(p-left));
            var up = Vector3.Cross(Survey.World(left,b),Survey.World(forward,a)).normalized;
            return Quaternion.LookRotation(Survey.World(left,b),up);
        }
    }
}
