using UnityEngine;
using static UnityEngine.Mathf;

namespace Frunze
{
    /// <summary>The street and driving views share one set of Blender assets.
    /// Instancing lets all buses use the same seven submissions for their
    /// body, four moving leaves, lights, rolling axles and real glazing.</summary>
    internal sealed class BusBody
    {
        public const float Entry=4.415f,Exit=-.35f,Floor=.355f,Kneel=.057f;
        // Hip centres of rows 4 and 8 from city_bus.py. The same marks
        // drive the instanced rider, the transfer rig and its aisle path.
        public static Vector3 Seat(int slot)=>new(slot==0?-1.308f:2.062f,.887f,.824f);
        public static Vector3 Aisle(int slot)=>new(Seat(slot).x+.338f,Floor+.002f,.082f);
        const float HalfLeaf=.345f,Hinge=.69f,Kerb=-1.261f,Radius=.493f;
        public const float DetailRange=105;
        readonly StreetBatch[] parts;
        readonly StreetBatch body,leaves,brakes,indicators,wheels,glass,windows;

        public BusBody(MeshCatalog library)
        {
            body=new StreetBatch(library.Get("Bus shell"),true,true,16);
            leaves=new StreetBatch(library.Get("Bus door"),true,false,48);
            brakes=new StreetBatch(library.Get("Bus brakes"),false,false,16);
            indicators=new StreetBatch(library.Get("Bus indicators"),false,false,16);
            wheels=new StreetBatch(library.Get("Bus axle"),true,true,24);
            glass=new StreetBatch(library.Get("Bus windows"),false,false,16);
            windows=new StreetBatch(library.Get("Bus door windows"),false,false,48);
            parts=new[]{body,leaves,brakes,indicators,wheels,glass,windows};
        }

        public void Clear(){foreach(var part in parts)part.Clear();}
        public void Submit(Material paint,Material glazing)
        {
            body.Submit(paint);
            leaves.Submit(paint);
            brakes.Submit(paint);
            indicators.Submit(paint);
            wheels.Submit(paint);
            glass.Submit(glazing);
            windows.Submit(glazing);
        }

        public void Add(Traffic.Car v,Vector3 point,Quaternion attitude,float clock,bool inside)=>
            Add(point,attitude,v.s,(v.serial+67)%128,v.Berth,v.braking,v.signal,
                clock+v.serial*.15f,v.Servicing?v.Berth.opening:0,inside:inside,speed:v.speed);

        // Textures use two destinations for the public service and two
        // stop names for the short trip available to passengers. A driver
        // can turn off the avenue, in which case retain the signed route.
        internal static Vector2 Displays(Quaternion attitude,TransitStop station)
        {
            var nose=attitude*Vector3.right;
            bool south=station!=null ? station.forward.y<0 : nose.x*.54f-nose.z*.84f>0;
            bool dyadkovo=station!=null ? station.Name=="Dyadkovo" : south;
            return new Vector2(south?1:0,dyadkovo?1:0);
        }

        public void Add(Vector3 p,Quaternion rot,float metres,int serial,TransitStop station,
                        bool braking=false,int signal=0,float clock=0,float opened=0,
                        float steering=0,bool inside=false,float speed=0)
        {
            var roll=rot*Quaternion.Euler(0,0,-Repeat(metres/Radius,2*PI)*Rad2Deg);
            for(int i=0;i<2;i++)
            {
                var axle=p+rot*new Vector3(i==0?-3.19f:3.16f,.487f,0);
                wheels.Add(Matrix4x4.TRS(axle,roll,Vector3.one),Vector4.one,
                    new Vector4(0,i==1?steering:0,0,0));
            }
            // Both axles stay on the road while the suspended body lowers.
            p-=rot*Vector3.up*(Kneel*opened);
            var matrix=Matrix4x4.TRS(p,rot,Vector3.one);
            var tint=inside?new Vector4(1,1,1,-1):Vector4.one;
            var display=Displays(rot,station);
            var paint=new Vector4(1,1,1,serial+Abs(speed)*.0036f+(inside?128:0));
            body.Add(matrix,paint,new Vector4(display.x,steering,0,display.y));
            glass.Add(matrix,tint);
            for(int s=-1;s<=1;s+=2)
            {
                var swing=Quaternion.Euler(0,opened*85*s,0);
                var offset=swing*new Vector3(-s*HalfLeaf,0,0)+new Vector3(s*Hinge,0,Kerb);
                for(int i=0;i<2;i++)
                {
                    var local=offset+new Vector3(i==0?Entry:Exit,0,0);
                    var door=Matrix4x4.TRS(p+rot*local,rot*swing,Vector3.one);
                    leaves.Add(door,Vector4.one);
                    windows.Add(door,tint);
                }
            }
            if(braking)brakes.Add(matrix,Vector4.one);
            if(signal!=0 && Repeat(clock,.71f)<.36f)
                indicators.Add(Matrix4x4.TRS(p,rot,new Vector3(1,1,signal)),Vector4.one);
        }
    }
}
