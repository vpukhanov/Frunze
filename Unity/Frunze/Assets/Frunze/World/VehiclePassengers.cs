using UnityEngine;

namespace Frunze
{
    internal sealed partial class VehicleView
    {
        // Seats use the resident palette and the same onboard slots as the
        // timetable. Only a handful of near vehicles need these batches.
        // Six outfits in street, driver and close passenger detail.
        readonly StreetBatch[] seated=new StreetBatch[18];
        readonly Mesh[] people=new Mesh[18];
        float cabinHigh2;
        bool occupied;
        void Seat(int key,in Matrix4x4 vehicle,float x,float y,float z,float scale=1)
        {
            if(seated[key]==null)
            {
                people[key]=new ResidentMesh(key%6,key>=12).Seated(key>=6 && key<12);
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
                for(int i=0;i<2;i++)
                {
                    if(stop!=null && !stop.Seated(i))continue;
                    var mark=BusBody.Seat(i);
                    int id=service.onboard[i];
                    Seat(id+(d<cabinHigh2?12:0),transform,mark.x,mark.y-lower,mark.z,ResidentMesh.Size(id));
                }
                return;
            }
            if(!showDriver || d>=near2)return;
            Seat(6+serial%6,transform,spec.key=="Courier"?.192f:.123f,spec.Belt-.401f,spec.halfWidth*.462f,.938f);
        }
    }
}
