using System;
using System.Linq;
using UnityEngine;
using UnityEngine.UI;
using Frunze;

public static class TravelTest
{
    // Exercise the actual serialized controls without opening panorama sites.
    public static object Run()
    {
        if(!Application.isPlaying)throw new InvalidOperationException("Run in Play mode");
        var h=UnityEngine.Object.FindAnyObjectByType<FrunzeHud>();
        var g=h.game;
        var data=g.district.Data;
        int clicks=0, flights=0;
        void Require(bool pass,string why){if(!pass)throw new InvalidOperationException(why);}
        void Click(HudButton b)
        {
            var button=b.GetComponent<Button>();
            Require(button && button.isActiveAndEnabled && button.IsInteractable(),b.name);
            button.onClick.Invoke();
            clicks++;
        }
        Require(h.mapGroups.Length==2 && h.stops.Length==data.Destinations.Length && h.stops.Length==h.pins.Length && h.shots.Length==data.views.Length,"Stale map");
        g.Restart();
        for(int i=0;i<h.stops.Length;i++)
        {
            g.Show(Page.Map);
            bool outing=i>=data.landmarks.Length;
            int start=outing?data.landmarks.Length:0,count=outing?Outings.Places.Length:data.landmarks.Length;
            if(i==start)Click(h.mapGroups[outing?1:0]);
            Require(h.stops.Count(s=>s.isActiveAndEnabled)==count && h.pins.Count(s=>s.isActiveAndEnabled)==count,"Map layers");
            Click(h.pins[i]);
            Require(h.SelectedStop==i,"Map symbol "+i);
            int next=start+(i+1-start)%count;
            Click(h.stops[next]);
            Require(h.SelectedStop==next,"Map row");
            Click(h.stops[i]);
            Click(h.travelAction);
            var destination=data.Destinations[i];
            float drift=Vector2.Distance(g.Player.Point,destination.Point);
            Require(g.Exploring && drift<.01f,"Travel "+i+" "+destination.name+" drift "+drift+" at "+g.Player.Point);
            if(outing)
            {
                g.VisitMap("night-"+destination.kind);
                Require(g.Player.OnGround && g.district.LocalHour==23 && Vector2.Distance(g.Player.Point,destination.Point)<.01f,"Outing link "+i);
            }
        }
        g.VisitMap("night");
        Require(g.Player.Flight==Pack.Hover && g.district.Night>.9f,"Night overview");
        g.VisitMap("day");
        Require(g.district.LocalHour==14,"Day overview");
        g.Travel(data.Destinations[^1]);
        g.Show(Page.Map);
        Click(h.mapGroups[0]);
        Click(h.stops[8]);
        Click(h.routeAction);
        Require(g.Guide.Active && g.Guide.Name==data.landmarks[8].name && g.Guide.Length>50,"Walking guidance");
        g.TogglePack();
        g.Guide.Follow(g.Player);
        Require(g.Guide.Mode=="Fly","Navigation mode");
        g.ClearPin();
        for(int i=0;i<h.shots.Length;i++)
        {
            g.Show(Page.Compare);
            Click(h.shots[i]);
            Require(i==h.SelectedView && h.sourceTitle.text==GameText.Text(data.views[i].name),"Photo button "+i);
            Click(h.GetComponentsInChildren<HudButton>().Single(b=>b.command==Command.View));
            Require(g.Exploring && g.Comparison==i,"View "+i);
            if(g.Player.Flight!=Pack.Off)flights++;
        }
        g.VisitMap("bridge");
        Require(g.Comparison<0 && g.Player.Point==data.landmarks[8].Point,"Bridge link");
        g.VisitMap("windows");
        Require(g.Player.Flight==Pack.Hover && Mathf.Abs(g.Player.Altitude-49.4f)<.02f
            && Vector2.Distance(g.Player.Point,new Vector2(365.059f,-142.193f))<.02f,"Dunayka window link");
        g.VisitMap("workshop");
        Require(g.Player.Point==data.landmarks[9].Point,"Workshop link");
        g.VisitMap("residents");
        Require(Vector2.Distance(g.Player.Point,new Vector2(328.55f,-56.26f))<.1f,"People link");
        g.VisitMap("frunze53");
        Require(g.Comparison==4,"Avenue reference link");
        g.VisitMap("review=57.57752539,39.91830754,145.4");
        Require(g.Player.Flight==Pack.Hover && g.Player.Altitude>=150 && g.Player.Pitch< -45,"Focus link");
        g.VisitMap("review=57.57624034,39.91952004,163.8");
        Require(g.Player.Flight==Pack.Hover && g.Player.Point.y< -165,"Expansion link");
        g.VisitMap("review=57.57658000,39.91951000,0.0");
        Require(g.Player.OnGround && Vector2.Distance(g.Player.Point,new Vector2(390,-158))<2,"Bridge pin");
        var point=g.Player.Point;
        foreach(var bad in new[]{"","review=1,2,0","review=NaN,0,0","review=89,180,0","review=57.578,39.913,9999","unknown"})
        {
            g.VisitMap(bad);
            Require(g.Player.Point==point && g.Player.OnGround,"Unexpected travel");
        }
        g.Travel(data.landmarks[5]);
        g.TogglePack();
        g.Show(Page.Map);
        Click(h.stops[9]);
        var length=h.routeLabel.text;
        Click(h.routeAction);
        Require(g.Guide.Points.Count>2 && length==GameText.Format("{0} m  ·  {1}",Mathf.RoundToInt(g.Guide.Length),GameText.Text("Fly")),"Flight preview differs from route");
        g.Restart();
        return new {clicks, stops=h.stops.Length,views=h.shots.Length,flights,length};
    }
}
