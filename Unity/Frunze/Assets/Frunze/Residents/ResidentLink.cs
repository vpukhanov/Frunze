using UnityEngine;
using static UnityEngine.Mathf;
using Walker=Frunze.Residents.Walker;

namespace Frunze
{
    internal sealed partial class ResidentRig
    {
        // The two characters remain independently steered. Join hands only
        // when both can reach, then release to pass a bollard or turn a corner.
        readonly struct ArmChain
        {
            readonly ResidentRig rig;
            readonly int arm;
            readonly Vector3 basePoint,elbow,wrist,palm;
            public readonly Vector3 start;
            public readonly float reach;

            public ArmChain(ResidentRig rig,Walker person,int arm)
            {
                this.rig=rig;
                this.arm=arm;
                int s=arm*2-1;
                float width=ResidentMesh.Shoulder(person.model);
                basePoint=new Vector3(0,1.435f,s*width);
                elbow=new Vector3(0,1.13f,s*(width+.038f));
                wrist=new Vector3(0,.868f,elbow.z);
                palm=new Vector3(0,.755f,elbow.z);
                start=rig.bones[(int)Joint.Arm+arm].TransformPoint(basePoint);
                reach=((elbow-basePoint).magnitude+(palm-elbow).magnitude)*person.scale;
            }

            public void Reach(Vector3 goal,float amount)
            {
                var pivot=rig.root.InverseTransformPoint(start);
                var delta=rig.root.InverseTransformPoint(goal)-pivot;
                float a=(elbow-basePoint).magnitude,b=(palm-elbow).magnitude;
                float length=Clamp(delta.magnitude,.14f,a+b-.004f);
                float along=(length*length+a*a-b*b)/(2*length);
                var line=delta.normalized;
                var pole=Vector3.ProjectOnPlane(new Vector3(-.72f,-1,(arm*2-1)*.23f),line).normalized;
                var bend=pivot+line*along+pole*Sqrt(Max(0,a*a-along*along));
                var upper=Quaternion.FromToRotation(elbow-basePoint,bend-pivot);
                var lower=Quaternion.FromToRotation(palm-elbow,pivot+line*length-bend);
                upper=Quaternion.Slerp(rig.bones[(int)(Joint.Arm+arm)].localRotation,upper,amount);
                lower=Quaternion.Slerp(rig.bones[(int)(Joint.Forearm+arm)].localRotation,lower,amount);
                var hand=Quaternion.Slerp(rig.bones[(int)(Joint.Hand+arm)].localRotation,lower,amount);
                var joint=pivot+upper*(elbow-basePoint);
                rig.Bone(Joint.Arm+arm,basePoint,pivot,upper);
                rig.Bone(Joint.Forearm+arm,elbow,joint,lower);
                rig.Bone(Joint.Hand+arm,wrist,joint+lower*(wrist-elbow),hand);
            }
        }

        public void Join(Walker child,Walker parent)
        {
            var trip=child.routine;
            var adult=new ArmChain(parent.rig,parent,trip.handSide);
            var little=new ArmChain(this,child,1-trip.handSide);
            float d=(little.start-adult.start).magnitude;
            float total=adult.reach+little.reach;
            float link=trip.hand*SmoothStep(0,1,(total-d)/.114f);
            if(link<.001f)return;
            var point=Vector3.Lerp(adult.start,little.start,adult.reach/total);
            // Bring the joined hands down and slightly forward, retaining
            // soft elbows. Both soles still follow their own moving terrain.
            var forward=parent.rig.root.rotation*Vector3.right;
            var target=point-Vector3.up*.293f+forward*(.064f+.048f*Sin(2*PI*parent.cycle));
            target=Vector3.MoveTowards(adult.start,target,adult.reach-.042f);
            target=Vector3.MoveTowards(little.start,target,little.reach-.026f);
            target=Vector3.MoveTowards(adult.start,target,adult.reach-.012f);
            little.Reach(target,link);
            adult.Reach(target,link);
        }
    }
}
