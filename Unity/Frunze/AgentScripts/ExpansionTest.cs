using System;
using UnityEngine;
using Frunze;

// In-memory Unity CLI check. Does not change the user's camera, route or scene.
public static class ExpansionTest
{
    static void Require(bool ok,string message)
    {
        if(!ok)throw new InvalidOperationException(message);
    }

    public static object Run()
    {
        var d=UnityEngine.Object.FindAnyObjectByType<District>();
        var p=new Explorer(d);
        var c=p.Obstacles;
        var s=d.Data;
        var hull=s.bounds.p;
        Require(hull.Length==9 && s.landmarks.Length==10 && s.views.Length==16,"Wrong survey in scene");
        var original=new[]{hull[0],hull[1],hull[hull.Length-2],hull[hull.Length-1]};
        double Area(Vector2[] ring)
        {
            double twice=0;
            for(int i=0,j=ring.Length-1;i<ring.Length;j=i++)
                twice+=(double)ring[j].x*ring[i].y-(double)ring[j].y*ring[i].x;
            return Math.Abs(twice)*.5;
        }
        double area=Area(hull),gain=area-Area(original);
        Require(Math.Abs(area-471405)<1 && Math.Abs(gain-42922)<1,"Check coverage "+area+" / "+gain);
        // The workshop must have a paved connection across the former edge.
        var road=new[]{new Vector2(480,-223.64f),new Vector2(377.771f,-341.183f),
            new Vector2(360.924f,-352.353f),new Vector2(351.525f,-335.514f),
            new Vector2(280.839f,-225.836f),new Vector2(244.004f,-167.184f)};
        int roadway=0;
        for(int i=1;i<road.Length;i++)
        {
            var count=Mathf.CeilToInt((road[i]-road[i-1]).magnitude/.5f);
            for(int k=0;k<=count;k++)
            {
                var midLane=Vector2.Lerp(road[i-1],road[i],k/(float)count);
                Require(c.Inside(midLane) && c.Clear(midLane),"Obstructed lane "+midLane);
                Require(d.Terrain.Sample(midLane).g<=1,"Missing road "+midLane);
                roadway++;
            }
        }
        var a=new Vector2(385.315f,-155.696f);
        var b=new Vector2(394.182f,-160.150f);
        var mid=(a+b)/2;
        Require(!MapGeometry.Inside(mid,original) && c.Inside(mid) && c.Inside(s.landmarks[9].Point),"Extension still outside");
        Require(!c.Inside(new Vector2(223,-240)),"Concave outline filled in by mistake");
        void Tick(float seconds, float move=0,bool boost=false,float lift=0)
        {
            for(int i=0;i<Mathf.RoundToInt(seconds*60);i++)
                p.Advance(1f/60,new Vector2(0,move),boost,lift);
        }
        var seam=c.Move(new Vector2(335,-106),new Vector2(0,-40),80,out bool edge,true);
        Require(!edge && seam.y< -145,"Former boundary still collidable");
        for(int i=0;i<=40;i++)
        {
            var pos=Vector2.Lerp(a,b,i/40f);
            Require(!c.OverWater(pos) && c.Clear(pos),"Deck blocked "+pos);
            Require(Mathf.Abs(d.Terrain.Feet(pos)-s.relief.Ground(pos)-.128f)<.003f,"Incorrect bridge deck height "+pos);
        }
        Require(p.Travel(a,Mathf.Atan2(b.x-a.x,b.y-a.y)*Mathf.Rad2Deg),"Cannot spawn on bridge");
        Tick(2,1,true);
        var crossing=p.Point;
        Require(p.OnGround && crossing.x>b.x,"Bridge blocked "+crossing);
        var water=new Vector2(395,-149);
        Require(c.OverWater(water) && !c.Clear(water) && c.Clear(water,0,70,true),"Channel mask");
        // Fly off the deck across the handrail, ask to land over water, then
        // reverse along the same heading and land back on the bridge.
        float heading=Mathf.Atan2(water.x-mid.x,water.y-mid.y)*Mathf.Rad2Deg;
        Require(p.Travel(mid,heading,0,16),"Bridge takeoff");
        Tick((water-mid).magnitude/9.5f,1);
        Tick(1);
        Require(c.OverWater(p.Point),"Missed river "+p.Point);
        p.TogglePack();
        Tick(5);
        Require(p.Flight==Pack.Hover && !p.OnGround,"Landed in water");
        Tick(.7f,0,false,1);
        Tick((water-mid).magnitude/9.5f,-1);
        Tick(1);
        Require(!c.OverWater(p.Point),"Missed bridge after hover "+p.Point);
        p.TogglePack();
        Tick(3);
        Require(p.OnGround,"Did not land on deck "+p.Point);
        var guide=new Itinerary(new FootpathAtlas(d.footpaths,c));
        int flights=0,turns=0;
        float maxDrift=0;
        foreach(var from in s.landmarks)
        {
            Require(p.Travel(from.Point,0,0,75),"Flight start");
            foreach(var to in s.landmarks)
            {
                if(from==to)continue;
                Require(guide.Set(to.Point,to.name),"Flight destination");
                guide.Follow(p);
                Require(guide.Mode=="Fly" && guide.Points.Count>=2,"Flight routing");
                flights++;
                if(guide.Points.Count>2)turns++;
                for(int i=1;i<guide.Points.Count;i++)
                {
                    var start=guide.Points[i-1];
                    var end=guide.Points[i];
                    // Check the whole leg in short moves. One 800 m Move would
                    // accumulate thousands of float additions in a single frame.
                    int pieces=Mathf.CeilToInt((end-start).magnitude/4);
                    var hit=start;
                    for(int j=1;j<=pieces;j++)
                    {
                        var target=Vector2.Lerp(start,end,(float)j/pieces);
                        hit=c.Move(hit,target-hit,75,out edge,true);
                        float drift=(hit-target).magnitude;
                        Require(!edge && drift<.002f,$"Air path {from.name} to {to.name}, edge={edge}, drift {drift:F4} at {hit}");
                        maxDrift=Mathf.Max(drift,maxDrift);
                    }
                }
            }
        }
        Require(turns>=2,"Detours missing");
        return new {area,gain,roadway,crossing,flights,turns,maxDrift,views=s.views.Length,stops=s.landmarks.Length,channel=s.channels.Length};
    }
}
