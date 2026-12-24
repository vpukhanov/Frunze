using System;
using UnityEngine;

namespace Frunze
{
    // A public catalog of camera marks. Each is a real, playable arrival.
    // Shared by the in-game walk, the map and the offline comparison renderer.
    // The catalog is immutable survey data with no scene or asset handles.
    [Unity.Scripting.LifecycleManagement.NoAutoStaticsCleanup]
    public readonly struct BuildingView
    {
        public enum Group { First,Shops,North,Platform }
        public readonly Group group;
        public readonly string key,name,detail;
        public readonly float x,z,heading,pitch,lift,verticalFov;

        BuildingView(Group group,string key,string name,string detail,float x,float z,float heading,float pitch,float lift=0,float verticalFov=62)
        {
            this.group=group;
            this.key=key;
            this.name=name;
            this.detail=detail;
            this.x=x;
            this.z=z;
            this.heading=heading;
            this.pitch=pitch;
            this.lift=lift;
            this.verticalFov=verticalFov;
        }

        public Survey.Stop Stop=>new Survey.Stop {
            name=name,x=x,y=z,heading=heading,pitch=pitch,agl=lift
        };
        public static int Index(string key)
        {
            for(int i=0;i<All.Length;i++)
                if(string.Equals(All[i].key,key,StringComparison.Ordinal))return i;
            return -1;
        }

        // East and north in survey metres, then degrees clockwise from
        // north, degrees up, and optional height over the pavement.
        public static readonly BuildingView[] All={
            new(Group.North,"roza","Frunze 45","Arcade",-23f,244f,48f,-5f,13f),
            new(Group.North,"vestibule","Frunze 45","Doors",-20.181f,288.5f,78.48f,7.08f),
            new(Group.North,"counter45","Frunze 45","Supermarket",-8.514f,275.164f,92.57f,18f),
            new(Group.North,"pharmacy","Frunze 45","Pharmacy",-5.43f,254.546f,17.38f,8.09f),
            new(Group.North,"lower2","Frunze 45","Side entrance",19.471f,261.787f,280.68f,11f),
            new(Group.North,"upper45","Frunze 45","Window displays",-3.684f,261.621f,33.38f,3f,3.7f),
            new(Group.North,"rooftop45","Frunze 45","Roof",-29.88f,251.87f,46.12f,-23.11f,25f),
            new(Group.North,"tower47","Frunze 47","Avenue",-5.9f,225.5f,45.12f,8.5f,11.5f),
            new(Group.North,"loggias","Frunze 47","Loggias",15.366f,260.506f,84.43f,13.81f),
            new(Group.North,"entry47","Frunze 47","Entrance",50.273f,267.123f,258.3f,3.84f),
            new(Group.North,"block49","Frunze 49","Avenue",7.743f,205.031f,101.16f,-4.3f,21.8f),
            new(Group.North,"balcony49","Frunze 49","Balcony detail",57.672f,194.979f,80.59f,14.66f,2.875f),
            new(Group.North,"door49","Frunze 49","Entrance",98.402f,191.653f,237.97f,8.09f),
            new(Group.North,"ozon","Frunze 49 k2","Shop corner",205.244f,102.201f,20.37f,3.68f),
            new(Group.North,"parcel49","Frunze 49 k2","Parcel shelves",211.703f,108.9f,316.39f,9f),
            new(Group.North,"wing49","Frunze 49 k2","Courtyard",205.907f,170.459f,65.31f,15.61f),
            new(Group.North,"long49","Frunze 49 k2","Long wing",211.234f,61.166f,10.78f,2.86f,13f),
            new(Group.North,"south51","Frunze 51","Street corner",116.559f,75.216f,115.7f,8.5f),
            new(Group.First,"tiles","Frunze 51","Panel block",247f,-36f,238f,14f),
            new(Group.North,"entry51","Frunze 51","Courtyard entry",206.53f,44.382f,257.59f,-0.12f),
            new(Group.First,"masonry","Frunze 51 k2","Window returns",295f,-28f,53f,11f),
            new(Group.First,"court","Frunze 51 k3","Courtyard",350f,24f,107f,18f),
            new(Group.Shops,"tyres","Frunze 51 k4","Tyre workshop",62f,2f,240f,3f),
            new(Group.Shops,"tyres6","Frunze 51 k4","Beneath the awning",60f,-10f,300f,3f),
            new(Group.Shops,"washer","Frunze 51 k4","Washer fluid",61.36f,-2.28f,186.45f,-7.7f),
            new(Group.Shops,"tyrewall","Frunze 51 k4","Service windows",55.222f,-1.101f,276.83f,2f),
            new(Group.First,"avenue","Frunze 53","Avenue",262f,-117f,110f,14f),
            new(Group.First,"entry","Frunze 53","Entrance",268f,-125f,56f,5f),
            new(Group.First,"pickup","Frunze 53","Pickup point",288f,-150f,16f,5f),
            new(Group.First,"deck","Frunze 53","Lower roof",282f,-109f,158f,-6f,33f),
            new(Group.First,"lift","Frunze 53","Stepped roof",330f,-120f,247f,-23f,48f),
            new(Group.First,"utilities","Frunze 51","Service buildings",261f,-64f,63f,2f),
            new(Group.First,"workyard","Frunze","Service yard",257.6f,-43.5f,57f,2f,1.35f),
            new(Group.First,"counter","Frunze market","Shop",237.1f,-113f,60f,-3f,1.26f),
            new(Group.First,"kiosks","Frunze 53","Kiosks",225f,-115f,60f,-14f,6f),
            new(Group.First,"roller","Frunze market","Shutters",234.9f,-107f,45f,-4f,0.6f),
            new(Group.First,"lowstall","Frunze market","Low stall",235f,-92f,159f,-12f,1.4f),
            new(Group.Shops,"restaurant","Frunze 56В","ПиццаФабрика",111f,-63f,282f,7f),
            new(Group.Shops,"pizzanorth","Frunze 56В","North entrance",88.93f,-26.92f,191.41f,2.5f),
            new(Group.Shops,"seating","Frunze 56В","Shop window",104f,-57f,266f,0f),
            new(Group.Shops,"dining","Frunze 56В","Playground side",95f,-75f,315f,3f),
            new(Group.Shops,"kitchen","Frunze 56В","Kitchen roof",59f,-77f,50f,-20f,13f),
            new(Group.Shops,"clinicview","Frunze 56Г","Dental offices",152f,-111f,263f,15f),
            new(Group.Shops,"petals","Frunze 56Г","Миллион роз",133.592f,-98.007f,224f,2f),
            new(Group.Shops,"label","Frunze 56Г","Stair tower",138f,-115f,307f,0f),
            new(Group.Shops,"brickwork","Frunze 56Г","Rear wall",112f,-117f,75f,12f),
            new(Group.Shops,"cooling","Frunze 56Г","Roof plant",123f,-126f,2f,-15f,14f),
            new(Group.Shops,"doors","Frunze 56Д","Лента entrance",45f,-244f,237f,7f),
            new(Group.Shops,"tram","Frunze 56Д","Hypermarket",76f,-224f,237f,7f),
            new(Group.Shops,"lockers","Frunze 56Д","Pickup windows",72.125f,-279.19f,275.14f,3.6f),
            new(Group.Shops,"merchandise","Frunze 56Д","Sliding doors",40.638f,-250.956f,248f,-1f),
            new(Group.Shops,"sign","Frunze 56Д","Roof sign",61f,-249f,276f,-5f,12f),
            new(Group.Shops,"racks","Frunze 56Д","Loading yard",-37f,-337f,34f,-15f,18f),
            new(Group.Shops,"four","Frunze 56И","Bays (estimate)",-19f,-20f,321f,3f),
            new(Group.Shops,"reception","Frunze 56И","Service door",-17f,5f,237f,5f),
            new(Group.First,"balconies","Ilyinskaya 30","Courtyard",317f,-46f,148f,-12f,34f),
            new(Group.First,"gable","Ilyinskaya 30","West wall",292.5f,-99f,58f,12f,11f),
            new(Group.First,"parapet","Ilyinskaya 19","Street",380f,97f,133f,7f,4.5f),
            new(Group.North,"lane21","Ilyinsky Lane 21","Elevation",237f,372.5f,117f,7f,9f),
            new(Group.North,"laneentry","Ilyinsky Lane 21","Front door",278.32f,363f,235f,8.9f),
            new(Group.North,"lane25","Ilyinsky Lane 25","Parcel centre",240f,432.5f,150f,1.4f),
            new(Group.North,"packages","Ilyinsky Lane 25","Pickup signs",250.6f,423.2f,125f,4f),
            new(Group.North,"pickuproof","Ilyinsky Lane 25","Stepped roof",232f,438.5f,147f,-30.53f,21.8f),
            new(Group.North,"tall21","Leskova 21","Tower",165.7f,377.1f,49.18f,18.45f,6.6f),
            new(Group.North,"base21","Leskova 21","Entrance",214.515f,365.089f,312.93f,1.36f),
            new(Group.North,"west23","Leskova 23","Western wing",52.323f,292.447f,340.62f,5.19f,3.2f),
            new(Group.North,"street23","Leskova 23","Upper floors",24f,325f,110f,3f,19f),
            new(Group.North,"east23","Leskova 23","Eastern wing",96f,366.6f,121f,0f,12f),
            new(Group.North,"entry23","Leskova 23","Eastern stairs",101.573f,315.545f,315.04f,1.36f),
            new(Group.North,"building","Leskova","Construction",-142f,223f,206f,-7f,16.2f),
            new(Group.North,"skeleton","Leskova","Structure",-196.76f,182.588f,137.11f,2.32f,3.35f),
            new(Group.North,"eastfront","Leskova","Frunze side",-87f,196f,237f,2f,11f),
            new(Group.North,"eastport","Leskova","Avenue steps",-112.1f,179f,237.4f,11.3f),
            new(Group.North,"worksfence","Leskova","Blue fence",-81.92f,258.06f,210.9f,3.7f),
            new(Group.North,"mast","Leskova","Roof lattice",-118f,181f,213.5f,-5.2f,31.6f),
            new(Group.North,"hut","Leskova","Upper level",-131.5f,159.6f,314.47f,-35.02f,30.34f),
            new(Group.North,"tp849","Leskova","ТП-849",76.721f,277.079f,74.08f,-2.78f),
            new(Group.North,"longroom","Leskova","Service building",92.003f,310.358f,123.55f,-2.04f,1.8f),
            new(Group.North,"shop23a","Leskova 23A","Wildberries",125.929f,320.561f,116.85f,10.64f),
            new(Group.North,"services","Leskova 23A","Exterior stair",125.568f,299.317f,40.83f,3.64f,0.9f),
            new(Group.North,"flat24","Lebedevskaya 24","Apartments",218.591f,294.824f,34.11f,8.12f),
            new(Group.North,"entry24","Lebedevskaya 24","Door",251.351f,301.365f,254.07f,4.02f),
            new(Group.North,"utility68","Lebedevskaya 24","ГРП-68",223.262f,366.594f,86.53f,-1.05f),
            new(Group.North,"garden99","Lebedevskaya 26","Kindergarten 99",130.89f,239.72f,72.7f,12.5f),
            new(Group.North,"class99","Kindergarten 99","Classroom wing",151.86f,232.11f,151.8f,15.24f),
            new(Group.North,"wing99","Kindergarten 99","Service wing",140.4f,217.16f,246.78f,-9.65f,1.75f),
            new(Group.North,"shinko","Yaroslavskaya 33A","Street",457.647f,-239.552f,352.31f,1.21f),
            new(Group.North,"yard","Yaroslavskaya 33A","Workshop",448.36f,-235.08f,15.1f,2.55f),
            new(Group.North,"bay","Yaroslavskaya 33A","Bay",446.891f,-230.26f,47.35f,1.72f),
            new(Group.North,"shinkoin","Yaroslavskaya 33A","Workshop interior",448.481f,-228.803f,41.74f,-1f),
            new(Group.North,"pump","Dunayka","Pump station",391.992f,-174.85f,171.79f,-3.12f),
            new(Group.Platform,"lescentre","Frunze 43/30","Shopping centre",-75.15f,348.8f,11.8f,-14.32f,17f,42f),
            new(Group.Platform,"lesdoors","Frunze 43/30","Storefront",-75.8f,369.92f,26.64f,12.52f,0f,60f),
            new(Group.Platform,"flowers","Frunze 45А","Flower shop",-43.9f,335.27f,63.98f,3.78f,0f,49f),
            new(Group.Platform,"ramp45","Frunze 45А","Access ramp",-31.88f,333.63f,38.54f,-8.76f,0.66f,51f),
            new(Group.Platform,"les28","Leskova 28","Bay windows",-6.69f,334.6f,358.31f,2.84f,10.2f,33.4f),
            new(Group.Platform,"lifts28","Leskova 28","Stair towers",-19.7f,337.1f,8.76f,-26.69f,68f,40.3f),
            new(Group.Platform,"rose41","Frunze 41","Stepped balconies",-124.9f,349.85f,13.2f,2.8f,14.9f,28f),
            new(Group.Platform,"crown41","Frunze 41","Rooftop",-114.9f,346.6f,6.72f,-22.93f,76f,33f),
            new(Group.Platform,"volga54","Frunze 54Б","Avenue side",-104.3f,324.1f,290f,5.2f,20.2f,65.5f),
            new(Group.Platform,"end54","Frunze 54Б","South end",-83.12f,287.4f,307.61f,10.65f,5f,43.5f),
        };
    }
}
