using System;
using UnityEngine;

namespace Frunze
{
    public enum Pack { Off, Hover, Landing }

    /// <summary>Deterministic first-person locomotion. A single physics model
    /// serves ground, ramps, roofs, jumps and free flight. No dependency on UI.</summary>
    public sealed class Explorer
    {
        public const float EyeLevel=1.67f, MaxAltitude=195, BoostSpeed=34;
        readonly Pavement terrain;
        public ObstacleMap Obstacles { get; }
        public Vector2 Point {get; private set;}
        public float Yaw {get; private set;}
        public float Pitch {get; private set;}
        public float Feet {get; private set;}
        public float Speed {get; private set;}
        public float Distance {get; private set;}
        public float Altitude {get; private set;}
        public float Vertical => vertical;
        public bool Boosting {get; private set;}
        public Pack Flight {get; private set;}
        public bool OnGround => !air && Flight==Pack.Off;
        public bool Bob {get;set;}=true;
        public Vector3 Eye => Survey.World(Point,Feet+EyeLevel+bob);
        public Quaternion Aim => Quaternion.Euler(-Pitch,Yaw,0);
        public event Action Boundary, Landed;
        public event Action<bool> Step;
        public event Action<Pack> ModeChanged;
        Vector2 velocity;
        float phase,vertical,bob;
        float? rise;
        bool air;

        public Explorer(District d)
        {
            d.ReadSurvey();
            terrain=d.Terrain;
            Obstacles=new ObstacleMap(d);
            if(!Travel(d.Data.landmarks[0]))throw new InvalidOperationException("Invalid district arrival point");
        }
        void Mode(Pack mode)
        {
            if(mode==Flight)return;
            Flight=mode;
            ModeChanged?.Invoke(mode);
        }
        public void TogglePack()
        {
            if(Flight==Pack.Off)
            {
                air=true;
                rise=Feet+3.75f;
                vertical=Mathf.Max(0,vertical);
                Mode(Pack.Hover);
            }
            else if(Flight==Pack.Landing)
            {
                rise=null;
                vertical=0;
                Mode(Pack.Hover);
            }
            else
            {
                rise=null;
                Mode(Pack.Landing);
            }
        }
        public void Jump()
        {
            if(!OnGround)return;
            vertical=3.37f;
            air=true;
        }
        public bool Travel(Survey.Stop stop) => Travel(stop.Point,stop.heading,stop.pitch,stop.agl);

        public bool Travel(Vector2 p,float heading,float pitch=0,float lift=0)
        {
            // Aerial views can be directly above a roof. Use the requested
            // airspace if clear, even if the pavement below is inaccessible.
            lift=Mathf.Clamp(lift,0,MaxAltitude);
            var valid=p;
            if(!(lift>0 && Obstacles.Inside(p) && Obstacles.Clear(p,.08f,terrain.Feet(p)+lift,true))
                && !Obstacles.FindWalkable(p,out valid))return false;
            Point=valid;
            Speed=vertical=phase=bob=Altitude=0;
            Yaw=Mathf.Repeat(heading,360);
            Pitch=Mathf.Clamp(pitch,-89.4f,89.4f);
            Feet=terrain.Feet(Point);
            if(lift>0 && Obstacles.Clear(Point,0,Feet+lift,true))
            {
                Altitude=lift;
                Feet+=lift;
            }
            Boosting=false;
            velocity=Vector2.zero;
            air=Altitude>0;
            rise=null;
            Mode(air?Pack.Hover:Pack.Off);
            return true;
        }

        public void Reset(Survey.Stop arrival)
        {
            Distance=0;
            Travel(arrival);
        }
        public void Look(Vector2 delta)
        {
            Yaw=Mathf.Repeat(Yaw+delta.x,360);
            Pitch=Mathf.Clamp(Pitch+delta.y,-89.4f,89.4f);
        }

        public bool InVehicle {get;private set;}

        internal void Dismount()=>InVehicle=false;

        internal void Ride(Vector2 p,float heading,float speed,float distance,bool boost)
        {
            InVehicle=true;
            Point=p;
            Speed=speed;
            Distance+=distance;
            Boosting=boost && speed>1;
            Yaw=heading;
            Feet=terrain.Feet(p);
            Pitch=Altitude=bob=vertical=0;
            velocity=Vector2.zero;
        }

        public void Advance(float dt, Vector2 direction,bool fast,float lift)
        {
            if(dt<=0)return;
            // Substeps keep a boosted landing below the thinnest map features.
            int n=Mathf.Clamp(Mathf.CeilToInt(dt*72),1,24);
            var start=Point;
            for(int i=0;i<n;i++)
                Integrate(dt/n,Vector2.ClampMagnitude(direction,1),fast,Mathf.Clamp(lift,-1,1));
            Speed=Vector2.Distance(start,Point)/dt;
            Boosting=fast && (Speed>.1f || Mathf.Abs(vertical)>1);
        }

        void Integrate(float dt,Vector2 move,bool fast,float lift)
        {
            bool flying=Flight!=Pack.Off;
            float speed=flying ? (fast?BoostSpeed:9.5f) : (fast?5.95f:2.12f);
            Vector2 right=Survey.Direction(Yaw);
            Vector2 target=(right*move.x+new Vector2(-right.y,right.x)*move.y)*speed;
            velocity=Vector2.Lerp(velocity,target,1-Mathf.Exp(-dt*(flying?8:15)));
            var p=Obstacles.Move(Point,velocity*dt,Feet+(OnGround?.249f:.039f),out bool edge,flying);
            float step=Vector2.Distance(p,Point);
            if(edge)Boundary?.Invoke();
            Point=p;
            Distance+=step;
            float surface=terrain.Feet(p);
            var span=Obstacles.Clearance(p,Feet);
            float floor=Mathf.Max(surface,Mathf.Max(Obstacles.Support(p),span.floor));
            float headroom=Mathf.Max(floor,span.ceiling-1.84f);
            if(flying)
            {
                if(Mathf.Abs(lift)>.02f)
                {
                    rise=null;
                    if(Flight==Pack.Landing && lift>0) Mode(Pack.Hover);
                }
                if(rise.HasValue && Feet>rise.Value-.06f)rise=null;
                float aim=Flight==Pack.Landing ? -Mathf.Clamp((Feet-floor)*1.8f+.95f,.9f,fast?27:13)
                    : rise.HasValue ? Mathf.Clamp((rise.Value-Feet)*3.9f,0,8) : lift*(fast?23:7.6f);
                vertical=Mathf.Lerp(vertical,aim,1-Mathf.Exp(-dt*10.4f));
                Feet+=vertical*dt;
                if(Feet>headroom){Feet=headroom;vertical=0;rise=null;}
                if(Feet>surface+MaxAltitude){Feet=surface+MaxAltitude;vertical=0;}
                if(Feet<floor+.04f && vertical<=0 && !rise.HasValue)
                {
                    Feet=floor;vertical=0;
                    // Hold a hover above the river until the player reaches a bank or deck.
                    if(Obstacles.OverWater(p)) Mode(Pack.Hover);
                    else if(Flight==Pack.Landing || lift<0)
                    {
                        air=false;velocity*=.2f;
                        Mode(Pack.Off);
                        Landed?.Invoke();
                    }
                }
                Feet=Mathf.Max(floor,Feet);
            }
            else
            {
                if(Feet-floor>1.2f && !air)
                {
                    // Protect the player on a roof edge or a sudden drop.
                    vertical=0; air=true; rise=null;
                    Mode(Pack.Hover);
                }
                else if(air || vertical>0)
                {
                    vertical-=9.81f*dt;
                    Feet+=vertical*dt;
                    if(Feet>headroom){Feet=headroom;vertical=0;}
                    if(Feet<=floor)
                    {
                        air=false;vertical=0;Feet=floor;
                        Landed?.Invoke();
                    }
                }
                else if(floor>Feet) Feet=floor;
                else Feet=Mathf.Lerp(Feet,floor,1-Mathf.Exp(-dt*15.5f));
                if(!air)
                {
                    int before=(int)phase;
                    phase+=step/(fast?1.47f:.89f);
                    if((int)phase!=before)Step?.Invoke(fast);
                }
                else if(vertical<0 && Feet-floor>1.8f)
                {
                    vertical=0;rise=null;
                    Mode(Pack.Hover);
                }
            }
            bob=OnGround && Bob ? Mathf.Min(step/dt,4)*.007f*Mathf.Sin(phase*2*Mathf.PI) : 0;
            Altitude=Mathf.Max(0,Feet-surface);
        }
    }
}
