using UnityEngine;
using static UnityEngine.Mathf;

namespace Frunze
{
    internal sealed partial class Traffic
    {
        public enum Phase { Running, Delayed, Ready, Boarding, Closing, Diverted, Suspended }

        public readonly struct Arrival
        {
            public readonly Phase state;
            public readonly float metres;
            public readonly int seconds;
            public Arrival(Phase state,float metres=0,int seconds=0)
            {
                this.state=state;
                this.metres=metres;
                this.seconds=seconds;
            }
        }

        // Integrate a trapezoidal speed profile with the same launch and
        // braking rates as Plan. The result is a forecast. Other traffic,
        // pedestrians, hailing and departures can change it on the next tick.
        static float SegmentSeconds(float d,float speed,float cruise)
        {
            if(d<.015f)return 0;
            const float a=BusAcceleration,b=BerthDeceleration;
            float v=Min(speed,Sqrt(2*b*d));
            float peak=Min(cruise,Sqrt((2*d+v*v/a)/(1/a+1/b)));
            float run=Max(0,d-.5f*((peak*peak-v*v)/a+peak*peak/b));
            return (peak-v)/a+run/Max(.1f,peak)+peak/b;
        }

        static float Estimate(Car coach,TransitStop goal)
        {
            // Account for intermediate platforms, including the remaining
            // dwell if this bus is currently exchanging passengers upstream.
            var path=coach.path;
            int at=coach.target;
            if(at<0)return float.PositiveInfinity;
            float t=coach.Servicing?coach.Berth.SecondsToLeave:
                SegmentSeconds(coach.remaining,coach.speed,coach.cruise);
            for(int i=0;i<path.stops.Count;i++)
            {
                var station=path.stops[at];
                if(station==goal)return t;
                if(i>0 || !coach.Servicing)t+=TransitStop.NominalDwell;
                at=(at+1)%path.stops.Count;
                float gap=Repeat(path.stops[at].s-station.s,path.Length);
                t+=SegmentSeconds(gap,0,coach.cruise);
            }
            return float.PositiveInfinity;
        }

        internal Arrival Forecast(TransitStop stop)
        {
            if(stop.vehicle!=null)
                return new Arrival(stop.Departing ? Phase.Closing :
                    stop.opening>.95f ? Phase.Boarding : Phase.Ready);
            Car bus=null;
            float nearest=float.PositiveInfinity;
            foreach(var c in cars)
            {
                if(!c.IsBus || c.taken || c.path!=stop.path || c.target<0)continue;
                float distance=c.Berth==stop?c.remaining:Repeat(stop.s-c.s,c.path.Length);
                if(distance>=nearest)continue;
                nearest=distance;
                bus=c;
            }
            if(bus==null)return new Arrival(Phase.Suspended);
            if(!HasService(stop,stop,out var blocked))return new Arrival(Phase.Suspended);
            if(blocked!=null)return new Arrival(Phase.Diverted,nearest);
            if(!bus.Servicing && (bus.speed<.18f && nearest>2 || bus.pass.Backing || bus==requested))
                return new Arrival(Phase.Delayed,nearest);
            float seconds=Estimate(bus,stop);
            if(float.IsInfinity(seconds))return new Arrival(Phase.Suspended);
            return new Arrival(Phase.Running,nearest,Max(1,CeilToInt(seconds)));
        }
    }
}
