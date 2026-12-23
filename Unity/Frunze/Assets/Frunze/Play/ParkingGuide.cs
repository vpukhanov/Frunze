using UnityEngine;
using static UnityEngine.Mathf;

namespace Frunze
{
    public sealed partial class Driving
    {
        const float Range=2.6f;
        float rangeTime;
        int rangeGear;
        public float ParkingClearance { get; private set; }=float.PositiveInfinity;
        public bool NearObstacle=>Active && ParkingClearance<Range && !Serving && !AtStop;

        // Curvature of the rear axle in radians per metre of travel.
        float Curvature=>Tan(Steering)/(2*Car.spec.axle*Car.scale.x);
        internal Vector4 RearGuide
        {
            get
            {
                var spec=Car.spec;
                return new Vector4(Curvature,spec.halfWidth*Car.scale.z,
                    (Bus?2.123f:spec.height*.807f)*Car.scale.y,
                    (spec.halfLength+.068f-spec.axle)*Car.scale.x);
            }
        }

        // Check the swept body along the same rear-axle path as Drive().
        // A central ray misses pillars, parked cars and a swinging front corner.
        // Reuse the current traffic sample and avoid allocations or physics queries.
        void ParkingRange(float dt)
        {
            if(Abs(Speed)>4.2f || Serving || AtStop || Leaving)
            {
                ClearRange();
                return;
            }
            rangeTime-=dt;
            if(rangeTime>0 && rangeGear==Gear && !Blocked)return;
            rangeGear=Gear;
            rangeTime=.086f;
            if(Blocked){ParkingClearance=0;return;}
            var car=Car;
            float k=Curvature;
            float axle=car.spec.axle*car.scale.x;
            var forward=Survey.Direction(car.yaw);
            var side=new Vector2(forward.y,-forward.x);
            // Enclose both bumpers over a short arc in the frame at its
            // midpoint. The lateral allowance includes nose swing about
            // the rear axle. Split only intervals that could contain a hit.
            bool ClearArc(float mid,float half)
            {
                float s=Gear<0?-mid:mid;
                float angle=k*s;
                float a=Sin(angle),halfSine=Sin(.5f*angle),b=2*halfSine*halfSine;
                Vector2 q=car.point+(Abs(k)<.0001f?forward*s:
                    forward*(a/k-axle*b)+side*(b/k+axle*a));
                float yaw=car.yaw+angle*Rad2Deg;
                var body=car.spec.Bounds(q,yaw,car.scale);
                float arc=Abs(k)*half;
                float swing=body.length+axle+.5f*half;
                var sweep=new VehicleHull(q,yaw,body.length+half+arc*(body.width+.5f*swing*arc),
                                           body.width+arc*swing);
                return map.Drivable(sweep,out _) && fleet.ClearOfTraffic(sweep);
            }
            const float stride=Range/8;
            float from=0,step=stride;
            while(from<Range)
            {
                float span=Min(step,Range-from);
                if(!ClearArc(from+span*.5f,span*.5f))
                {
                    if(span<=.0008f){ParkingClearance=from;return;}
                    step=span*.5f;
                    continue;
                }
                from+=span;
                step=Min(stride,step*2);
            }
            ParkingClearance=float.PositiveInfinity;
        }

        void ClearRange(){ParkingClearance=float.PositiveInfinity;rangeTime=0;}
    }
}
