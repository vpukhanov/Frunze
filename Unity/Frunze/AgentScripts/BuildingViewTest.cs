using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UI;
using Frunze;

public static class BuildingViewTest
{
    public static object Run()
    {
        if(!Application.isPlaying)throw new InvalidOperationException("Run in Play mode");
        var hud=UnityEngine.Object.FindAnyObjectByType<FrunzeHud>();
        var j=hud.game;
        var player=j.Player;
        var map=player.Obstacles;
        var keys=new HashSet<string>();
        int ground=0,air=0;
        float drift=0,levelError=0;
        var errors=new List<string>();
        void Check(bool ok,string why)
        {
            if(!ok)errors.Add(why);
        }
        void Press(Command action)
        {
            var button=hud.GetComponentsInChildren<HudButton>(true)
                .First(b=>b.command==action && b.isActiveAndEnabled);
            button.GetComponent<Button>().onClick.Invoke();
        }
        j.Restart();
        j.Show(Page.Compare);
        Press(Command.Buildings);
        Check(j.Building==0,"Tour button");
        for(int i=0;i<BuildingView.All.Length;i++)
        {
            var b=BuildingView.All[i];
            var p=b.Stop.Point;
            Check(keys.Add(b.key) && BuildingView.Index(b.key)==i,"Key "+b.key);
            j.VisitMap("view="+b.key);
            Check(j.Exploring && j.Building==i && j.Comparison<0 && hud.referenceBar.activeInHierarchy,"Visit "+b.key);
            var target=Survey.World(p,j.district.Terrain.Feet(p)+Explorer.EyeLevel+b.lift);
            var delta=Vector3.Distance(player.Eye,target);
            drift=Mathf.Max(drift,delta);
            Check(delta<.025f,b.key+" drift "+delta);
            Check(map.Inside(p) && map.Clear(player.Point,0,player.Feet,player.Flight!=Pack.Off),"Clear "+b.key);
            Check(Mathf.Abs(Mathf.DeltaAngle(player.Yaw,b.heading))<.01f && Mathf.Abs(player.Pitch-b.pitch)<.01f,"Aim "+b.key);
            Check(b.verticalFov>=15 && b.verticalFov<=88 && Mathf.Abs(j.lens.Lens.FieldOfView-b.verticalFov)<.1f,"Lens "+b.key);
            if(player.Flight!=Pack.Off)air++;else ground++;
            for(int t=0;t<18;t++)player.Advance(1/30f,Vector2.zero,false,0);
            float held=Vector3.Distance(player.Eye,target);
            levelError=Mathf.Max(levelError,held);
            Check(held<.05f,b.key+" rest "+held);
            hud.compareTitle.ForceMeshUpdate();
            hud.compareSource.ForceMeshUpdate();
            Check(!hud.compareTitle.isTextTruncated && !hud.compareSource.isTextTruncated,"Label "+b.key);
            player.Look(new Vector2(17,-4));
            Press(Command.OpenCurrent);
            Check(Mathf.Abs(Mathf.DeltaAngle(player.Yaw,b.heading))<.01f,"Restore "+b.key);
        }
        Press(Command.Next);
        Check(j.Building==0,"Wrap next");
        Press(Command.Previous);
        Check(j.Building==BuildingView.All.Length-1,"Wrap previous");
        var keep=j.Building;
        j.VisitMap("view=no-such-model");
        j.VisitMap("view=");
        Check(j.Building==keep,"Unknown key");
        j.BuildingTour();
        Check(j.Building==-1 && !hud.referenceBar.activeSelf,"Dismiss");
        j.Compare(0);
        Check(j.Building<0 && j.Comparison==0 && hud.referenceBar.activeSelf,"Panorama");
        j.Restart();
        if(errors.Count>0)throw new InvalidOperationException(string.Join(", ",errors));
        return new {ground,air,drift,levelError,views=keys.Count};
    }
}
