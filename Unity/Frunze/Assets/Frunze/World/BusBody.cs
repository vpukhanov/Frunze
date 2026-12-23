using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Frunze
{
    /// <summary>Near variant of the district bus. The four leaves and the
    /// light clusters use shared instanced meshes, with no per-bus GameObjects.</summary>
    internal sealed class BusBody : System.IDisposable
    {
        public const float Entry=4.415f,Exit=-.35f,Floor=.355f,Kneel=.057f;
        const float Jamb=.70f;
        const int Paint=0xecc52f,Seal=0x262a2b,Rail=0xf1bb43;
        readonly Mesh[] parts=new Mesh[5];
        readonly StreetBatch[] batches=new StreetBatch[5];

        public BusBody(Mesh bus)
        {
            var body=new Builder();
            var wheels=new Builder();
            body.CopyShell(bus,wheels);
            Side(body,-5.37f,Exit-Jamb);
            Side(body,Exit+Jamb,Entry-Jamb);
            Side(body,Entry+Jamb,5.37f);
            body.Box(0,.327f,0,10.72f,.056f,2.45f,0x585b5a);
            body.Box(0,1.605f,.87f,10.69f,2.54f,.067f,0x353e40);
            body.Box(0,2.735f,0,10.63f,.105f,2.22f,0xaea99a);
            for(int i=0;i<2;i++)
            {
                float x=i==0?Entry:Exit;
                body.Box(x,2.824f,-1.194f,2*Jamb,.332f,.062f,Paint,13);
                body.Box(x,2.632f,-1.227f,2*Jamb,.064f,.138f,Seal);
                body.Box(x,.345f,-1.207f,2*Jamb,.033f,.154f,Rail);
                body.Box(x,2.573f,-.59f,.75f,.035f,.13f,0xffe9b4,16);
                for(int s=-1;s<=1;s+=2)
                {
                    body.Box(x+Jamb*s,1.50f,-1.207f,.045f,2.31f,.15f,Seal);
                    body.Box(x+.79f*s,1.49f,-.52f,.041f,2.34f,.04f,Rail);
                    body.Box(x+.79f*s,1.20f,-.805f,.042f,.044f,.61f,Rail);
                }
            }
            // Recessed, upholstered seats across the aisle.
            for(int i=0;i<12;i++)
            {
                float x=i*.844f-4.85f;
                body.Box(x,1.947f,.827f,.8f,1.11f,.052f,0x283844,14);
                body.Box(x-.26f,1.08f,.59f,.091f,.69f,.444f,0x3d6779);
                body.Box(x,.771f,.59f,.49f,.093f,.444f,0x4c7b8a);
                body.Box(x-.26f,1.446f,.59f,.059f,.041f,.4f,0x96a3a5);
            }
            var leaf=new Builder();
            leaf.Box(0,1.49f,0,.686f,2.26f,.08f,0x303537);
            leaf.Box(0,1.49f,-.053f,.557f,2.054f,.036f,0x435662,14);
            leaf.Box(0,1.46f,.05f,.57f,.061f,.031f,Rail);
            leaf.Box(0,1.48f,-.078f,.54f,.016f,.023f,Seal);
            var brakes=new Builder();
            for(int s=-1;s<=1;s+=2)
                brakes.Box(-5.447f,.664f,.91f*s,.036f,.229f,.173f,0xff3623,16);
            brakes.Box(-5.402f,2.786f,0,.07f,.086f,1.05f,0xef361e,16);
            var indicator=new Builder();
            indicator.Box(-5.453f,.9f,-.91f,.044f,.14f,.187f,0xffab19,16);
            indicator.Box(5.412f,.637f,-1.097f,.067f,.133f,.117f,0xffab19,16);
            indicator.Box(3.16f,.893f,-1.286f,.28f,.104f,.035f,0xffab19,16);
            parts[0]=body.Make("Low floor bus");
            parts[1]=leaf.Make("Inward door");
            parts[2]=brakes.Make("Brake lamps");
            parts[3]=indicator.Make("Direction indicators");
            parts[4]=wheels.Make("Bus axle");
            for(int i=0;i<parts.Length;i++)
                batches[i]=new StreetBatch(parts[i],i<=1 || i==4,false,i==1?40:20);
        }

        static void Side(Builder body,float a,float b)
        {
            body.Box((a+b)*.5f,1.65f,-1.195f,b-a,2.68f,.06f,Paint,13);
            float trimA=Max(-5.225f,a),trimB=Min(5.225f,b);
            // The lower trim ends at the wheel wells.
            for(int section=0;section<3;section++)
            {
                float left=Max(trimA,section==0?-5.225f:section==1?-2.675f:3.675f);
                float right=Min(trimB,section==0?-3.705f:section==1?2.645f:5.225f);
                if(right>left)body.Box((left+right)*.5f,.496f,-1.235f,right-left,.12f,.06f,0x4a5051);
            }
            for(int i=0;i<10;i++)
            {
                float x=-4.73f+1.055f*i;
                float lo=Max(a+.036f,x-.5075f),hi=Min(b-.036f,x+.5075f);
                if(hi-lo<.115f)continue;
                body.Box((lo+hi)*.5f,1.98f,-1.235f,hi-lo,1.44f,.06f,0x25323e,14);
                body.Box((lo+hi)*.5f,2.405f,-1.276f,hi-lo,.049f,.04f,0x242523);
            }
        }

        public void Clear(){foreach(var batch in batches)batch.Clear();}
        public void Submit(Material material){foreach(var batch in batches)batch.Submit(material);}
        public void Dispose(){foreach(var mesh in parts)if(mesh)Object.Destroy(mesh);}

        public void Add(Traffic.Car v,Vector3 p,Quaternion rot,float clock)
        {
            Pose(p,rot,-Repeat(v.s/.493f,2*PI),0,v.Servicing?v.Berth.opening:0,
                 v.braking,Repeat(clock+v.serial*.15f,.71f)<.36f?v.signal:0);
        }

        public void Pose(Vector3 p,Quaternion rot,float spin,float steer,float opened,bool brakes,int signal)
        {
            // Roll about the hubs using actual road distance. The chassis
            // kneels on the suspension while both axles stay on the road.
            var roll=Quaternion.Euler(0,0,spin*Rad2Deg);
            for(int i=0;i<2;i++)
            {
                var axle=p+rot*new Vector3(i==0?-3.19f:3.16f,.505f,0);
                batches[4].Add(Matrix4x4.TRS(axle,rot*roll,Vector3.one),Vector4.one);
            }
            p-=rot*Vector3.up*(Kneel*opened);
            var matrix=Matrix4x4.TRS(p,rot,Vector3.one);
            batches[0].Add(matrix,Vector4.one);
            float angle=opened*85;
            for(int s=-1;s<=1;s+=2)
            {
                var swing=Quaternion.Euler(0,angle*s,0);
                var offset=swing*new Vector3(-s*.345f,0,0)+new Vector3(s*.69f,0,-1.261f);
                for(int i=0;i<2;i++)
                {
                    var local=offset+new Vector3(i==0?Entry:Exit,0,0);
                    batches[1].Add(Matrix4x4.TRS(p+rot*local,rot*swing,Vector3.one),Vector4.one);
                }
            }
            if(brakes)batches[2].Add(matrix,Vector4.one);
            if(signal!=0)
                batches[3].Add(Matrix4x4.TRS(p,rot,new Vector3(1,1,signal)),Vector4.one);
        }

        sealed class Builder
        {
            readonly List<Vector3> p=new(),n=new();
            readonly List<Vector2> uv=new();
            readonly List<Color32> colors=new();
            readonly List<int> triangles=new();

            public void CopyShell(Mesh original,Builder wheels)
            {
                // Reuse the Blender wheels as a separate axle and retain the
                // mirrors, roof, route boards and lights. Replace the closed flank,
                // glazing, trim and static doors with the openable version.
                original.GetVertices(p);
                original.GetNormals(n);
                original.GetUVs(0,uv);
                original.GetColors(colors);
                var t=original.triangles;
                int[] axle=new int[p.Count];
                for(int i=0;i<p.Count;i++)
                {
                    if(p[i].x>=-2.6f || p[i].y>=1.01f)continue;
                    var color=colors[i];
                    if(!Tyre((color.r<<16)|(color.g<<8)|color.b))continue;
                    axle[i]=wheels.p.Count;
                    wheels.p.Add(p[i]+new Vector3(3.19f,-.505f,0));
                    wheels.uv.Add(uv[i]);wheels.n.Add(n[i]);wheels.colors.Add(color);
                }
                for(int i=0;i<t.Length;i+=3)
                {
                    int a=t[i],b=t[i+1],c=t[i+2];
                    var ink=colors[a];
                    int rgb=(ink.r<<16)|(ink.g<<8)|ink.b;
                    if(Tyre(rgb))
                    {
                        if(p[a].x<0)
                        {
                            wheels.triangles.Add(axle[a]);wheels.triangles.Add(axle[b]);wheels.triangles.Add(axle[c]);
                        }
                        continue;
                    }
                    if(p[a].z<-1.15f && p[b].z<-1.15f && p[c].z<-1.15f)
                    {
                        if(ink.a==13 || ink.a==14 || rgb==0x242523 || rgb==0x1c1c1b ||
                           rgb==0x4a5051 || rgb==0x393e3f)continue;
                        if((rgb==0x303537 || rgb==0x25292a) &&
                            Max(p[a].z,Max(p[b].z,p[c].z))< -1.21f &&
                            Min(p[a].z,Min(p[b].z,p[c].z))> -1.35f)continue;
                    }
                    triangles.Add(a);triangles.Add(b);triangles.Add(c);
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
                var color=new Color32((byte)(rgb>>16),(byte)(rgb>>8),(byte)rgb,finish);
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
