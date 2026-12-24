using System;

namespace Frunze
{
    // Additional pedestrian viewpoints, in the same metre grid as the survey.
    // Keep landmark numbers stable for spawn, route and street-name lookups.
    public static class Outings
    {
        static Survey.Stop At(string key,string name,string label,string icon,float x,float y,float heading,float pitch)
            =>new Survey.Stop{kind=key,name=name,label=label,icon=icon,x=x,y=y,heading=heading,pitch=pitch};

        public static readonly Survey.Stop[] Places={
            At("playground","Ilyinskaya slide","No. 30 · Ball games in the afternoon","tree",331f,-120f,32f,-2f),
            At("swings","Frunze swings","No. 51 · Benches beside the play area","building",233f,61f,303f,-4f),
            At("eastyard","East playground","Follow the path beside the open field","tree",313f,24f,38f,0f),
            At("nursery","Kindergarten","Northern playground · Follow the fence","building",177f,185f,0f,-1f),
            At("gate","The blue gate","Families arrive in the morning","walk",115.82f,238.9f,254f,-10f),
            At("parcels","Parcel pickup","Leskova · Collecting parcels after work","cart",123.65f,322.6f,86f,-6f),
            At("shopping","Corner shop","Walk to the shops from Frunze 53","cart",233f,-118f,48f,-4f),
            At("cafe","Avenue bench","Stop here for a break at lunchtime","pizza",65.5f,-55f,338f,-4f),
            At("shelter","Dyadkovo shelter","Watch departures or board a bus","bus",159f,-17f,327f,-1f),
            At("citybound","Towards the centre","Leskova · Late buses and shop lights","bus",-67.49f,333.82f,351f,1f)
        };

        public static Survey.Stop Find(string slug)=>Array.Find(Places,s=>s.kind==slug);

        // One array per survey. The HUD and its editor builder use the same order.
        public static Survey.Stop[] With(Survey.Stop[] landmarks)
        {
            var stops=new Survey.Stop[landmarks.Length+Places.Length];
            Array.Copy(landmarks,stops,landmarks.Length);
            Array.Copy(Places,0,stops,landmarks.Length,Places.Length);
            return stops;
        }
    }
}
