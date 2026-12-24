using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Frunze
{
    /// <summary>Survey paths provide destinations. People retain their own pace,
    /// position and intention when they change detail level or the camera turns.</summary>
    internal sealed class Residents : System.IDisposable
    {
        internal sealed class Walker
        {
            public int model, speaker, detail;
            public float distance;
            public Vector2 home, goal, position, velocity, desired;
            public float scale, pace, yaw, cycle, motion, clock, look, wait, think, blocked, facing, direction, turn;
            public bool idle, toCorner;
            public bool alternate;
            public int Outfit=>model+(alternate?8:0);
            public Vector2? corner;
            public Walker partner;
            public Crosswalk crossing;
            public ResidentRoutine routine;
            public ResidentRig rig;
            public ResidentRig.Footing footing;
        }

        readonly List<Walker> paths=new();
        readonly District district;
        readonly Pavement ground;
        readonly FootTraffic movement;
        const int Outfits=14;
        readonly StreetBatch[] distant=new StreetBatch[Outfits];
        readonly Mesh[] silhouettes=new Mesh[Outfits-6];
        readonly ResidentItems belongings=new();
        readonly StreetBatch[] seats=new StreetBatch[Outfits];
        readonly Mesh[] seatedMeshes=new Mesh[Outfits];
        const int Limit=14;
        readonly Walker[] close=new Walker[Limit];
        readonly ResidentRig[] rigs=new ResidentRig[Limit];
        readonly Mesh[,] wardrobe=new Mesh[Outfits,2];
        static readonly float[] Sizes={1.024f,.954f,1.025f,.93f,1,.969f};
        int used;
        float elapsed;

        Walker Add(Vector2 a,Vector2 b,int id,float phase,bool idle=false)
        {
            int k=(id*17+1)%6;
            bool reverse=phase>1;
            var start=Vector2.Lerp(a,b,reverse?2-phase:phase);
            if(!movement.Space(start,paths))
            {
                if(idle)return null;
                bool found=false;
                for(int i=1;i<=16;i++)
                {
                    start=Vector2.Lerp(a,b,Repeat(phase+i*.382f,1));
                    if(movement.Space(start,paths)){found=true;break;}
                }
                if(!found)return null;
            }
            float speed=Sizes[k]*(1.28f+.14f*Sin(id*2));
            var w=new Walker
            {
                home=idle?start:reverse?b:a,goal=reverse?a:b,position=start,model=k,scale=Sizes[k],
                pace=speed,yaw=Survey.Yaw(reverse?a-b:b-a),idle=idle,clock=id*1.67f,
                cycle=Repeat(.21f+id*.379f,1),motion=idle?0:1,think=0
            };
            w.facing=w.yaw;
            w.velocity=idle?Vector2.zero:Survey.Direction(w.yaw)*speed;
            paths.Add(w);
            return w;
        }

        void Conversation(Vector2 a,Vector2 b,float verge)
        {
            var dir=(b-a).normalized;
            var edge=new Vector2(dir.y,-dir.x);
            // Stand at the edge of the courtyard pavement, leaving a through route.
            for(int i=0;i<8;i++)
            {
                float side=i%2==0?verge:-verge;
                var center=Vector2.Lerp(a,b,.695f-.055f*(i/2))+edge*side;
                var p=center-dir*.62f;
                var q=center+dir*.62f;
                if(!movement.Space(p,paths)||!movement.Space(q,paths))continue;
                var one=Add(p,q,12,0,true);
                var two=Add(q,p,15,0,true);
                one.speaker=side<0?1:-1;two.speaker=-one.speaker;
                one.partner=two;two.partner=one;
                one.yaw+=15*one.speaker;
                two.yaw+=15*two.speaker;
                one.facing=one.yaw;
                two.facing=two.yaw;
                return;
            }
        }

        // The expanded district includes paths in the pavement mask that
        // are absent from walks. Probe a strip indicated by the walking grid
        // and keep only its longest unobstructed paved section. Parked bays,
        // railings and changes to the district boundary truncate it.
        bool PavementRun(Vector2 from,Vector2 to,out Vector2 a,out Vector2 b)
        {
            var dir=(to-from).normalized;
            var right=new Vector2(dir.y,-dir.x);
            int count=FloorToInt(Vector2.Distance(from,to)*4);
            float best=0;
            a=b=from;
            for(int offset=-3;offset<=3;offset++)
            {
                var start=from+right*(offset*.15f);
                int length=0;
                for(int i=0;i<=count;i++)
                {
                    var p=start+dir*(.25f*i);
                    var sample=ground.Sample(p);
                    if(sample.g>0 || sample.b<70 || !movement.Clear(p)){length=0;continue;}
                    length++;
                    float score=length-Abs(offset)*2;
                    if(length<41||score<=best)continue;
                    best=score;
                    a=p-dir*((length-1)*.25f);
                    b=p;
                }
            }
            return best>0;
        }

        void Court(Vector2 a,Vector2 b,float verge)
        {
            Conversation(a,b,verge);
            float length=Vector2.Distance(a,b);
            Add(a,b,7,length<16?1.565f:1.47f);
            Add(a,b,10,Max(.11f,2.35f/length));
        }

        public Residents(District d)
        {
            district=d;
            ground=d.Terrain;
            movement=new FootTraffic(d);
            for(int k=0;k<6;k++)distant[k]=new StreetBatch(d.street.Get("Walker"+k),true,true,28);
            // Identify the Ilyinskaya court by location, independent of the order
            // and number of survey records when neighbouring blocks are resurveyed.
            Vector2 court=new(314,-53);
            float best=6*6;
            Survey.Shape focus=null;
            foreach(var line in d.Data.walks)
            {
                if(line.p.Length<2 || (line.p[1]-line.p[0]).sqrMagnitude<8*8)continue;
                float distance=MapGeometry.DistanceVector(court,line.p[0],line.p[1]).sqrMagnitude;
                if(distance<best){best=distance;focus=line;}
            }
            if(focus!=null)Court(focus.p[0],focus.p[1],.815f);
            else if(PavementRun(new Vector2(297,-73),new Vector2(334,-50.8f),out var a,out var b))
                Court(a,b,-1.17f);

            foreach(var stop in d.Data.landmarks)if(stop.name=="Dunayka bridge")
            {
                var dir=Survey.Direction(stop.heading-90+1.4f);
                if(PavementRun(stop.Point-dir*5,stop.Point+dir*25,out var begin,out var end))
                    Add(begin,end,16,1.43f);
            }
            if(focus==null && PavementRun(new Vector2(297,-73),new Vector2(291,-63),out var gate,out var lane))
            {
                // From the path beside the lamp, follow the quiet access drive
                // as far as the first parked car visible from the arrival point.
                var corner=lane+new Vector2(-.1f,.85f);
                var along=new Vector2(.84f,.54f);
                float length=0;
                while(length<10 && movement.Clear(corner+along*length))length+=.25f;
                if(length>6)
                {
                    var arrival=Add(corner,corner+along*(length-.45f),20,1.30f);
                    if(arrival!=null)
                    {
                        arrival.corner=corner;
                        arrival.toCorner=true;
                        arrival.goal=gate;
                    }
                }
            }
            for(int j=0;j<d.Data.walks.Length;j++)
            {
                var line=d.Data.walks[j];
                if(line==focus || line.p.Length<2)continue;
                var p=line.p;
                float distance=(p[1]-p[0]).magnitude;
                bool nearby=MapGeometry.DistanceVector(court,p[0],p[1]).sqrMagnitude<100*100;
                if(distance<17 || (!nearby && distance<46 && j%3!=0 && j>12))continue;
                Add(p[0],p[1],j,Repeat(j*.75487f+.336f,1)*2);
                if(distance>128)Add(p[0],p[1],j+13,Repeat(j*.34f+.9f,1)*2);
            }
            int id=7;
            foreach(var g in d.Data.groups)if(g.key=="Dyadkovo stop" || g.key=="Leskova stop")
                foreach(var r in g.items)
                {
                    var dir=Survey.Direction(r.yaw);
                    var side=new Vector2(dir.y,-dir.x);
                    for(int i=0;i<5;i++)
                    {
                        var p=r.Point+1.46f*dir+(.34f+(i%2==0?1:-1)*.7f*i)*side;
                        if(Add(p,p+dir-side*.6f,id,0,true)!=null)break;
                    }
                    id++;
                }
        }

        internal void AtLights(Survey data,Traffic flow)
        {
            if(movement.schedule!=null)return;
            movement.service=flow;
            if(data.crossings!=null)for(int i=0;i<data.crossings.Length;i++)
            {
                var p=data.crossings[i].p;
                if(p.Length!=8)continue;
                var route=new Crosswalk(flow,p,i);
                var w=Add(route.From,route.To,37+i,0);
                if(w==null)continue;
                w.crossing=route;
                w.pace=1.44f+.146f*Repeat(.671f*i+.03f,1);
            }
            movement.schedule=new ResidentDay(district,movement,paths);
        }

        internal bool Near(Vector2 point,float radius)
        {
            foreach(var w in paths)if((w.position-point).sqrMagnitude<radius*radius)return true;
            return false;
        }

        internal bool Inside(in VehicleHull box)
        {
            foreach(var w in paths)if(box.Near(w.position,.36f))return true;
            return false;
        }

        public void Hide()
        {
            while(used>0)rigs[--used].Hide();
            foreach(var w in paths)w.crossing?.Hide(w);
            movement.ResetObserver();
        }

        public void Dispose()
        {
            foreach(var rig in rigs)rig?.Dispose();
            foreach(var mesh in wardrobe)if(mesh)Object.Destroy(mesh);
            foreach(var mesh in seatedMeshes)if(mesh)Object.Destroy(mesh);
            foreach(var mesh in silhouettes)if(mesh)Object.Destroy(mesh);
            belongings.Dispose();
        }

        // Fixed-capacity nearest set. A metre of hysteresis prevents mesh
        // changes every frame when the camera idles near a detail threshold.
        void Select(Vector2 eye,float height,bool fine)
        {
            int count=0,capacity=fine?Limit:8;
            foreach(var w in paths)
            {
                float distance=(w.position-eye).sqrMagnitude+height*height;
                float range=(fine?32:19)+(w.detail>0?1:0);
                float high=(fine?11:7)+(w.detail==2?1:0);
                w.detail=0;
                if(distance>=range*range)continue;
                int slot=count;
                while(slot>0 && close[slot-1].distance>distance)slot--;
                if(slot==capacity)continue;
                if(count==capacity)close[count-1].detail=0;
                else count++;
                for(int i=count-1;i>slot;i--)close[i]=close[i-1];
                close[slot]=w;
                w.distance=distance;
                w.detail=distance<high*high?2:1;
            }
        }

        public int Draw(Vector2 eye,float height,float dt,Material material,bool fine,bool playing)
        {
            if(dt>0)
            {
                elapsed+=dt;
                movement.Advance(paths,eye,height,dt);
            }
            if(playing)Select(eye,height,fine);
            foreach(var model in distant)model?.Clear();
            foreach(var batch in seats)batch?.Clear();
            belongings.Clear();
            int count=0,near=0;
            foreach(var w in paths)
            {
                w.rig=null;
                var p=w.position;
                if((p-eye).sqrMagnitude>145*145)continue;
                var pos=Survey.World(p,ground.Feet(p)+.002f);
                var trip=w.routine;
                bool bench=trip!=null && trip.Seated;
                ResidentRig rig=null;
                if(playing && w.detail>0)
                {
                    int level=w.detail-1;
                    var mesh=wardrobe[w.Outfit,level]??=new ResidentMesh(w.Outfit,level==1).Create();
                    rig=rigs[near++]??=new ResidentRig(ground,material);
                    w.rig=rig;
                    float talk=w.speaker==0?0:SmoothStep(0,1,w.speaker*Sin(elapsed*.91f+.56f*Sin(elapsed*.63f)))*(1-w.motion);
                    float watch=w.idle && w.partner==null?
                        SmoothStep(0,1,1.9f-Abs(Repeat(w.clock,14)-7))*(1-w.motion):0;
                    if(trip!=null){talk=trip.gesture;watch=trip.phone;}
                    rig.Show(mesh,w,pos,talk,watch);
                    if(bench)rig.Bench(w,trip);
                }
                else if(playing && bench && trip.seat>.52f)
                {
                    int id=w.Outfit;
                    if(seats[id]==null)
                    {
                        var m=seatedMeshes[id]=new ResidentMesh(id,false).Seated(false);
                        seats[id]=new StreetBatch(m,true,false,4);
                    }
                    var hip=ResidentRig.BenchHip(ground,w,trip);
                    var mat=Matrix4x4.TRS(hip,Quaternion.Euler(0,trip.Goal.yaw,0),Vector3.one*w.scale);
                    seats[id].Add(mat,Vector4.one);
                }
                else
                {
                    var mat=Matrix4x4.TRS(pos,Quaternion.Euler(0,w.yaw,0),Vector3.one*w.scale);
                    int id=playing?w.Outfit:w.model;
                    if(!playing && id>=6)id=id==6?2:1;
                    if(distant[id]==null)
                    {
                        var mesh=silhouettes[id-6]=new ResidentMesh(id,false).Silhouette();
                        distant[id]=new StreetBatch(mesh,true,true,8);
                    }
                    distant[id].Add(mat,Vector4.one,new Vector4(2*PI*(w.cycle+.25f),w.motion,0,0));
                }
                if(playing && trip!=null)belongings.Draw(w,rig,pos);
                count++;
            }
            while(used>near)rigs[--used].Hide();
            used=near;
            if(playing)foreach(var w in paths)
                if(w.rig!=null && w.routine!=null && w.routine.hand>0 && w.routine.companion.rig!=null)
                    w.rig.Join(w,w.routine.companion);
            foreach(var model in distant)model?.Submit(material);
            foreach(var batch in seats)batch?.Submit(material);
            belongings.Submit(material);
            return count;
        }
    }
}
