using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;
using Car=Frunze.Traffic.Car;

namespace Frunze
{
    /// <summary>Borrow one adjacent lane for a stationary obstruction. Keep a
    /// reservation in both lanes until the rear of the vehicle has merged back.</summary>
    internal struct TransitLane
    {
        public bool active;
        public int extra,buffer;
        public float room;
        public bool tight;
        public bool Backing=>backup>0;
        public float backup;
        float begin,full,back,end,center;

        public bool Occupies(int lane,Car owner)=>lane==owner.lane || active && (lane==extra || lane==buffer);

        public void Offset(float s,ref float lateral,ref float slope,ref int signal)
        {
            if(!active)return;
            float t=InverseLerp(begin,full,s),u=InverseLerp(back,end,s);
            float w=SmoothStep(0,1,t)-SmoothStep(0,1,u);
            float shift=center-lateral;
            slope=(1-w)*slope+shift*6*(t*(1-t)/(full-begin)-u*(1-u)/(end-back));
            lateral+=shift*w;
            signal=s<=full?(shift<=0?-1:1):s>=back-4?(shift<=0?1:-1):0;
        }

        static bool Gap(Car v,int lane,List<Car> cars)
        {
            foreach(var other in cars)
            {
                if(other==v || other.taken || other.path!=v.path || !other.pass.Occupies(lane,other))continue;
                float d=other.s-v.s;
                float gap=Abs(d)-v.half-other.half;
                if(gap<5+1.4f*(d<0?other.speed:v.speed))return false;
            }
            return true;
        }

        // Perpendicular projections of a parked rectangle onto the local
        // avenue tangent. The route has only a handful of long segments.
        static void Project(Traffic.Path path,(Vector2 point,float yaw,float halfLength,float halfWidth) o,
                            out float s,out float lateral,out float length,out float width)
        {
            s=path.Project(o.point);
            var f=path.Axis(s);
            var right=new Vector2(f.y,-f.x);
            lateral=Vector2.Dot(o.point-path.At(s),right);
            var axis=Survey.Direction(o.yaw);
            float along=Abs(Vector2.Dot(f,axis)),across=Abs(Vector2.Dot(right,axis));
            length=o.halfLength*along+o.halfWidth*across;
            width=o.halfLength*across+o.halfWidth*along;
        }

        public void Consider(Car v,List<Car> cars,List<(Vector2 point,float yaw,float halfLength,float halfWidth)> parked)
        {
            room=float.PositiveInfinity;
            backup=0;
            if(active && v.s>=end)active=false;
            if(active && v.s>=full+2)buffer=-1;
            if(active || v.Servicing || parked==null || parked.Count==0)return;
            float first=float.PositiveInfinity,last=0;
            float span=v.IsBus?25:19;
            foreach(var o in parked)
            {
                if((o.point-v.point).sqrMagnitude>81*81)continue;
                Project(v.path,o,out float s,out float lateral,out float length,out float width);
                float start=s-length-v.half;
                if(s<=v.s || start-v.s>span+31)continue;
                Traffic.Lane(v,s,out float center,out _,out _);
                if(Abs(lateral-center)>width+v.width+.32f)continue;
                first=Min(first,start);
                last=Max(last,s+length+v.half);
            }
            if(float.IsPositiveInfinity(first))return;
            // Hold far enough back to get a turning radius when a gap opens.
            room=Max(0,first-v.s-span*.78f);
            float gap=first-v.s;
            if(gap>span+6 || last+span+3>=v.path.Length)return;
            float need=v.IsBus?13:7.4f;
            if(gap<need)
            {
                // A driver may have parked after we were already waiting on
                // their bumper. Ease back only with clear road behind us.
                if(v.speed>.05f || v.s<need+10)return;
                foreach(var rear in cars)
                {
                    if(rear==v || rear.taken || rear.path!=v.path || !rear.pass.Occupies(v.lane,rear))continue;
                    float d=v.s-rear.s;
                    if(d>0 && d<v.half+rear.half+need-gap+rear.speed*1.7f+4)return;
                }
                foreach(var o in parked)
                {
                    if((o.point-v.point).sqrMagnitude>32*32)continue;
                    Project(v.path,o,out float s,out float lateral,out float length,out float width);
                    if(s>=v.s || Abs(lateral-Traffic.LaneWidth*(1-v.lane))>width+v.width+.45f)continue;
                    if(v.s-s<length+v.half+need-gap+2)return;
                }
                backup=need-gap+.2f;
                return;
            }
            for(int i=0;i<(v.lane==1?2:1);i++)
            {
                int lane=v.lane==1?(i==0?2:0):1;
                if(!Gap(v,lane,cars))continue;
                tight=gap<span*.88f;
                // The corners of a long coach sweep into the far lane on a
                // short approach. Reserve the additional space before turning.
                buffer=tight && lane==1?2-v.lane:-1;
                if(buffer>=0 && !Gap(v,buffer,cars))continue;
                center=Traffic.LaneWidth*(1-lane);
                bool clear=true;
                foreach(var o in parked)
                {
                    if((o.point-v.point).sqrMagnitude>130*130)continue;
                    Project(v.path,o,out float s,out float lateral,out float length,out float width);
                    if(s+length<v.s-v.half || s-length>last+span+v.half+3)continue;
                    if(Abs(lateral-center)<width+v.width+.3f){clear=false;break;}
                }
                if(!clear)continue;
                active=true;
                extra=lane;
                begin=v.s;
                full=first-1;
                back=last+2;
                end=back+span;
                room=float.PositiveInfinity;
                // A bus cannot open its doors from a passing lane. Continue to
                // the next platform if this one falls inside the diversion.
                if(v.Berth!=null && v.remaining<=end-v.s+2)v.NextStop();
                return;
            }
        }
    }
}
