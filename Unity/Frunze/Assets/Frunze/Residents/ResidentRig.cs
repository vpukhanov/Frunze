using UnityEngine;
using UnityEngine.Rendering;
using static UnityEngine.Mathf;
using Walker=Frunze.Residents.Walker;

namespace Frunze
{
    /// <summary>One pooled renderer per nearby resident. Joints use flat, root-relative
    /// skin matrices so a planted foot can be solved independently of the spine.</summary>
    internal sealed partial class ResidentRig
    {
        public static float StrideLength(float angle)=>Lerp(1.30f,.49f,Abs(Sin(angle*Deg2Rad)));
        readonly Transform root;
        readonly Transform[] bones=new Transform[(int)Joint.Count];
        readonly SkinnedMeshRenderer body;
        readonly Pavement ground;

        public ResidentRig(Pavement pavement,Material material)
        {
            ground=pavement;
            root=new GameObject("Resident"){hideFlags=HideFlags.HideInHierarchy}.transform;
            for(int i=0;i<bones.Length;i++)
            {
                bones[i]=new GameObject(((Joint)i).ToString()){hideFlags=HideFlags.HideInHierarchy}.transform;
                bones[i].SetParent(root,false);
            }
            body=root.gameObject.AddComponent<SkinnedMeshRenderer>();
            body.bones=bones;
            body.rootBone=root;
            body.sharedMaterial=material;
            body.quality=SkinQuality.Bone2;
            body.lightProbeUsage=LightProbeUsage.Off;
            body.reflectionProbeUsage=ReflectionProbeUsage.Off;
            body.skinnedMotionVectors=false;
            body.motionVectorGenerationMode=MotionVectorGenerationMode.ForceNoMotion;
        }

        public void Hide(){if(body)body.enabled=false;}
        public void Dispose()
        {
            if(!root)return;
            Hide();
            Object.Destroy(root.gameObject);
        }

        static readonly Vector3 Hip=new(0,.925f,0), Chest=new(0,1.18f,0), Neck=new(.012f,1.515f,0);
        const float Reach=.84f, Ankle=.085f, Track=.089f;
        static readonly Vector3[] sole=ResidentMesh.Sole(Ankle);

        // Owned by the walker, independent of which renderer is assigned.
        public struct Footing
        {
            public Anchor right, left;
            public float time, waist;
            public bool sampled;
        }

        public struct Anchor
        {
            public Vector2 strike, last;
            public float cycle, yaw, floor;
        }

        struct Step
        {
            public Vector3 ankle;
            public Quaternion shoe;
        }

        struct Placement
        {
            public float x,z,roll,swing;
            public Quaternion rotation;
        }

        // Heel strike, foot flat, heel lift, toe-off, recovery, late extension.
        // In stance the sole's pivot recedes exactly as far as the root travels.
        Placement PlanShoe(Walker w,float cycle,int s,Vector3 position,Quaternion turn,Vector2 travel,
                     ref Anchor foot,float dt,bool reset)
        {
            float blend=w.motion,size=w.scale;
            float swing=Clamp01((cycle-.6f)*2.5f);
            float roll=12*SmoothStep(1,0,cycle/.11f)-46*SmoothStep(0,1,(cycle-.396f)/.236f)
                        +58*SmoothStep(0,1,(cycle-.636f)/.318f);
            float slide=.25f-cycle+SmoothStep(0,1,swing);
            float x=travel.x*slide;
            // Fade from a staggered resting stance to a narrower walking track.
            float z=Lerp(.113f*s,s*(.063f+.25f*Abs(travel.y))+slide*travel.y,blend);
            x=Lerp(s*.055f,x,blend);

            // At strike, pin the footprint to the surface. Roll off that
            // contact as the heel lifts. Let the toe swivel on a tight turn.
            float lead=Clamp(DeltaAngle(w.yaw,w.facing),-37,37)*(1-blend);
            float splay=-s*Lerp(11,5,blend);
            var aim=Quaternion.Euler(0,lead,0)*new Vector3(x,0,z);
            var ball=new Vector3(.06f,0,0);
            aim+=Quaternion.Euler(0,lead+splay,0)*ball;
            Vector2 flat=Survey.Plan(position+turn*aim*size);
            if(reset || cycle<foot.cycle)
            {
                foot.strike=flat;
                foot.yaw=w.yaw+lead+splay;
            }
            foot.cycle=cycle;
            float pin=SmoothStep(1,0,(cycle-.395f)/.37f);
            flat=Vector2.Lerp(flat,foot.strike,pin);
            if(!reset)flat=Vector2.MoveTowards(foot.last,flat,dt*4.65f);
            var swivel=Clamp(DeltaAngle(w.yaw,foot.yaw),-40,40);
            var rotation=Quaternion.Euler(0,Lerp(lead+splay,swivel,pin),0);
            var localFlat=Quaternion.Inverse(turn)*(Survey.World(flat,position.y)-position)/size-rotation*ball;
            return new Placement{
                x=Clamp(localFlat.x,-.47f,.35f),
                z=s*Clamp(s*localFlat.z,-.06f,.41f),
                roll=roll*blend*Clamp01(travel.x),rotation=rotation,swing=swing
            };
        }

        // A fast sidestep can take the pelvis across the planted foot.
        // Keep shoe widths apart by moving the unloaded foot. Constraining
        // each shoe to its own half of the torso would drag both along.
        static void Separate(ref Placement right,ref Placement left,float cycle)
        {
            float clearance=Max(0,.112f-(left.z-right.z));
            float shift=SmoothStep(0,1,.5f+1.8f*Sin(2*PI*(cycle-.02f)));
            left.z+=clearance*shift;
            right.z-=clearance*(1-shift);
        }

        Step Contact(Walker w,Placement pose,Vector3 position,Quaternion turn,
                     ref Anchor foot,float dt,bool reset)
        {
            const float heel=-.075f,toe=.19f;
            float x=pose.x,z=pose.z,roll=pose.roll,swing=pose.swing;
            float blend=w.motion,size=w.scale,lift=Sin(swing*PI);
            var ball=new Vector3(.06f,0,0);
            var rotation=pose.rotation;
            var previous=foot.last;
            if(reset || dt>0)foot.last=Survey.Plan(position+turn*(new Vector3(x,0,z)+rotation*ball)*size);
            var pitch=Quaternion.Euler(0,0,roll);
            var pivot=new Vector3(roll>=0?heel:toe,-Ankle,0);
            var delta=rotation*(pivot-pitch*pivot);
            var ankle=new Vector3(x,Ankle,z)+delta;
            var shoe=rotation*pitch;
            // Test the actual outsole. A centreline misses the edge of
            // a narrow kerb, even when heel and toe samples both look clear.
            var center=turn*ankle*size;
            var basis=turn*shoe;
            float support=float.NegativeInfinity,ahead=support;
            bool lookAhead=!reset && dt>0 && swing>0;
            var probe=lookAhead?Vector2.ClampMagnitude((foot.last-previous)*(.062f/dt),.185f):Vector2.zero;
            int interval=w.detail==1?2:1;
            for(int i=0;i<sole.Length;i+=interval)
            {
                var offset=center+basis*sole[i]*size;
                var p=Survey.Plan(position+offset);
                support=Max(support,ground.Feet(p)-offset.y+.001f);
                // Anticipate a step while the shoe is in the air. Its
                // existing swing height already supplies some clearance.
                if(lookAhead && i<sole.Length/2 && (i&1)==0)
                    ahead=Max(ahead,ground.Feet(p+probe)-offset.y-.016f);
            }
            float rise=(.062f*blend+.041f*w.turn)*lift*lift;
            float target=Max(support,ahead);
            foot.floor=reset?target:Max(support-.009f-rise*size,MoveTowards(foot.floor,target,dt*1.62f));
            ankle.y+=(foot.floor-position.y)/size+rise;
            return new Step{ankle=ankle,shoe=shoe};
        }

        void Bone(Joint id,Vector3 origin,Vector3 target,Quaternion q)
        {
            bones[(int)id].SetLocalPositionAndRotation(target-q*origin,q);
        }

        static float Limit(Vector3 hip,Vector3 foot)
        {
            float x=foot.x-hip.x,z=foot.z-hip.z;
            return foot.y+Sqrt(Max(.01f,Reach*Reach-x*x-z*z))-.001f-hip.y;
        }

        void Leg(int i,Vector3 hip,Step foot)
        {
            float z=(2*i-1)*Track;
            // Limit extension if a fast swing meets a sudden drop.
            var v=Vector3.ClampMagnitude(foot.ankle-hip,Reach);
            foot.ankle=hip+v;
            var forward=Vector3.ProjectOnPlane(Vector3.right,v).normalized;
            var knee=(hip+foot.ankle)*.5f+forward*(.5f*Sqrt(Max(0,Reach*Reach-v.sqrMagnitude)));
            var bindHip=Hip+new Vector3(0,0,z);
            var thigh=Quaternion.FromToRotation(Vector3.down,knee-hip);
            var shin=Quaternion.FromToRotation(Vector3.down,foot.ankle-knee);
            Bone(Joint.Thigh+i,bindHip,hip,thigh);
            Bone(Joint.Shin+i,new Vector3(0,.505f,z),knee,shin);
            Bone(Joint.Foot+i,new Vector3(0,Ankle,z),foot.ankle,foot.shoe);
        }

        void Arm(int i,float shoulder,Vector3 chest,Quaternion spine,float swing,float motion,float talk,float time,bool satchel,float watch,ResidentRoutine trip)
        {
            int s=i*2-1;
            float carry=trip?.bag??0;
            var bind=new Vector3(0,1.435f,s*shoulder);
            var start=chest+spine*(bind-Chest);
            // A bag restricts the ipsilateral arm. Relax the elbow and wrist
            // independently at the backswing. A speaker lifts one forearm.
            float gesture=i==0 ? talk*(1-carry) : 0;
            if(i==0)watch=0;else carry=0;
            float clearance=satchel && s==1 ? 6 : 0;
            float arc=motion*(clearance>0?9:18)*s*swing;
            float angle=-6+arc*(1-.73f*carry)+gesture*23+watch*25+2*Sin(time)*s*(1-motion);
            var upper=spine*Quaternion.Euler(-s*(2+clearance+9*carry),0,angle);
            var elbow=new Vector3(0,1.13f,s*(shoulder+.038f));
            var bend=start+upper*(elbow-bind);
            var fore=upper*Quaternion.Euler(0,gesture*-27+watch*56,
                14+5*s*swing*motion+gesture*(57+8*Sin(time*4))+watch*93)*Quaternion.AngleAxis(watch*88,Vector3.up);
            if(i==0 && trip!=null && trip.HasBall)
            {
                // Dip before release, cushion the catch. The forearm turns
                // palm up while the other arm continues to counter-swing.
                float t=trip.Toss;
                float lift=SmoothStep(0,1,(t+.226f)/.226f)*SmoothStep(0,1,(ResidentRoutine.Flight+.204f-t)/.204f);
                float dip=SmoothStep(0,1,1-Abs(t+.22f)/.23f)+
                          SmoothStep(0,1,1-Abs(t-ResidentRoutine.Flight-.24f)/.24f);
                upper=spine*Quaternion.Euler(6,0,3+lift*13-dip*9-4*swing*motion);
                fore=upper*Quaternion.Euler(0,-9,75+lift*9-dip*8)*Quaternion.AngleAxis(-87,Vector3.up);
                bend=start+upper*(elbow-bind);
                gesture=0;
            }
            var wrist=new Vector3(0,.868f,elbow.z);
            var end=bend+fore*(wrist-elbow);
            var hand=fore*Quaternion.Euler(gesture*43,s*8,-6+gesture*12-watch*11);
            Bone(Joint.Arm+i,bind,start,upper);
            Bone(Joint.Forearm+i,elbow,bend,fore);
            Bone(Joint.Hand+i,wrist,end,hand);
        }

        public void Show(Mesh mesh,Walker w,Vector3 position,float talk,float watch)
        {
            int style=w.model;
            float size=w.scale,cycle=w.cycle,motion=w.motion,time=w.clock,look=w.look;
            ref var stance=ref w.footing;
            float dt=time-stance.time;
            bool reset=!stance.sampled || dt<0 || dt>.16f;
            stance.sampled=true;
            stance.time=time;
            if(body.sharedMesh!=mesh)
            {
                body.sharedMesh=mesh;
                body.localBounds=new Bounds(new Vector3(-.13f,.9f,0),new Vector3(2.12f,2.2f,1.45f));
            }
            body.enabled=true;
            Quaternion turn=Quaternion.Euler(0,w.yaw,0);
            root.SetPositionAndRotation(position,turn);
            root.localScale=Vector3.one*size;

            var travel=Survey.Direction(w.direction)*StrideLength(w.direction);
            var r=PlanShoe(w,cycle,-1,position,turn,travel,ref stance.right,dt,reset);
            var l=PlanShoe(w,Repeat(cycle+.5f,1),1,position,turn,travel,ref stance.left,dt,reset);
            Separate(ref r,ref l,cycle);
            var right=Contact(w,r,position,turn,ref stance.right,dt,reset);
            var left=Contact(w,l,position,turn,ref stance.left,dt,reset);
            float t=2*PI*cycle,arc=Cos(t-.14f),weight=Sin(t-.22f);
            float breath=Sin(2.02f*time),shift=Sin(time*.87f);
            float sway=Lerp(shift*.026f,-.029f*weight,motion);
            var pelvis=Quaternion.Euler(2*motion*weight,-5*arc*motion,0);
            var hips=new Vector3(0,Lerp(.921f,.897f-.021f*Cos(2*t-.52f),motion),sway);
            var spread=pelvis*new Vector3(0,0,Track);
            // Follow both soles instead of the single terrain pixel at the
            // root, which can jump by a whole kerb in one rendered frame.
            float floor=(stance.left.floor+stance.right.floor)*.5f;
            hips.y+=(floor-position.y)/size;
            float limit=Min(Limit(hips-spread,right.ankle),Limit(hips+spread,left.ankle));
            float waist=position.y+size*(hips.y+Min(0,limit));
            if(!reset)waist=MoveTowards(stance.waist,waist,dt*1.25f);
            stance.waist=waist;
            hips.y=(waist-position.y)/size;
            Bone(Joint.Hips,Hip,hips,pelvis);
            Leg(0,hips-spread,right);
            Leg(1,hips+spread,left);

            var spine=Quaternion.Euler(-1.8f*weight*motion+shift*(1-motion),5*arc*motion+.22f*look,-2*motion+.45f*breath);
            var chest=hips+spine*(Chest-Hip)+new Vector3(0,breath*.004f,-sway*.28f);
            Bone(Joint.Chest,Chest,chest,spine);
            var gaze=Quaternion.Euler(1.6f*shift,Lerp(look,-11,watch)+2*Sin(time*1.13f),
                -2+breath+talk*3*Sin(time*4)-watch*29);
            if(w.routine?.companion!=null)
            {
                float nod=SmoothStep(0,1,(Abs(look)-16)/20);
                float difference=w.routine.companion.scale-size;
                if(w.routine.resting && w.routine.Goal.kind==Visit.Play && w.routine.companion.routine.HasBall)
                    nod=1-Clamp01(w.routine.companion.routine.Height*.78f);
                gaze*=Quaternion.Euler(0,0,Clamp(75*difference,-22,23)*nod);
            }
            if(w.routine!=null && w.routine.HasBall)
                gaze*=Quaternion.Euler(0,0,w.routine.Height*42-(w.routine.resting?12:0));
            var neck=chest+spine*(Neck-Chest);
            Bone(Joint.Head,Neck,neck,gaze);

            // Brief asymmetric closure. A different clock for each person
            // prevents simultaneous blinks. Only the speaker articulates.
            float blink=Repeat(time,3.67f+style*.17f);
            float open=blink<.08f?SmoothStep(1,.1f,blink/.08f):SmoothStep(.1f,1,(blink-.08f)/.12f);
            Expression(Joint.Eyes,ResidentMesh.FaceHeight(style,1.626f),open,neck,gaze);
            Expression(Joint.Mouth,ResidentMesh.FaceHeight(style,1.567f),1+talk*1.45f*Abs(Sin(11*time)),neck,gaze);
            for(int i=0;i<2;i++)Arm(i,ResidentMesh.Shoulder(style),chest,spine,Cos(t-.29f),motion,talk,time,style==1||style==5,watch,w.routine);
        }

        // First sidestep across the aisle, then shift weight back into the
        // cushion. The animation is reversible. At full weight every skin
        // matrix matches the static mesh that replaces the moving passenger.
        public void Settle(Walker w,float phase,Vector3 hipWorld,Quaternion bus)
        {
            var seat=ResidentMesh.SeatPose(w.model);
            float side=SmoothStep(0,1,phase/.71f);
            float bend=SmoothStep(0,1,(phase-.36f)/.64f);
            float lean=Sin(bend*PI);
            var level=Quaternion.Slerp(root.rotation,bus,side);
            root.rotation=level;
            var finalHip=Quaternion.Inverse(level)*(hipWorld-root.position)/w.scale;
            Vector3 Pivot(Joint joint,Vector3 bind)
            {
                var bone=bones[(int)joint];
                return bone.localPosition+bone.localRotation*bind;
            }
            Quaternion Blend(Joint joint,float t)=>Quaternion.Slerp(
                bones[(int)joint].localRotation,seat[(int)joint].rotation,t);
            Vector3 waist=Pivot(Joint.Hips,Hip);
            waist.z=Lerp(waist.z,finalHip.z,side);
            waist.x=Lerp(waist.x,finalHip.x,bend)+.038f*lean;
            waist.y=Lerp(waist.y,finalHip.y,bend)-.024f*Sin(side*PI);
            // Transfer weight from one foot to the other, retaining one
            // supporting sole during the lateral step. Flex the stance knee
            // before the swinging leg would pull a shoe off the deck.
            Vector3 AnkleTarget(int i,out float t)
            {
                t=SmoothStep(0,1,(phase-(i==1?0:.36f))/.36f);
                var bind=new Vector3(0,Ankle,(2*i-1)*Track);
                var id=Joint.Foot+i;
                var ankle=Vector3.Lerp(Pivot(id,bind),finalHip+seat[(int)id].MultiplyPoint3x4(bind),t);
                ankle.y+=Sin(PI*t)*.087f;
                return ankle;
            }
            var right=AnkleTarget(0,out float shiftRight);
            var left=AnkleTarget(1,out float shiftLeft);
            var pelvis=Blend(Joint.Hips,side);
            var stance=pelvis*(Vector3.forward*Track);
            float limit=Min(Limit(waist-stance,right),Limit(waist+stance,left));
            waist.y+=Min(0,limit);
            Bone(Joint.Hips,Hip,waist,pelvis);
            // Keep both legs at their bind lengths. Ease out the foot solver
            // at the seat, where even the toes use the baked pose.
            for(int i=0;i<2;i++)
            {
                int s=2*i-1;
                float t=i==0?shiftRight:shiftLeft;
                var bind=new Vector3(0,Ankle,s*Track);
                var id=Joint.Foot+i;
                var ankle=i==0?right:left;
                var spread=new Vector3(0,0,s*Track);
                var a=waist+pelvis*spread;
                var shoe=Blend(id,t);
                // Blend the direction of the knee, never the position of
                // the ankle. A rotation blend alone lifts both feet during
                // the final few centimetres of descent.
                var v=Vector3.ClampMagnitude(ankle-a,Reach);
                var target=seat[(int)(Joint.Thigh+i)].rotation*Vector3.down;
                var pole=Vector3.Slerp(Vector3.right,target,bend);
                var knee=a+v*.5f+Vector3.ProjectOnPlane(pole,v).normalized*
                    (.5f*Sqrt(Max(0,Reach*Reach-v.sqrMagnitude)));
                var upper=Blend(Joint.Thigh+i,bend);
                var lower=Blend(Joint.Shin+i,bend);
                upper=Quaternion.FromToRotation(upper*Vector3.down,knee-a)*upper;
                lower=Quaternion.FromToRotation(lower*Vector3.down,a+v-knee)*lower;
                Bone(Joint.Thigh+i,Hip+spread,a,upper);
                Bone(Joint.Shin+i,new Vector3(0,.505f,s*Track),knee,lower);
                Bone(id,bind,a+v,shoe);
            }

            var spine=Quaternion.Euler(0,0,-16*lean)*Blend(Joint.Chest,bend);
            var chest=waist+spine*(Chest-Hip);
            Bone(Joint.Chest,Chest,chest,spine);
            var neck=chest+spine*(Neck-Chest);
            var look=Quaternion.Euler(0,0,-5*lean)*Blend(Joint.Head,bend);
            Bone(Joint.Head,Neck,neck,look);
            Bone(Joint.Eyes,Neck,neck,look);
            Bone(Joint.Mouth,Neck,neck,look);
            bones[(int)Joint.Eyes].localScale=bones[(int)Joint.Mouth].localScale=Vector3.one;
            for(int i=0;i<2;i++)
            {
                float s=2*i-1;
                var arm=new Vector3(0,1.435f,s*ResidentMesh.Shoulder(w.model));
                var elbow=new Vector3(0,1.13f,s*(ResidentMesh.Shoulder(w.model)+.038f));
                var wrist=new Vector3(0,.868f,elbow.z);
                var shoulder=chest+spine*(arm-Chest);
                var upper=Quaternion.Euler(0,0,13*lean)*Blend(Joint.Arm+i,bend);
                var lower=Quaternion.Euler(0,0,22*lean)*Blend(Joint.Forearm+i,bend);
                var joint=shoulder+upper*(elbow-arm);
                Bone(Joint.Arm+i,arm,shoulder,upper);
                Bone(Joint.Forearm+i,elbow,joint,lower);
                Bone(Joint.Hand+i,wrist,joint+lower*(wrist-elbow),Blend(Joint.Hand+i,bend));
            }
        }

        void Expression(Joint part,float pivot,float scale,Vector3 neck,Quaternion gaze)
        {
            var bone=bones[(int)part];
            bone.localScale=new Vector3(1,scale,1);
            bone.SetLocalPositionAndRotation(neck+gaze*(Vector3.up*(pivot*(1-scale))-Neck),gaze);
        }
    }
}
