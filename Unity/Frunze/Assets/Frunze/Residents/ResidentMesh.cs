using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Frunze
{
    // Joint pairs are adjacent, beginning with the right side. +X forward, +Z left.
    internal enum Joint { Hips, Chest, Head, Thigh, ThighL, Shin, ShinL, Foot, FootL,
                          Arm, ArmL, Forearm, ForearmL, Hand, HandL, Eyes, Mouth, Count }

    /// <summary>Original adult clothing patterns, cut in millimetres in bind space.
    /// A shared, two-weight mesh per outfit and detail level, no per-frame mesh edits.</summary>
    internal sealed partial class ResidentMesh
    {
        readonly List<Vector3> vertices;
        readonly List<Color32> colors;
        readonly List<Vector2> restUV;
        // Finish numbers 64–71 are reserved for rigged residents in
        // Rendering/ResidentSurface.hlsl. They share the street draw pass.
        const byte Skin=64, HairFibre=65, Knit=66, Denim=67, Hide=68, Cornea=69, Lens=70, Whisker=71;
        readonly List<BoneWeight> weights;
        readonly List<int> triangles;
        readonly int style, skin, hair, cloth, pants, shoe;
        readonly bool fine, slim;
        readonly float shoulder;
        Joint joint;
        int side;
        const int Ink=0x303339, Cream=0xefe6d4, Leather=0x854931;

        // Far silhouettes and values follow the six palettes in tools/people.py.
        public ResidentMesh(int id, bool detailed)
        {
            // Reserve per pattern once. The close mesh includes a denser
            // facial patch and folds at the bend points of the clothing.
            int capacity=detailed?14336:3456;
            vertices=new(capacity);
            colors=new(capacity);
            restUV=new(capacity);
            weights=new(capacity);
            triangles=new(capacity*6);
            style=id;
            fine=detailed;
            slim=id%2==1;
            shoulder=Shoulder(id)*1000;
            (skin,hair,cloth,pants,shoe)=id switch
            {
                0 => (0xd79a76,0x382723,0x557c94,0x414451,0x674c40),
                1 => (0xf1bf9f,0xaf7b45,0xca7744,0x59738d,0xe9ded3),
                2 => (0xbc825d,0x292325,0x455858,0x313942,0x252d35),
                3 => (0xe7ab85,0x523228,0xe8dec4,0x53505e,0xece4db),
                4 => (0xd4a07c,0x998b81,0x73795e,0x5b514f,0x764c3a),
                _ => (0xe8b593,0x512e23,0xa65749,0x40546a,0xe9dfcf)
            };
        }

        public static float Shoulder(int id) => id%2==1 ? .176f : id==2 ? .206f : .194f;

        public Mesh Create()
        {
            Trunk();
            Portrait();
            for(side=0;side<2;side++)
            {
                int sign=2*side-1;
                Leg(sign);
                Arm(sign);
            }
            var mesh=new Mesh {name=$"Resident {style} · {(fine?"close":"street")}",hideFlags=HideFlags.DontSave};
            mesh.SetVertices(vertices);
            mesh.SetColors(colors);
            mesh.SetUVs(0,restUV);
            mesh.SetTriangles(triangles,0);
            mesh.RecalculateNormals();
            // The rig writes skin matrices directly as local transforms.
            var bind=new Matrix4x4[(int)Joint.Count];
            for(int i=0;i<bind.Length;i++)bind[i]=Matrix4x4.identity;
            mesh.bindposes=bind;
            mesh.boneWeights=weights.ToArray();
            mesh.UploadMeshData(false);
            return mesh;
        }

        BoneWeight Weight(float y)
        {
            int a=(int)joint,b=a;
            float w=0;
            switch(joint)
            {
                case Joint.Hips:
                    b=(int)Joint.Chest; w=InverseLerp(990,1280,y);break;
                case Joint.Thigh:
                    a+=side;
                    if(y<270){a=(int)Joint.Shin+side;b=(int)Joint.Foot+side;w=InverseLerp(153,90,y);}
                    else if(y<715){b=(int)Joint.Shin+side;w=InverseLerp(561,453,y);}
                    else {b=(int)Joint.Hips;w=InverseLerp(818,956,y);}
                    break;
                case Joint.Arm:
                    a+=side;
                    if(y>1310){b=(int)Joint.Chest;w=InverseLerp(1370,1490,y)*.65f;}
                    else if(y>1000){b=(int)Joint.Forearm+side;w=InverseLerp(1172,1089,y);}
                    else {a=(int)Joint.Forearm+side;b=(int)Joint.Hand+side;w=InverseLerp(906,844,y);}
                    break;
                case Joint.Hand: case Joint.Foot: a+=side;b=a;break;
            }
            return new BoneWeight {boneIndex0=a,weight0=1-w,boneIndex1=b,weight1=w};
        }

        byte Surface(int rgb)
        {
            if(rgb==skin)return Skin;
            if(rgb==hair)return HairFibre;
            if(rgb==cloth || rgb==Ink || rgb==0x395567)return Knit;
            if(rgb==pants)return Denim;
            if(rgb==shoe || rgb==Leather)return Hide;
            return 0;
        }

        void Point(Vector3 p,int rgb,float shade,byte finish=255)
        {
            if(finish==255)finish=Surface(rgb);
            vertices.Add(.001f*p);
            // Skinning moves the model, leaving the weave, vellus hair and
            // creases anchored in the original pattern's coordinates.
            float u=p.z+.61f*p.x;
            restUV.Add(new Vector2(u,p.y)*.001f);
            colors.Add(new Color32((byte)Min(255,(rgb>>16)*shade),
                (byte)Min(255,((rgb>>8)&255)*shade),(byte)Min(255,(rgb&255)*shade),finish));
            weights.Add(Weight(p.y));
        }

        void Tri(int a,int b,int c){triangles.Add(a);triangles.Add(b);triangles.Add(c);}

        void Stitch(int start,int count,bool first,bool last)
        {
            for(int i=0;i<count;i++)
            {
                int a=start+i,b=start+(i+1)%count;
                if(!first){Tri(a-count,a,b-count);Tri(b-count,a,b);}
                if(i>0 && i<count-1)
                {
                    if(first)Tri(start,a,b);
                    if(last)Tri(start,b,a);
                }
            }
        }

        readonly struct Ring
        {
            public readonly float y,x,depth,width,shade,z;
            public Ring(float y,float x,float depth,float width,float shade=1,float z=0)
            {
                this.y=y; this.x=x; this.depth=depth; this.width=width; this.shade=shade; this.z=z;
            }
            public Vector3 At(float angle,float squareness)
            {
                float c=Cos(angle),s=Sin(angle),k=1+squareness*c*c*s*s;
                return new Vector3(x+c*depth*k,y,z+s*width*k);
            }
        }

        // A slightly squared cross section for shoes, bags and trouser legs.
        void Loft(int color,float offset,int n,float squareness,params Ring[] rings)
        {
            int count=fine?n:Max(6,n/2);
            for(int r=0;r<rings.Length;r++)
            {
                var row=rings[r];
                int start=vertices.Count;
                for(int i=0;i<count;i++)
                {
                    var p=row.At(i*2*PI/count,squareness);
                    p.z+=offset;
                    float shade=row.shade;
                    if(fine && (color==cloth || color==pants) && p.y>120)
                        Drape(ref p,row,i*2*PI/count,color==pants,ref shade);
                    Point(p,color,shade);
                    float radius=joint==Joint.Arm?.054f:joint==Joint.Thigh?.071f:
                        joint==Joint.Hand?.034f:joint==Joint.Hips?.144f:.092f;
                    restUV[restUV.Count-1]=new Vector2(Acos(Sin(i*2*PI/count+.22f))*radius,.001f*p.y);
                }
                Stitch(start,count,r==0,r==rings.Length-1);
            }
        }

        void Oval(int color,float x,float y,float z,float depth,float height,float width,float shade=1,int n=10)
        {
            int count=fine?n:6, rows=fine?6:4;
            for(int i=0;i<rows;i++)
            {
                float angle=PI*(i/(rows-1f)-.5f),k=Max(.05f,Cos(angle));
                int start=vertices.Count;
                for(int j=0;j<count;j++)
                {
                    float a=j*2*PI/count;
                    Point(new Vector3(x+depth*k*Cos(a),y+height*Sin(angle),z+width*k*Sin(a)),color,shade);
                }
                Stitch(start,count,i==0,i==rows-1);
            }
        }

        // Connected piping, stitching, straps and fingers. Transport the section
        // around each bend to avoid twisting at the corners.
        void Cord(int color,float radius,params Vector3[] path)
        {
            int count=fine?6:4;
            Vector3 axis=Vector3.right;
            for(int i=0;i<path.Length;i++)
            {
                int start=vertices.Count;
                Vector3 tangent=(path[Min(i+1,path.Length-1)]-path[Max(0,i-1)]).normalized;
                if(Abs(Vector3.Dot(axis,tangent))>.98f)axis=Abs(tangent.y)<.9f?Vector3.up:Vector3.forward;
                Vector3 along=Vector3.Cross(axis,tangent).normalized;
                axis=Vector3.Cross(tangent,along);
                for(int j=0;j<count;j++)
                {
                    float a=j*2*PI/count;
                    Point(path[i]+radius*(Cos(a)*axis+Sin(a)*along),color,1);
                }
                Stitch(start,count,i==0,i==path.Length-1);
            }
        }
    }
}
