using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Frunze
{
    /// <summary>Near variant of the district bus. The four leaves and the
    /// light clusters use shared instanced meshes, with no per-bus GameObjects.</summary>
    internal sealed partial class BusBody : System.IDisposable
    {
        public const float Entry=4.415f,Exit=-.35f,Floor=.355f,Kneel=.057f;
        const float Jamb=.70f;
        const int Paint=0xecc52f,Seal=0x262a2b,Rail=0xf1bb43;
        readonly Mesh[] parts=new Mesh[7];
        readonly StreetBatch[] batches=new StreetBatch[7];

        public BusBody(Mesh bus)
        {
            var body=new Builder();
            var glass=new Builder();
            var doorGlass=new Builder();
            var wheels=new Builder();
            body.CopyShell(bus,wheels);
            Wheels(wheels);
            Fittings(body);
            Coach(body,glass);
            Side(body,glass,-5.37f,5.37f,1);
            Side(body,glass,-5.37f,Exit-Jamb,-1);
            Side(body,glass,Exit+Jamb,Entry-Jamb,-1);
            Side(body,glass,Entry+Jamb,5.37f,-1);
            body.Box(0,.327f,0,10.72f,.056f,2.45f,0x585b5a);
            body.Box(0,.251f,0,10.02f,.116f,1.98f,0x2d3033);
            body.Box(0,2.329f,.17f,10.57f,.046f,.046f,Rail);
            body.Box(0,.748f,1.125f,10.69f,.784f,.067f,0x6d7172);
            body.Box(0,2.735f,0,10.63f,.105f,2.22f,0xaea99a);
            for(int i=0;i<2;i++)
            {
                float x=i==0?Entry:Exit;
                body.Box(x,2.824f,-1.194f,2*Jamb,.332f,.062f,Paint,13);
                body.Box(x,2.632f,-1.227f,2*Jamb,.064f,.138f,Seal);
                body.Box(x,.345f,-1.207f,2*Jamb,.033f,.154f,Rail);
                body.Box(x,.35f,-.942f,2*Jamb,.014f,.353f,0x363d3f);
                for(int j=0;j<4;j++)body.Box(x,.357f,-1.076f+j*.08f,1.307f,.006f,.022f,0x6b7272);
                body.Box(x,.337f,-1.284f,1.324f,.026f,.012f,0xfbe291);
                body.Box(x,2.509f,-.418f,1.32f,.044f,.052f,Rail);
                body.Box(x+.65f,1.614f,-.435f,.148f,.213f,.104f,0x4c5557);
                body.Box(x+.65f,1.65f,-.489f,.116f,.074f,.01f,0x91bb8b,16);
                body.Box(x,2.573f,-.59f,.75f,.035f,.13f,0xffe9b4,16);
                for(int s=-1;s<=1;s+=2)
                {
                    body.Box(x+Jamb*s,1.50f,-1.207f,.045f,2.31f,.15f,Seal);
                    body.Box(x+.65f*s,1.43f,-.418f,.044f,2.17f,.044f,Rail);
                    body.Box(x+.669f*s,1.22f,-.755f,.044f,.044f,.702f,Rail);
                }
            }
            var leaf=new Builder();
            foreach(float side in new[]{-1f,1f})
            {
                leaf.Box(.312f*side,1.49f,0,.063f,2.26f,.08f,0x303537);
                leaf.Box(0,1.49f+1.08f*side,0,.61f,.104f,.08f,0x303537);
            }
            doorGlass.Pane(new Vector3(0,1.49f,-.032f),Vector3.right*.286f,Vector3.up*1.029f,0x395669);
            leaf.Box(0,1.46f,.05f,.57f,.061f,.031f,Rail);
            leaf.Box(0,1.48f,-.078f,.54f,.016f,.023f,Seal);
            leaf.Box(0,1.18f,-.077f,.614f,.061f,.017f,0xdfbc5c);
            leaf.Box(0,.453f,-.077f,.53f,.096f,.021f,0x676e6e);
            leaf.Arc(new Vector3(0,1.214f,-.091f),Vector3.left,0,.076f,0,2*PI,16,0xf2c145);
            leaf.Arc(new Vector3(0,1.214f,-.096f),Vector3.left,0,.052f,0,2*PI,16,Rubber);
            leaf.Arc(new Vector3(0,1.214f,-.10f),Vector3.left,0,.029f,0,2*PI,16,0x6eb085,16);
            var brakes=new Builder();
            for(int s=-1;s<=1;s+=2)
                brakes.Box(-5.442f,.738f,.996f*s,.019f,.168f,.173f,0xff3623,16);
            brakes.Box(-5.402f,2.786f,0,.07f,.086f,1.05f,0xef361e,16);
            var indicator=new Builder();
            indicator.Box(-5.448f,.942f,-.996f,.015f,.13f,.171f,0xffab19,16);
            indicator.Box(5.429f,.668f,-1.106f,.012f,.144f,.073f,0xffab19,16);
            indicator.Box(3.16f,1.147f,-1.286f,.181f,.057f,.011f,0xffab19,16);
            parts[0]=body.Make("Low floor bus");
            parts[1]=leaf.Make("Inward door");
            parts[2]=brakes.Make("Brake lamps");
            parts[3]=indicator.Make("Direction indicators");
            wheels.WheelSurfaces();
            parts[4]=wheels.Make("Bus axle");
            parts[5]=glass.Make("Bus windows");
            parts[6]=doorGlass.Make("Door glazing");
            for(int i=0;i<parts.Length;i++)
                batches[i]=new StreetBatch(parts[i],i<=1 || i==4,i==4 || i==0,i==1||i==6?40:20);
        }

        public void Clear(){foreach(var batch in batches)batch.Clear();}
        public void Submit(Material material,Material glazing=null)
        {
            for(int i=0;i<batches.Length;i++)batches[i].Submit(i>=5 && glazing?glazing:material);
        }
        public void Dispose()
        {
            for(int i=0;i<parts.Length;i++)
            {
                var mesh=parts[i];
                parts[i]=null;
                if(!mesh)continue;
                if(Application.isPlaying)Object.Destroy(mesh);
                else Object.DestroyImmediate(mesh);
            }
        }

        public void Add(Traffic.Car v,Vector3 p,Quaternion rot,float clock,bool inside=false)=>
            Add(p,rot,v.s,v.braking,v.signal,clock+v.serial*.15f,v.Servicing?v.Berth.opening:0,inside:inside,speed:v.speed);

        // Parked and player-operated buses may use the same closed model.
        public void Add(Vector3 p,Quaternion rot,float metres,bool braking=false,
                        int signal=0,float clock=0,float opened=0,float steering=0,bool inside=false,float speed=0)
        {
            // Roll about the hubs using actual road distance. The chassis
            // kneels on the suspension while both axles stay on the road.
            var roll=rot*Quaternion.Euler(0,0,-Repeat(metres/.493f,2*PI)*Rad2Deg);
            for(int i=0;i<2;i++)
            {
                var axle=p+rot*new Vector3(i==0?-3.19f:3.16f,.487f,0);
                batches[4].Add(Matrix4x4.TRS(axle,roll,Vector3.one),Vector4.one,
                    new Vector4(0,i==1?steering:0,0,0));
            }
            p-=rot*Vector3.up*(Kneel*opened);
            var matrix=Matrix4x4.TRS(p,rot,Vector3.one);
            var windows=inside?new Vector4(1,1,1,-1):Vector4.one;
            batches[0].Add(matrix,new Vector4(1,1,1,Abs(speed)*.0036f+(inside?128:0)),new Vector4(0,steering,0,0));
            batches[5].Add(matrix,windows);
            float angle=opened*85;
            for(int s=-1;s<=1;s+=2)
            {
                var swing=Quaternion.Euler(0,angle*s,0);
                var offset=swing*new Vector3(-s*.345f,0,0)+new Vector3(s*.69f,0,-1.261f);
                for(int i=0;i<2;i++)
                {
                    var local=offset+new Vector3(i==0?Entry:Exit,0,0);
                    var door=Matrix4x4.TRS(p+rot*local,rot*swing,Vector3.one);
                    batches[1].Add(door,Vector4.one);
                    batches[6].Add(door,windows);
                }
            }
            if(braking)batches[2].Add(matrix,Vector4.one);
            if(signal!=0 && Repeat(clock,.71f)<.36f)
                batches[3].Add(Matrix4x4.TRS(p,rot,new Vector3(1,1,signal)),Vector4.one);
        }

        sealed partial class Builder
        {
            readonly List<Vector3> p=new(),n=new();
            readonly List<Vector2> uv=new();
            readonly List<Color32> colors=new();
            readonly List<int> triangles=new();

            public void CopyShell(Mesh original,Builder wheels)
            {
                // Use the Blender tyre positions and retain its front display,
                // roof, glazing and plate. Cut away the closed kerbside flank
                // and substitute openable doors and the moving lamp clusters.
                var points=original.vertices;
                var normals=original.normals;
                var tex=original.uv;
                var ink=original.colors32;
                var t=original.triangles;
                // Many vertices of the source belong only to the old doors
                // and static wheels. Copy a vertex only when a face uses it.
                var used=new int[points.Length];
                int Vertex(int id,Builder target)
                {
                    if(used[id]!=0)return used[id]-1;
                    var q=points[id];
                    if(target==wheels)q+=new Vector3(3.19f,-.505f,0);
                    if(ink[id].a==11)
                    {
                        bool sign=q.y>2;
                        int side=q.z>0?1:0;
                        int corner=q.y>(sign?2.67f:.52f)?3-side:side;
                        (sign?board:plate)[corner]=tex[id];
                    }
                    var v=target.p.Count;
                    target.p.Add(q);target.n.Add(normals[id]);target.uv.Add(tex[id]);target.colors.Add(ink[id]);
                    used[id]=v+1;
                    return v;
                }
                for(int i=0;i<t.Length;i+=3)
                {
                    int a=t[i],b=t[i+1],c=t[i+2];
                    var color=ink[a];
                    int rgb=(color.r<<16)|(color.g<<8)|color.b;
                    Builder target=this;
                    if(Tyre(rgb))
                    {
                        if(points[a].x>=0 || (rgb!=0x222427 && rgb!=0x2b2c2e))continue;
                        target=wheels;
                    }
                    // The old solid block and its glass overlays become a hollow
                    // shell. Retain the source roof equipment, displays and tyres.
                    if(color.a==13 || color.a==14 || rgb==0x242523)continue;
                    if(color.a==16 || rgb==0x303537 || rgb==0x25292a ||
                       rgb==0xec9b39 || rgb==0xb8782c || rgb==0xb33221 ||
                       rgb==0x8b2719 || rgb==0x4a5051 || rgb==0x393e3f)continue;
                    if(points[a].z<-1.15f && points[b].z<-1.15f && points[c].z<-1.15f &&
                       (color.a==13 || color.a==14 || rgb==0x242523 || rgb==0x1c1c1b))continue;
                    target.triangles.Add(Vertex(a,target));
                    target.triangles.Add(Vertex(b,target));
                    target.triangles.Add(Vertex(c,target));
                }
            }

            static bool Tyre(int rgb)=>rgb==0x222427 || rgb==0x2b2c2e || rgb==0x9c9c98 ||
                rgb==0x464a50 || rgb==0xb8b8b7 || rgb==0xbabab8;

            void Quad(Vector3 center,Vector3 a,Vector3 b,Color32 color)
            {
                int v=p.Count;
                var normal=Vector3.Cross(a,b).normalized;
                p.Add(center-a-b);p.Add(center+a-b);p.Add(center+a+b);p.Add(center-a+b);
                for(int i=0;i<4;i++){n.Add(normal);colors.Add(color);}
                uv.Add(Vector2.zero);uv.Add(Vector2.right);uv.Add(Vector2.one);uv.Add(Vector2.up);
                triangles.Add(v);triangles.Add(v+1);triangles.Add(v+2);
                triangles.Add(v);triangles.Add(v+2);triangles.Add(v+3);
            }

            public void Box(float x,float y,float z,float w,float h,float d,int rgb,byte finish=0)
            {
                var o=new Vector3(x,y,z);
                var a=new Vector3(w*.5f,0,0);
                var b=new Vector3(0,h*.5f,0);
                var c=new Vector3(0,0,d*.5f);
                var color=Color(rgb,finish);
                Quad(o+a,b,c,color);Quad(o-a,c,b,color);
                Quad(o+b,c,a,color);Quad(o-b,a,c,color);
                Quad(o+c,a,b,color);Quad(o-c,b,a,color);
            }

            public Mesh Make(string label)
            {
                var mesh=new Mesh{name=label,hideFlags=HideFlags.DontSave};
                mesh.SetVertices(p);mesh.SetNormals(n);mesh.SetUVs(0,uv);mesh.SetColors(colors);
                mesh.SetTriangles(triangles,0);
                mesh.UploadMeshData(true);
                return mesh;
            }
        }
    }
}
