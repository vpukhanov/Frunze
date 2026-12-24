using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Frunze
{
    /// <summary>Passenger renderers are separate from the timetable. A camera cut,
    /// a pause or the People switch never interrupts a transfer.</summary>
    internal sealed class TransitRiders : System.IDisposable
    {
        readonly StreetLife world;
        readonly Pavement ground;
        readonly Mesh[,] models=new Mesh[6,2];
        readonly StreetBatch[] distant=new StreetBatch[6];
        readonly ResidentRig[] sidewalk=new ResidentRig[6],steps=new ResidentRig[6];
        int onFoot,onStep;
        Texture2D blank;
        Pavement deck;
        readonly Survey.Grid support=new(){n=2,step=2048,offset=1024,mm=new int[4]};
        public int Visible {get;private set;}

        public TransitRiders(District district)
        {
            world=district.GetComponent<StreetLife>();
            ground=district.Terrain;
            for(int i=0;i<distant.Length;i++)
                distant[i]=new StreetBatch(district.street.Get("Walker"+i),true,true,16);
        }

        public void Hide()
        {
            while(onFoot>0)sidewalk[--onFoot].Hide();
            while(onStep>0)steps[--onStep].Hide();
            Visible=0;
        }

        public void Dispose()
        {
            Hide();
            foreach(var rig in sidewalk)rig?.Dispose();
            foreach(var rig in steps)rig?.Dispose();
            foreach(var mesh in models)if(mesh)Object.Destroy(mesh);
            if(blank)Object.Destroy(blank);
        }

        // Feed the same foot solver a temporary support plane while a passenger
        // steps between the low floor and the kerb. Show samples synchronously,
        // so all doorway rigs can share this four-point patch.
        Pavement StepPlane(Vector2 p,float height,Vector2 slope)
        {
            if(deck==null)
            {
                blank=new Texture2D(1,1,TextureFormat.RGBA32,false){name="Bus step",hideFlags=HideFlags.DontSave};
                blank.SetPixel(0,0,Color.black);
                blank.Apply(false,false);
                deck=new Pavement(support,blank);
            }
            for(int i=0;i<4;i++)
            {
                var corner=new Vector2((i&1)*support.step-support.offset,(i>>1)*support.step-support.offset);
                support.mm[i]=RoundToInt(1000*(height+Vector2.Dot(corner-p,slope)));
            }
            return deck;
        }

        // Fit the support plane to the two actual footprints. A fixed ramp
        // under the hips makes the trailing foot rise before it leaves the kerb.
        void Threshold(TransitStop stop,Residents.Walker w,Vector2 local,out float floor,out Vector2 slope)
        {
            var p=w.position;
            float edge=stop.kerb;
            var bus=stop.vehicle;
            if(bus==null){floor=ground.Feet(p);slope=Vector2.zero;return;}
            // The chassis is a rigid plane. Use its actual grade, which can
            // differ from the terrain under the nose of a long bus.
            var up=ground.Grade(bus.point,bus.yaw)*Vector3.up;
            slope=-(new Vector2(up.x,up.z))/up.y;
            float deck=ground.Ground(bus.point)+.004f+Vector2.Dot(p-bus.point,slope)
                +(BusBody.Floor-BusBody.Kneel*stop.opening)/up.y;
            if(local.y<edge-.72f){floor=deck;return;}
            deck+=.006f;
            var landing=stop.World(new Vector2(local.x,edge+.27f));
            float curb=stop.platform?ground.Ground(landing)+BusPlatform.Height(edge+.27f):ground.Feet(landing);
            float Surface(float u)=>SmoothStep(deck,curb,InverseLerp(edge-.204f,edge+.015f,u));
            var feet=w.footing;
            float direction=Vector2.Dot(Survey.Direction(w.yaw),stop.right);
            // The toe leaves the bus last on the way out. The heel is last
            // in the opposite direction. Allow the other end of the shoe to
            // roll up while this end still supports the weight.
            Step Contact(float phase,ResidentRig.Anchor foot)
            {
                float slide=.25f-phase+SmoothStep(0,1,(phase-.60f)/.40f);
                float u=local.y+direction*(.06f+slide*1.3f)*w.scale;
                if(feet.sampled && w.clock-feet.time<.16f && phase>.03f && phase<.59f)
                    u=stop.Local(foot.last).y;
                float angle=12*SmoothStep(1,0,phase/.11f)-46*SmoothStep(0,1,(phase-.396f)/.236f)
                           +58*SmoothStep(0,1,(phase-.636f)/.318f);
                angle*=Deg2Rad*w.motion;
                float sign=angle<0?1:-1;
                float pivot=u+direction*sign*.131f*w.scale;
                float other=pivot-direction*sign*.262f*w.scale*Cos(angle);
                float rise=.262f*w.scale*Abs(Sin(angle));
                var height=Max(Surface(pivot),Surface(other)-rise);
                return new Step(pivot-local.y,other-local.y,rise,height);
            }
            var a=Contact(w.cycle,feet.right);
            var b=Contact(Repeat(w.cycle+.5f,1),feet.left);
            if(a.height<b.height)(a,b)=(b,a);
            float lo=0,hi=1.06f;
            if(Abs(a.height-b.height)>.001f)
                for(int i=0;i<8;i++)
                {
                    float probe=(lo+hi)*.5f;
                    if(a.Level(probe)>b.Level(probe))lo=probe;else hi=probe;
                }
            floor=Max(a.Level(lo),b.Level(lo));
            slope=-stop.right*lo;
        }

        readonly struct Step
        {
            readonly float pivot,other,rise;
            public readonly float height;
            public Step(float pivot,float other,float rise,float height)
            {
                this.pivot=pivot;this.other=other;this.rise=rise;this.height=height;
            }
            public float Level(float tilt)=>height+Min(pivot*tilt,other*tilt+rise);
        }

        public void Draw(List<TransitStop> stops,Vector2 eye,float agl,Material material)
        {
            bool fine=world && world.fine;
            int foot=0,step=0;
            Visible=0;
            foreach(var batch in distant)batch.Clear();
            foreach(var stop in stops)
            {
                if((stop.shelter-eye).sqrMagnitude>105*105)continue;
                for(int i=0;i<TransitStop.RiderCount;i++)
                {
                    var r=stop.At(i);
                    if(!r.visible)continue;
                    var w=r.walker;
                    float sq=(w.position-eye).sqrMagnitude+agl*agl;
                    if(sq>95*95)continue;
                    float floor=ground.Feet(w.position);
                    var local=stop.Local(w.position);
                    bool crossing=local.y<stop.kerb+.71f;
                    bool apron=BusPlatform.Supports(stop,local);
                    var slope=Vector2.zero;
                    if(crossing)Threshold(stop,w,local,out floor,out slope);
                    else if(apron)
                    {
                        floor=ground.Ground(w.position)+BusPlatform.Height(local.y);
                        slope=stop.right*(BusPlatform.Height(local.y+.15f)-BusPlatform.Height(local.y-.15f))/.3f;
                        crossing=true;
                    }
                    float range=(fine?34:21)+(w.detail>0?1:0);
                    float high=(fine?14:8)+(w.detail==2?1:0);
                    var pos=Survey.World(w.position,floor+.002f);
                    // Keep the whole transfer on the animated rig within
                    // the distance used to draw seated occupants.
                    bool cabin=stop.vehicle!=null && local.y<stop.kerb && sq<41*41;
                    if((sq<range*range || cabin) && (crossing?step<steps.Length:foot<sidewalk.Length))
                    {
                        if(cabin)
                        {
                            float reach=fine?14:8;
                            w.detail=(stop.vehicle.point-eye).sqrMagnitude<reach*reach?2:1;
                        }
                        else w.detail=sq<high*high?2:1;
                        var mesh=models[w.model,w.detail-1]??=new ResidentMesh(w.model,w.detail==2).Create();
                        ResidentRig rig;
                        if(crossing)
                        {
                            var surface=StepPlane(w.position,floor,slope);
                            rig=steps[step++]??=new ResidentRig(surface,material);
                        }
                        else rig=sidewalk[foot++]??=new ResidentRig(ground,material);
                        float watch=r.waiting && !cabin?SmoothStep(0,1,1.52f-Abs(Repeat(w.clock+3,16)-8)):0;
                        if(r.seatPhase>0 && stop.vehicle!=null)
                        {
                            // Anchor the feet in the aisle. The rig itself
                            // covers the lateral distance to the seat.
                            var bus=stop.vehicle;
                            var attitude=ground.Grade(bus.point,bus.yaw);
                            var basePoint=Survey.World(bus.point,ground.Ground(bus.point)+.004f)
                                -attitude*Vector3.up*(BusBody.Kneel*stop.opening);
                            pos=basePoint+attitude*BusBody.Aisle(r.seat);
                            rig.Show(mesh,w,pos,0,0);
                            rig.Settle(w,r.seatPhase,basePoint+attitude*BusBody.Seat(r.seat),attitude);
                        }
                        else rig.Show(mesh,w,pos,0,watch);
                    }
                    else
                    {
                        w.detail=0;
                        var matrix=Matrix4x4.TRS(pos,Quaternion.Euler(0,w.yaw,0),Vector3.one*w.scale);
                        distant[w.model].Add(matrix,Vector4.one,new Vector4(2*PI*(w.cycle+.25f),w.motion,0,0));
                    }
                    Visible++;
                }
            }
            while(onFoot>foot)sidewalk[--onFoot].Hide();
            while(onStep>step)steps[--onStep].Hide();
            onFoot=foot;
            onStep=step;
            foreach(var batch in distant)batch.Submit(material);
        }
    }
}
