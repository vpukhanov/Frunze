using UnityEngine;
using static UnityEngine.Mathf;

namespace Frunze
{
    /// <summary>One player, many vehicles. The motor uses metres, seconds,
    /// steering angle and the actual distance between each model's axles.</summary>
    public sealed partial class Driving
    {
        internal readonly VehicleFleet fleet;
        readonly Explorer player;
        readonly Pavement ground;
        readonly Journey game;
        RoadVehicle Car=>fleet.seat;
        public bool Active=>Car!=null;
        public ExitGuide Departure {get;}=new();
        public bool CanGuide=>Active && !Bus && game.minimap && !game.Guide.Active && Departure.Available(Position);
        public bool Bus=>Car!=null && Car.spec.Bus;
        public string Model=>Active?Car.spec.key:fleet.Candidate;
        public bool Available=>!Active && fleet.Candidate!=null;
        public bool Waiting=>!Active && fleet.Wait;
        public Pickup Offer=>Active?Pickup.Ready:fleet.Offer;
        int viewMode;
        public bool Hood=>viewMode!=0;
        public bool Cabin=>viewMode==1;
        public bool Braking {get;private set;}
        public bool Leaving {get;private set;}
        public bool Blocked {get;private set;}
        public float Speed {get;private set;}
        public float Steering {get;private set;}
        public float Revs {get;private set;}
        public float Throttle {get;private set;}
        public int Gear {get;private set;}
        public Vector2 Position=>Active?Car.point:player.Point;
        public float Heading=>Active?Repeat(Car.yaw+90,360):player.Yaw;
        public float Maximum=>Bus?20.8f:Car?.spec.key=="Courier"?25f:31f;
        public float Odometer {get;private set;}
        internal Traffic.Reading Approach
        {
            get
            {
                if(!Active || Gear<0 || Serving || AtStop || Leaving)return default;
                var direction=Survey.Direction(Car.yaw);
                var nose=Car.point+direction*(Car.spec.halfLength*Car.scale.x);
                return fleet.ActiveFlow?.AheadLight(nose,direction)??default;
            }
        }
        public Vector3 CameraPoint {get;private set;}
        public Quaternion CameraAim {get;private set;}
        public float Fov=>game.fieldOfView+(Cabin?9:Hood?5:0)+Min(6,Abs(Speed)*.29f);
        // The in-dash display uses the same destination and scale as
        // the rotating paper map. Its centre is shifted to show more ahead.
        internal Vector4 Instruments
        {
            get
            {
                if(!Active)return new Vector4(0,0,-2,-2);
                Vector2 pin=new(-2,-2);
                if(game.Guide.Active || HasStop)
                {
                    Vector2 target=(game.Guide.Active?game.Guide.Goal:NextStop)-Position;
                    Vector2 front=Survey.Direction(Car.yaw);
                    pin=new Vector2((front.y*target.x-front.x*target.y)/224,
                                    Vector2.Dot(front,target)/120-.12f);
                    pin=pin/Max(1,Max(Abs(pin.x)/.456f,Abs(pin.y)/.413f))+Vector2.one*.5f;
                }
                return new Vector4(.098f+.79f*Revs,Gear,pin.x,pin.y);
            }
        }
        internal Vector4 Motion=>Active?new Vector4(spin,Steering,Car.spec.radius,Braking?1:Speed<-.15f?-1:.5f):Vector4.zero;
        float spin,lean,pitch,pan,tilt,idle,arm,lift,shiftDelay,blockedTime,noticeTime,hornDelay;
        bool reverse;
        int reserved=-1;
        public bool Reserved=>reserved>=0;
        Vector2 spawn;
        float spawnYaw;
        readonly ObstacleMap map;

        public Driving(Journey game)
        {
            this.game=game;
            ground=game.district.Terrain;
            player=game.Player;
            map=player.Obstacles;
            fleet=new VehicleFleet(game.district,game.street,map);
        }

        public void Search()=>fleet.Probe(player);

        // A passenger exchange may outlast the brief safe handoff window.
        // A request remains valid only beside that particular vehicle.
        internal void OnFoot()
        {
            Search();
            if(reserved<0)return;
            if(reserved!=fleet.Slot || Offer==Pickup.GetCloser || player.Flight!=Pack.Off)
            {
                reserved=-1;
                game.Notify("Seat request cancelled");
            }
            else if(Offer==Pickup.Ready && !fleet.ActiveFlow.DoorClosing(reserved))
            {
                reserved=-1;
                Interact();
            }
        }

        public bool Interact()
        {
            if(!game.Exploring || game.Riding)return false;
            if(game.Trip.Waiting)game.Trip.Clear();
            if(Active)
            {
                if(Serving){game.Notify("Wait for the doors to close");return false;}
                if(Abs(Speed)>1.1f)
                {
                    Leaving=!Leaving;
                    game.Notify(Leaving?"Braking to get out":"Staying in the vehicle");
                    return true;
                }
                return Exit();
            }
            if(player.Flight!=Pack.Off)return false;
            Search();
            if(reserved>=0 && reserved==fleet.Slot && fleet.ActiveFlow.DoorClosing(reserved))
            {
                reserved=-1;
                game.Notify("Seat request cancelled");
                return false;
            }
            if(!Available){game.Notify("Stand beside a parked or stopped vehicle");return false;}
            if(Waiting)
            {
                if(Offer==Pickup.Passengers)
                {
                    reserved=reserved==fleet.Slot?-1:fleet.Slot;
                    game.Notify(reserved<0?"Seat request cancelled":"Taking over when the doors clear");
                    return false;
                }
                if(Offer==Pickup.FlagDown)
                {
                    bool signalled=fleet.FlagDown(player.Point);
                    game.Notify(signalled?"Signalled  ·  Walk up when it stops":"Wait for a safe place to stop");
                    return signalled;
                }
                game.Notify(Offer switch{
                    Pickup.Stopping=>"Slowing down  ·  Wait by the road",
                    _=>"Walk closer to the door"});
                return false;
            }
            if(!fleet.Enter()){game.Notify("Let the passengers finish first");return false;}
            reserved=-1;
            spawn=Car.point;
            spawnYaw=Car.yaw;
            Departure.Bind(game.district.Data.departures,Model,spawn,spawnYaw,Car.spec.axle*Car.scale.x);
            viewMode=0;
            PanHome();
            ResetMotor();
            BeginRoute();
            player.Ride(Car.point,Heading,0,0,false);
            game.VehicleChanged();
            game.Play(Cue.Door);
            game.Notify(GameText.Format("{0}  ·  Driver’s seat",GameText.Text(Bus?"Bus":Model)));
            return true;
        }

        void ResetMotor()
        {
            Speed=Steering=spin=lean=pitch=shiftDelay=blockedTime=noticeTime=hornDelay=Throttle=Revs=0;
            ClearRange();
            reverse=Braking=Blocked=Leaving=false;
            Gear=1;
        }

        public void LeaveForTravel()
        {
            reserved=-1;
            if(!Active)return;
            Departure.Hide();
            EndRoute();
            fleet.Park();
            ResetMotor();
            player.Dismount();
        }

        bool Exit()
        {
            Speed=0;Leaving=false;
            fleet.TrafficSnapshot(Car.point);
            if(!fleet.StepOut(Car,out var p,out float look))
            {
                game.Notify("No room to get out here");
                return false;
            }
            LeaveForTravel();
            player.Travel(p,look,-7);
            Search();
            game.VehicleChanged();
            game.Play(Cue.Door);
            return true;
        }

        // Always lead the player to a real, available car, even after the
        // original one has been borrowed and left somewhere else.
        public void FindCar()=>NearCar(new Vector2(52.167f,12.03f),"2nd Bondarny Lane");
        public void FindInLot()=>NearCar(new Vector2(5.208f,46.835f),"Bondarny car park");
        public void FindAtWorkshop()=>NearCar(new Vector2(452.70f,-235.30f),"Yaroslavskaya Street");

        void NearCar(Vector2 preferred,string street)
        {
            LeaveForTravel();
            float best=float.PositiveInfinity;
            Survey.Stop stop=null;
            for(int i=0;i<fleet.Count;i++)
            {
                var car=fleet.Parked(i);
                float d=(preferred-car.point).sqrMagnitude;
                if(d>=best || !map.Inside(car.point))continue;
                fleet.TrafficSnapshot(car.point);
                if(!fleet.StepOut(car,out var p,out var yaw,2.31f))continue;
                best=d;
                stop=new Survey.Stop{x=p.x,y=p.y,heading=yaw,pitch=-14,name=street};
            }
            if(stop!=null)game.Travel(stop);
            else game.Restart();
            Search();
        }

        public void Recover()
        {
            if(!Active || Serving)return;
            fleet.TrafficSnapshot(spawn);
            var box=Car.spec.Bounds(spawn,spawnYaw,Car.scale);
            if(!map.Drivable(box,out _) || !fleet.ClearOfTraffic(box))
            {
                game.Notify("The original spot is occupied");
                return;
            }
            Car.point=spawn;
            Car.yaw=spawnYaw;
            Car.SetPose(ground);
            fleet.Report();
            ResetMotor();
            Departure.Recover();
            PanHome();
            player.Ride(Car.point,Heading,0,0,false);
            game.VehicleChanged();
            game.Notify("Returned to the starting spot");
        }

        public void ToggleCamera()
        {
            if(!Active)return;
            viewMode=(viewMode+1)%3;
            PanHome();
            game.Play();
            game.Notify(Cabin?"Driver’s view":Hood?"Bonnet camera":"Follow camera");
        }

        public void Horn()
        {
            if(!Active || hornDelay>0)return;
            hornDelay=.54f;
            game.Play(Bus?Cue.BusHorn:Cue.Horn);
        }

        void PanHome(){pan=tilt=arm=lift=idle=0;}
        public void Look(Vector2 delta)
        {
            if(delta.sqrMagnitude<.0001f)return;
            idle=0;
            pan=Mathf.DeltaAngle(0,pan+delta.x);
            if(Hood)pan=Clamp(pan,Cabin?-111:-75,Cabin?111:75);
            tilt=Clamp(tilt+delta.y,Hood?-21:-41,Hood?43:10);
        }

        // A clear view of the roof can still put a neighbouring car or fence
        // across the boot. Find the shallowest boom angle that also sees the
        // lower bumper. For a required slope m from that bumper to the lens,
        // L(sin(a) - m cos(a)) = bumperY - pivotY - m * reach.
        float BumperLift(Vector3 pivot,float reach,float length,float angle)
        {
            float blend=1-SmoothStep(0,1,InverseLerp(3,10,Abs(Speed)));
            if(blend<=0)return 0;
            var radial=Survey.Plan(Quaternion.Euler(0,Heading+pan,0)*Vector3.back);
            float rim=ground.Feet(Position+radial*reach)+.34f;
            float rise=rim-pivot.y;
            float start=Clamp(angle,0,72)*Deg2Rad;
            float limit=length*Cos(start);
            float slope=(length*Sin(start)-rise)/Max(.1f,limit-reach);
            float target=start;
            for(float d=reach+.03f;d<limit;d+=.15f)
            {
                float top=map.CameraFloor(Position+radial*d)-rim;
                // Ignore the kerb immediately behind a wheel. A few centimetres
                // at that distance would otherwise pitch the camera up sharply.
                if(top<.16f)continue;
                // Cover the full interval between samples, including thin rails.
                float gap=Max(.02f,d-reach-.15f);
                if(top+.025f<=slope*gap)continue;
                slope=(top+.025f)/gap;
                float offset=(rise-slope*reach)/(length*Sqrt(1+slope*slope));
                target=Atan(slope)+Asin(Clamp(offset,-1,1));
                limit=length*Cos(target);
            }
            return Max(0,Min(70,target*Rad2Deg)-angle)*blend;
        }

        public void Camera(float dt,bool cut)
        {
            idle+=dt;
            if(Serving && !Hood && ServiceCamera(dt))return;
            if(idle>1.25f && Abs(Speed)>.45f)
            {
                float recenter=1-Exp(-dt*3.8f);
                pan=LerpAngle(pan,0,recenter);tilt=Lerp(tilt,0,recenter);
            }
            var c=Car;
            float height=c.spec.height*c.scale.y;
            float distance=c.spec.halfLength*c.scale.x;
            var pivot=Survey.World(c.point,ground.Feet(c.point));
            var f=Survey.Direction(c.yaw);
            float road=Atan((ground.Ground(c.point+f*distance)-ground.Ground(c.point-f*distance))/(2*distance))*Rad2Deg;
            if(Cabin)
            {
                // Use the chassis transform (including its lean and kneel)
                // to keep the instrument panel steady while crossing a kerb.
                Vector3 eye=Bus
                    ?new Vector3(4.062f,1.753f-Doors*BusBody.Kneel,.636f)
                    :new Vector3(c.spec.key=="Courier"?.166f:.078f,c.spec.Belt+.331f,.394f);
                CameraPoint=c.matrix.MultiplyPoint3x4(eye);
                CameraAim=c.matrix.rotation*Quaternion.Euler((Bus?8:5.4f)-tilt,90+pan,0);
                return;
            }
            if(Hood)
            {
                var view=ground.Grade(c.point,c.yaw);
                CameraPoint=pivot+view*new Vector3(Bus?distance+.2f:distance*.543f,Bus?2.17f:height*.89f,Bus?.6f:.24f);
                CameraAim=Quaternion.Euler(5-tilt-road,Heading+pan,0);
                return;
            }
            pivot.y+=height*.78f+.43f;
            float angle=(Bus?17.5f:16.2f)-tilt-road;
            float length=distance+(Bus?7.3f:4.8f)+Min(1.27f,Abs(Speed)*.061f);
            float reach=distance*Abs(Cos(pan*Deg2Rad))+c.spec.halfWidth*c.scale.z*Abs(Sin(pan*Deg2Rad));
            float needed=BumperLift(pivot,reach,length,angle);
            float damped=Lerp(lift,needed,1-Exp(-dt*(needed>lift?11:4.1f)));
            lift=arm<=0 || cut ? needed : MoveTowards(lift,damped,62*dt);
            float rise=Min(lift,Max(0,72-angle));
            Vector3 back=Quaternion.Euler(angle+rise,Heading+pan,0)*Vector3.back;
            float max=length;
            for(float d=.6f;d<length+.24f;d+=.24f)
            {
                if(map.CameraClear(pivot+back*Min(d,length)))continue;
                max=Max(.42f,d-.25f);
                break;
            }
            arm=arm<=0 || cut || arm>=max ? max : Lerp(arm,max,1-Exp(-dt*6.8f));
            // Keep the camera above the roof when a wall shortens its boom.
            CameraPoint=pivot+back*arm;
            CameraPoint= new Vector3(CameraPoint.x,Max(CameraPoint.y,pivot.y+height*.235f),CameraPoint.z);
            float down=(Bus?15:13)-tilt-road+rise+Clamp01(1-arm/length)*14;
            // Leave room above the bottom controls, even at narrow field
            // of view. A player's deliberate tilt takes priority.
            Vector2 planar=Survey.Plan(CameraPoint)-c.point;
            float h=ground.Feet(c.point+planar.normalized*reach)+.25f;
            float rear=Atan2(CameraPoint.y-h,planar.magnitude-reach)*Rad2Deg;
            down+=Max(0,rear-down-Fov*.345f)*Clamp01(1-Abs(tilt)*.1f);
            CameraAim=Quaternion.Euler(Min(down,82),Heading+pan,0);
        }

        public void Advance(float dt,Vector2 input,bool boost,bool brake)
        {
            if(!Active || dt<=0)return;
            var start=Position;
            bool hit=false,edge=false;
            hornDelay-=dt;
            noticeTime-=dt;
            if(Leaving){brake=true;input=Vector2.zero;}
            fleet.TrafficSnapshot(start);
            if(Bus && BusStep(dt,brake && !Leaving)){ClearRange();return;}
            float before=Speed;
            int steps=Clamp(CeilToInt(dt*Max(80,Abs(Speed)/.102f)),1,48);
            float h=dt/steps;
            for(int i=0;i<steps;i++)
            {
                Motor(h,input,boost,brake);
                if(!Drive(h,out edge)){hit=true;Speed=0;break;}
            }
            if(hit)
            {
                if(!Blocked && Abs(before)>2.75f && noticeTime<=0)game.Play(Cue.Bump);
                blockedTime+=dt;
                if(noticeTime<=0 && (blockedTime>.22f || Abs(before)>2))
                {
                    game.Notify(edge?"Edge of the mapped area":"Path blocked");
                    noticeTime=2.5f;
                }
            }
            else blockedTime=0;
            Blocked=hit;
            float travel=Vector2.Distance(start,Position);
            Odometer+=travel;
            float force=Clamp((Speed-before)/dt,-11,7);
            pitch=Lerp(pitch,.103f*force,1-Exp(-dt*6.6f));
            lean=Lerp(lean,Clamp(Steering*Speed*Speed*.046f,-1.7f,1.7f),1-Exp(-dt*7.1f));
            Car.SetPose(ground,lean,pitch);
            fleet.Report();
            player.Ride(Car.point,Heading,Abs(Speed),travel,boost);
            ParkingRange(dt);
            if(Departure.Active)
            {
                if(!CanGuide)Departure.Hide();
                else
                {
                    Departure.Update(Position);
                    if(Departure.Finished)game.Notify("Frunze Avenue");
                }
            }
            if(Leaving && Abs(Speed)<.12f)Exit();
        }

        void Motor(float dt,Vector2 input,bool boost,bool brake)
        {
            float v=Abs(Speed);
            var spec=Car.spec;
            // Retain the physical steering lock for a slow parking crawl.
            // Blend into the reduced high-speed lock above walking pace.
            float damp=SmoothStep(0,1,(v-.72f)/1.4f);
            float turn=input.x*(Bus?.64f:.623f)/(1+damp*v*v*(Bus?.0039f:.006f));
            Steering=MoveTowards(Steering,turn,dt*(Abs(input.x)<.05f?2.5f:Bus?1.16f:1.6f));
            float pedal=Abs(input.y)<.09f?0:input.y;
            bool opposite=pedal!=0 && (pedal<0)!=reverse;
            if(!brake && opposite && v<.1f && shiftDelay<=0)
            {
                reverse=!reverse;
                opposite=false;
            }
            if(opposite && v>.1f)shiftDelay=.29f;
            else shiftDelay=Max(0,shiftDelay-dt);
            Braking=brake || opposite;
            Throttle=Braking?0:Abs(pedal);
            float cap=reverse?(Bus?4.2f:7.8f):Maximum*(boost?1:.745f);
            float factor=Bus?.58f:(spec.key=="Courier"?.82f:1);
            bool soft=ground.Sample(Car.point).g>1;
            if(soft)cap*=.62f;
            float rolling=(soft?2.78f:1.04f)+v*v*.0017f;
            if(Braking)Speed=MoveTowards(Speed,0,dt*(brake?13.75f:9.1f)*(Bus?.78f:1));
            else if(Throttle<.05f || v>cap+.01f)Speed=MoveTowards(Speed,0,dt*rolling);
            else
            {
                float force=(boost?7.7f:5.65f)*factor*(soft?.68f:1)*Throttle;
                float grade=ground.Ground(Car.point+Survey.Direction(Car.yaw))-ground.Ground(Car.point);
                float dv=Max(.31f,force*(1-.62f*v/cap)-(reverse?-1:1)*grade*8.2f);
                Speed=MoveTowards(Speed,(reverse?-1:1)*cap,dv*dt);
            }
            float span=Bus?4.5f:6.75f;
            Gear=reverse?-1:Mathf.Min(5,1+FloorToInt(v/span));
            float rpm=reverse?v/8:(v/span-(Gear-1))*.72f+(Gear>1?.24f:0);
            Revs=Lerp(Revs,Clamp01(rpm+.15f*Throttle),1-Exp(-dt*8));
        }

        bool Drive(float dt,out bool edge)
        {
            edge=false;
            float distance=Speed*dt;
            if(Abs(distance)<1e-7f)return true;
            float wheelbase=2*Car.spec.axle*Car.scale.x;
            float delta=distance*Tan(Steering)/wheelbase*Rad2Deg;
            float yaw=Car.yaw+delta;
            // The rear axle follows the trajectory and the nose swings out.
            var p=Car.point+Survey.Direction(Car.yaw+delta*.5f)*distance
                +(Survey.Direction(yaw)-Survey.Direction(Car.yaw))*(wheelbase*.5f);
            var next=Car.spec.Bounds(p,yaw,Car.scale);
            if(!map.Drivable(next,out edge) || !fleet.ClearOfTraffic(next))return false;
            Car.point=p;
            Car.yaw=Repeat(yaw,360);
            spin=Repeat(spin-distance/(Car.spec.radius*Car.scale.y),2*PI);
            return true;
        }
    }
}
