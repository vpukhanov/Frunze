using UnityEngine;
using static UnityEngine.Mathf;
using Walker=Frunze.Residents.Walker;

namespace Frunze
{
    internal sealed partial class ResidentRig
    {
        // Use the measured world height of the new slats where available.
        // The original Blender seat stands 0.542 m above StreetLife's base.
        public static Vector3 BenchHip(Pavement ground,Walker w,ResidentRoutine trip)
        {
            var p=trip.SeatAnchor;
            var front=Survey.Direction(trip.Goal.yaw);
            float slat=trip.Goal.seatTop;
            if(float.IsNaN(slat))slat=ground.Ground(p)+Max(0,ground.Kerb(p)-.06f)+.542f;
            return Survey.World(p+front*.109f,slat+.095f*w.scale);
        }

        // Weight goes onto the slats only once both feet have stepped back.
        // The same two-link knee solve and heel/toe support as walking are
        // used throughout. Reversing the curve stands the walker up again.
        public void Bench(Walker w,ResidentRoutine trip)
        {
            float phase=trip.seat;
            float bend=SmoothStep(0,1,InverseLerp(.24f,.98f,phase));
            float lean=Sin(bend*PI);
            float size=w.scale;
            var goal=trip.Goal;
            var final=BenchHip(ground,w,trip);
            var turn=Quaternion.Euler(0,goal.yaw,0);
            var right=Vector3.back*Track;
            var shift=SmoothStep(0,1,phase/.58f);
            var inverse=Quaternion.Inverse(root.rotation);
            Vector3 Pivot(Joint joint,Vector3 bind)
            {
                var bone=bones[(int)joint];
                return bone.localPosition+bone.localRotation*bind;
            }
            Step Plant(int i)
            {
                int s=2*i-1;
                var id=Joint.Foot+i;
                var bind=new Vector3(0,Ankle,s*Track);
                float t=SmoothStep(0,1,(phase-i*.26f)/.26f);
                var shoe=Quaternion.Slerp(bones[(int)id].localRotation,
                    inverse*turn*Quaternion.Euler(0,-s*10,0),t);
                var end=final+turn*new Vector3(.405f+.047f*i,0,s*.112f)*size;
                var ankle=Vector3.Lerp(Pivot(id,bind),inverse*(end-root.position)/size,t);
                var world=root.position+root.rotation*ankle*size;
                float support=float.NegativeInfinity;
                for(int j=0;j<sole.Length;j++)
                {
                    var d=root.rotation*shoe*sole[j]*size;
                    support=Max(support,ground.Feet(Survey.Plan(world+d))-d.y+.001f);
                }
                ankle.y=(support-root.position.y)/size+.047f*Sin(PI*t);
                return new Step{ankle=ankle,shoe=shoe};
            }
            var a=Plant(0);
            var b=Plant(1);
            var hip=Vector3.Lerp(Pivot(Joint.Hips,Hip),inverse*(final-root.position)/size,bend);
            hip.x-=.097f*shift*(1-bend);
            hip.z+=.038f*Sin(phase*PI*4)*(1-shift);
            hip.y-=.039f*lean;
            hip.y+=Min(0,Min(Limit(hip+right,a.ankle),Limit(hip-right,b.ankle)));
            Bone(Joint.Hips,Hip,hip,Quaternion.identity);
            Leg(0,hip+right,a);
            Leg(1,hip-right,b);

            float time=w.clock;
            float breath=Sin(time*1.54f);
            var spine=Quaternion.Euler(.92f*Cos(time*.91f),w.look*.21f,-29*lean-3*bend+.85f*breath);
            var chest=hip+spine*(Chest-Hip);
            var neck=chest+spine*(Neck-Chest);
            var gaze=Quaternion.Euler(Sin(time),w.look+2*Cos(time*.75f),-12*lean-3+1.6f*breath);
            Bone(Joint.Chest,Chest,chest,spine);
            Bone(Joint.Head,Neck,neck,gaze);
            float blink=Repeat(time,3.67f+w.model*.17f);
            float open=blink<.08f?SmoothStep(1,.1f,blink/.08f):SmoothStep(.1f,1,(blink-.08f)/.12f);
            Expression(Joint.Eyes,1.626f,open,neck,gaze);
            Expression(Joint.Mouth,1.567f,1,neck,gaze);
            for(int i=0;i<2;i++)
            {
                int s=i*2-1;
                float width=ResidentMesh.Shoulder(w.model);
                var arm=new Vector3(0,1.435f,s*width);
                var elbow=new Vector3(0,1.13f,s*(width+.038f));
                var wrist=new Vector3(0,.868f,elbow.z);
                var shoulder=chest+spine*(arm-Chest);
                float q=SmoothStep(0,1,phase/.7f);
                var upper=Quaternion.Slerp(bones[(int)(Joint.Arm+i)].localRotation,
                    Quaternion.Euler(0,s*6,14+7*lean),q);
                var lower=Quaternion.Slerp(bones[(int)(Joint.Forearm+i)].localRotation,
                    Quaternion.Euler(0,s*21,65+13*lean+1.9f*breath),q);
                var joint=shoulder+upper*(elbow-arm);
                Bone(Joint.Arm+i,arm,shoulder,upper);
                Bone(Joint.Forearm+i,elbow,joint,lower);
                Bone(Joint.Hand+i,wrist,joint+lower*(wrist-elbow),
                     lower*Quaternion.Euler(0,0,5*q));
            }
        }
    }
}
