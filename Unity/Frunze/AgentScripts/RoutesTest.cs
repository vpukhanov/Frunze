using UnityEngine;
using System;
using Frunze;
using System.Collections.Generic;

public static class RoutesTest
{
    public static object Run()
    {
        var d=UnityEngine.Object.FindAnyObjectByType<District>();
        var player=new Explorer(d);
        var graph=new FootpathAtlas(d.footpaths,player.Obstacles);
        var line=new List<Vector2>();
        int links=0, pairs=0;
        float distance=0, drift=0;
        foreach(var a in d.Data.Destinations)
        foreach(var b in d.Data.Destinations)
        {
            if(a==b)continue;
            if(!graph.Pin(b.Point,out var to) || !graph.Path(a.Point,to,line) || line.Count<2 ||
                Vector2.Distance(a.Point,line[0])>.001f || Vector2.Distance(to,line[line.Count-1])>.001f)
                throw new InvalidOperationException("Missing "+a.name+" to "+b.name);
            pairs++;
            for(int i=1;i<line.Count;i++)
            {
                var p=line[i-1];var q=line[i];
                var end=player.Obstacles.Move(p,q-p,float.NegativeInfinity,out _);
                float error=Vector2.Distance(end,q);
                drift=Mathf.Max(drift,error);
                if(error>.022f)throw new InvalidOperationException($"Blocked {a.name} to {b.name} at {p} to {q} by {error}");
                distance+=Vector2.Distance(p,q);
                links++;
            }
        }
        var guide=new Itinerary(graph);
        guide.Set(d.Data.landmarks[4].Point,"Lenta");
        guide.Follow(player);
        var ground=guide.Length;
        if(guide.Mode!="Walk")throw new Exception("Walking route");
        player.TogglePack();
        guide.Follow(player);
        if(guide.Mode!="Fly" || guide.Length>=ground)throw new Exception("Flight route");
        return new {pairs,links,distance,drift,ground,direct=guide.Length};
    }
}
