using System.Collections.Generic;
using UnityEngine;

namespace Frunze
{
    /// <summary>Continuous movement against the mapped footprints, walls, trees,
    /// local roof profiles and street furniture. All distances are metres.</summary>
    public sealed partial class ObstacleMap
    {
        public const float Radius=.34f;
        struct Block
        {
            public Vector2[] p;
            public Rect area;
            public bool open, border, absolute, river;
            public float radius, height;
            public Roof roof;
            public int Edges => open ? p.Length-1:p.Length;
        }
        public struct Span
        {
            public float floor,ceiling;
            public bool blocked;
        }

        readonly Pavement ground;
        readonly Vector2[] outline;
        internal Vector2[] Boundary=>outline;
        readonly Dictionary<int,List<Block>> cells=new Dictionary<int,List<Block>>();
        readonly Dictionary<int,List<Roof>> overhang=new Dictionary<int,List<Roof>>();
        readonly Dictionary<int,Roof> roofs=new Dictionary<int,Roof>();
        readonly Dictionary<int,float> caps=new Dictionary<int,float>();
        readonly List<Block> empty=new List<Block>();
        const float Tile=10;
        static int Cell(float a)=> Mathf.FloorToInt(a/Tile);
        static int Key(int i,int j)=> i*4096+j;
        static int Cell(Vector2 p)=>Key(Cell(p.x),Cell(p.y));

        static void Index<T>(Dictionary<int,List<T>> table,Rect b,T value)
        {
            int x1=Cell(b.xMax), y1=Cell(b.yMax);
            for(int i=Cell(b.xMin);i<=x1;i++)for(int j=Cell(b.yMin);j<=y1;j++)
            {
                int key=Key(i,j);
                if(!table.TryGetValue(key,out var list)) table[key]=list=new List<T>();
                list.Add(value);
            }
        }

        void Add(Vector2[] vertices,bool open=false,float radius=0,bool border=false,float height=2.15f,int building=0,bool river=false)
        {
            if(vertices.Length==0) return;
            Vector2 low=vertices[0],high=low;
            foreach(var p in vertices){low=Vector2.Min(low,p);high=Vector2.Max(high,p);}
            float pad=Radius+radius+.5f;
            var bounds=Rect.MinMaxRect(low.x-pad,low.y-pad,high.x+pad,high.y+pad);
            roofs.TryGetValue(building,out var roof);
            if(building!=0 && roof==null && caps.TryGetValue(building,out float cap)) height=cap;
            Index(cells,bounds,new Block{p=vertices,area=bounds,open=open,border=border,
                radius=radius,height=height,roof=roof,absolute=building!=0,river=river});
        }

        public ObstacleMap(District d)
        {
            d.ReadSurvey();
            ground=d.Terrain;
            var data=d.Data;
            outline=data.bounds.p;
            var source=new Dictionary<int,MeshCatalog.Part>();
            foreach(var part in d.architecture.entries) source.Add(int.Parse(part.key),part);
            foreach(var item in data.buildings)
            {
                var part=source[item.id];
                caps[item.id]=part.anchor.y+part.mesh.bounds.max.y;
                if(!item.near) continue;
                var roof=new Roof(part,item.baseHeight,item.walkDeck);
                roofs.Add(item.id,roof);
                Index(overhang,roof.area,roof);
            }
            for(int j=0;j<outline.Length;j++)Add(new[]{outline[j],outline[(j+1)%outline.Length]},true,0,true);
            foreach(var area in data.solids) Add(area.p,height:area.height,building:area.building);
            if(data.channels!=null)
                foreach(var polygon in data.channels) Add(polygon.p,river:true);
            foreach(var line in data.walls) Add(line.p,true,.06f);
            foreach(var item in CourtyardScene.Footprints) Add(item.p,height:item.height);
            foreach(var g in data.groups)
            {
                var spec=VehicleSpec.Of(g.key);
                if(spec.key!=null)
                {
                    // Replace the generic 4.55 m survey stall with the car's
                    // scaled body before computing walk routes or approaches.
                    // A first pickup now has the same clearance as a repark.
                    foreach(var car in g.items)
                    {
                        Vacate(car.Point,Bay(car.Point));
                        Park(spec.Bounds(car.Point,car.yaw,car.scale),spec.height*car.scale.y);
                    }
                    continue;
                }
                bool tree=g.key.StartsWith("Tree");
                float radius=0,height=3.25f;
                switch(g.key)
                {
                    case "Signal": radius=.19f; height=7.14f; break;
                    case "Crossing": case "Parking": radius=.08f; break;
                    case "Stop sign": radius=.11f; break;
                    case "Bin": radius=.24f; height=.84f; break;
                    case "Flag": radius=.09f; height=8.75f; break;
                    case "Dumpster": radius=.72f; height=1.58f; break;
                    case "Lot light": radius=.15f; height=10.7f; break;
                }
                if(!tree && radius==0) continue;
                foreach(var r in g.items)
                {
                    if(tree)
                    {
                        height=10*r.scale.y;
                        if(height<=2.9f) continue;
                        radius=.019f*height;
                    }
                    Add(new[]{r.Point},radius:radius,height:height);
                }
            }
        }

        public bool Inside(Vector2 p) => MapGeometry.Inside(p,outline);
        public float RoofTop(int way,Vector2 p) => roofs[way].Top(p);
        public bool RoofSpan(int way,Vector2 p,out float low,out float high) => roofs[way].Query(p,out low,out high);

        public Span Clearance(Vector2 p,float feet)
        {
            Span span=new Span{floor=float.NegativeInfinity,ceiling=float.PositiveInfinity};
            if(!overhang.TryGetValue(Cell(p),out var list)) return span;
            foreach(var roof in list)
            {
                if(!roof.Query(p,out float low,out float high)) continue;
                if(feet>=high-.29f) span.floor=Mathf.Max(span.floor,high);
                else if(low>=feet+1.755f) span.ceiling=Mathf.Min(span.ceiling,low);
                else if(feet>ground.Ground(p)+.38f) span.blocked=true;
            }
            return span;
        }

        List<Block> Near(Vector2 p) => cells.TryGetValue(Cell(p),out var list)?list:empty;
        float Ceiling(in Block b,Vector2 p)
        {
            if (b.border) return float.PositiveInfinity;
            if (b.roof!=null) return b.roof.Top(p);
            return b.absolute ? b.height : ground.Ground(p)+b.height;
        }

        static bool Overlaps(Vector2 p, in Block b, float pad)
        {
            if (!b.open && b.p.Length>2 && MapGeometry.Inside(p,b.p)) return true;
            float r=Radius+b.radius+pad;
            for(int j=0;j<b.Edges;j++)
                if(MapGeometry.DistanceVector(p,b.p[j],b.p[(j+1)%b.p.Length]).sqrMagnitude<r*r) return true;
            return false;
        }

        public bool OverWater(Vector2 p)
        {
            foreach(var b in Near(p))
                if(b.river && b.area.Contains(p) && Overlaps(p,b,-.003f)) return true;
            return false;
        }

        public float Support(Vector2 p)
        {
            float floor=float.NegativeInfinity;
            foreach(var b in Near(p))
                if(!b.border && !b.river && b.area.Contains(p) && Overlaps(p,b,-.003f))
                    floor=Mathf.Max(floor,Ceiling(b,p));
            return floor;
        }

        public bool Clear(Vector2 p,float pad=0,float feet=float.NegativeInfinity,bool flying=false)
        {
            if(!Inside(p))return false;
            bool walk=float.IsNegativeInfinity(feet);
            if(!walk && Clearance(p,feet).blocked)return false;
            foreach(var b in Near(p))
            {
                if(!b.area.Contains(p))continue;
                if(b.river ? flying : !walk && feet>=Ceiling(b,p)-.025f)continue;
                if(Overlaps(p,b,pad))return false;
            }
            return true;
        }

        public bool FindWalkable(Vector2 p,out Vector2 target,float range=12)
        {
            target=p;
            if(Clear(p,.2f))return true;
            for(float r=.5f;r<range;r+=.5f) for(int j=0;j<24;j++)
            {
                var q=p+Survey.Direction(-15*j)*r;
                if(Clear(q,.2f)){target=q;return true;}
            }
            return false;
        }

        public Vector2 Move(Vector2 p,Vector2 delta,float feet,out bool edge,bool flying=false)
        {
            edge=false;
            int steps=1+Mathf.FloorToInt(delta.magnitude/.155f);
            delta/=steps;
            for(int s=0;s<steps;s++)
            {
                var last=p;
                p+=delta;
                for(int n=0;n<4;n++)
                {
                    bool hit=false;
                    foreach(var b in Near(p))
                    {
                        if(!b.area.Contains(p) || (b.river ? flying : feet>=Ceiling(b,p)-.025f))continue;
                        float radius=Radius+b.radius;
                        for(int j=0;j<b.Edges;j++)
                        {
                            var v=MapGeometry.DistanceVector(p,b.p[j],b.p[(j+1)%b.p.Length]);
                            float d=v.magnitude;
                            if(d<radius && d>1e-6f)
                            {
                                hit=true;
                                edge|=b.border;
                                p+=v*((radius-d+.0005f)/d);
                            }
                        }
                    }
                    if(!hit)break;
                }
                if(!Clear(p,-.002f,feet,flying))p=last;
            }
            return p;
        }
    }
}
