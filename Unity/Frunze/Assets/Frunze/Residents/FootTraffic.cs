using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;
using Walker=Frunze.Residents.Walker;

namespace Frunze
{
    /// <summary>Short-range steering on the district's mapped pavements.
    /// Parked vehicles, walls, trees, buildings and the boundary share Explorer's
    /// clearance test. Reserve all three moving lanes, including bus overhang.</summary>
    internal sealed class FootTraffic
    {
        readonly ObstacleMap obstacles;
        readonly List<(Vector2 a,Vector2 b,Rect area)> lanes=new();
        const float RoadMargin=3.41f+1.61f+.6f;
        Vector2 observer,velocity;
        bool tracking;
        float playerSpeed;
        Vector2 travel,across;

        public FootTraffic(District district)
        {
            var journey=Application.isPlaying?Object.FindAnyObjectByType<Journey>():null;
            obstacles=journey && journey.district==district && journey.Player!=null?
                journey.Player.Obstacles:new ObstacleMap(district);
            foreach(var lane in district.Data.routes)
                for(int i=1;i<lane.p.Length;i++)
                {
                    var a=lane.p[i-1];var b=lane.p[i];
                    var low=Vector2.Min(a,b)-Vector2.one*RoadMargin;
                    var high=Vector2.Max(a,b)+Vector2.one*RoadMargin;
                    lanes.Add((a,b,new Rect(low,high-low)));
                }
        }

        internal bool Open(Vector2 p)
        {
            if(obstacles.Driver.HasValue && obstacles.Driver.Value.Near(p,.43f))return false;
            return obstacles.Clear(p,.03f);
        }

        public bool Clear(Vector2 p)
        {
            if(!Open(p))return false;
            foreach(var lane in lanes)
                if(lane.area.Contains(p) &&
                   MapGeometry.DistanceVector(p,lane.a,lane.b).sqrMagnitude<RoadMargin*RoadMargin)return false;
            return true;
        }

        public bool Space(Vector2 p,List<Walker> paths)
        {
            if(!Clear(p))return false;
            foreach(var other in paths)if((p-other.position).sqrMagnitude<1.1f*1.1f)return false;
            return true;
        }

        public void ResetObserver()=>tracking=false;

        public void Advance(List<Walker> paths,Vector2 eye,float height,float dt)
        {
            var delta=eye-observer;
            velocity=tracking && delta.sqrMagnitude<4?Vector2.ClampMagnitude(delta/dt,6):Vector2.zero;
            playerSpeed=velocity.magnitude;
            travel=playerSpeed>.2f?velocity/playerSpeed:Vector2.zero;
            across=new Vector2(travel.y,-travel.x);
            observer=eye;
            tracking=Abs(height)<1.7f;
            // Short substeps keep hard clearance independent of frame rate.
            int steps=CeilToInt(dt/.05f);
            float step=dt/steps;
            for(int i=0;i<steps;i++)
            {
                foreach(var w in paths)
                {
                    float distance=(eye-w.position).sqrMagnitude;
                    if(distance>165*165 && w.crossing==null)continue;
                    w.clock+=step;
                    if(w.crossing!=null)
                    {
                        w.crossing.Plan(w,this,tracking,observer);
                        Move(w,paths,step);
                        continue;
                    }
                    w.think-=step;
                    if(w.think<=0)
                    {
                        Plan(w,paths);
                        w.think=distance<36*36?.087f:.23f;
                    }
                    Move(w,paths,step);
                }
            }
        }

        // Anticipate closest approach. For head-on encounters both walkers
        // prefer their own right; otherwise keep the side already established.
        static void Yield(Vector2 delta,Vector2 relative,Vector2 forward,float radius,ref float side,ref float pace)
        {
            float along=Vector2.Dot(delta,forward);
            if(along<-.28f)return;
            float time=Clamp(Vector2.Dot(delta,relative)/Max(.01f,relative.sqrMagnitude),0,1.55f);
            var miss=delta-time*relative;
            if(miss.sqrMagnitude>radius*radius)return;
            float lateral=delta.x*forward.y-delta.y*forward.x;
            float urgency=1-SmoothStep(0,1,along/3.3f);
            side+=(lateral>.14f?-1:1)*urgency*1.25f;
            if(Abs(lateral)<radius*.9f)pace=Min(pace,Lerp(.24f,1,Clamp01((along-.4f)/1.35f)));
        }

        void Plan(Walker w,List<Walker> paths)
        {
            var offset=observer-w.position;
            float d=offset.sqrMagnitude;
            if(w.idle)
            {
                // Make room for a passer-by, then step back to the conversation.
                w.desired=Vector2.ClampMagnitude((w.home-w.position)*1.9f,.65f);
                if(tracking && playerSpeed<.2f && d<1.25f)
                    w.desired-=offset.normalized*Max(0,1.15f-Sqrt(d))*2.4f;
                if(w.partner!=null)
                    w.facing=Survey.Yaw(w.partner.position-w.position)+15*w.speaker;
                return;
            }
            if(w.toCorner && (w.corner.Value-w.position).sqrMagnitude<.65f*.65f)
                w.toCorner=false;
            if((!w.toCorner && (w.goal-w.position).sqrMagnitude<.32f*.32f)||w.blocked>.86f)
            {
                (w.goal,w.home)=(w.home,w.goal);
                w.toCorner=w.corner.HasValue && !w.toCorner;
                w.wait=.72f+.42f*Sin(w.clock);
                w.blocked=0;
            }
            var start=w.toCorner?w.home:w.corner??w.home;
            var end=w.toCorner?w.corner.Value:w.goal;
            var toward=end-w.position;
            float length=toward.magnitude;
            var dir=toward.normalized;
            var right=new Vector2(dir.y,-dir.x);
            float lateral=0,pace=Clamp01(length/1.1f);
            foreach(var other in paths)
            {
                var diff=other.position-w.position;
                if(other==w||diff.sqrMagnitude>12)continue;
                Yield(diff,dir*w.pace-other.velocity,dir,other.idle?.9f:.8f,ref lateral,ref pace);
            }
            if(tracking && playerSpeed<.2f && d<25)Yield(offset,dir*w.pace-velocity,dir,1.04f,ref lateral,ref pace);
            // Prefer the surveyed centreline again once the obstruction clears.
            var drift=MapGeometry.DistanceVector(w.position,start,end);
            float correction=Clamp(Vector2.Dot(drift,right)*.64f,-.55f,.55f);
            var wish=(dir+right*Clamp(lateral-correction,-1.4f,1.4f)).normalized;
            w.desired=Vector2.zero;
            for(int i=0;i<5;i++)
            {
                var candidate=i==0?wish:(dir*.65f+right*((i%2==0?-1:1)*(i<3?.55f:1.75f))).normalized;
                if(!Clear(w.position+candidate*.42f)||!Clear(w.position+candidate*1.12f))continue;
                w.desired=candidate*w.pace*pace;
                break;
            }
            w.facing=Survey.Yaw(w.desired==Vector2.zero?dir:w.desired);
        }

        // Someone approaching from behind can overtake us. Reserve a strip
        // along their predicted line of travel, including at a sprint.
        bool MakeRoom(Walker w,List<Walker> paths,ref Vector2 target)
        {
            if(playerSpeed<.2f)return false;
            var offset=w.position-observer;
            float along=Vector2.Dot(offset,travel);
            if(along<-.55f || along>8)return false;
            float closing=playerSpeed-Vector2.Dot(target,travel);
            if(along>Max(1,closing*1.26f))return false;
            float lateral=Vector2.Dot(offset,across);
            if(Abs(lateral)>1.1f)return false;
            float side=Abs(lateral)>.10f?Sign(lateral):-1;
            bool Free(float sign)
            {
                var goal=w.position+across*(sign*.93f-lateral);
                if(!Clear(goal))return false;
                foreach(var other in paths)
                    if(other!=w && (other.position-goal).sqrMagnitude<.69f*.69f)return false;
                return true;
            }
            if(Abs(lateral)<.36f && !Free(side) && Free(-side))side=-side;
            float margin=side*.98f-lateral;
            float time=Clamp(along/Max(.1f,closing),.25f,1);
            float rate=Clamp(margin*2/time,-1.62f,1.62f);
            target=travel*Vector2.Dot(target,travel)*Lerp(.55f,1,Abs(lateral))+across*rate;
            return true;
        }

        void Move(Walker w,List<Walker> paths,float dt)
        {
            bool waiting=w.wait>0;
            if(waiting)w.wait-=dt;
            float lastYaw=w.yaw;
            w.yaw=MoveTowardsAngle(w.yaw,w.facing,dt*155);
            float turning=Abs(DeltaAngle(lastYaw,w.yaw))/(dt*155);
            float alignment=Clamp01(1.35f-Abs(DeltaAngle(w.yaw,w.facing))/80);
            var target=waiting?Vector2.zero:w.desired*alignment;
            bool sidestep=tracking && MakeRoom(w,paths,ref target);
            w.velocity=Vector2.MoveTowards(w.velocity,target,dt*(sidestep?7.5f:3.6f));
            var next=w.position+w.velocity*dt;
            // Separate only the moving resident. Never redirect the player.
            if(tracking && (next-observer).sqrMagnitude<.64f*.64f)
            {
                var away=(next-observer).normalized;
                if(away==Vector2.zero)away=Survey.Direction(w.yaw+90);
                next=Vector2.MoveTowards(next,observer+away*.64f,dt*Max(1.5f,playerSpeed));
                w.velocity=(next-w.position)/dt;
            }
            bool blocked=false;
            if(w.velocity.sqrMagnitude>.0001f)
            {
                blocked=w.crossing!=null?!Open(next):!Clear(next);
                if(tracking && !sidestep)blocked|=Crowded(w,next,observer,.76f);
                foreach(var other in paths)
                    if(other!=w && Crowded(w,next,other.position,.69f)){blocked=true;break;}
                if(blocked)w.velocity=Vector2.zero;
                else w.position=next;
            }
            float speed=w.velocity.magnitude;
            if(!w.idle && !waiting && speed<.09f && alignment>.7f)w.blocked+=dt;
            else w.blocked=0;
            // Turn in short steps. For lateral avoidance rotate the foot trajectory
            // into the direction of actual travel while the torso keeps its bearing.
            float direction=speed>.08f?DeltaAngle(w.yaw,Survey.Yaw(w.velocity)):0;
            w.direction=MoveTowardsAngle(w.direction,direction,dt*355);
            w.turn=MoveTowards(w.turn,turning*Clamp01(1-speed/w.pace),dt*6);
            float cadence=Min(1.69f,speed/(ResidentRig.StrideLength(w.direction)*w.scale));
            // Shorten each step as we slow down. Turning in place still
            // requires a sequence of weight transfers between the feet.
            float beat=Clamp01(speed/.23f)*w.pace/(1.30f*w.scale);
            float pivot=turning*1.29f;
            w.cycle=Repeat(w.cycle+Max(pivot,Max(beat,cadence))*dt,1);
            w.motion=MoveTowards(w.motion,Clamp01(speed/w.pace),dt*4);
            var delta=observer-w.position;
            float glance=w.partner!=null?-15*w.speaker:w.idle?18*Sin(.83f*w.clock):5*Sin(w.clock*.7f);
            if(tracking && delta.sqrMagnitude<10 && (w.partner==null || Sin(w.clock*1.78f)>.68f))
            {
                float angle=DeltaAngle(w.yaw,Survey.Yaw(delta));
                if(Abs(angle)<100)glance=Clamp(angle,-39,39);
            }
            w.look=MoveTowards(w.look,glance,dt*86);
        }

        static bool Crowded(Walker w,Vector2 next,Vector2 point,float radius)
        {
            float dist=(next-point).sqrMagnitude;
            return dist<radius*radius && dist<(w.position-point).sqrMagnitude;
        }
    }
}
