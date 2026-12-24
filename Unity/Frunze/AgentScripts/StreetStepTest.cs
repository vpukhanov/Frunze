// Exercise the same continuous capsule and ground query as a live game.
// A doorway can pass static checks but stop a moving player on its last riser.
using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using Frunze;

public static class StreetStepTest
{
    public static object Run()
    {
        var d=UnityEngine.Object.FindAnyObjectByType<District>();
        var player=new Explorer(d);
        player.Bob=false;
        var ways=d.Data.buildings.ToDictionary(b=>b.id);
        var records=new List<object>();
        var fail=new List<string>();
        int trials=0;
        void Walk(string name,int way,int edge,float across,float start,float walk,float target,float end, float tolerance=.055f)
        {
            var b=ways[way];
            var p=b.outline.p;
            var a=p[edge];var axis=(p[(edge+1)%p.Length]-a).normalized;
            var inward=new Vector2(-axis.y,axis.x);
            Vector2 XY(float x,float y)=>a+axis*x+inward*y;
            float grade(float distance)=>d.Terrain.Ground(XY(across,distance))-b.baseHeight;
            float depth()=>Vector2.Dot(player.Point-a,inward);
            float height()=>player.Feet-b.baseHeight;
            float peak=0,closest=99,farthest=0,upper=-99,lower=99,maxFloorError=0;
            var bad=new HashSet<string>();
            foreach(int hz in new[]{30,60,90,144})
            foreach(bool fast in new[]{false,true}){
                trials++;
                var origin=XY(across,start);
                if(!player.Travel(origin,Survey.Yaw(axis)) || (origin-player.Point).magnitude>.015f){
                    bad.Add("spawn moved");continue;
                }
                void Go(float sign,float seconds)
                {
                    float factor=fast && sign!=0?2.12f/5.95f:1;
                    for(int i=0;i<Mathf.RoundToInt(hz*seconds*factor);i++){
                        float y=height();
                        player.Advance(1f/hz,new Vector2(0,sign),fast,0);
                        peak=Mathf.Max(peak,height()-y);
                        if(player.Flight!=Pack.Off)bad.Add("pack");
                    }
                }
                Go(1,walk); Go(0,.41f);
                closest=Mathf.Min(closest,depth());
                farthest=Mathf.Max(farthest,depth());
                upper=Mathf.Max(upper,height());lower=Mathf.Min(lower,height());
                if(depth()<end)bad.Add("short approach");
                if(Mathf.Abs(height()-target)>tolerance)bad.Add("landing height");
                Go(-1,Mathf.Max(.85f,(depth()-start+.37f)/2.12f));Go(0,.49f);
                float delta=Mathf.Abs(player.Feet-d.Terrain.Feet(player.Point));
                maxFloorError=Mathf.Max(delta,maxFloorError);
                if(depth()>start+.22f || delta>.038f)bad.Add("return");
            }
            if(bad.Count>0)fail.Add(name+" "+string.Join("/",bad));
            records.Add(new{name,grade=grade(start),closest,farthest,lower,upper,peak,maxFloorError});
        }
        Walk("Directory",99779099,9,1.657f,-3.67f,3.72f,1.804f,2.48f);
        Walk("Pharmacy",99779099,9,36.803f,-2.71f,4.67f,2.358f,5.52f);
        Walk("Basement",99779099,0,8.64f,-2.899f,2.775f,.227f,1.05f);
        Walk("Parcels",95867655,9,1.369f,-5.17f,3.45f,.817f,-.68f);
        foreach(int k in new[]{16,9}){
            var p=ways[920041902].outline.p;
            float middle=(p[k]-p[k+1]).magnitude*.5f;
            Walk("Portico "+k,920041902,k,middle,-10.94f,5.33f,1.96f,-.84f);
        }
        void Entrance(string name,int way,int edge,float from,float landing,float end)
        {
            var p=ways[way].outline.p;
            float centre=Vector2.Distance(p[edge],p[(edge+1)%p.Length])*.5f;
            Walk(name,way,edge,centre,from,2.39f,landing,end);
        }
        Entrance("Ilyinsky 21",109972592,1,-4.95f,.495f,-1.975f);
        foreach(int edge in new[]{36,40,44,48,2,6})
            Entrance("Frunze 49 wall "+edge,95867670,edge,-3.55f,.649f,-.60f);
        foreach(int edge in new[]{2,8,14,18,22,28})
            Entrance("Frunze 51 wall "+edge,94511646,edge,-3.55f,.649f,-.60f);
        Walk("Lane display",95867627,0,11.23f,-4.25f,2.83f,.173f,-.47f,.10f);
        Walk("Lane service",95867627,0,27.09f,-4.25f,2.83f,.173f,-.47f,.10f);
        Walk("Workshop",118481774,3,15.218f,-2.5f,1.86f,.081f,-.58f,.13f);
        Walk("Pickup counter",432077750,3,3.875f,-4.81f,2.65f,.521f,-.86f);
        Walk("Exterior stair",432077750,3,7.32f,-4.58f,4.62f,3.385f,2.79f);
        Walk("North restaurant",894952980,2,19.971f,-6.15f,3.47f,.099f,-.82f,.09f);
        Walk("Leskova 23 · wall 9",95867597,9,6.7216f,-3.2998f,2.35f,.495f,-0.6983f);
        Walk("Leskova 23 · wall 13",95867597,13,6.6953f,-3.3006f,2.35f,.495f,-0.6977f);
        Walk("Leskova 23 · wall 17",95867575,17,6.8756f,-3.3000f,2.35f,.495f,-0.6980f);
        Walk("Leskova 23 · wall 21",95867575,21,6.7095f,-3.2997f,2.35f,.495f,-0.6986f);
        Walk("Leskova 23 · wall 25",95867575,25,6.7445f,-3.3000f,2.35f,.495f,-0.6977f);
        Walk("Leskova 23 · wall 29",95867575,29,6.6678f,-3.3000f,2.35f,.495f,-0.6983f);
        Walk("Leskova 21 · wall 3",169317900,3,9.5592f,-4.0802f,2.35f,.495f,-1.4777f);
        Walk("Leskova 21 · wall 11",169317900,11,12.8287f,-4.0802f,2.35f,.495f,-1.4784f);
        if(fail.Count>0)throw new InvalidOperationException("Step checks failed for "+string.Join(", ",fail));
        return new{trials,records};
    }
}
