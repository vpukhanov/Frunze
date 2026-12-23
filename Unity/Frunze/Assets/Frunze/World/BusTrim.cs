using UnityEngine;
using static UnityEngine.Mathf;

namespace Frunze
{
    // The extra fittings share the body, wheel and door submissions. Broad
    // panels read at street scale. Fine hardware is visible at the kerb.
    internal sealed partial class BusBody
    {
        const int Rubber=0x242828,Steel=0xb9c2c2,Alloy=0x929e9f,Lens=0x882e20;

        static void Wheels(Builder axle)
        {
            for(int side=-1;side<=1;side+=2)
            {
                var face=Vector3.right*side;
                void Circle(float z,float radius,int ink,int count=24)=>
                    axle.Arc(new Vector3(0,0,z*side),face,0,radius,0,2*PI,count,ink);
                Circle(1.251f,.372f,0x282c2d);
                Circle(1.255f,.326f,Rubber);
                Circle(1.261f,.309f,Steel);
                Circle(1.265f,.281f,0x707c80);
                Circle(1.269f,.251f,Alloy);
                Circle(1.282f,.168f,Steel);
                Circle(1.291f,.094f,0x727c80);
                Circle(1.298f,.076f,Alloy);
                for(int n=0;n<10;n++)
                {
                    float a=n*PI*.2f;
                    var radial=face*Cos(a)+Vector3.up*Sin(a);
                    axle.Arc(radial*.218f+Vector3.forward*(side*1.274f),face,0,.035f,0,2*PI,8,Rubber);
                    axle.Arc(radial*.127f+Vector3.forward*(side*1.288f),face,0,.021f,0,2*PI,6,0x41484b);
                }
            }
        }

        static void Fittings(Builder body)
        {
            // Charcoal surround, washer pivots, wipers, bumper and lower intake.
            body.Box(5.376f,2.715f,0,.012f,.468f,2.405f,0x22292e);
            body.Box(5.389f,.909f,0,.032f,.083f,2.381f,Seal);
            body.Box(5.395f,.333f,0,.058f,.106f,2.416f,Seal);
            body.Box(5.391f,.719f,0,.034f,.152f,1.171f,Rubber);
            body.Box(5.379f,.524f,0,.01f,.153f,.555f,Seal);
            for(int j=0;j<3;j++)body.Box(5.412f,.668f+j*.05f,0,.012f,.009f,1.102f,0x596061);

            body.Box(-5.376f,2.505f,0,.012f,.286f,1.534f,0x22292e);
            body.Box(-5.392f,.344f,0,.042f,.108f,2.42f,Rubber);
            body.Box(-5.392f,.859f,0,.054f,.59f,1.697f,0x957a30);
            body.Box(-5.413f,.859f,0,.022f,.556f,1.664f,Paint,13);
            body.Box(-5.425f,.904f,0,.009f,.292f,1.419f,0x413e34);
            for(int j=0;j<6;j++)body.Box(-5.431f,.78f+j*.049f,0,.009f,.024f,1.436f,0xb49132);
            body.Box(-5.435f,.632f,0,.009f,.153f,.553f,Rubber);
            body.Mark(new Vector3(-5.441f,.632f,0),Vector3.back,.514f,.119f,false);
            body.Mark(new Vector3(-5.392f,2.501f,0),Vector3.back,1.50f,.244f,true);
            body.Box(2.582f,2.139f,-1.279f,1.868f,.376f,.039f,Seal);
            body.Mark(new Vector3(2.582f,2.139f,-1.305f),Vector3.right,1.782f,.294f,true);

            for(int s=-1;s<=1;s+=2)
            {
                float side=1.248f*s;
                // Side glazing, panel breaks and lamps above the wheel arches.
                body.Box(0,2.70f,side,10.606f,.046f,.06f,Seal);
                body.Box(0,2.933f,1.235f*s,10.69f,.04f,.038f,0x83724c);
                foreach(float x in new[]{-3.19f,3.16f})
                {
                    body.Arc(new Vector3(x,.505f,1.226f*s),Vector3.right*s,0,.552f,-.36f,PI+.36f,18,0x171a1c);
                    var center=new Vector3(x,.523f,1.267f*s);
                    body.Arc(center,Vector3.right*s,.501f,.553f,-.344f,PI+.344f,18,Rubber);
                    body.Box(x,1.147f,side,.207f,.081f,.04f,Seal);
                    body.Box(x,1.147f,1.274f*s,.167f,.044f,.019f,0xe9a543);
                }
                body.Box(-4.553f,.867f,side,1.013f,.37f,.031f,0x453f32);
                for(int i=0;i<7;i++)body.Box(-4.553f,.709f+.051f*i,1.268f*s,1.025f,.027f,.025f,0xb29433);
                body.Box(-4.32f,1.245f,side,2.053f,.045f,.061f,Seal);
                body.Box(-2.201f,1.245f,side,2.15f,.045f,.061f,Seal);
                body.Box(2.01f,1.245f,side,3.244f,.045f,.061f,Seal);
                body.Box(1.506f,.883f,side,2.031f,.021f,.029f,0xb0922b);
                body.Box(1.506f,.939f,side,2.031f,.063f,.029f,0xead994);
                body.Box(.68f,.687f,side,.118f,.061f,.035f,0xc88a33);
                body.Box(-5.216f,.694f,side,.115f,.061f,.035f,Lens);

                // Narrow upright mirrors on swept cantilever arms.
                body.Box(5.228f,2.513f,1.39f*s,.054f,.058f,.33f,Seal);
                body.Box(5.237f,2.22f,1.466f*s,.112f,.588f,.167f,Seal);
                body.Mirror(2.249f,1.466f*s,.216f);
                body.Mirror(1.996f,1.466f*s,.029f);
                body.Box(5.296f,2.196f,1.466f*s,.015f,.33f,.113f,0x50534e);

                float baseZ=s*.557f;
                body.FrontBar(5.411f,baseZ-.126f,.966f,baseZ+.216f,1.15f,.026f,Rubber);
                body.FrontBar(5.427f,baseZ-.448f,1.019f,baseZ+.41f,1.192f,.041f,0x181d1e);
                body.Box(5.414f,.991f,baseZ-.126f,.025f,.064f,.074f,Seal);
                body.Box(5.393f,.649f,.916f*s,.043f,.337f,.542f,Seal);
                body.Box(5.42f,.532f,.919f*s,.012f,.032f,.39f,0xf3eacb,16);
                for(int k=0;k<2;k++)
                {
                    float z=(.765f+k*.183f)*s;
                    body.Arc(new Vector3(5.417f,.668f,z),Vector3.back,0,.086f,0,2*PI,16,Steel);
                    body.Arc(new Vector3(5.423f,.668f,z),Vector3.back,0,.064f,0,2*PI,16,k==0?0xbfcdd0:0xffecc4,16);
                }
                body.Box(5.419f,.668f,1.106f*s,.011f,.144f,.073f,0xb1712c);
                body.Box(-5.394f,.798f,.996f*s,.062f,.726f,.231f,Seal);
                body.Box(-5.429f,.798f,.996f*s,.017f,.661f,.176f,Lens);
                body.Box(-5.438f,.942f,.996f*s,.009f,.133f,.171f,0xaf5c20);
                body.Box(-5.438f,.574f,.996f*s,.009f,.079f,.171f,0xc3c0ae);
                body.Box(-5.438f,1.056f,.996f*s,.009f,.045f,.163f,0xd34c24);
                body.Box(-5.393f,2.833f,1.024f*s,.016f,.061f,.184f,Lens);
            }
        }

        sealed partial class Builder
        {
            readonly Vector2[] board=new Vector2[4],plate=new Vector2[4];

            // Reuse the surveyed bus's Cyrillic display and plate atlas regions.
            public void Mark(Vector3 center,Vector3 right,float width,float height,bool destination)
            {
                int start=p.Count;
                Quad(center,-right*(width*.5f),Vector3.up*(height*.5f),new Color32(255,255,255,11));
                for(int i=0;i<4;i++)uv[start+i]=(destination?board:plate)[i^1];
            }

            public void Mirror(float y,float z,float height)
            {
                Quad(new Vector3(5.164f,y,z),Vector3.back*.069f,Vector3.up*height,Color(0x809094,84));
            }

            public void FrontBar(float x,float z,float y,float endZ,float endY,float width,int ink)
            {
                var along=new Vector3(0,endY-y,endZ-z)*.5f;
                var cross=Vector3.Cross(Vector3.right,along).normalized*(width*.5f);
                Quad(new Vector3(x,y,z)+along,along,cross,Color(ink));
            }

            static Color32 Color(int rgb,byte finish=0)=>new((byte)(rgb>>16),(byte)(rgb>>8),(byte)rgb,finish);

            public void Arc(Vector3 center,Vector3 right,float inner,float outer,float begin,float end,int count,int ink,byte finish=0)
            {
                var normal=Vector3.Cross(right,Vector3.up);
                var color=Color(ink,finish);
                int pivot=p.Count;
                if(inner==0){p.Add(center);n.Add(normal);uv.Add(Vector2.zero);colors.Add(color);}
                for(int i=0;i<=count;i++)
                {
                    float a=Lerp(begin,end,(float)i/count);
                    var radial=right*Cos(a)+Vector3.up*Sin(a);
                    int k=p.Count;
                    if(inner!=0)
                    {
                        p.Add(center+radial*inner);n.Add(normal);uv.Add(Vector2.zero);colors.Add(color);
                    }
                    p.Add(center+radial*outer);n.Add(normal);uv.Add(Vector2.one);colors.Add(color);
                    if(i==0)continue;
                    if(inner==0)
                    {
                        triangles.Add(pivot);triangles.Add(k-1);triangles.Add(k);
                    }
                    else
                    {
                        triangles.Add(k-2);triangles.Add(k-1);triangles.Add(k+1);
                        triangles.Add(k-2);triangles.Add(k+1);triangles.Add(k);
                    }
                }
            }
        }
    }
}
