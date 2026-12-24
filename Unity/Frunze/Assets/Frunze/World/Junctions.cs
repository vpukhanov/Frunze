using UnityEngine;
using static UnityEngine.Mathf;

namespace Frunze
{
    internal sealed partial class Traffic
    {
        // A deterministic signal programme for the game, not a city timetable.
        // Clock runs only while the rest of street traffic is advancing.
        const float Cycle=54f, GreenEnd=32f, AmberEnd=35.25f;
        const float SideStart=37f,SideEnd=49f,SideAmberEnd=52f;
        const float ApproachBrake=3.12f;
        const float NoseMargin=.34f;
        double signalTime;
        float Clock => (float)(signalTime%Cycle);

        internal sealed class Gate
        {
            public readonly float line,offset;
            public Gate(float distance,float shift) { line=distance;offset=shift; }
            public float Phase(float now)=>Repeat(now+offset,Cycle);
        }

        // +Y in the Blender prototype is the direction of travel. The
        // painted bar is 2.14 m upstream of the upright at both crossings.
        internal static bool SideArm(float yaw)=>Abs(Cos(yaw*Deg2Rad))<.7f;
        static float Shift(Vector2 post)=>post.y>100?4f:14f;

        void AttachSignals(Survey.Group group)
        {
            signals=group.items;
            foreach(var pole in group.items)
            {
                if(SideArm(pole.yaw))continue;
                float a=pole.yaw*Deg2Rad;
                var ahead=new Vector2(Sin(a),Cos(a));
                var bar=pole.Point-ahead*2.14f;
                foreach(var path in routes)
                {
                    float d=path.Project(bar);
                    var toPole=bar-path.At(d);
                    if(toPole.sqrMagnitude>11*11 || Vector2.Dot(path.Axis(d),ahead)<.91f)continue;
                    path.gates.Add(new Gate(d,Shift(pole.Point)));
                }
            }
        }

        internal Vector4 Lamps(Vector2 post,bool side)
        {
            float t=Repeat(Clock+Shift(post),Cycle);
            bool green=side?t>=SideStart && t<SideEnd:t<GreenEnd;
            bool change=side?t>=SideEnd && t<SideAmberEnd:t>=GreenEnd && t<AmberEnd;
            bool prepare=side?t>=SideStart-1.3f && t<SideStart:t>=Cycle-1.3f;
            bool walk=side?t<GreenEnd-2:t>=SideStart && t<SideEnd-1;
            return new Vector4(!green && !change?1:0,change || prepare?1:0,green?1:0,walk?1:0);
        }

        // The overhead lens can rise above the windscreen when the
        // driver stops near the bar. Repeat its aspect in the instrument
        // cluster only inside the approach and facing that same arm.
        internal enum Aspect { None,Red,Prepare,Amber,Green }
        internal readonly struct Reading
        {
            public readonly Aspect aspect;
            public readonly float distance;
            public readonly int seconds;
            public Reading(Aspect aspect,float distance,int seconds)
            {
                this.aspect=aspect;
                this.distance=distance;
                this.seconds=seconds;
            }
        }
        Survey.Item[] signals;
        internal Reading AheadLight(Vector2 nose,Vector2 drive)
        {
            if(signals==null)return default;
            Reading result=default;
            foreach(var pole in signals)
            {
                float a=pole.yaw*Deg2Rad;
                var arm=new Vector2(Sin(a),Cos(a));
                if(Vector2.Dot(arm,drive)<.886f)continue;
                var to=pole.Point-nose;
                float range=Vector2.Dot(arm,to)-2.14f;
                if(range<-.75f || range>58 || result.aspect!=Aspect.None && range>result.distance)continue;
                float across=to.x*arm.y-to.y*arm.x;
                bool side=SideArm(pole.yaw);
                float span=side?8.8f:pole.Point.y>100?11.8f:14.42f;
                if(across<.81f || across>span)continue;
                float t=Repeat(Clock+Shift(pole.Point),Cycle);
                var code=Lamps(pole.Point,side);
                var aspect=code.z>0?Aspect.Green:code.x==0?Aspect.Amber:code.y>0?Aspect.Prepare:Aspect.Red;
                float next=side?SideStart:0;
                int wait=CeilToInt(Repeat(next-t,Cycle));
                result=new Reading(aspect,Max(0,range),aspect==Aspect.Red || aspect==Aspect.Prepare?wait:0);
            }
            return result;
        }

        // Every lane on a carriageway uses the same stop line. Once a
        // vehicle's nose crosses it on green, let the tail clear the road.
        // On amber coast through only inside the braking distance and with
        // enough time left. Re-check after each substep in case the queue
        // or a pedestrian slows the car down.
        static bool CrossOnAmber(float phase,float distance,float speed)
        {
            if(phase>=AmberEnd || speed<.8f)return false;
            float threshold=speed*(.25f+speed/(2*ApproachBrake));
            return distance<threshold && distance+NoseMargin<speed*(AmberEnd-phase-.06f);
        }

        static void ObserveSignals(Car car,float now,float dt,ref float room,ref float goal)
        {
            foreach(var gate in car.path.gates)
            {
                float ahead=gate.line-car.s-car.half;
                if(ahead<0 || ahead>64)continue;
                float phase=gate.Phase(now);
                float d=Max(0,ahead-NoseMargin);
                if(phase<GreenEnd){car.held=null;continue;}
                if(car.held!=gate && CrossOnAmber(phase,d,car.speed))continue;
                car.held=gate;
                room=Min(room,d);
                goal=Min(goal,Max(0,Sqrt(2*ApproachBrake*d)-ApproachBrake*dt));
            }
        }
    }
}
