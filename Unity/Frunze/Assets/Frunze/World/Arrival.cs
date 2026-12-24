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

        // A platform clock needs to include the queue at the *future*
        // signal phase. The closest vehicle alone is not enough when two
        // cars ahead of it are also waiting for a green. Reuse a scratch
        // copy of this one lane. No rendering, AI, or passenger mutations.
        readonly Car[] preview=new Car[PerLane];
        readonly float[] dwell=new float[PerLane];
        const float ForecastStep=.1f;

        float Estimate(Car coach,TransitStop goal,float metres)
        {
            if(coach.target<0)return float.PositiveInfinity;
            var path=coach.path;
            var live=coach;
            int count=0;
            do
            {
                var v=preview[count]??=new Car();
                v.type=live.type;
                v.path=path;
                v.target=live.target;
                v.remaining=live.remaining;
                v.half=live.half;
                v.s=live.s;
                v.speed=live.speed;
                v.cruise=live.cruise;
                v.held=live.held;
                dwell[count++]=live.Servicing?Max(.01f,live.Berth.SecondsToLeave):0;
                live=live.next;
            }while(count<PerLane && live!=coach && Repeat(live.s-coach.s,path.Length)<metres+75);

            const float dt=ForecastStep;
            float now=Clock;
            int horizon=CeilToInt((metres/4+2*Cycle+TransitStop.NominalDwell*path.stops.Count)/dt);
            for(int step=1;step<=horizon;step++)
            {
                float t=step*dt;
                // Travel in lane order. A car sees its leader's state from
                // the beginning of the step, just as it does in Plan.
                for(int i=0;i<count;i++)
                {
                    var v=preview[i];
                    if(dwell[i]>0)
                    {
                        dwell[i]-=dt;
                        if(dwell[i]<=0)v.NextStop();
                        continue;
                    }
                    float room=float.PositiveInfinity,speed=v.cruise;
                    ObserveSignals(v,now+t,dt,ref room,ref speed);
                    if(i+1<count)
                    {
                        var front=preview[i+1];
                        float gap=Repeat(front.s-v.s,path.Length)-v.half-front.half;
                        FollowGap(v,front,gap,ref room,ref speed);
                    }
                    StopAtBerth(v,dt,ref room,ref speed);
                    Integrate(v,room,speed,dt,false);
                    v.speed=v.planned;
                    v.s=Repeat(v.s+v.advance,path.Length);
                    if(v.target<0)continue;
                    v.remaining=Max(0,v.remaining-v.advance);
                    if(v.remaining>.78f*dt*dt || v.speed>0)continue;
                    if(i==0 && v.Berth==goal)return t;
                    v.s=v.Berth.s;
                    v.remaining=0;
                    dwell[i]=TransitStop.NominalDwell;
                }
            }
            return float.PositiveInfinity;
        }

        // A coach stopped at a scheduled red is still on its timetable.
        // Leave the delay state for a blockage, a hail or a manoeuvre.
        bool AtRed(Car bus)
        {
            float now=Clock;
            foreach(var gate in bus.path.gates)
            {
                float d=gate.line-bus.s;
                if(d>=0 && d<=45 && gate.Phase(now)>=GreenEnd)return true;
            }
            return false;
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
            if(!bus.Servicing && (bus.speed<.18f && nearest>2 && !AtRed(bus) || bus.pass.Backing || bus==requested))
                return new Arrival(Phase.Delayed,nearest);
            float seconds=Estimate(bus,stop,nearest);
            if(float.IsInfinity(seconds))return new Arrival(Phase.Suspended);
            return new Arrival(Phase.Running,nearest,Max(1,CeilToInt(seconds)));
        }
    }
}
