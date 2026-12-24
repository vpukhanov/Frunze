using UnityEngine;
using static UnityEngine.Mathf;

namespace Frunze
{
    // The traffic simulation owns the bus. A passenger uses a real seat for
    // one continuous section of its path, never the wrap at the survey edge.
    public sealed class BusTrip
    {
        readonly Journey game;
        readonly Explorer actor;
        readonly VehicleFleet fleet;
        Traffic line;
        TransitStop origin,destination,diverted;
        public bool Blocked=>diverted!=null;
        string Diversion=>GameText.Format("Move the vehicle blocking {0}",GameText.Text(diverted.Name));
        internal Traffic.Car Coach { get; private set; }
        float elapsed,still,look,tilt;
        int seat;
        Vector2 returnTo;
        float returnYaw;
        public bool Active=>Coach!=null;
        public bool Available=>origin!=null && !Active;
        public bool Waiting {get; private set;}
        public float Speed=>Coach?.speed??0;
        public float Approach=>Waiting?line.NearestArrival(origin):0;
        internal Traffic.Arrival Arrival=>Waiting?line.Forecast(origin):default;
        public bool CanStepOut=>Active && Coach.Servicing && Coach.Berth.opening>.9f && !Coach.Berth.Departing;
        public bool Boarding=>Active && Coach.Servicing && Coach.Berth==origin;
        public bool Arriving=>Active && Coach.Servicing && Coach.Berth==destination;
        public float Length=>destination==null?0:destination.s-origin.s;
        public float Remaining=>!Active?Length:Clamp(destination.s-Coach.s,0,Length);
        public Vector2 NextStop=>destination?.shelter??actor.Point;
        public string Name=>destination?.Name??"";
        public Vector3 CameraPoint {get;private set;}
        public Quaternion CameraAim {get;private set;}

        internal BusTrip(Journey journey)
        {
            game=journey;
            actor=game.Player;
            fleet=game.Drive.fleet;
        }

        internal void Clear()
        {
            if(Active)actor.Dismount();
            Coach=null;
            Waiting=false;
            origin=destination=diverted=null;
            line=null;
            still=elapsed=0;
        }

        // Offer a trip on the departure side only. The last platform on each
        // mapped carriageway is for alighting. Routes can have more stops.
        internal void OnFoot()
        {
            if(Active)return;
            var flow=fleet.ActiveFlow;
            TransitStop from=null,to=null,blocked=null;
            if(flow!=null && !game.Driving && !game.Drive.Reserved && actor.OnGround)
            {
                for(int i=0;i<flow.Stops.Count;i++)
                {
                    var stop=flow.Stops[i];
                    var p=stop.Local(actor.Point);
                    if(Abs(p.x)>9.5f || p.y<stop.kerb-.2f || p.y>stop.kerb+6.8f)continue;
                    var stops=stop.path.stops;
                    int next=stops.IndexOf(stop)+1;
                    if(next>=stops.Count || !flow.HasService(stop,stops[next],out blocked))continue;
                    from=stop;
                    to=stops[next];
                    break;
                }
            }
            if(origin!=from || line!=flow)
            {
                if(Waiting)game.Notify("Left the bus queue");
                Clear();
                line=flow;origin=from;destination=to;
            }
            diverted=blocked;
            if(Blocked && Waiting)
            {
                Waiting=false;
                game.Notify(Diversion);
            }
            if(!Waiting || origin?.vehicle==null)return;
            if(origin.DriverService || origin.Departing || origin.opening<.98f)return;
            returnTo=actor.Point;
            returnYaw=actor.Yaw;
            Waiting=false;
            Coach=origin.vehicle;
            seat=0;
            look=24;tilt=4;
            game.Guide.Clear();
            Pose(0);
            game.VehicleChanged();
            game.Play(Cue.Door);
            game.Notify(GameText.Format("Next stop  ·  {0}",GameText.Text(Name)));
        }

        public void Select()
        {
            if(!game.Exploring || game.Driving)return;
            if(Active){SwitchSeat();return;}
            if(Waiting){Waiting=false;game.Notify("Left the bus queue");return;}
            OnFoot();
            if(!Available)return;
            if(Blocked){game.Notify(Diversion);return;}
            Waiting=true;
            game.Play();
            game.Notify(GameText.Format("Waiting for the bus to {0}",GameText.Text(Name)));
            OnFoot();
        }

        public void Exit()
        {
            if(!Active)return;
            if(CanStepOut && TryStepOut(Coach.Berth))return;
            game.Notify(GameText.Format("Getting off at {0}",GameText.Text(Name)));
        }

        public void SwitchSeat()
        {
            if(!Active)return;
            seat=1-seat;
            look=seat==0?26:-26;
            tilt=4;
            Pose(0);
            game.VehicleChanged();
            game.Play();
        }
        internal void Look(Vector2 turn)
        {
            look=Clamp(look+turn.x,-134,134);
            tilt=Clamp(tilt-turn.y,-73,73);
        }

        // Aim from the headrest, just below the eye line of the standing
        // passengers. Seats are taken from the Blender seat rows.
        void Pose(float moved)
        {
            float kneel=Coach.Servicing?BusBody.Kneel*Coach.Berth.opening:0;
            var road=game.district.Terrain;
            var center=Survey.World(Coach.point,road.Ground(Coach.point)+.004f);
            var grade=road.Grade(Coach.point,Coach.yaw);
            float x=seat==0?-2.15f:.418f,z=seat==0?-.834f:.834f;
            var head=new Vector3(x,1.61f-kneel+(seat==0?.106f:0),z);
            if(game.headMotion)
            {
                float roll=Clamp01(Speed*.12f);
                head.y+=Sin(Coach.s*1.21f)*.005f*roll+Sin(elapsed*1.9f)*.0024f;
                head.z+=Sin(Coach.s*.73f)*.004f*roll;
            }
            CameraPoint=center+grade*head;
            CameraAim=grade*Quaternion.Euler(tilt,90+look,0);
            actor.Ride(Survey.Plan(CameraPoint),Repeat(Coach.yaw+90+look,360),Speed,moved,false);
        }

        // The pose and bus must use the same integration step, even at
        // low frame rates. The renderer skips this step in LateUpdate.
        internal void Advance(float dt)
        {
            if(!Active)return;
            if(line!=fleet.ActiveFlow || Coach.taken){Return();return;}
            float before=Coach.s;
            line.StepWithPassenger(Coach,dt);
            float delta=Coach.s-before;
            elapsed+=dt;
            still=Abs(delta)<.01f*dt?still+dt:0;
            if(Abs(delta)>6 || Coach.s>destination.s+.1f || still>42 || elapsed>145)
            {
                Return();
                return;
            }
            if(Arriving && destination.opening>.98f && TryStepOut(destination))return;
            Pose(Abs(delta));
        }

        // Keep the middle door, the queue and the edge of the road free.
        // Wait for a gap if an arriving passenger occupies the first point.
        bool TryStepOut(TransitStop stop)
        {
            fleet.TrafficSnapshot(stop.shelter);
            for(int i=0;i<16;i++)
            for(int j=0;j<5;j++)
            {
                float along=-3.72f+((i&1)==0?1:-1)*((i+1)/2)*.76f;
                var point=stop.World(new Vector2(along,stop.kerb+1.73f+.59f*j));
                if(!fleet.ExitClear(point) || (stop.platform && !line.OnPlatform(point)))continue;
                float heading=Survey.Yaw(stop.Parking-point)+90;
                if(!actor.Travel(point,heading,-5))continue;
                Finish(stop.Name);
                return true;
            }
            return false;
        }
        internal void Return()
        {
            if(!Active){Clear();return;}
            if(!actor.Travel(returnTo,returnYaw))actor.Reset(game.district.Data.landmarks[0]);
            Finish(GameText.Format("Back at {0}",GameText.Text(origin.Name)));
        }
        void Finish(string notice)
        {
            Clear();
            game.Drive.Search();
            game.VehicleChanged();
            game.Play(Cue.Arrival);
            game.Notify(notice);
        }
    }
}
