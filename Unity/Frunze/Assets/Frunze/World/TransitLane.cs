using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;
using Car=Frunze.Traffic.Car;

namespace Frunze
{
    /// <summary>A temporary deviation from the survey lane. Reserve every
    /// affected lane before turning, then leave the original queue intact.</summary>
    internal struct TransitLane
    {
        // Project each abandoned vehicle once per route and simulation tick.
        // The list is shared by reference and can change between ticks.
        public readonly struct Block
        {
            public readonly float s,lateral,length,width;
            public Block(Traffic.Path path,(Vector2 point,float yaw,float halfLength,float halfWidth) o)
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
        }

        public bool active,tight;
        public float room,backup,delay;
        public int request;
        public bool Backing=>backup>0;
        public static float TurningRoom(Car v)=>v.IsBus?13f:7.4f;
        int lanes;
        float begin,full,back,end,center;
        const float Width=Traffic.LaneWidth,Margin=.21f;
        static readonly float[] Adjust={0,.38f,-.38f,.66f,-.66f,.92f,-.92f,1.19f,-1.19f,1.46f,-1.46f};

        const float CoachSpan=25;

        // A parked vehicle can make a driver skip the platform even when
        // the doors themselves are clear. Match the margin and the distance
        // needed either to turn out after the stop or to merge back in.
        internal static bool Bypasses(Car coach,TransitStop stop,in Block b)
        {
            if(b.s-b.length-coach.half>=stop.s+CoachSpan*.78f+1 ||
               b.s+b.length+coach.half+CoachSpan+4<stop.s)return false;
            Traffic.Lane(coach,b.s,out float lateral,out float slope,out _);
            return Abs(lateral-b.lateral)<b.width+Envelope(coach,slope)+Margin;
        }

        public bool Shares(Car other)=>(lanes & (other.pass.active?other.pass.lanes:1<<other.lane))!=0;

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

        bool Gap(Car v,List<Car> cars)
        {
            foreach(var other in cars)
            {
                if(other==v || other.taken || other.path!=v.path || other.lane==v.lane || !Shares(other))continue;
                float d=other.s-v.s;
                if(Abs(d)-v.half-other.half<3.7f+1.16f*(d<0?other.speed:v.speed))return false;
            }
            return true;
        }

        static float Envelope(Car v,float slope)=>(v.width+Abs(slope)*v.half)/Sqrt(1+slope*slope);

        // Keep the complete turning envelope clear of other parked cars,
        // including those beside the approach or the return to this lane.
        bool Clear(Car v)
        {
            foreach(var b in v.path.blocks)
            {
                float reach=b.length+v.half+.35f;
                float from=Max(begin,b.s-reach),to=Min(end,b.s+reach);
                if(to<from)continue;
                int n=Max(1,CeilToInt((to-from)/1.25f));
                for(int i=0;i<=n;i++)
                {
                    float s=Lerp(from,to,(float)i/n);
                    Traffic.Lane(v,s,out float offset,out float slope,out int signal);
                    Offset(s,ref offset,ref slope,ref signal);
                    if(Abs(b.lateral-offset)<b.width+Envelope(v,slope)+Margin)return false;
                }
            }
            return true;
        }

        bool TryLane(Car v,List<Car> cars,int lane,float bias)
        {
            center=Width*(1-lane)+bias;
            if(Abs(center)+v.width>5.36f)return false;
            active=true;
            // Bound the actual sweep of the front and rear corners. A slight
            // adjustment away from a neighbouring lane need not reserve it.
            float low=float.PositiveInfinity,high=float.NegativeInfinity;
            for(int j=0;j<2;j++)
            for(int n=0;n<=8;n++)
            {
                float s=j==0?Lerp(begin,full,n/8f):Lerp(back,end,n/8f);
                Traffic.Lane(v,s,out float offset,out float slope,out int signal);
                Offset(s,ref offset,ref slope,ref signal);
                float radius=Envelope(v,slope)+.18f;
                low=Min(low,offset-radius);
                high=Max(high,offset+radius);
            }
            lanes=1<<v.lane;
            for(int i=0;i<3;i++)
            {
                float x=Width*(1-i);
                if(Abs(x-Clamp(x,low,high))<(i==0?1.56f:1.18f))lanes|=1<<i;
            }
            if(!Clear(v)){active=false;return false;}
            if(!Gap(v,cars))
            {
                if(request==0)request=lanes;
                active=false;
                return false;
            }
            request=0;
            return true;
        }

        // If a driver parks in front of a queue, the lead vehicle may have
        // stopped too close to turn. Ask only the stationary part of the
        // queue to ease back. Each driver checks their own rear clearance.
        public void MakeRoom(Car leader)
        {
            float need=backup;
            var front=leader;
            while(front.previous!=leader)
            {
                var rear=front.previous;
                float gap=front.s-rear.s-front.half-rear.half;
                if(gap<0 || rear.Servicing || rear.pass.active || rear.speed>.06f)break;
                need-=Max(0,gap-1.56f);
                if(need<.02f || need<=rear.pass.backup || rear.s<need+2)break;
                rear.pass.backup=need;
                front=rear;
            }
        }

        public float Reverse(Car v,List<Car> cars,float maxStep)
        {
            float distance=Min(maxStep,backup);
            foreach(var rear in cars)
            {
                if(rear==v || rear.taken || rear.path!=v.path || rear.s>=v.s)continue;
                if(rear.pass.active?!rear.pass.Shares(v):rear.lane!=v.lane)continue;
                float gap=v.s-rear.s-v.half-rear.half;
                distance=Min(distance,gap-1.43f-rear.speed*.83f);
            }
            Traffic.Lane(v,v.s,out float lateral,out float slope,out int _);
            foreach(var o in v.path.blocks)
            {
                if(o.s>=v.s || Abs(o.lateral-lateral)>o.width+Envelope(v,slope)+.45f)continue;
                distance=Min(distance,v.s-o.s-o.length-v.half-1.1f);
            }
            return Max(0,distance);
        }

        public void Consider(Car v,List<Car> cars,float dt)
        {
            delay=request!=0 && v.speed<2.45f?delay+dt:0;
            request=0;
            room=float.PositiveInfinity;
            backup=0;
            if(active && v.s>=end)active=false;
            if(active && v.s>=full)tight=false;
            if(v.Servicing || v.path.blocks.Count==0)return;
            float first=float.PositiveInfinity,last=0;
            float span=v.IsBus?CoachSpan:19;
            // Treat close obstructions as one continuous detour. Otherwise
            // there may be no space left after merging back for a second turn.
            for(int k=0;k<v.path.blocks.Count;k++)
            {
                float before=last;
                foreach(var b in v.path.blocks)
                {
                    float start=b.s-b.length-v.half;
                    if(b.s<=v.s || start>Max(v.s+span+31,last+2*span+4))continue;
                    Traffic.Lane(v,b.s,out float lateral,out float slope,out int signal);
                    Offset(b.s,ref lateral,ref slope,ref signal);
                    if(Abs(lateral-b.lateral)>=b.width+Envelope(v,slope)+Margin)continue;
                    first=Min(first,start);
                    last=Max(last,b.s+b.length+v.half);
                }
                if(last==before)break;
            }
            if(float.IsPositiveInfinity(first))return;
            float gap=first-v.s;
            if(active){room=Max(0,gap-1.14f);return;}
            // Serve a stop before the diversion if that leaves turning room.
            if(v.Berth!=null && gap>=v.remaining+span*.78f+1)return;
            room=Max(0,gap-span*.78f);
            if(gap>span+6 || last+span+3>=v.path.Length)return;
            // The leader must clear its turn before its followers can book
            // the gap. Reserving from the back can deadlock a stopped queue.
            if(v.next!=v && v.next.s>v.s && v.next.s<first+v.half+v.next.half+4 &&
               (!v.next.pass.active || v.next.speed<2.8f))return;
            float need=TurningRoom(v);
            if(gap<need)
            {
                if(v.speed<.05f && v.s>need+2)backup=need-gap+.13f;
                return;
            }

            begin=v.s;
            full=first-1;
            back=last+2;
            end=back+span;
            tight=gap<span*.88f;
            // Prefer a small in-lane adjustment. Only borrow a second lane
            // when one is obstructed and the entire manoeuvre is available.
            for(int delta=0;delta<3;delta++)
            for(int side=1;side>=-1;side-=2)
            {
                int lane=v.lane+delta*side;
                if(lane<0 || lane>2 || delta==0 && side<0)continue;
                foreach(float bias in Adjust)
                {
                    if(delta==0 && Abs(bias)>1)continue;
                    if(!TryLane(v,cars,lane,bias))continue;
                    room=float.PositiveInfinity;
                    // Never open doors from a passing lane.
                    if(v.Berth!=null && v.remaining<=end-v.s+2)v.NextStop();
                    return;
                }
            }
        }
    }
}
