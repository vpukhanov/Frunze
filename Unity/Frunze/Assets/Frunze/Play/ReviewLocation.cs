using System;
using System.Globalization;
using UnityEngine;

namespace Frunze
{
    // The local map can open a saved pin at walking height, or a polygon
    // from above. Choose a safe landing point before moving the player's eyes.
    internal static class ReviewLocation
    {
        static bool Number(string text,out double value)=>
            double.TryParse(text,NumberStyles.AllowLeadingSign|NumberStyles.AllowDecimalPoint,
                CultureInfo.InvariantCulture,out value) && !double.IsInfinity(value) && !double.IsNaN(value);

        public static bool Resolve(string address, Survey survey,Explorer player,Itinerary guide,out Survey.Stop stop)
        {
            stop=null;
            if(!address.StartsWith("review=",StringComparison.Ordinal))return false;
            var args=address.Substring(7).Split(',');
            if(args.Length!=3 || !Number(args[0],out double lat) || !Number(args[1],out double lon) ||
                !Number(args[2],out double radius) || Math.Abs(lat)>90 || Math.Abs(lon)>180 || radius<0 || radius>2000)return false;
            var target=survey.ToMetres(lat,lon);
            if(!player.Obstacles.Inside(target) || !guide.TryPin(target,out var p))return false;
            float height=0;
            if(radius>0)
            {
                height=Mathf.Clamp((float)radius*1.63f,62,Explorer.MaxAltitude-4);
                // A north-facing oblique view from just south of the point.
                var south=target-Vector2.up*(height*.29f);
                if(player.Obstacles.Inside(south) && guide.TryPin(south,out var camera) &&
                    (south-camera).sqrMagnitude<225)p=camera;
            }
            else if((p-target).sqrMagnitude>2.25f)
            {
                // Inside a building, look back at the marked façade from the
                // nearest open side rather than looking through the front wall.
                var outside=p+(p-target).normalized*7f;
                if(guide.TryPin(outside,out var q) && (q-outside).sqrMagnitude<9)p=q;
            }
            if(!player.Obstacles.FindWalkable(p,out var safe))return false;
            var dir=target-safe;
            float heading=dir.sqrMagnitude>.8f?Mathf.Atan2(dir.x,dir.y)*Mathf.Rad2Deg:0;
            float pitch=height>0 ? -Mathf.Atan2(height,Mathf.Max(.1f,dir.magnitude))*Mathf.Rad2Deg : (dir.magnitude>3?8:0);
            stop=new Survey.Stop{x=safe.x,y=safe.y,agl=height,heading=heading,pitch=pitch,name=height>0?"Review area":"Review pin"};
            return true;
        }
    }
}
