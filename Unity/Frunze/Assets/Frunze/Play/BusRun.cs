using UnityEngine;
using static UnityEngine.Mathf;

namespace Frunze
{
    // A driver may ignore the stops and drive freely. Holding the service
    // brake in a vacant bay engages a short parking assist, then the ordinary
    // stop simulation takes over the two doors and both passenger streams.
    public sealed partial class Driving
    {
        TransitStop next,docking,advised;
        Vector2 startBay;
        float startAngle,parkTime,parkDuration,heldBrake,serviceView;
        int boardedBefore,alightedBefore;
        bool loading;
        internal TransitStop Platform=>loading?docking:null;
        internal TransitStop ServiceStop=>Bus?docking??next:null;
        public bool Serving=>docking!=null;
        public bool Aligning=>Serving && !loading;
        public bool Closing=>Serving && loading && docking.Departing;
        public bool AtStop {get;private set;}
        public int On=>loading?docking.boarded-boardedBefore:0;
        public int Off=>loading?docking.alighted-alightedBefore:0;
        public float Doors=>Serving?docking.opening:0;
        public bool HasStop=>Bus && next!=null;
        public Vector2 NextStop=>next?.Parking??Position;
        public float StopDistance=>Vector2.Distance(NextStop,Position);

        void BeginRoute()
        {
            if(!Bus || fleet.ActiveFlow==null)return;
            foreach(var stop in fleet.ActiveFlow.Stops)
            {
                if((stop.Parking-Position).sqrMagnitude<1 && stop.boarded>0)
                    Car.previousStop=stop;
            }
            PickStop();
        }

        void EndRoute()
        {
            // A map jump or scene reset must not strand a queue on the road.
            if(loading && docking!=null && docking.vehicle==Car.service)docking.Release(true);
            next=docking=advised=null;
            loading=AtStop=false;
            heldBrake=serviceView=0;
        }

        void PickStop()
        {
            next=null;
            AtStop=false;
            if(fleet.ActiveFlow==null)return;
            var ahead=Survey.Direction(Car.yaw);
            float best=float.MaxValue;
            foreach(var s in fleet.ActiveFlow.Stops)
            {
                var delta=s.Parking-Position;
                float dist=delta.magnitude;
                if(s==Car.previousStop)
                {
                    if(dist<28)continue;
                    Car.previousStop=null;
                }
                if(!map.Inside(s.Parking))continue;
                float side=Vector2.Dot(s.right,delta);
                float along=Vector2.Dot(s.forward,delta);
                float facing=Vector2.Dot(s.forward,ahead);
                // Prefer an upcoming stop on this carriageway. A stop behind
                // the bus is useful only as a nearby reversing target.
                if(facing<.25f || along< -3.4f || dist>470)continue;
                float score=dist+Abs(side)*2+55*(1-facing);
                if(score>=best)continue;
                best=score;
                next=s;
                AtStop=facing>.948f && along> -1.1f && along<5.1f && Abs(side)<2.25f && s.vehicle==null;
            }
            if(next==null || StopDistance>21)advised=null;
            if(next!=null && next!=advised && StopDistance<15 && next.vehicle==null)
            {
                game.Notify("Bus stop  ·  Hold the brake beside the kerb");
                advised=next;
            }
        }

        bool BusStep(float dt,bool brake)
        {
            if(fleet.ActiveFlow==null)
            {
                EndRoute();
                return false;
            }
            if(docking==null)
            {
                PickStop();
                heldBrake=AtStop && brake && Abs(Speed)<.6f?heldBrake+dt:0;
                if(heldBrake<.38f)return false;
                heldBrake=0;
                startBay=Position;
                startAngle=Car.yaw;
                parkDuration=Max(.48f,StopDistance/1.58f);
                parkTime=0;
                docking=next;
                for(int n=1;n<=24;n++)
                {
                    if(FreePose(n/24f,out _,out _))continue;
                    docking=null;
                    if(noticeTime<=0){game.Notify("Bus bay obstructed");noticeTime=2;}
                    return false;
                }
                ResetMotor();
                game.Notify("Pulling up to the kerb");
            }
            Braking=true;
            Speed=0;
            if(!loading)
            {
                parkTime+=dt;
                float t=SmoothStep(0,1,parkTime/parkDuration);
                if(docking.vehicle!=null || !FreePose(t,out var pos,out var angle))
                {
                    game.Notify("Bus bay obstructed");
                    docking=null;
                    heldBrake=0;
                    return true;
                }
                var travel=Vector2.Distance(pos,Position);
                spin=Repeat(spin-travel/Car.spec.radius,2*PI);
                Odometer+=travel;
                Car.point=pos;
                Car.yaw=angle;
                Car.SetPose(ground);
                fleet.Report();
                player.Ride(pos,Heading,0,travel,false);
                if(t>=1)
                {
                    boardedBefore=docking.boarded;
                    alightedBefore=docking.alighted;
                    // The detached timetable entry has no path of its own.
                    // Foot placement on a slope needs the actual parked pose.
                    Car.service.point=Car.point;
                    Car.service.yaw=Car.yaw;
                    Car.service.axis=Survey.Direction(Car.yaw);
                    docking.Arrive(Car.service);
                    loading=true;
                    game.Play(Cue.AirBrake);
                }
                return true;
            }
            if(docking.vehicle!=Car.service)
            {
                game.Notify(GameText.Format("Doors closed  ·  {0} on  ·  {1} off",On,Off));
                Car.previousStop=docking;
                game.Play(Cue.AirBrake);
                loading=false;
                docking=null;
                serviceView=0;
                PanHome();
                PickStop();
            }
            return true;
        }

        bool FreePose(float t,out Vector2 position,out float yaw)
        {
            position=Vector2.Lerp(startBay,docking.Parking,t);
            yaw=LerpAngle(startAngle,Survey.Yaw(docking.forward),t);
            var hull=Car.spec.Bounds(position,yaw,Car.scale);
            return map.Drivable(hull,out _) && fleet.ClearOfTraffic(hull);
        }

        bool ServiceCamera(float dt)
        {
            if(!loading)return false;
            // Stay outside the bus, sweeping around its rear toward the kerb.
            // Let the regular collision-aware camera handle confined stops.
            serviceView=Min(1,serviceView+dt*.93f);
            float t=SmoothStep(0,1,serviceView);
            var p=Position+docking.right*(4.62f*t)-docking.forward*Lerp(12.56f,4.18f,t);
            var y=ground.Feet(p)+Lerp(6.62f,1.83f,t);
            var camera=Survey.World(p,y);
            if(!map.CameraClear(camera))return false;
            var target=Survey.World(Position+docking.right*.55f,ground.Feet(Position)+1.54f);
            CameraPoint=camera;
            CameraAim=Quaternion.LookRotation(target-camera);
            return true;
        }
    }
}
