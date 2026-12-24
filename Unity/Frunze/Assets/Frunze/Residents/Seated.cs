using UnityEngine;
using static UnityEngine.Mathf;

namespace Frunze
{
    /// <summary>Repose each existing resident pattern once in hip space.
    /// The resulting mesh uses a normal instanced draw, without a live rig.</summary>
    internal sealed partial class ResidentMesh
    {
        static readonly float[] scale={1.024f,.954f,1.025f,.93f,1,.969f};
        public static float Size(int id)=>scale[id];
        static readonly Matrix4x4[][] poses=new Matrix4x4[12][];
        internal static Matrix4x4[] SeatPose(int style,bool driver=false)
        {
            int index=style+(driver?6:0);
            if(poses[index]!=null)return poses[index];
            var pose=new Matrix4x4[(int)Joint.Count];
            void Bone(Joint joint,Vector3 bind,Vector3 pivot,Quaternion q)
            {
                pose[(int)joint]=Matrix4x4.TRS(pivot-q*bind,q,Vector3.one);
            }
            Vector3 hip=new(0,.925f,0),chest=new(0,1.18f,0),neck=new(.012f,1.515f,0);
            var spine=Quaternion.Euler(0,0,driver?4:2-style*.7f);
            var gaze=spine*Quaternion.Euler(0,driver?0:(style%4-1)*9,-1-style%3);
            Bone(Joint.Hips,hip,Vector3.zero,Quaternion.identity);
            Bone(Joint.Chest,chest,spine*(chest-hip),spine);
            foreach(var joint in new[]{Joint.Head,Joint.Eyes,Joint.Mouth})Bone(joint,neck,spine*(neck-hip),gaze);
            for(int i=0;i<2;i++)
            {
                float s=i*2-1;
                var pelvis=new Vector3(0,0,s*.089f);
                float leg=driver?24:6-4*i+style%3;
                // Keep the sole on the deck for each resident's stature.
                float drop=(BusBody.Seat(0).y-BusBody.Floor-.002f)/Size(style)-.085f;
                float angle=Acos(Clamp(drop/.42f-Cos(leg*Deg2Rad),-1,1))*Rad2Deg;
                var femur=Quaternion.Euler(0,-s*3.3f,driver?85:angle);
                var shin=Quaternion.Euler(0,0,leg);
                var knee=pelvis+femur*Vector3.down*.42f;
                var ankle=knee+shin*Vector3.down*.42f;
                Bone(Joint.Thigh+i,hip+pelvis,pelvis,femur);
                Bone(Joint.Shin+i,new Vector3(0,.505f,pelvis.z),knee,shin);
                Bone(Joint.Foot+i,new Vector3(0,.085f,pelvis.z),ankle,Quaternion.Euler(0,-s*5,driver?12:0));

                float width=Shoulder(style);
                var arm=new Vector3(0,1.435f,s*width);
                var elbow=new Vector3(0,1.13f,s*(width+.038f));
                var wrist=new Vector3(0,.868f,elbow.z);
                var start=spine*(arm-hip);
                var upper=Quaternion.Euler(0,s*8,driver?34:16);
                var lower=Quaternion.Euler(0,s*(driver?5:25),driver?99:59);
                var bend=start+upper*(elbow-arm);
                var end=bend+lower*(wrist-elbow);
                Bone(Joint.Arm+i,arm,start,upper);
                Bone(Joint.Forearm+i,elbow,bend,lower);
                Bone(Joint.Hand+i,wrist,end,lower*Quaternion.Euler(0,0,driver?-12:9));
            }
            return poses[index]=pose;
        }

        public Mesh Seated(bool driver)
        {
            var mesh=Create();
            var pose=SeatPose(style,driver);
            var points=mesh.vertices;
            var normals=mesh.normals;
            for(int i=0;i<points.Length;i++)
            {
                var w=weights[i];
                var a=pose[w.boneIndex0];
                var b=pose[w.boneIndex1];
                var p=points[i];
                var n=normals[i];
                points[i]=a.MultiplyPoint3x4(p)*w.weight0+b.MultiplyPoint3x4(p)*w.weight1;
                normals[i]=(a.MultiplyVector(n)*w.weight0+b.MultiplyVector(n)*w.weight1).normalized;
            }
            mesh.Clear(false);
            mesh.name=driver?"Seated driver "+style:"Seated rider "+style;
            mesh.SetVertices(points);
            mesh.SetNormals(normals);
            mesh.SetColors(colors);
            mesh.SetUVs(0,restUV);
            mesh.SetTriangles(triangles,0);
            mesh.UploadMeshData(true);
            return mesh;
        }
    }
}
