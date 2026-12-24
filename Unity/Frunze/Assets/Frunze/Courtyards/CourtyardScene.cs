using System;
using System.Collections.Generic;
using UnityEngine;

namespace Frunze
{
    /// <summary>Grade-matched yard kit. The street survey stays intact for
    /// seating, lights, traffic, residents, collisions and source inspection.
    /// Only the render pass skips the specific original instances listed here.</summary>
    [Unity.Scripting.LifecycleManagement.AutoStaticsCleanup]
    internal sealed partial class CourtyardScene
    {
        // Fields assigned by Unity's JSON deserializer.
#pragma warning disable CS0649
        [Serializable] internal sealed class Block
        {
            public string source;
            public Vector2[] p;
            public float height;
        }

        [Serializable] sealed class Row
        {
            public string key;
            public float x,y,z,yaw,size,tall,range,begin;
            public bool world,shade,wear;
        }
        [Serializable] sealed class Replacement
        {
            public string source;
            public float x,y,yaw;
        }
        [Serializable] sealed class Plan
        {
            public Row[] rows;
            public Replacement[] replaced;
            public Block[] blocks;
        }
#pragma warning restore CS0649
        struct Pose
        {
            internal Vector3 center;
            internal float radius;
            internal Matrix4x4 matrix;
        }
        sealed class Set
        {
            internal StreetBatch batch;
            internal readonly List<Pose> poses=new();
            internal float range,begin;
            internal bool wear;
        }
        static Plan plan;
        static MeshCatalog models;
        static TextAsset file;
        static bool Load()
        {
            if(plan!=null && models && file)return true;
            file=Resources.Load<TextAsset>("FrunzeCourtyardsPlan");
            models=Resources.Load<MeshCatalog>("FrunzeCourtyards");
            if(!file || !models)return false;
            plan=JsonUtility.FromJson<Plan>(file.text);
            return plan!=null;
        }

        internal static Block[] Footprints=>Load()?plan.blocks:Array.Empty<Block>();
        internal static CourtyardScene Read()=>Load()?new CourtyardScene():null;

        readonly Dictionary<string,List<Replacement>> replaced=new();
        readonly List<Set> groups=new();
        readonly Material wear=Resources.Load<Material>("FrunzeCourtyardWear");
        Vector3 last=Vector3.positiveInfinity;
        bool oldFine;

        CourtyardScene()
        {
            foreach(var item in plan.replaced)
            {
                if(!replaced.TryGetValue(item.source,out var list))
                    replaced[item.source]=list=new List<Replacement>();
                list.Add(item);
            }
            var parts=new Dictionary<string,MeshCatalog.Part>();
            foreach(var mesh in models.entries)parts.Add(mesh.key,mesh);
            var lookup=new Dictionary<string,Set>();
            foreach(var row in plan.rows)
            {
                var part=parts[row.key];
                if(!lookup.TryGetValue(row.key,out var set))
                {
                    set=new Set
                    {
                        batch=new StreetBatch(part.mesh,row.shade,false,row.world?1:32),
                        range=row.range,begin=row.begin,wear=row.wear
                    };
                    groups.Add(set);
                    lookup.Add(row.key,set);
                }
                // The project importer puts every non-Street mesh on a local
                // pivot. Reapply it before orienting the kit in survey space.
                var m=Matrix4x4.Translate(part.anchor);
                if(!row.world)m=Matrix4x4.TRS(new Vector3(row.x,row.z,row.y),
                    Quaternion.Euler(0,row.yaw,0),new Vector3(row.size,row.tall,row.size))*m;
                var b=part.mesh.bounds;
                // At a level transition both versions must test the exact
                // same anchor, even when their bounds differ by a few cm.
                set.poses.Add(new Pose
                {
                    center=row.world?m.MultiplyPoint3x4(b.center):new Vector3(row.x,row.z,row.y),
                    matrix=m,radius=row.world?b.extents.magnitude:0
                });
            }
        }

        internal bool Replaces(string key,in Survey.Item item)
        {
            if(replaced.TryGetValue(key,out var rows))
                foreach(var target in rows)
                    if(Mathf.Abs(target.x-item.x)<.005f && Mathf.Abs(target.y-item.y)<.005f
                       && Mathf.Abs(Mathf.DeltaAngle(target.yaw,item.yaw))<.02f)return true;
            return false;
        }

        internal void Draw(Vector3 camera,bool fine,Material surfaces)
        {
            bool refresh=(camera-last).sqrMagnitude>4 || fine!=oldFine;
            foreach(var set in groups)
            {
                if(refresh)
                {
                    set.batch.Clear();
                    // Keep furniture silhouettes in fast mode, drop fine trim
                    // sooner. Use actual 3D distance when flying over a square.
                    float Scaled(float d)=>fine?d:d*(d<100?.64f:.81f);
                    float range=Scaled(set.range),begin=Scaled(set.begin);
                    foreach(var item in set.poses)
                    {
                        float r=range+item.radius, sqr=(item.center-camera).sqrMagnitude;
                        if(sqr>=begin*begin && sqr<r*r)
                            set.batch.Add(item.matrix,Vector4.one);
                    }
                }
                if(!set.wear || wear)set.batch.Submit(set.wear ? wear : surfaces);
            }
            if(refresh){last=camera;oldFine=fine;}
        }
    }
}
