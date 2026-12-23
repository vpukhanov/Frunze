using UnityEngine;
using static UnityEngine.Mathf;

namespace Frunze
{
    internal sealed partial class BusBody
    {
        // Single panes keep the transmittance consistent on both sides.
        // Mullions, the lower skin and window gaskets are opaque solids.
        static void Side(Builder body,Builder glass,float a,float b,int side)
        {
            float mid=(a+b)*.5f,z=side*1.195f;
            body.Box(mid,.787f,z,b-a,.954f,.06f,Paint,13);
            body.Box(mid,2.84f,z,b-a,.30f,.06f,Paint,13);
            body.Box(mid,1.264f,z*1.047f,b-a,.036f,.039f,Seal);
            body.Box(mid,2.405f,z*1.056f,b-a,.042f,.036f,0x242523);
            body.Box(mid,.548f,z*.967f,b-a,.379f,.048f,0x4d5355);
            for(int section=0;section<3;section++)
            {
                float left=Max(a,section==0?-5.225f:section==1?-2.675f:3.675f);
                float right=Min(b,section==0?-3.705f:section==1?2.645f:5.225f);
                if(right>left)body.Box((left+right)*.5f,.496f,side*1.235f,right-left,.12f,.06f,0x4a5051);
            }
            body.Box(a+.024f,1.984f,z+.026f*side,.048f,1.438f,.076f,Seal);
            body.Box(b-.024f,1.984f,z+.026f*side,.048f,1.438f,.076f,Seal);
            float first=a+.012f;
            for(int i=0;i<10;i++)
            {
                float end=i==9?b-.012f:Min(b-.012f,-4.20f+1.055f*i);
                if(end<first+.063f)continue;
                var position=new Vector3((first+end)*.5f,1.98f,1.232f*side);
                glass.Pane(position,Vector3.right*((end-first)*.5f),Vector3.up*.724f,0x385368);
                if(end<b-.05f)
                {
                    body.Box(end,1.976f,side*1.225f,.055f,1.47f,.07f,0x1d2426);
                    body.Box(end,1.976f,side*1.173f,.073f,1.39f,.05f,0x736f65);
                    body.Box(end-.1f,2.424f,side*1.283f,.183f,.032f,.018f,0x586368);
                    body.Box(end,.888f,side*1.226f,.01f,.712f,.01f,0x94782c);
                }
                first=end;
            }
        }

        static void Coach(Builder body,Builder glass)
        {
            body.Box(5.32f,.622f,0,.1f,.638f,2.447f,Paint,13);
            body.Box(5.32f,2.738f,0,.1f,.508f,2.447f,Paint,13);
            body.Box(-5.32f,.789f,0,.1f,.976f,2.447f,Paint,13);
            body.Box(-5.32f,2.817f,0,.1f,.35f,2.447f,Paint,13);
            body.Box(0,2.876f,0,10.62f,.211f,2.364f,0xc0bdb4);
            glass.Pane(new Vector3(5.38f,1.708f,0),Vector3.back*1.182f,Vector3.up*.78f,0x80a2b5);
            glass.Pane(new Vector3(-5.38f,1.957f,0),Vector3.forward*1.17f,Vector3.up*.708f,0x334f65);
            body.Box(-5.379f,1.25f,0,.032f,.042f,2.349f,Seal);
            body.Box(-5.379f,2.656f,0,.032f,.04f,2.349f,Seal);
            // Front and rear corner pillars, ventilation and night lights.
            for(int side=-1;side<=1;side+=2)
            {
                body.Box(5.328f,1.725f,1.177f*side,.121f,1.62f,.121f,0x22292e);
                body.Box(-5.33f,1.975f,1.171f*side,.12f,1.438f,.169f,0x22292e);
                body.Box(5.046f,1.178f,.548f*side,.288f,.26f,.64f,0x30383a);
                for(int i=0;i<4;i++)
                {
                    float x=-3.762f+i*2.411f;
                    body.Box(x,2.679f,.623f*side,1.885f,.036f,.222f,0x787c78);
                    body.Box(x,2.657f,.623f*side,1.737f,.012f,.141f,0xe4e2da,16);
                    body.Box(x,2.618f,1.091f*side,1.825f,.12f,.127f,0xb7b8b2);
                }
            }
            body.Box(-5.062f,.802f,0,.429f,.93f,2.332f,0x4e565b);
            // Staggered blue seats leave the door paths and standing area free.
            for(int i=0;i<10;i++)
            {
                float x=-4.718f+i*.856f;
                bool pair=i<=3 || i>=7;
                float lift=i<3?.24f:i==3?.106f:0;
                foreach(int side in new[]{1,-1})
                {
                    if(side<0 && !pair)continue;
                    float z=.834f*side;
                    body.Box(x,.499f+lift*.5f,z,.641f,.32f+lift,.647f,0x595d5d);
                    body.Box(x,.712f+lift,z,.44f,.131f,.484f,0x406981);
                    body.Box(x-.198f,1.067f+lift,z,.106f,.701f,.457f,0x284660);
                    body.Box(x-.152f,1.082f+lift,z,.052f,.562f,.375f,0x446f88);
                    body.Box(x-.198f,1.404f+lift,z,.06f,.054f,.441f,0x7397a9);
                    body.Box(x-.198f,1.469f+lift,z,.034f,.031f,.22f,Rail);
                    for(int s=-1;s<=1;s+=2)body.Box(x-.198f,1.436f+lift,z+.103f*s,.035f,.092f,.028f,Rail);
                }
            }
            for(int s=-1;s<=1;s+=2)
            {
                body.Box(-.49f,2.334f,.504f*s,9.173f,.036f,.034f,Rail);
                for(int i=0;i<7;i++)
                {
                    float x=-4.102f+1.307f*i;
                    if(s<0 && Abs(x-Exit)<.79f)continue;
                    body.Box(x,1.537f,.504f*s,.037f,2.292f,.037f,Rail);
                    body.Box(x,.781f,.504f*s,.073f,.094f,.072f,0x373c3f);
                    body.Box(x+.352f,2.227f,.504f*s,.038f,.213f,.019f,0x323334);
                    body.Box(x+.352f,2.121f,.504f*s,.154f,.031f,.027f,0x55595a);
                }
            }
            // Enclosed driver's station and tilted dashboard.
            body.Box(3.58f,.838f,.533f,.074f,1.003f,1.172f,0x484e52);
            body.Box(3.58f,1.886f,.059f,.055f,1.314f,.048f,Seal);
            body.Box(3.58f,2.521f,.59f,.062f,.048f,1.116f,Seal);
            glass.Pane(new Vector3(3.581f,1.913f,.582f),Vector3.forward*.541f,Vector3.up*.61f,0x829eb6);
            body.Box(4.02f,.669f,.641f,.497f,.522f,.517f,0x282d31);
            body.Box(3.854f,1.263f,.641f,.138f,.906f,.522f,0x3b444d);
            body.Box(3.86f,1.79f,.64f,.134f,.182f,.313f,0x34383a);
            body.Box(4.902f,.791f,.608f,.782f,.798f,1.112f,0x33393b);
            body.Box(4.926f,1.21f,.608f,.703f,.082f,1.05f,0x465054);
            body.Cockpit();
        }

        sealed partial class Builder
        {
            // The steering hub and column angle are also used in VehicleFinish.
            public void Cockpit()
            {
                const int rubber=0x303339,veneer=0x656b71;
                var hub=new Vector3(4.489f,1.282f,.636f);
                var axis=new Vector3(.645f,-.764f,0).normalized;
                var up=new Vector3(-axis.y,axis.x,0);
                var left=Vector3.forward;
                var screen=new Vector3(4.85f,1.427f,.636f);
                // Curved shroud and anti-glare lip above the panel.
                Box(4.936f,1.36f,.636f,.17f,.268f,.559f,rubber);
                Box(4.878f,1.526f,.636f,.196f,.024f,.533f,0x303536);
                Box(4.873f,1.298f,.636f,.237f,.153f,.597f,rubber);
                for(int s=-1;s<=1;s+=2)
                {
                    Box(4.881f,1.42f,.636f+s*.255f,.187f,.188f,.025f,0x313437);
                    Box(4.849f,1.309f,.636f+s*.382f,.229f,.128f,.195f,0x272b2e);
                    for(int i=0;i<3;i++)
                    for(int j=0;j<3;j++)
                    {
                        float x=4.769f+i*.059f,z=.636f+s*(.323f+j*.058f);
                        Box(x,1.386f,z,.046f,.031f,.047f,i==2&&j==0?0x902821:0x171a1c);
                        Box(x,1.402f,z,.023f,.004f,.008f,i+j==3?0x7fc681:0xb6c5c7);
                    }
                }
                Quad(screen-Vector3.right*.044f,Vector3.back*.233f,new Vector3(.019f,.088f,0),Color(0xffffff,89));
                Box(4.904f,1.394f,.092f,.172f,.199f,.248f,0x212426);
                Quad(new Vector3(4.813f,1.401f,.092f),Vector3.back*.11f,Vector3.up*.061f,Color(0xffffff,92));
                Tube(hub,hub+axis*.349f,.058f,0x292b30);
                // Moulded controls on the two column stalks.
                foreach(int s in new[]{-1,1})
                {
                    var a=hub+axis*.103f;
                    Tube(a,a+left*s*.236f,.013f,0x1e2223);
                    Tube(a+left*s*.198f,a+left*s*.288f,.024f,0x303539);
                }
                const byte steer=91;
                // Share each cross-section, including the closing seam.
                int start=p.Count;
                var ink=Color(rubber,steer);
                for(int i=0;i<48;i++)
                {
                    float theta=i*PI/24;
                    Vector3 radial=left*Cos(theta)+up*Sin(theta);
                    for(int j=0;j<10;j++)
                    {
                        float angle=j*PI/5;
                        Vector3 normal=radial*Cos(angle)+axis*Sin(angle);
                        p.Add(hub+radial*.217f+normal*.023f);
                        n.Add(normal);
                        colors.Add(ink);
                        uv.Add(Vector2.zero);
                        int a=start+i*10,b=start+(i+1)%48*10,k=(j+1)%10;
                        triangles.Add(a+j);triangles.Add(b+j);triangles.Add(a+k);
                        triangles.Add(a+k);triangles.Add(b+j);triangles.Add(b+k);
                    }
                }
                foreach(float a in new[]{.119f,PI-.119f,PI*1.379f,PI*1.621f})
                {
                    Vector3 dir=left*Cos(a)+up*Sin(a);
                    Tube(hub,hub+dir*.209f,.032f,0x25282c,steer);
                    Tube(hub+dir*.053f-axis*.031f,hub+dir*.157f-axis*.031f,.008f,veneer,steer);
                }
                Tube(hub+axis*.015f,hub-axis*.044f,.094f,0x25282c,steer,24);
                Tube(hub-axis*.044f,hub-axis*.055f,.081f,0x3a3e43,steer,24);
                Tube(hub-axis*.055f,hub-axis*.058f,.039f,0x9fa8af,steer,18);
                Tube(hub-axis*.058f,hub-axis*.061f,.032f,0x454a51,steer,18);
            }

            void Tube(Vector3 start,Vector3 end,float radius,int rgb,byte layer=0,int count=8)
            {
                var axis=(end-start).normalized;
                var x=Vector3.Cross(axis,Abs(axis.y)<.89f?Vector3.up:Vector3.forward).normalized;
                var y=Vector3.Cross(axis,x);
                int a=p.Count;
                Color32 ink=Color(rgb,layer);
                for(int i=0;i<=count;i++)
                {
                    float t=i*2*PI/count;
                    var normal=x*Cos(t)+y*Sin(t);
                    int k=p.Count;
                    p.Add(start+normal*radius);p.Add(end+normal*radius);
                    n.Add(normal);n.Add(normal);
                    colors.Add(ink);colors.Add(ink);
                    uv.Add(Vector2.zero);uv.Add(Vector2.zero);
                    if(i==0)continue;
                    triangles.Add(k-2);triangles.Add(k);triangles.Add(k+1);
                    triangles.Add(k-2);triangles.Add(k+1);triangles.Add(k-1);
                    if(i<2 || i==count)continue;
                    triangles.Add(a);triangles.Add(k);triangles.Add(k-2);
                    triangles.Add(a+1);triangles.Add(k-1);triangles.Add(k+1);
                }
            }
            public void Pane(Vector3 center,Vector3 u,Vector3 v,int rgb)=>Quad(center,u,v,Color(rgb,14));
            public void WheelSurfaces()
            {
                for(int i=0;i<colors.Count;i++)
                {
                    var c=colors[i];
                    c.a=(byte)(c.r>90?87:86);
                    colors[i]=c;
                }
            }
        }
    }
}
