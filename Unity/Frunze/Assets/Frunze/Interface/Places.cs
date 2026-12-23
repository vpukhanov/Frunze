using UnityEngine;

namespace Frunze
{
    public static class Places
    {
        static string Label(string s) => s switch
        {
            "улица Лескова"=>"Leskova Street","проспект Фрунзе"=>"Frunze Avenue",
            "Ильинская улица"=>"Ilyinskaya Street","Лебедевская улица"=>"Lebedevskaya Street",
            "Ильинский переулок"=>"Ilyinsky Lane","2-й Бондарный переулок"=>"2nd Bondarny Lane",
            "Дядьковская улица"=>"Dyadkovskaya Street","Ярославская улица"=>"Yaroslavskaya Street",
            "Морозовская улица"=>"Morozovskaya Street","улица Жуковского"=>"Zhukovskogo Street",
            "Балтийская улица"=>"Baltiyskaya Street","Дружная улица"=>"Druzhnaya Street",_=>s
        };
        public static string At(Survey data,Vector2 p)
        {
            if(MapGeometry.Inside(p,data.coop.p))return "Sudostroitel garages";
            float best=float.PositiveInfinity;
            string name=null;
            foreach(var stop in data.landmarks)
            {
                float reach=stop.name=="Dunayka bridge" ? 38 : stop.name=="Yaroslavskaya Street" ? 42 : stop.icon switch { "tree"=>80,"cart"=>62,"building"=>48,"garage"=>51,_=>28 };
                float d=(p-stop.Point).magnitude;
                if(d<reach && d<best){best=d;name=stop.name;}
            }
            if(name!=null)return name;
            best=float.PositiveInfinity;
            foreach(var road in data.roads)
                for(int i=1;i<road.p.Length;i++)
                {
                    float d=MapGeometry.DistanceVector(p,road.p[i-1],road.p[i]).sqrMagnitude;
                    if(d<best){best=d;name=road.label;}
                }
            if(best>144)
            {
                if(p.y< -326 && p.x<150)return "Birch grove";
                if(p.y< -155 && p.x> -80 && p.x<150)return "Lenta";
                if(p.x>235 && p.y<100 && best>3025)return "Ilyinskaya Street";
                if(p.x>115 && p.y>90 && best>3025)return "Residential courtyard";
            }
            return Label(name??"Frunze district");
        }
    }
}
