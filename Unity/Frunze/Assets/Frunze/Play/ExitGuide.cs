using System;
using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Frunze
{
    /// <summary>Optional map ink from an original parking bay to Frunze Avenue.
    /// Never changes the driver, steering or velocity. A moved car, new pin or
    /// substantial detour ends the suggestion. It is not a live traffic feed.</summary>
    public sealed class ExitGuide
    {
        Survey.Departure plan;
        readonly List<Vector2> trace=new(),visible=new();
        readonly List<float> length=new();
        int cursor;
        public bool Active {get;private set;}
        public bool Finished {get;private set;}
        public bool Reverse=>Active && plan.orders[cursor]>='5';
        public float Remaining {get;private set;}
        public float Leg {get;private set;}
        public IReadOnlyList<Vector2> Points=>visible;
        public bool Backing(int segment)=>Active && plan.orders[cursor+segment]>='5';

        public bool Available(Vector2 position)=>plan!=null && !Finished &&
            (Active || (position-plan.origin).sqrMagnitude<144);

        static Vector2 Dir(double a)=>new((float)Math.Cos(a),(float)Math.Sin(a));

        internal void Bind(Survey.Departure[] plans,string model,Vector2 centre,float yaw,float axle)
        {
            Hide();
            plan=null;
            Finished=false;
            if(plans==null)return;
            foreach(var item in plans)
            {
                if(item.model!=model || (item.origin-centre).sqrMagnitude>.0025f ||
                    Abs(DeltaAngle(item.angle*Rad2Deg,-yaw))>.5f || Abs(item.axle-axle)>.001f ||
                    string.IsNullOrEmpty(item.orders))continue;
                plan=item;
                return;
            }
        }

        public void Hide()
        {
            Active=false;
            visible.Clear();
        }

        internal void Recover()
        {
            Finished=false;
            if(Active)Start(plan.origin);
        }

        internal bool Start(Vector2 position)
        {
            if(!Available(position))return false;
            // Recreate the exact analytic arcs tested by RoadTest, from the
            // axle spacing of this model. Only do this for a requested route.
            trace.Clear();
            length.Clear();
            double angle=plan.angle;
            var rear=plan.origin-Dir(angle)*plan.axle;
            trace.Add(plan.origin);
            length.Add(0);
            foreach(char c in plan.orders)
            {
                int code=c-'0';
                float distance=code>=5?-plan.step:plan.step;
                double curve=(code%5-2)*Math.Tan(.601)/(4*plan.axle);
                double turn=curve*distance;
                rear+=Dir(angle+.5*turn)*(float)(curve==0?distance:2*Math.Sin(.5*turn)/curve);
                angle+=turn;
                Vector2 pt=rear+Dir(angle)*plan.axle;
                length.Add(length[^1]+Vector2.Distance(trace[^1],pt));
                trace.Add(pt);
            }
            if((trace[^1]-plan.target).sqrMagnitude>.01f)return false;
            cursor=0;
            Active=true;
            Update(position);
            return Active;
        }

        // Project onto a short window around the current manoeuvre. A small
        // continuity bias keeps both halves of a three-point turn distinct.
        internal void Update(Vector2 p)
        {
            if(!Active)return;
            int count=trace.Count-1;
            int a=Max(0,cursor-3),b=Min(count,cursor+18);
            float best=float.PositiveInfinity,progress=0;
            int nearest=cursor;
            Vector2 contact=trace[cursor];
            for(int i=a;i<b;i++)
            {
                Vector2 along=trace[i+1]-trace[i];
                float t=Clamp01(Vector2.Dot(p-trace[i],along)/Max(.0001f,along.sqrMagnitude));
                Vector2 q=trace[i]+along*t;
                float distance=(p-q).sqrMagnitude+.032f*Abs(i-cursor);
                if(distance>=best)continue;
                best=distance;
                contact=q;
                progress=Lerp(length[i],length[i+1],t);
                nearest=i;
            }
            if(best>121){Hide();return;}
            Remaining=length[count]-progress;
            if(Remaining<3.2f && (p-plan.target).sqrMagnitude<20)
            {
                Finished=true;
                Hide();
                return;
            }
            cursor=nearest;
            if(cursor+1<count && length[cursor+1]-progress<.42f)cursor++;
            int end=cursor+1;
            while(end<count && Backing(end-cursor)==Reverse)end++;
            Leg=length[end]-progress;
            visible.Clear();
            visible.Add(contact);
            for(int i=cursor+1;i<=count;i++)visible.Add(trace[i]);
        }
    }
}

