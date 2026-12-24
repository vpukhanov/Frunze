using UnityEngine;
using static UnityEngine.Mathf;
using Walker=Frunze.Residents.Walker;

namespace Frunze
{
    internal enum Item { Market, Pickup, Telephone, Ball, Count }

    internal sealed partial class ResidentMesh
    {
        // Small original props. All coordinates describe millimetres from
        // the hand grip. Folded corners catch light even at pavement scale.
        public Mesh Belonging(Item item)
        {
            joint=Joint.Hips;
            switch(item)
            {
                case Item.Market: ShoppingBag(false);break;
                case Item.Pickup: ShoppingBag(true);break;
                case Item.Telephone: Telephone();break;
                case Item.Ball: PlaygroundBall();break;
            }
            return SurfaceMesh(item.ToString());
        }

        void ShoppingBag(bool parcel)
        {
            int body=parcel?0x537ea3:0xc99763;
            int trim=parcel?0x253f58:0x874722;
            int line=parcel?0xe9ecdf:0x31584a;
            float h=parcel?-392:-456;
            // The base is folded under the two side panels. The outer face
            // carries two woven stripes and a small contrasting patch.
            Loft(body,0,16,1.34f,new(h,0,141,65,.65f),new(h+18,0,157,79,.86f),
                new(h+42,-1,155,78),new(-202,0,161,73),new(-151,0,163,71),
                new(-146,0,163,71,.85f),new(-145,0,157,66,.7f),new(-142,0,155,65,.61f));
            Loft(trim,0,16,1.34f,new(h+25,0,158,79),new(h+52,0,157,79));
            Loft(line,0,16,1.34f,new(h+61,0,158,80),new(h+68,0,158,79));
            Loft(trim,0,16,1.34f,new(-164,0,164,72),new(-151,0,165,72));
            for(int s=-1;s<=1;s+=2)
            {
                Cord(line,6,new(-101,-190,s*74),new(-101,-130,s*69),new(-71,-41,s*22),
                    new(-40,-4,s*6),new(37,0,s*5),new(72,-25,s*20),new(102,-139,s*71),new(102,-190,s*74));
                Oval(line,0,-234,s*77,42,39,6);
                Oval(body,0,-234,s*82,21,20,4);
            }
            if(parcel)
            {
                Loft(0xc5a078,0,16,1.3f,new(-180,0,119,57),new(-125,0,119,57));
                Loft(0x9e7346,0,16,1.3f,new(-137,0,120,59),new(-132,0,120,59));
                Loft(Cream,0,16,1.3f,new(-128,20,45,58),new(-124,20,45,58));
                return;
            }
            // Loaf and a bunch of leaves on opposite sides of the handles.
            Loft(0xeabd71,7,12,0,new(-181,-91,34,34,.78f),new(-139,-97,42,39,.86f),
                new(-74,-112,43,38),new(-28,-120,38,32),new(-1,-126,20,20),new(7,-128,6,5));
            for(int i=0;i<3;i++)Cord(0xc27c3f,4,
                new(-93-i*7,-118+i*36,-28),new(-111-i*7,-106+i*36,-31),new(-124-i*7,-93+i*36,-26));
            for(int i=-1;i<=1;i++)
            {
                int green=i==0?0x488547:0x6e9a45;
                Loft(green,25*i,9,0,new(-185,77,20,13,.66f),new(-147,89,28,17),
                    new(-102+12*i,99,47,18),new(-70+22*i,115,21,12),new(-58+21*i,120,5,4));
                Cord(0x8ba859,3,new(90,-149,25*i-18),new(105,-113,25*i-19),new(118,-74+17*i,25*i-12));
            }
        }

        void Telephone()
        {
            Loft(0x262830,0,16,1.25f,new(-72,0,5,29),new(-68,0,6,35),new(67,0,6,35),new(72,0,5,29));
            int start=vertices.Count;
            Loft(0x86bfd2,0,16,1.25f,new(-63,-6,1,31),new(66,-6,1,31));
            for(int i=start;i<vertices.Count;i++)
            {
                var c=colors[i];c.a=16;colors[i]=c;
            }
            Oval(0x101318,7,57,21,2,9,9);
            Oval(0x405569,8,57,21,2,6,6);
        }

        void PlaygroundBall()
        {
            const float radius=92;
            for(int j=0;j<=14;j++)
            {
                float a=PI*(j/14f-.5f),k=Max(.025f,Cos(a));
                int first=vertices.Count;
                for(int i=0;i<18;i++)
                {
                    float angle=2*PI*i/18;
                    int color=j==7 || j==8?0xf2be41:j==6 || j==9?Cream:0xbf4638;
                    Point(new Vector3(k*Cos(angle),Sin(a),k*Sin(angle))*radius,color,1);
                }
                Stitch(first,18,j==0,j==14);
            }
        }
    }

    internal sealed partial class ResidentRig
    {
        internal Vector3 Grip(Walker w,int side)
        {
            int s=side*2-1;
            var palm=new Vector3(.004f,side==0?.757f:.786f,s*(ResidentMesh.Shoulder(w.model)+.021f));
            return bones[(int)(Joint.Hand+side)].TransformPoint(palm);
        }
    }

    /// <summary>One lazy instanced draw per prop. The grocery bag hangs
    /// vertically from its handles and swings less than an unloaded arm.</summary>
    internal sealed class ResidentItems
    {
        readonly Mesh[] meshes=new Mesh[(int)Item.Count];
        readonly StreetBatch[] bins=new StreetBatch[(int)Item.Count];

        void Add(Item id,Vector3 point,Quaternion rotation,float scale)
        {
            int k=(int)id;
            if(bins[k]==null)
            {
                meshes[k]=new ResidentMesh(0,true).Belonging(id);
                bins[k]=new StreetBatch(meshes[k],true,false,8);
            }
            bins[k].Add(Matrix4x4.TRS(point,rotation,Vector3.one*scale),Vector4.one);
        }

        public void Draw(Walker w,ResidentRig rig,Vector3 root)
        {
            var trip=w.routine;
            if(trip.HasBall)
            {
                float lift=trip.Height;
                var turn=Quaternion.Euler(0,w.yaw,0);
                var grip=rig!=null?rig.Grip(w,0):
                    root+turn*new Vector3(.391f,1.041f,-.26f)*w.scale;
                var held=grip+Vector3.up*.087f;
                // The throw starts and ends at the palm. During flight
                // disconnect the ball from breathing and arm movement.
                var release=root+turn*new Vector3(.435f,1.22f,-.256f)*w.scale+Vector3.up*.087f;
                var point=Vector3.Lerp(held,release,SmoothStep(0,1,lift/.38f))+Vector3.up*lift;
                float spin=Clamp01(trip.Toss/ResidentRoutine.Flight);
                Add(Item.Ball,point,turn*Quaternion.Euler(28,0,11+360*spin),1);
            }
            if(trip.bag>.04f)
            {
                var route=trip.route;
                bool box=route==ResidentMap.Parcel || route==ResidentMap.Errands ||
                         route==ResidentMap.Collect || route==ResidentMap.Deliver;
                float swing=Sin(w.cycle*2*PI-.45f)*w.motion;
                var grip=rig!=null?rig.Grip(w,0):
                    root+Quaternion.Euler(0,w.yaw,0)*new Vector3(-.057f*swing,.741f,-.327f)*w.scale;
                Add(box?Item.Pickup:Item.Market,grip,Quaternion.Euler(0,w.yaw,4.5f*swing),w.scale*trip.bag);
            }
            if(rig!=null && trip.phone>.17f)
            {
                var turn=Quaternion.Euler(0,w.yaw-12,-27);
                Add(Item.Telephone,rig.Grip(w,1)+turn*new Vector3(.012f,.034f,0),turn,
                    SmoothStep(0,1,(trip.phone-.17f)*2.5f));
            }
        }

        public void Clear(){foreach(var b in bins)b?.Clear();}
        public void Submit(Material material){foreach(var b in bins)b?.Submit(material);}
        public void Dispose(){foreach(var m in meshes)if(m)Object.Destroy(m);}
    }
}
