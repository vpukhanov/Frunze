using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Frunze
{
    /// <summary>Dimensions of the local Blender bodywork, in metres. All car
    /// transforms share a +X nose, +Z left and a centreline at wheel height 0.</summary>
    internal readonly struct VehicleSpec
    {
        public readonly string key;
        public readonly float halfLength,halfWidth,height,axle,radius;
        public bool Bus=>key=="Bus";
        // Waist of the door and cowl in the Blender kit. Eye positions
        // and seat pads share these measurements, before per-car scale.
        public float Belt=>key switch
        {
            "Liftback"=>.91f,"Estate"=>.931f,"SUV"=>1.054f,"City"=>.876f,"Compact"=>.862f,
            "Courier"=>1.061f,"Wagon"=>.887f,"Saloon"=>.862f,"Crossover"=>1.018f,_=>.91f
        };
        public bool Tall=>height>1.59f || key=="Estate" || key=="Wagon";

        VehicleSpec(string key,float x,float z,float h,float axle,float radius)
        {
            this.key=key;halfLength=x;halfWidth=z;height=h;this.axle=axle;this.radius=radius;
        }

        public static VehicleSpec Of(string key) => key switch {
            "City"      => new(key,1.981f,.838f,1.522f,1.228f,.304f),
            "Liftback"  => new(key,2.331f,.906f,1.459f,1.371f,.317f),
            "Estate"    => new(key,2.343f,.907f,1.53f,1.388f,.331f),
            "SUV"       => new(key,2.283f,.941f,1.75f,1.348f,.361f),
            "Saloon"    => new(key,2.326f,.915f,1.435f,1.375f,.32f),
            "Wagon"     => new(key,2.28f,.866f,1.53f,1.39f,.33f),
            "Crossover" => new(key,2.235f,.915f,1.75f,1.34f,.36f),
            "Compact"   => new(key,2.022f,.866f,1.514f,1.223f,.31f),
            "Courier"   => new(key,2.368f,.915f,2.088f,1.45f,.35f),
            "Bus"       => new(key,5.37f,1.25f,3.27f,3.175f,.493f),
            _ => default
        };

        public VehicleHull Bounds(Vector2 point,float yaw,Vector3 scale)=>new VehicleHull(point,yaw,
            (halfLength-(Bus?.04f:.105f))*scale.x,(halfWidth-(Bus?0:.045f))*scale.z);
    }

    internal sealed class RoadVehicle
    {
        public VehicleSpec spec;
        public Vector2 point;
        public float yaw;
        public Vector3 scale;
        public Vector4 tint;
        public Vector2[] obstacle;
        public bool used;
        public Traffic.Car service;
        public TransitStop previousStop;
        public Matrix4x4 matrix,distant;
        public VehicleHull Hull=>spec.Bounds(point,yaw,scale);
        // The walk survey reserves a full parking space, including clearance
        // beyond the smaller city car's nose. Its first pickup releases it.
        public VehicleHull AccessBox=>obstacle!=null && !used?new VehicleHull(point,yaw,2.275f,.915f):Hull;

        public void SetPose(Pavement ground,float lean=0,float pitch=0)
        {
            var pos=Survey.World(point,ground.Ground(point)+Max(.004f,ground.Kerb(point)-.055f));
            var rotation=ground.Grade(point,yaw)*Quaternion.Euler(lean,0,pitch);
            matrix=Matrix4x4.TRS(pos,rotation,scale);
            var size=scale;
            if(spec.key=="City" || spec.key=="Compact")size.x*=.86f;
            if(spec.key=="Courier")size.y*=1.22f;
            distant=Matrix4x4.TRS(pos,rotation,size);
        }
    }

    /// <summary>Take a vehicle out of its normal instanced draw only when it
    /// changes hands. A parked vehicle retains its exact model, size and colour.</summary>
    internal sealed class VehicleFleet
    {
        readonly Dictionary<string,StreetBatch> near=new();
        readonly StreetBatch farCar,farVan;
        readonly List<RoadVehicle> stalls=new();
        readonly List<(Vector2 point,float yaw,float halfLength,float halfWidth)> moved=new();
        readonly Pavement ground;
        readonly ObstacleMap map;
        readonly Survey survey;
        readonly StreetLife street;
        readonly List<VehicleHull> trafficBodies=new();
        public RoadVehicle seat {get;private set;}
        public string Candidate {get;private set;}
        public Pickup Offer {get;private set;}
        public bool Wait=>Offer!=Pickup.Ready;
        public bool FlagDown(Vector2 p)=>Offer==Pickup.FlagDown && flowIndex>=0 && traffic.FlagDown(flowIndex,p);
        public int Count=>stalls.Count;
        public RoadVehicle Parked(int i)=>stalls[i];
        int chosen,flowIndex;
        public int Slot=>flowIndex;
        RoadVehicle passing=new();
        Traffic traffic;
        public Traffic ActiveFlow=>street.traffic?traffic:null;

        public VehicleFleet(District district,StreetLife street,ObstacleMap map)
        {
            this.street=street;
            this.map=map;
            ground=district.Terrain;
            survey=district.Data;
            farCar=new StreetBatch(district.street.Get("Distant car"),false);
            farVan=new StreetBatch(district.street.Get("Distant wagon"),false);
            foreach(var group in survey.groups)
            {
                var spec=VehicleSpec.Of(group.key);
                if(spec.key==null)continue;
                near[group.key]=new StreetBatch(district.street.Get(group.key),true,true,64);
                foreach(var row in group.items)
                {
                    var car=new RoadVehicle{spec=spec,point=row.Point,yaw=row.yaw,tint=row.Color,scale=row.scale,obstacle=map.Bay(row.Point)};
                    car.tint.w=stalls.Count%128;
                    car.SetPose(ground);
                    stalls.Add(car);
                }
            }
            near["Bus"]=new StreetBatch(district.street.Get("Bus"),true,true,8);
        }

        public void Connect(Traffic current)
        {
            traffic=current;
            traffic?.SetParked(moved);
            Report();
        }

        public void Report()
        {
            if(seat!=null)
            {
                var box=seat.Hull;
                map.Driver=box;
                traffic?.SetDriver(seat.point,seat.yaw,box.length,box.width);
            }
            else
            {
                map.Driver=null;
                traffic?.SetDriver(null,0,0,0);
            }
        }

        // Query live actors once per frame, outside the steering substeps.
        public void TrafficSnapshot(Vector2 p)
        {
            trafficBodies.Clear();
            if(!street.traffic || traffic==null)return;
            for(int i=0;i<traffic.VehicleCount;i++)
            {
                if(!traffic.TryGetVehicle(i,out var key,out var q,out float yaw,out _,out _))continue;
                if((q-p).sqrMagnitude<24*24)trafficBodies.Add(VehicleSpec.Of(key).Bounds(q,yaw,Vector3.one));
            }
        }

        public bool ClearOfTraffic(in VehicleHull box)
        {
            foreach(var other in trafficBodies)if(box.Touches(other))return false;
            if(!street.people)return true;
            if(street.ResidentInside(box))return false;
            if(street.traffic && traffic!=null)
            {
                int n=CeilToInt(box.length/.67f);
                for(int i=-n;i<=n;i++)
                    if(traffic.PassengerNear(box.Point(i*box.length/n,0),box.width+.31f))return false;
            }
            return true;
        }

        bool ExitClear(Vector2 p)
        {
            if(!map.Clear(p,.205f))return false;
            if(street.people && street.ResidentNear(p,.82f))return false;
            foreach(var other in trafficBodies)if(other.Near(p,.88f))return false;
            return !street.people || !street.traffic || traffic==null || !traffic.PassengerNear(p,.85f);
        }

        public bool StepOut(RoadVehicle car,out Vector2 q,out float yaw,float distance=1.02f)
        {
            var spec=car.spec;
            var box=car.AccessBox;
            for(int attempt=0;attempt<26;attempt++)
            {
                int side=(attempt%2==0?1:-1)*(spec.Bus?-1:1);
                float away=attempt<8?distance:distance+.9f;
                if(attempt<16)
                {
                    float x=attempt%8<2?(spec.Bus?4.24f:.48f):attempt%8<4?-.57f:attempt%8<6?box.length-.14f:-box.length+.1f;
                    q=box.Point(x,side*(box.width+away));
                }
                else if(attempt<22)q=box.Point(side*(box.length+distance),attempt<18?0:attempt<20?.79f:-.79f);
                else q=box.Point(side*(box.length+.78f),attempt<24?box.width+1.03f:-box.width-1.03f);
                yaw=Survey.Yaw(box.center-q)+90;
                if(!ExitClear(q))continue;
                // The door cannot lead through a railing or a courtyard wall.
                Vector2 toward=box.Closest(q);
                if(!map.Clear(Vector2.MoveTowards(toward,q,.56f),-.035f))continue;
                if(!map.Clear((toward+q)*.5f,-.03f))continue;
                return true;
            }
            q=car.point;yaw=car.yaw+90;
            return false;
        }

        bool Accessible(in VehicleHull box,Vector2 from,Vector2 heading,ref float best)
        {
            Vector2 nearest=box.Closest(from);
            float d=Vector2.Distance(nearest,from);
            float facing=Vector2.Dot((box.center-from).normalized,heading);
            float score=d*.54f+1.65f*(1-facing)+(box.HitsEdge(from,from+heading*8,.02f)?0:.76f);
            if(score>=best || d>2.45f || !map.Inside(box.center))return false;
            for(float step=.17f;step<d-.34f;step+=.16f)
                if(!map.Clear(Vector2.MoveTowards(from,nearest,step),-.24f))return false;
            best=score;
            return true;
        }

        public void Probe(Explorer player)
        {
            Candidate=null;
            chosen=flowIndex=-1;
            Offer=Pickup.Ready;
            if(seat!=null || !player.OnGround || player.Altitude>.39f)return;
            var p=player.Point;
            var heading=Survey.Direction(player.Yaw-90);
            float best=6;
            for(int i=0;i<stalls.Count;i++)
            {
                var car=stalls[i];
                if((car.point-p).sqrMagnitude>9*9 || !Accessible(car.AccessBox,p,heading,ref best))continue;
                chosen=i;
                Candidate=car.spec.key;
            }
            if(!street.traffic || traffic==null)return;
            float aim=32;
            for(int i=0;i<traffic.VehicleCount;i++)
            {
                if(!traffic.TryGetVehicle(i,out var key,out var q,out float yaw,out var tint,out float speed))continue;
                var delta=q-p;
                float d2=delta.sqrMagnitude;
                if(d2>32*32)continue;
                var spec=VehicleSpec.Of(key);
                if(spec.key==null)continue;
                var box=spec.Bounds(q,yaw,Vector3.one);
                bool called=traffic.IsRequested(i);
                bool close=d2<=9*9 && Accessible(box,p,heading,ref best);
                if(!close)
                {
                    // Look straight at a vehicle from the pavement to signal it.
                    // Prefer nearby usable doors and the first body on the ray.
                    if(chosen>=0 || (flowIndex>=0 && best<6) || Abs(player.Pitch)>25 || !map.Inside(q))continue;
                    float along=Vector2.Dot(heading,delta);
                    if(along<0 || along>=aim || !box.HitsEdge(p,p+heading*33,.14f))continue;
                    bool hidden=false;
                    var closest=box.Closest(p);
                    float distance=(closest-p).magnitude;
                    for(float step=.24f;step<distance-.15f;step+=.35f)
                        if(!map.Clear(Vector2.MoveTowards(p,closest,step),-.26f)){hidden=true;break;}
                    if(hidden)continue;
                    aim=along;
                }
                flowIndex=i;
                Offer=traffic.Exchanging(i)?close?Pickup.Passengers:Pickup.GetCloser:
                    Abs(speed)>2.15f?called?Pickup.Stopping:Pickup.FlagDown:
                    close?Pickup.Ready:Pickup.GetCloser;
                Candidate=key;
                passing.spec=spec;
                passing.point=q;
                passing.yaw=yaw;
                passing.scale=Vector3.one;
                passing.tint=tint;
                passing.tint.w=(i+67)%128;
            }
        }

        void UpdateStops()
        {
            moved.Clear();
            foreach(var parked in stalls)
            {
                if(!parked.used)continue;
                var box=parked.Hull;
                moved.Add((parked.point,parked.yaw,box.length,box.width));
            }
        }

        public bool Enter()
        {
            if(Candidate==null || Wait || seat!=null)return false;
            if(flowIndex>=0)
            {
                if(!traffic.TakeVehicle(flowIndex))return false;
                seat=passing;
                if(seat.spec.Bus)seat.service=traffic.DetachedBus(flowIndex);
                passing=new RoadVehicle();
            }
            else
            {
                seat=stalls[chosen];
                stalls.RemoveAt(chosen);
                map.Vacate(seat.point,seat.obstacle);
                seat.obstacle=null;
                if(seat.used)UpdateStops();
            }
            Candidate=null;
            seat.used=true;
            seat.SetPose(ground);
            Report();
            return true;
        }

        public void Park()
        {
            if(seat==null)return;
            seat.SetPose(ground);
            seat.obstacle=map.Park(seat.Hull,seat.spec.height*seat.scale.y);
            stalls.Add(seat);
            seat=null;
            UpdateStops();
            Report();
        }

        public int Draw(Vector2 eye,bool air,bool fine,Material material,Vector4 motion,VehicleView view)
        {
            foreach(var pair in near)pair.Value.Clear();
            farCar.Clear();farVan.Clear();
            float range=(fine?1.11f:.8f)*(air?1.29f:1);
            float full=92*range*(fine?1:.64f),end=388*range;
            int count=0;
            foreach(var car in stalls)
            {
                float d=(car.point-eye).sqrMagnitude;
                if(d>end*end)continue;
                if(view!=null && view.Add(car.spec,car.matrix,car.tint,default,d)){count++;continue;}
                if(d<full*full || car.spec.Bus)near[car.spec.key].Add(car.matrix,car.tint);
                else (car.spec.Tall?farVan:farCar).Add(car.distant,car.tint);
                count++;
            }
            if(seat!=null && view!=null)
                view.Cabin(seat.spec,seat.matrix,4,0,!street.driver.Hood,seat.service,street.driver.Platform);
            if(seat!=null && (view==null || !view.Add(seat.spec,seat.matrix,seat.tint,motion,0,true,street.driver.Doors,street.driver.Cabin,street.driver.Speed)))
                near[seat.spec.key].Add(seat.matrix,seat.tint);
            foreach(var pair in near)pair.Value.Submit(material);
            farCar.Submit(material);
            farVan.Submit(material);
            return count+(seat==null?0:1);
        }
    }
}
