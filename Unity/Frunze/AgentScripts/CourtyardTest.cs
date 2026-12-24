// Run against the loaded Frunze scene in Edit mode and Play mode.
// Checks do not relocate the player, save the scene or alter the survey.
using System;
using System.Linq;
using System.Reflection;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Frunze;

public static class CourtyardTest
{
#pragma warning disable CS0649
    [Serializable] class Block {public string source;public Vector2[] p;public float height;}
    [Serializable] class Row {public string key;public float x,y,z,yaw,size,tall,range,begin;public bool world,shade,wear;}
    [Serializable] class Source {public string source;public float x,y,yaw;}
    [Serializable] class Plan {public Row[] rows;public Block[] blocks;public Source[] replaced;}
#pragma warning restore CS0649
    static void Check(bool value,string message)
    {
        if(!value)throw new InvalidOperationException(message);
    }
    static object Field(object what,string key)
    {
        var info=what.GetType().GetField(key,BindingFlags.Instance|BindingFlags.Public|BindingFlags.NonPublic);
        if(info==null)throw new Exception("Missing field "+key);
        return info.GetValue(what);
    }

    static Plan Decode(TextAsset input)
    {
        // Pipeline assemblies do not register nested data types with JsonUtility.
        // Localization includes another copy, so name the package assembly.
        var convert=Type.GetType("Newtonsoft.Json.JsonConvert, Newtonsoft.Json",true);
        var decode=convert.GetMethod("DeserializeObject",new[]{typeof(string),typeof(Type)});
        return (Plan)decode.Invoke(null,new object[]{input.text,typeof(Plan)});
    }

    // Upper bounds before frustum rejection. Includes everything behind the observer.
    public static object Budget()
    {
        var d=UnityEngine.Object.FindAnyObjectByType<District>();
        d.ReadSurvey();
        var byKey=Resources.Load<MeshCatalog>("FrunzeCourtyards").entries.ToDictionary(e=>e.key);
        var plan=Decode(Resources.Load<TextAsset>("FrunzeCourtyardsPlan"));
        var results=new List<object>();
        foreach(bool fine in new[]{true,false})
        foreach(var p in new[]{new Vector2(331,-120),new(330,-59),new(225,60),new(225,142),new(280,12),new(177,185),new(0,0)})
        {
            var camera=Survey.World(p,d.Terrain.Feet(p)+1.67f);
            int instances=0,batches=0,triangles=0,shadowTriangles=0;
            foreach(var set in plan.rows.GroupBy(r=>r.key))
            {
                var m=byKey[set.Key];
                var b=m.mesh.bounds;
                int count=0;
                foreach(var r in set)
                {
                    float range=r.range*(fine?1f:r.range<100?.64f:.81f);
                    var centre=r.world ? b.center+m.anchor : new Vector3(r.x,r.z,r.y);
                    float distance=Vector3.Distance(camera,centre);
                    float begin=r.begin*(fine?1f:r.begin<100?.64f:.81f);
                    if(distance>=begin && distance<range+(r.world?b.extents.magnitude:0))count++;
                }
                instances+=count;
                int capacity=set.First().world?1:32;
                batches+=(count+capacity-1)/capacity;
                int n=(int)m.mesh.GetIndexCount(0)*count/3;
                triangles+=n;
                if(set.First().shade)shadowTriangles+=n;
            }
            results.Add(new{fine,x=p.x,y=p.y,instances,batches,triangles,shadowTriangles});
        }
        return results;
    }

    // Developer handoff. Coordinates are actual Unity world metres. The
    // active render pass and simulation have no CSV or file dependency.
    public static object Anchors()
    {
        var d=UnityEngine.Object.FindAnyObjectByType<District>();
        d.ReadSurvey();
        var plan=Decode(Resources.Load<TextAsset>("FrunzeCourtyardsPlan"));
        var output=new List<string>{"kind,base_x,base_y,base_z,target_x,target_y,target_z,heading_degrees"};
        int seats=0,poles=0,equipment=0;
        float plinthError=0;
        foreach(var r in plan.rows)
        {
            bool seat=r.key=="Bench",lamp=r.key=="Lamp plinth";
            if(!seat && !lamp && !r.key.StartsWith("Tower 0") && !r.key.StartsWith("Tower 1")
                && r.key!="Double swing")continue;
            var pos=new Vector3(r.x,r.z,r.y);
            var q=Quaternion.Euler(0,r.yaw,0);
            string kind;
            Vector3 target;
            float heading;
            if(seat)
            {
                kind="seat";
                target=pos+q*new Vector3(0,.460f,-.006f);
                heading=r.yaw+180;seats++;
            }
            else if(lamp)
            {
                var lampRow=d.Data.groups.Single(g=>g.key=="Lamp").items.Single(a=>
                    Vector2.Distance(a.Point,Survey.Plan(pos))<.005f && Mathf.Abs(Mathf.DeltaAngle(a.yaw,r.yaw))<.02f);
                float height=d.Terrain.Ground(lampRow.Point)+Mathf.Max(0,d.Terrain.Kerb(lampRow.Point)-.06f);
                plinthError=Mathf.Max(plinthError,Mathf.Abs(height-pos.y));
                pos=Survey.World(lampRow.Point,height);
                kind="lamp";
                target=pos+Quaternion.Euler(0,lampRow.yaw,0)*new Vector3(1.35f,7.10f,0);
                heading=lampRow.yaw+90;poles++;
            }
            else
            {
                bool swing=r.key=="Double swing";
                kind=swing?"swing":"tower";
                target=pos+Vector3.up*(swing?.48f:1.26f);
                heading=r.yaw+(swing?180:-90);equipment++;
            }
            heading=Mathf.Repeat(heading,360);
            output.Add(FormattableString.Invariant($"{kind},{pos.x:F3},{pos.y:F3},{pos.z:F3},{target.x:F3},{target.y:F3},{target.z:F3},{heading:F3}"));
        }
        Check(seats==13 && poles==34 && equipment==8,"Survey anchor count");
        var path=System.IO.Path.Combine("CourtyardProof","anchors.csv");
        System.IO.Directory.CreateDirectory("CourtyardProof");
        System.IO.File.WriteAllLines(path,output);
        return new{path,seats,poles,equipment,plinthError};
    }

    public static object Run()
    {
        var d=UnityEngine.Object.FindAnyObjectByType<District>();
        var player=new Explorer(d);
        var street=d.GetComponent<StreetLife>();
        var obstacles=player.Obstacles;
        var graph=new FootpathAtlas(d.footpaths,obstacles);
        var library=Resources.Load<MeshCatalog>("FrunzeCourtyards");
        var material=Resources.Load<Material>("FrunzeCourtyardWear");
        var input=Resources.Load<TextAsset>("FrunzeCourtyardsPlan");
        Check(input && library && material && material.enableInstancing && material.GetTexture("_Layers"),"Missing yard resources");
        var plan=Decode(input);
        var byName=library.entries.ToDictionary(e=>e.key);
        var allowed=new HashSet<int>{0,5,7,8,9,10,13,17,19};
        int triangles=0,vertices=0,peak=0;
        foreach(var e in library.entries)
        {
            var m=e.mesh;
            Check(m && m.vertexCount>0 && m.subMeshCount==1 && m.colors32.All(c=>allowed.Contains(c.a)),e.key+" invalid mesh or surface code");
            Check(plan.rows.Any(r=>r.key==e.key),e.key+" unused");
            int n=(int)m.GetIndexCount(0)/3;
            peak=Math.Max(n,peak);triangles+=n;vertices+=m.vertexCount;
        }
        var bench=byName["Bench"];
        var lumber=bench.mesh.vertices.Select(v=>v+bench.anchor).Where(v=>Mathf.Abs(v.x)>.94f && v.y<.50f);
        Check(Mathf.Abs(lumber.Max(v=>v.y)-.46f)<.001f,"Seat surface elevation");
        foreach(var r in plan.rows)
        {
            Check(byName.ContainsKey(r.key)&& r.range>0 && r.size>0 && r.tall>0,r.key+" invalid plan");
            Check(r.wear==r.key.StartsWith("Wear "),r.key+" incompatible wear material");
            if(r.begin>0)Check(plan.rows.Count(o=>"Distant "+o.key==r.key && o.x==r.x && o.y==r.y &&
                o.z==r.z && o.yaw==r.yaw && o.range==r.begin)==1,r.key+" LOD gap");
        }

        var expected=new Dictionary<string,string>
        {
            ["Bench"]="Bench",["Bin"]="Bin",["Swings"]="Double swing",
            ["Climbing frame"]="Tower ",["Dumpster"]="Container"
        };
        var goals=new List<Vector2>{
            new(327.2f,-124.5f),new(327.5f,-112.3f),new(343,-111),new(345,-101.6f),
            new(333.6f,-55.7f),new(228.02f,12.16f),new(222.25f,143.63f),
            new(298,-117),new(233,61),new(313,24),new(177,185),new(280,-93)
        };
        var mismatch=new List<string>();
        bool play=Application.isPlaying;
        if(play)Check(Field(street,"courtyards")!=null,"No courtyard draw pass");
        int seats=0,bins=0,frames=0,swings=0,containers=0;
        float highest=0;
        foreach(var s in plan.replaced)
        {
            var p=new Vector2(s.x,s.y);
            var g=d.Data.groups.Single(g=>g.key==s.source);
            Check(g.items.Count(i=>Vector2.Distance(i.Point,p)<.005f && Mathf.Abs(Mathf.DeltaAngle(i.yaw,s.yaw))<.02f)==1,s.source+" survey changed "+p);
            var row=plan.rows.Single(r=>(r.key==expected[s.source] ||
                (s.source=="Climbing frame" && (r.key=="Tower 0" || r.key=="Tower 1"))) &&
                Vector2.Distance(p,new Vector2(r.x,r.y))<.005f && Mathf.Abs(Mathf.DeltaAngle(s.yaw,r.yaw))<.02f);
            float floor=d.Terrain.Feet(p);
            if(s.source=="Dumpster")
            {
                // Wheel slabs bridge changes in the terrain mask under the axle.
                var pad=byName["Wheel pad "+Mathf.RoundToInt(p.x)];
                float top=pad.anchor.y+pad.mesh.bounds.max.y;
                Check(top>=floor-.003f && top-floor<.156f,"Container slab mismatch "+p);
                floor=top+.011f;
            }
            var diff=Mathf.Abs(row.z-floor);
            highest=Mathf.Max(highest,diff);
            if(diff>.015f)mismatch.Add(s.source+" grade "+p+" "+diff);
            if(play)
            {
                // A source row must remain in the survey for simulation and
                // disappear from the ordinary street render list only.
                var band=((IEnumerable)Field(street,"scenery")).Cast<object>().Single(b=>(string)Field(b,"key")==s.source);
                foreach(object item in (IEnumerable)Field(band,"items"))
                    Check(Vector2.Distance((Vector2)Field(item,"p"),p)>.005f,s.source+" double drawn "+p);
            }
            switch(s.source)
            {
                case "Bench":
                    var facing=Quaternion.Euler(0,s.yaw,0)*Vector3.back;
                    var front=p+.92f*Survey.Plan(facing);
                    if(!obstacles.Clear(front,.03f))mismatch.Add("Blocked seat "+p);
                    else goals.Add(front);
                    seats++;break;
                case "Bin":bins++;break;
                case "Climbing frame":frames++;break;
                case "Swings":swings++;break;
                case "Dumpster":containers++;break;
            }
        }
        Check(seats==13 && bins==13 && frames==4 && swings==4 && containers==3,"Replacement counts");
        foreach(var b in plan.blocks)
        {
            var p=b.p.Aggregate(Vector2.zero,(s,v)=>s+v)/b.p.Length;
            Check(!obstacles.Clear(p) && obstacles.Support(p)>=d.Terrain.Ground(p)+b.height-.003f,b.source+" missing collision at "+p);
        }
        var line=new List<Vector2>();
        float drift=0,snap=0,len=0;
        int routes=0,links=0;
        foreach(var target in goals)
        {
            var start=target.y<0 ? new Vector2(233,61):new Vector2(331,-120);
            if(!obstacles.Clear(target)|| !graph.Pin(target,out var goal) || !graph.Path(start,goal,line) || line.Count<2)
            {
                mismatch.Add("Unreachable "+target);continue;
            }
            snap=Mathf.Max(snap,Vector2.Distance(goal,target));
            routes++;
            for(int j=1;j<line.Count;j++)
            {
                var a=line[j-1];var b=line[j];
                var actual=obstacles.Move(a,b-a,float.NegativeInfinity,out _);
                float error=Vector2.Distance(actual,b);
                if(error>.022f)mismatch.Add("Collision "+a+" to "+b);
                drift=Mathf.Max(drift,error);links++;len+=Vector2.Distance(a,b);
            }
        }
        Check(mismatch.Count==0,string.Join(" | ",mismatch));
        Check(snap<1.1f && routes==25 && plan.blocks.Length==48,"Footprint or route count");
        return new{play,meshes=byName.Count,rows=plan.rows.Length,triangles,vertices,peak,blocks=plan.blocks.Length,
            seats,bins,frames,swings,containers,highest,routes,links,len,drift,snap,mismatch};
    }
}
