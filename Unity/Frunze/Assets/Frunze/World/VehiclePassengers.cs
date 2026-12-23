using UnityEngine;

namespace Frunze
{
    internal sealed partial class VehicleView
    {
        // Seats use the resident palette and the same onboard slots as the
        // timetable. Only a handful of near vehicles need these batches.
        readonly StreetBatch[] seated=new StreetBatch[12];
        readonly Mesh[] people=new Mesh[12];
        bool occupied;
        void Seat(int key,in Matrix4x4 vehicle,float x,float y,float z,float scale=1)
        {
            if(seated[key]==null)
            {
                people[key]=new ResidentMesh(key%6,false).Seated(key>=6);
                seated[key]=new StreetBatch(people[key],false,false,24);
            }
            var m=vehicle*Matrix4x4.TRS(new Vector3(x,y,z),Quaternion.identity,Vector3.one*scale);
            seated[key].Add(m,Vector4.one);
        }

        public void Cabin(VehicleSpec spec,in Matrix4x4 transform,int serial,float d,bool showDriver,
                          Traffic.Car service=null,TransitStop stop=null)
        {
            if(!occupied)return;
            if(spec.Bus)
            {
                if(d>41*41)return;
                float lower=(stop?.opening??0)*BusBody.Kneel;
                if(showDriver)Seat(6+serial%6,transform,4.062f,1.046f-lower,.636f,.976f);
                if(service==null)return;
                if(stop==null || stop.Seated(0))Seat(service.onboard[0],transform,-1.308f,.887f-lower,.824f,.983f);
                if(stop==null || stop.Seated(1))Seat(service.onboard[1],transform,2.062f,.887f-lower,.824f,.949f);
                return;
            }
            if(!showDriver || d>=near2)return;
            Seat(6+serial%6,transform,spec.key=="Courier"?.192f:.123f,spec.Belt-.401f,spec.halfWidth*.462f,.938f);
        }
    }
}
