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
                    if(crossing)
                    {
                        float bus=ground.Ground(w.position)+BusBody.Floor-BusBody.Kneel*stop.opening+.004f;
                        var landing=stop.World(new Vector2(r.local.x,stop.kerb+.6f));
                        float curb=stop.platform?ground.Ground(landing)+BusPlatform.Height(stop.kerb+.6f):ground.Feet(landing);
                        float u=InverseLerp(stop.kerb-.47f,stop.kerb+.64f,r.local.y);
                        floor=SmoothStep(bus,curb,u);
                        slope=stop.right*((curb-bus)*6*u*(1-u)/1.11f);
                    }
                    else if(apron)
                    {
                        floor=ground.Ground(w.position)+BusPlatform.Height(local.y);
                        slope=stop.right*(BusPlatform.Height(local.y+.15f)-BusPlatform.Height(local.y-.15f))/.3f;
                        crossing=true;
                    }
                    float range=(fine?34:21)+(w.detail>0?1:0);
                    float high=(fine?14:8)+(w.detail==2?1:0);
                    var pos=Survey.World(w.position,floor+.002f);
                    if(sq<range*range && (crossing?step<steps.Length:foot<sidewalk.Length))
                    {
                        w.detail=sq<high*high?2:1;
                        var mesh=models[w.model,w.detail-1]??=new ResidentMesh(w.model,w.detail==2).Create();
                        ResidentRig rig;
                        if(crossing)
                        {
                            var surface=StepPlane(w.position,floor,slope);
                            rig=steps[step++]??=new ResidentRig(surface,material);
                        }
                        else rig=sidewalk[foot++]??=new ResidentRig(ground,material);
                        float watch=r.waiting?SmoothStep(0,1,1.52f-Abs(Repeat(w.clock+3,16)-8)):0;
                        rig.Show(mesh,w,pos,0,watch);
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
