using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;
using Walker=Frunze.Residents.Walker;

namespace Frunze
{
    /// <summary>One continuous trip. The driver, player, friends and approaching
    /// strangers all change how fast the resident covers the route. Arrival is
    /// triggered by physical proximity, never by a cut to the destination.</summary>
    internal sealed class ResidentRoutine
    {
        readonly ResidentRoute initial,via;
        public ResidentRoute route;
        public readonly Walker person;
        readonly float start;
        readonly int side;
        public Walker companion;
        public float hand;
        public int handSide;
        public float station,rest,stay,seat,gesture,phone,bag;
        public int sign;
        public int visits,leaves,connections;
        public bool resting;
        public ResidentPlace Goal=>sign>0?route.b:route.a;
        public bool Seated=>seat>0;
        public float ToGo=>sign>0?route.Length-station:station;
        public bool Child=>person.model>=6;
        public bool Shopping=>route!=ResidentMap.Coffee && companion==null;
        public bool HasBall=>Child && (route.a.kind==Visit.Play || route.b.kind==Visit.Play);
        public const float Flight=.84f;
        public float Toss
        {
            get
            {
                if(!HasBall || !resting || Goal.kind!=Visit.Play || rest<2.35f)return -1;
                float cycle=person.model==6?2.47f:2.81f;
                float t=Repeat(rest-2.35f,cycle)-.56f;
                return stay-rest+t>Flight+.72f?t:-1;
            }
        }
        public float Height
        {
            get
            {
                float t=Toss;
                return t>0 && t<Flight?4.905f*t*(Flight-t):0;
            }
        }

        float progress,stuck,away,lastVisit,playYaw;
        int dodge;
        bool returning;
        TransitStop platform;
        Traffic service;
        Vector2 stopped;
        public Vector2 SeatAnchor=>Goal.point-Survey.Direction(Goal.yaw)*.77f;

        public ResidentRoutine(Walker person,ResidentRoute route,float start,int side,ResidentRoute via)
        {
            this.person=person;
            initial=this.route=route;
            this.via=via;
            this.start=start;
            this.side=side;
        }

        Vector2 Offset(float s,float width)
        {
            var d=route.Tangent(s);
            return new Vector2(d.y,-d.x)*(side*width);
        }

        // At a different time of day an existing traveller can turn homeward
        // but keeps their exact point, footfalls, clothing and current action.
        public void Homeward()
        {
            returning=true;
            if(resting || companion!=null && companion.routine.resting)stay=Min(stay,rest+2.8f);
            else if(sign>0 && (route.a.kind==Visit.Home || route==ResidentMap.Class ||
                route==ResidentMap.AfterGate))LeaveTogether();
        }

        public void Continue()=>returning=false;

        public void Place(int period,float adjust=0)
        {
            var w=person;
            route=initial;
            float fraction=Clamp(Abs(start)+adjust,.012f,.988f);
            sign=start>0?1:-1;
            if(period==2 && route.a.kind==Visit.Home && route.b.kind!=Visit.Play && route.b.kind!=Visit.Bench)
                sign=-1;
            station=progress=fraction*route.Length;
            var tangent=route.Tangent(station);
            w.position=route.At(station)+Offset(station,.485f);
            w.home=sign>0?route.a.point:route.b.point;
            w.goal=Goal.point;
            w.yaw=w.facing=Survey.Yaw(tangent*sign);
            w.velocity=w.desired=tangent*(sign*w.pace);
            w.idle=resting=returning=false;
            platform=null;
            w.footing=default;
            w.motion=1;
            w.wait=w.blocked=w.think=w.turn=w.direction=0;
            rest=stay=stuck=away=seat=gesture=phone=hand=lastVisit=0;
            dodge=0;
            bag=Shopping && (sign<0?route.b.kind:route.a.kind)==Visit.Shop?1:0;
        }

        public void Advance(float dt)
        {
            if(Child && companion!=null)
            {
                // Never reach across the body or through a bag. Re-establish
                // the hold after falling back into step on the other side.
                var parent=companion;
                var d=person.position-parent.position;
                var forward=Survey.Direction(parent.yaw);
                float lateral=d.x*forward.y-d.y*forward.x;
                int arm=lateral>0?0:1;
                if(hand<=0)handSide=arm;
                bool sideBySide=!resting && !parent.idle && arm==handSide && (!HasBall || arm==0)
                    && Abs(lateral)>.61f && Abs(lateral)<1.165f && Abs(Vector2.Dot(forward,d))<.33f
                    && Abs(DeltaAngle(parent.yaw,person.yaw))<31 && person.motion>.45f && parent.motion>.45f;
                hand=MoveTowards(hand,sideBySide?1:0,dt*(sideBySide?2.7f:4.2f));
            }
            if(!resting)return;
            var w=person;
            rest+=dt;
            var goal=Goal;
            float remain=stay-rest;
            float settle=Min(SmoothStep(0,1,(rest-1.4f)/1.82f),SmoothStep(0,1,remain/1.83f));
            float activity=SmoothStep(0,1,rest-.7f)*SmoothStep(0,1,remain);
            if(goal.kind==Visit.Bench)seat=settle;
            if(Shopping && (goal.kind==Visit.Shop || goal.kind==Visit.Home || goal.kind==Visit.Work || goal.kind==Visit.Bus))
                bag=MoveTowards(bag,goal.kind==Visit.Shop?1:0,dt*1.48f*Clamp01(rest-1.9f));
            float cue=Sin(1.04f*w.clock+side);
            gesture=activity*(companion!=null?SmoothStep(0,1,cue):goal.kind==Visit.Shop?.55f*SmoothStep(0,1,cue):0);
            phone=0;
            if(!Child && companion==null && goal.kind!=Visit.Bench)
            {
                if(goal.kind==Visit.Bus || goal.kind==Visit.Work || goal.kind==Visit.Look)
                    phone=activity*SmoothStep(0,1,Min(rest-1.32f,5.6f-rest));
                else if(goal.kind==Visit.Shop || goal.kind==Visit.Home)
                    gesture=Max(gesture,.75f*SmoothStep(0,1,1.6f-Abs(rest-2.3f)));
            }
            // A household whose shift ended in view waits on its own
            // doorstep until off camera. Never lead children back to a
            // playground after dark just to complete another cycle.
            if(remain>0 || returning && (goal.kind==Visit.Home ||
                route==ResidentMap.Class && goal.kind==Visit.School))return;
            if(companion!=null)
            {
                var other=companion.routine;
                // Let the slower walker finish catching up. A blocked
                // companion cannot permanently strand the rest of the group.
                if(other.sign==sign && (!other.resting || other.rest<other.stay-.12f)
                   && rest<stay+6)return;
            }
            LeaveTogether();
        }

        void LeaveTogether()
        {
            // One decision for both members, even on a blocked path or on
            // different sides of the simulation's reduced update radius.
            // A late shift change on the second leg can still require
            // crossing a gate or the kiosk to reach the path to the flat.
            var other=route==initial?via:initial;
            bool homeLink=other!=null && other.a.kind==Visit.Home && other.b.point==Goal.point;
            bool connect=resting && (!returning || homeLink) && (companion==null || companion.routine.resting);
            if(companion!=null && companion.routine.sign==sign)companion.routine.Leave(connect);
            Leave(connect);
        }

        void Leave(bool connect)
        {
            if(resting)leaves++;
            resting=person.idle=false;
            seat=phone=gesture=0;
            platform=null;
            person.desired=Vector2.zero;
            var stop=Goal.point;
            sign=-sign;
            if(connect && via!=null)
            {
                var other=route==initial?via:initial;
                if(other.a.point==stop || other.b.point==stop)
                {
                    route=other;
                    sign=other.a.point==stop?1:-1;
                    station=sign>0?0:other.Length;
                    connections++;
                }
            }
            person.home=person.goal;
            person.goal=Goal.point;
            person.blocked=person.think=stuck=0;
            progress=station;
        }

        void Arrive(FootTraffic space,List<Walker> crowd)
        {
            var w=person;
            resting=w.idle=true;
            visits++;
            rest=stuck=w.blocked=0;
            stopped=w.position;
            w.desired=w.velocity=Vector2.zero;
            var goal=Goal;
            playYaw=goal.yaw;
            if(HasBall && goal.kind==Visit.Play)
            {
                // Leave a free patch of ground on the throwing side.
                for(int i=0;i<8;i++)
                {
                    float yaw=goal.yaw+(i%2==0?i/2:-(i+1)/2)*45;
                    var p=w.position+Survey.Direction(yaw+18)*.58f;
                    if(!space.Clear(p) || !space.CrowdFree(w,p,crowd,.76f))continue;
                    playYaw=yaw;
                    break;
                }
            }
            stay=goal.kind switch
            {
                Visit.Home=>5.8f,
                Visit.Work=>19.2f,
                Visit.Shop=>10.4f,
                Visit.Bus=>17,
                Visit.School=>12.6f,
                Visit.Play=>17.1f,
                Visit.Bench=>22.8f,
                Visit.Gate=>8.4f,
                _=>8.2f
            };
            stay+=1.98f*Sin(1.3f*visits+route.Length);
            if(goal.kind==Visit.Bus && space.service!=null)
            {
                service=space.service;
                float nearest=16*16;
                for(int i=0;i<service.Stops.Count;i++)
                {
                    var stop=service.Stops[i];
                    var sq=(w.position-stop.shelter).sqrMagnitude;
                    if(sq>=nearest)continue;
                    nearest=sq;platform=stop;
                }
                if(platform!=null && service.PassengerNear(w.position,25))
                {
                    float distance=service.NearestArrival(platform);
                    if(distance<140)stay=Max(stay,distance/8.4f+6.5f);
                }
            }
            if(returning && goal.kind!=Visit.Home)stay=4.5f;
            if(companion!=null && companion.routine.resting && companion.routine.sign==sign)
                stay=Max(3,companion.routine.stay-companion.routine.rest);
            lastVisit=w.clock;
            Rest();
        }

        void Rest()
        {
            var w=person;
            var goal=Goal;
            w.facing=goal.yaw;
            if(goal.kind==Visit.Play && HasBall)w.facing=playYaw;
            else if(goal.kind==Visit.Play && companion!=null && companion.routine.HasBall)
                w.facing=Survey.Yaw(companion.position-w.position);
            else if(companion!=null && rest>1.4f && Sin(rest*1.27f)>.17f)
                w.facing=Survey.Yaw(companion.position-w.position);
            else if(goal.kind==Visit.Bus && platform!=null && service.PassengerNear(w.position,25))
            {
                // Follow the real approach, then turn toward the front
                // doors. The transit rider pool owns boarding and seats.
                float distance=platform.vehicle!=null?-3.8f:Min(9,service.NearestArrival(platform));
                float gaze=Survey.Yaw(platform.Parking-platform.forward*distance-w.position);
                w.facing=MoveTowardsAngle(goal.yaw,gaze,68);
            }
            else if(goal.kind==Visit.Bus)w.facing+=SmoothStep(0,1,Sin(rest*.76f))*54;
            else if(goal.kind==Visit.Play || goal.kind==Visit.Look)
                w.facing+=Sin(rest*.64f)*(Child?50:25);
            // Return to the chosen place after making room for a passer-by.
            w.desired=Vector2.ClampMagnitude((stopped-w.position)*1.56f,.53f);
        }

        public float Look(float ordinary)
        {
            var w=person;
            if(Toss>-.28f && Toss<Flight+.25f)return 11;
            if(companion!=null && Sin(w.clock*.79f+side*.91f)>.32f)
                return Clamp(DeltaAngle(w.yaw,Survey.Yaw(companion.position-w.position)),-38,38);
            if(!resting)return ordinary;
            if(Goal.kind==Visit.Bus)return 22*Sin(.75f*rest);
            if(Goal.kind==Visit.Bench)return 18*Sin(.57f*w.clock)+6*Sin(1.26f*w.clock);
            return ordinary*.64f;
        }

        // Far travellers keep the same steering and collision rules with
        // a lower update rate, even when their companion is a step closer.
        public float Throttle(float dt)
        {
            away+=dt;
            if(away<.16f)return 0;
            float result=away;
            away=0;
            return result;
        }

        public void Plan(FootTraffic space,List<Walker> crowd,float seconds)
        {
            var w=person;
            var goal=Goal;
            if(resting){Rest();return;}
            away=0;
            station=route.Locate(w.position,station);
            float remain=ToGo;
            float range=(w.position-goal.point).magnitude;
            bool bench=goal.kind==Visit.Bench;
            float radius=bench?.076f:companion!=null?.79f:.34f;
            // A doorstep can already have a neighbour on it. Queue beside
            // them, leaving the single place on a bench strictly reserved.
            if(!bench && range<1.56f && !space.CrowdFree(w,goal.point,crowd,.73f))radius=1.4f;
            if(companion!=null && companion.routine.resting && (w.position-companion.position).sqrMagnitude<2.4f)
                radius=1.78f;
            if(range<=radius && remain<1.84f && w.clock-lastVisit>1.2f)
            {
                Arrive(space,crowd);
                return;
            }
            if((station-progress)*sign>.15f)
            {
                progress=station;
                stuck=0;dodge=0;
            }
            else stuck+=seconds;
            if(stuck>3.8f && w.clock-lastVisit>2)
            {
                if(companion!=null && companion.routine.resting && range<2.3f){Arrive(space,crowd);return;}
                // A new parked car can completely close a narrow entrance.
                // Walk back to the previous place, never through the car.
                LeaveTogether();
                return;
            }

            float look=stuck>.51f?2.35f:1.19f;
            float aim=Clamp(station+sign*look,0,route.Length);
            var center=route.At(aim);
            float speed=w.pace*Clamp01((Max(range,remain)+.032f)/(bench?.78f:1.05f));
            if(companion!=null)
            {
                float gap=(station-companion.routine.station)*sign;
                if(companion.routine.sign==sign && !companion.routine.resting)
                    speed*=Clamp(1-.38f*gap,.18f,1.26f);
                var delta=companion.position-w.position;
                if(delta.sqrMagnitude>4 && !companion.routine.resting &&
                   (gap>1.48f || gap>0 && Vector2.Dot(delta,center-w.position)<-.24f))
                {
                    w.desired=Vector2.zero;
                    w.facing=Survey.Yaw(companion.position-w.position);
                    return;
                }
                // Side by side on an open pavement. Fall into single file
                // at a narrow door or where there is a parked vehicle.
                var offset=Offset(aim,.494f);
                if(delta.sqrMagnitude>4.2f && gap<=0 && Vector2.Dot(delta,center-w.position)>0)
                    center=Vector2.Lerp(center,companion.position,.52f);
                else if(space.Clear(center+offset) && space.Clear(center-offset))center+=offset;
                else if(Child && remain>2.5f)
                    speed*=Clamp(1-(gap+1)*.53f,.17f,1);
            }
            var toward=center-w.position;
            if(toward.sqrMagnitude<.0001f)toward=goal.point-w.position;
            var dir=toward.normalized;
            float ahead=Min(toward.magnitude,1.11f);
            if(range<.66f && bench)
            {
                dir=(goal.point-w.position).normalized;
                speed=Min(speed,1.59f*range);
            }
            space.Steer(w,crowd,dir,ref speed,ahead,ref dodge,stuck);
        }
    }
}
