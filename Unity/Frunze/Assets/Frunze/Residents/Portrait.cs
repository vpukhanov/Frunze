using UnityEngine;
using static UnityEngine.Mathf;

namespace Frunze
{
    internal sealed partial class ResidentMesh
    {
        // Millimetres relative to the same neutral pose as ResidentRig.
        // Each section gives height, anterior extent, width and occipital extent.
        static readonly Vector4[] cranium={
            new(1515,100,13,75),new(1518,108,22,44),new(1524,114,33,13),
            new(1534,115,45,-10),new(1544,112,55,-28),new(1552,115,60,-42),
            new(1564,119,65,-56),new(1576,118,68,-64),new(1588,117,71,-70),
            new(1603,116,74,-76),new(1614,113,75,-79),new(1626,113,75,-79),
            new(1641,120,74,-78),new(1656,119,75,-75),new(1674,115,76,-69),
            new(1692,108,72,-59),new(1708,97,64,-48),new(1723,83,52,-34),
            new(1736,60,34,-10),new(1742,37,19,10),new(1744,25,5,20)
        };

        static float Bell(float x,float centre,float extent)
        {
            float t=(x-centre)/extent;
            return Abs(t)>3?0:Exp(-t*t);
        }

        static float Ramp(float start,float end,float value)
        {
            float f=InverseLerp(start,end,value);
            return f*f*(3-2*f);
        }

        static int Mix(int a,int b,float t)
        {
            t=Clamp01(t);
            return (RoundToInt(LerpUnclamped(a>>16,b>>16,t))<<16) |
                (RoundToInt(LerpUnclamped((a>>8)&255,(b>>8)&255,t))<<8) |
                RoundToInt(LerpUnclamped(a&255,b&255,t));
        }

        Vector4 Section(float y)
        {
            int k=1;
            while(k<cranium.Length-1 && cranium[k].x<y)k++;
            var a=cranium[k-1];var b=cranium[k];
            var c=cranium[Max(0,k-2)];var d=cranium[Min(cranium.Length-1,k+1)];
            float t=InverseLerp(a.x,b.x,y),s=1-t;
            var r=Vector4.LerpUnclamped(a,b,t*t*(3-2*t))+(b.x-a.x)*t*s*(
                (b-c)*(s/(b.x-c.x))-(d-a)*(t/(d.x-a.x)));
            float jaw=style>=6?-3:slim?-5:style==2?4:2;
            float cheek=style>=6?5:style==2||style==3?2.5f:style==5?-2:0;
            r.z+=jaw*Bell(y,1548,32)+cheek*Bell(y,1591,30);
            r.y+=(slim?-2:1)*Bell(y,1536,24)+(style==4?2:0)*Bell(y,1560,49);
            return r;
        }
        float EyeOffset=>style switch{1=>30,2=>33.1f,3=>32.6f,4=>31.4f,5=>33,_=>31.5f};
        bool FacialHair=>style==2 || style==0 && !alternate;
        float Relief(float y,float z)
        {
            float a=Abs(z);
            float strength=style>=6?.82f:slim?.88f:style==4?1.1f:1;
            float depth=style>=6?.62f:style==4?1.08f:style==1?.92f:1;
            float x=0;
            // Orbital recesses, the arch over each eye, the cheek and the temple.
            x-=4.8f*Bell(a,EyeOffset,17)*Bell(y,1626,10);
            x+=2.9f*strength*Bell(a,29,24)*Bell(y-.045f*a,1640,9);
            x+=4*Bell(a,44,19)*Bell(y,1606,17);
            x-=2.7f*Bell(a,55,13)*Bell(y,1575,21);
            x-=3.2f*Bell(a,61,9)*Bell(y,1648,23);
            // A single surface forms the bridge, tip, wings and philtrum.
            float width=strength*(10.3f+2.5f*Bell(y,1594,8));
            x+=depth*(15*Bell(y,1611,21)+16.6f*Bell(y,1597,8.7f)+
                4*Bell(y,1621,18))*Bell(z,0,width)*Ramp(1580,1592,y);
            x+=10*strength*Bell(a,12*strength,5.8f)*Bell(y,1593,6);
            x-=1.9f*Bell(a,16,3)*Bell(y,1598,7);
            x+=1.1f*Bell(a,4.5f,2)*Bell(y,1580,6);
            x-=1.3f*Bell(z,0,4)*Bell(y,1578,6);
            // Mouth corners, chin pad and the crease beside the nose.
            x-=1.7f*Bell(a,22,4.8f)*Bell(y,1567,6.9f);
            x+=3.6f*Bell(z,0,21)*Bell(y,1534,12);
            x-=(style==4?2.9f:1.35f)*Bell(a,18+(1590-y)*.37f,4.1f)*Bell(y,1577,21);
            x+=.32f*Sin(.048f*y+.096f*z+style*2);
            return x;
        }

        float FaceDepth(float y,float z)
        {
            var r=Section(y);
            float c=Sqrt(Max(.0001f,1-z*z/(r.z*r.z)));
            return Lerp(r.w,r.y,.5f+.5f*c)+Relief(y,z)*Ramp(0,.47f,c);
        }
        float BeardMask(float y,float a,float c)
        {
            if(!FacialHair)return 0;
            float line=1548+.0098f*a*a+1.45f*Sin(a*.237f+style);
            float goatee=Ramp(line+4,line-5,y)*Ramp(-.33f,.16f,c);
            float side=Ramp(58,69,a)*Ramp(1641,1618,y)*Ramp(-.42f,-.05f,c);
            float mustache=Bell(y,1579-.014f*a*a,5.2f)*Ramp(36,25,a)*Ramp(0,5,a);
            float tuft=Bell(y,1555,4.6f)*Bell(a,0,11);
            return Clamp01(Max(goatee,Max(side,Max(mustache,tuft)))*1.28f);
        }

        int Complexion(float y,float z,float c,out float brightness,out float beard)
        {
            float a=Abs(z),front=Ramp(.015f,.51f,c);
            float rose=Bell(y,1601,15)*(Bell(a,42,18)+.69f*Bell(a,0,14));
            float sockets=Bell(y,1627,13)*Bell(a,EyeOffset,19);
            float trough=Bell(y,1616,6)*Bell(a,EyeOffset,16);
            float jaw=Ramp(1561,1514,y);
            float hollow=Bell(y,1576,22)*Bell(a,53,12);
            float fold=Bell(a,17+(1590-y)*.39f,2.9f)*Bell(y,1577,19);
            float nostril=Bell(y,1589,3)*Bell(a,9.5f,3.9f);
            float cheek=Bell(y,1609,9)*Bell(a,44,16);
            int tone=Mix(skin,0xb0514b,front*(.24f*rose+.14f*trough+.09f*fold));
            tone=Mix(tone,0x8b5450,front*(.205f*sockets+.055f*hollow));
            if(style==4)tone=Mix(tone,0x844434,front*.12f*trough);
            brightness=.985f-.13f*jaw-.035f*(1-front)+front*(.075f*cheek-.064f*hollow
                -.095f*sockets-.045f*fold-.40f*nostril-.07f*Bell(a,0,19)*Bell(y,1587,4));
            beard=BeardMask(y,a,c);
            if(style==4 && front>.1f)tone=Mix(tone,0x554641,.22f*Clamp01((1564-y)/24)*front);
            return Mix(tone,hair,beard*(style==0?.88f:.79f));
        }

        void HeadSurface()
        {
            int frontal=fine?64:16, rear=fine?32:12;
            int count=frontal+rear;
            int rows=fine?50:21;
            for(int j=0;j<rows;j++)
            {
                // Extra resolution between the chin and eyebrows.
                float y=!fine?cranium[j].x:j<5?1515+j*5:j<=41?
                    1540+(j-5)*3:cranium[12+j-41].x;
                var r=Section(y);
                int start=vertices.Count;
                for(int i=0;i<count;i++)
                {
                    float theta=i<frontal?Lerp(-1.035f,1.035f,i/(float)frontal):
                        Lerp(1.035f,2*PI-1.035f,(i-frontal)/(float)rear);
                    float c=Cos(theta),z=Sin(theta)*r.z,front=Ramp(0,.47f,c);
                    float x=Lerp(r.w,r.y,.5f+.5f*c);
                    if(front>0)x+=Relief(y,z)*front;
                    int tone=Complexion(y,z,c,out float shade,out float beard);
                    float thickness=beard*(style==0?3:1.9f);
                    Point(new(x+thickness*c,y-thickness*Ramp(1548,1515,y),z+thickness*Sin(theta)),tone,shade,beard>.47f?Whisker:Skin);
                    restUV[restUV.Count-1]=new Vector2(Acos(Sin(theta+.37f))*.083f,.001f*y);
                }
                Stitch(start,count,j==0,j==rows-1);
            }
        }

        // Narrow patches laid along the surface. Normals face outward on
        // both halves. The eye rig scales the visible opening while blinking.
        void JoinPatch(int start,int n,bool reverse=false,int stride=0)
        {
            if(stride==0)stride=n;
            for(int k=0;k<n-1;k++)
            {
                int i=start+k;
                int a=i-stride;
                if(reverse){Tri(a,i,a+1);Tri(a+1,i,i+1);}
                else {Tri(a,a+1,i);Tri(a+1,i+1,i);}
            }
        }

        void Eyelids(int s)
        {
            float centre=EyeOffset;
            float width=style>=6?16.1f:slim?14:14.8f;
            int steps=fine?24:9;
            int brow=Mix(hair,0x4f3327,style==1||style==4?.5f:.1f);
            for(int i=0;i<=steps;i++)
            {
                float u=i/(float)steps,t=2*u-1;
                float z=s*(centre+t*width);
                float y=1626+t*(slim?1.45f:.64f);
                float peak=Pow(Max(.0001f,Sin(PI*u)),.82f);
                float high=y+peak*(style>=6?6.35f:slim?5.25f:4.81f)*(1-.19f*t);
                float low=y-peak*4.3f*(1+.15f*t);
                float x=FaceDepth(1626,z);
                int start=vertices.Count;
                joint=Joint.Eyes;
                int n=fine?8:4;
                for(int j=0;j<n;j++)
                {
                    float v=j/(n-1f),h=Lerp(low,high,v);
                    float d=Lerp(x,FaceDepth(h,z),.66f)+1.6f+peak*(2.3f+.92f*Sin(v*PI));
                    Point(new(d,h,z),style switch {1=>0x55666a,4=>0x61706a,0=>0x6a482b,3=>0x71624f,_=>0x4f3427},1,Cornea);
                    restUV[restUV.Count-1]=new Vector2((Abs(z)-centre)/5.35f,(h-1626)/5.35f);
                }
                // Adjacent columns interleave eight eye vertices with the two lid strips.
                if(i>0)JoinPatch(start,n,s<0,fine?n+6:n);
                if(!fine)continue;
                start=vertices.Count;
                float band=peak*(slim?1.15f:.87f);
                float lip=FaceDepth(high,z)+1.68f+peak*2.18f;
                Point(new(lip+.55f,high-.1f,z),brow,1,0);
                Point(new(lip+.6f,high+band,z),brow,1,0);
                Point(new(lip+.1f,high+band+.42f,z),skin,.86f,Skin);
                if(i>0)JoinPatch(start,3,s<0,n+6);
                joint=Joint.Head;
                start=vertices.Count;
                float h0=high+1, h1=high+peak*3.2f+1;
                Point(new(FaceDepth(h0,z)+2,h0,z),skin,.84f,Skin);
                Point(new(FaceDepth(h1,z)+.75f,h1,z),skin,.81f,Skin);
                Point(new(FaceDepth(h1+.65f,z)+.35f,h1+.65f,z),skin,.98f,Skin);
                if(i>0)JoinPatch(start,3,s<0,n+6);
            }
            joint=Joint.Head;
            int segments=fine?21:7;
            for(int i=0;i<=segments;i++)
            {
                float t=i/(float)segments,z=s*Lerp(13,53,t);
                float y=1642+Sin(3.54f*t)*(slim?5.2f:3.15f)-2.9f*t;
                float breadth=(style>=6?3.9f:slim?4.2f:6.2f)*(.56f+.44f*Sin(t*PI))*Ramp(1,.58f,t);
                int start=vertices.Count;
                for(int k=0;k<4;k++)
                {
                    float h=y+breadth*(k/3f-.48f);
                    float shade=Sin(k*PI/3)*Ramp(0,.14f,t)*Ramp(1,.72f,t);
                    Point(new(FaceDepth(h,z)+1.15f,h,z),Mix(skin,brow,.29f+shade*.71f),.92f,HairFibre);
                }
                if(i>0)JoinPatch(start,4,s<0);
            }
        }

        void Lips()
        {
            int n=fine?28:10;
            int upper=Mix(skin,slim?0xa83d49:0x813e34,style>=6?.36f:slim?.64f:.46f);
            int lower=Mix(upper,0xef9c93,.3f);
            for(int i=0;i<=n;i++)
            {
                float t=i*2f/n-1,a=Abs(t),z=t*(style==2?25.5f:slim?23.6f:24.8f);
                float h=Pow(1-a*a,.73f),y=1566.8f+(.68f+.3f*style)*a*a-.46f*Bell(a,.32f,.24f);
                int start=vertices.Count;
                float x=FaceDepth(y,z);
                joint=Joint.Mouth;
                Point(new(x+.85f+h*1.9f,y-1.35f*h,z),0x512b28,.84f,Skin);
                Point(new(x+1+h*2,y+.49f*h,z),0x512b28,.86f,Skin);
                if(i>0)JoinPatch(start,2);
            }
            for(int upperLip=0;upperLip<2;upperLip++)
            for(int i=0;i<=n;i++)
            {
                float t=i*2f/n-1,a=Abs(t),z=t*(style==2?25.5f:slim?23.6f:24.8f);
                float h=Pow(1-a*a,.73f),y=1566.8f+(.68f+.3f*style)*a*a-.46f*Bell(a,.32f,.24f);
                float top=y+(3.9f+Bell(a,.27f,.26f)*1.75f)*h;
                float bottom=y-(slim?6:5.1f)*h;
                int start=vertices.Count;
                int rgb=upperLip==1?upper:lower;
                for(int k=0;k<5;k++)
                {
                    float s=k*.25f;
                    float v=upperLip==1?Lerp(y+.26f,top,s):Lerp(y-1,bottom,s);
                    float d=FaceDepth(v,z)+.84f+h*(2.35f*(1-s)+2.64f*Sin(PI*s));
                    joint=k==0?Joint.Mouth:Joint.Head;
                    Point(new(d,v,z),Mix(rgb,skin,Max(s*s*.39f,1-h)),k==0?.76f:1,Skin);
                }
                if(i>0)JoinPatch(start,5,upperLip==0);
            }
            joint=Joint.Head;
        }

        void Details(int s)
        {
            // Ear shell, tragus, outer helix and lobe.
            Oval(skin,9,1605,s*75,14,28,9,.92f,14);
            if(fine)
            {
                int shadow=Mix(skin,0x73332e,.53f);
                Oval(shadow,10,1607,s*83,7,15,2,.95f);
                Cord(skin,2.24f,new(18,1612,s*81),new(19,1623,s*81),new(11,1630,s*83),
                    new(3,1628,s*83),new(-3,1619,s*84),new(0,1600,s*84),new(9,1588,s*83));
                Cord(skin,2.4f,new(7,1618,s*85),new(5,1608,s*85),new(11,1599,s*85));
                Oval(skin,20,1605,s*82,3,6,3);
                if(slim && style<6)Oval(0xe6c88f,16,1586,s*83,3,4,3);
                // The lower edge of each nostril follows the nose surface.
                for(int i=0;i<=10;i++)
                {
                    float t=i/10f,z=s*Lerp(4.6f,13.6f,t)*(slim?.9f:1);
                    float y=1589.3f+1.2f*Sin(t*2.9f);
                    int start=vertices.Count;
                    for(int a=-1;a<=1;a++)
                    {
                        float yy=y+a*1.45f*Sin(t*PI);
                        Point(new(FaceDepth(yy,z)+1.05f,yy,z),shadow,a==0?.42f:.68f,Skin);
                    }
                    if(i>0)JoinPatch(start,3,s<0);
                }
            }
            Eyelids(s);
        }

        void Glasses(int sideSign)
        {
            if(style!=3 && style!=4)return;
            bool shades=style==3 && !alternate;
            int frame=shades?0x342925:0x685347;
            int n=fine?36:14;
            var rim=new Vector3[n+1];
            for(int i=0;i<=n;i++)
            {
                float t=2*PI*(i%n)/n,a=Cos(t),b=Sin(t);
                float z=35+24.1f*Sign(a)*Pow(Abs(a),shades?.86f:.72f);
                float y=1625+(shades?18.5f:15.4f)*Sign(b)*Pow(Abs(b),shades?.91f:.73f)+.6f*a;
                float x=137-(z-11)*.26f;
                rim[i]=new(x,y,z*sideSign);
            }
            Cord(frame,shades?2.45f:1.72f,rim);
            if(shades)
            {
                int first=vertices.Count;
                Point(new(135,1625,35*sideSign),0x302c31,1,Lens);
                for(int i=0;i<n;i++)Point(rim[i],0x24252a,1,Lens);
                for(int i=0;i<n;i++)Tri(first,first+i+1,first+(i+1)%n+1);
            }
            Cord(frame,1.78f,new(136,1630,12*sideSign),new(138,1634,7*sideSign),new(138,1635,0));
            Cord(frame,1.82f,new(125,1632,57*sideSign),new(119,1632,65*sideSign),
                new(99,1631,69*sideSign),new(25,1625,79*sideSign),new(2,1614,78*sideSign));
        }

        Vector3 Tuft(float a,float t)
        {
            float c=Cos(a),s=Sin(a);
            float fringe=style switch{1=>.34f,4=>.61f,5=>.47f,2=>.49f,_=>.44f};
            float side=slim?-.57f:-.13f,back=slim?-1.09f:-.76f;
            float edge=Lerp(back,side,Ramp(-.94f,-.15f,c));
            edge=Lerp(edge,fringe,Ramp(.07f,.82f,c));
            edge+=.064f*Sin(a*3+style)+.018f*Sin(15*a+style)-.071f*Bell(a,PI*.36f,.14f);
            float latitude=Lerp(edge,1.558f,t);
            float fall=a+(.85f+style*.077f)*t;
            float part=Bell(c,.9f,.3f)*Bell(s,style==0?.37f:-.34f,.095f);
            float wave=(.49f*Sin(fall*13)+.26f*Sin(fall*27+style)+.21f*Sin(fall*37+1.7f));
            float k=Cos(latitude)*(1+.025f*wave-.023f*part);
            float bulk=style==6?.978f:slim?1.015f:style==4?1.01f:1.026f;
            return new(18+(116+3*s)*k*c*bulk,1626+(135+3*s)*Sin(latitude)+3*wave*k,
                (slim?94:89)*k*s*bulk+4*t);
        }

        void Hair()
        {
            int n=fine?82:28,m=fine?12:6;
            for(int j=0;j<=m;j++)
            {
                float t=j/(float)m;
                int start=vertices.Count;
                for(int i=0;i<n;i++)
                {
                    float a=2*PI*i/n;
                    var p=Tuft(a,t);
                    float tone=.83f+.22f*t+.092f*Sin(a*13+t*11)+.064f*Sin(a*28+t*19+style);
                    Point(p,hair,tone,HairFibre);
                    restUV[restUV.Count-1]=new Vector2((a+t*(.85f+style*.077f))*.093f,t*.177f);
                }
                if(j==0)
                {
                    // One inward turn outlines the hairline without covering
                    // the brow or joining opposite sides across the skull.
                    for(int i=0;i<n;i++)
                    {
                        var q=vertices[start+i]*1000;
                        Point(q,hair,.89f,HairFibre);
                        // Copy the already proportioned outer ring. The
                        // pupil adjustment in Point must only happen once.
                        if(style>=6)vertices[vertices.Count-1]=q*.001f;
                        restUV[restUV.Count-1]=restUV[start+i];
                        vertices[start+i]=.001f*Vector3.Lerp(q,new Vector3(19,1626,0),.32f);
                    }
                    Stitch(start+n,n,false,false);
                }
                else Stitch(start,n,false,j==m);
            }
            if(fine)
            {
                // Short tapered wisps follow the swept parting and break the
                // outline of the ears. A muted underlayer shows through gaps.
                for(int i=0;i<54;i++)
                {
                    float a=2*PI*i/54,phase=Sin(i*1.75f+style);
                    int tint=Mix(hair,0xdbc4b2,.04f+.035f*phase);
                    for(int j=0;j<=6;j++)
                    {
                        float f=j/6f,t=Lerp(-.038f-.019f*phase,.44f+.16f*phase,f);
                        float angle=a-t*(.77f+style*.077f)+.028f*Sin(f*PI*2+phase);
                        float width=.004f+.021f*Sin(f*PI);
                        int start=vertices.Count;
                        for(int q=-1;q<=1;q++)
                        {
                            float v=angle+width*q;
                            var pos=Tuft(v,t);
                            var dir=(pos-new Vector3(19,1626,0)).normalized;
                            float lift=Sin(PI*f)*(q==0?4:2)-1.3f;
                            Point(pos+dir*lift,tint,.78f+.23f*f+.075f*phase,HairFibre);
                            restUV[restUV.Count-1]=new Vector2(a*.09f+q*.0024f,t*.155f);
                        }
                        if(j>0)JoinPatch(start,3);
                    }
                }
            }
            if(style==2 && alternate)
            {
                Loft(0x3b424b,0,30,0,new(1652,12,125,97,.76f),new(1683,13,128,99),
                    new(1737,11,107,89),new(1774,9,69,62),new(1785,8,20,21));
                Loft(0x565965,0,30,0,new(1654,14,127,101),new(1678,13,131,104));
            }
            if(style==2 && !alternate)
            {
                Loft(Ink,0,28,0,new(1663,14,122,96),new(1685,13,123,97),new(1736,11,97,83),new(1770,10,56,54),new(1776,10,19,19));
                Oval(Ink,121,1664,0,91,9,94,1,22);
                Oval(cloth,128,1708,0,7,15,17);
                if(fine)Cord(cloth,1.8f,new(135,1681,0),new(134,1701,0),new(107,1736,0),new(68,1770,0),new(12,1777,0));
            }
            if(style==1||style==3)
            {
                Oval(hair,-73,1601,0,56,108,85,1,18);
                if(style==1 && !alternate)
                {
                    Oval(Leather,-120,1591,0,34,32,41);
                    Loft(hair,0,22,0,new(1393,-165,20,28,.81f),new(1423,-173,34,43),new(1509,-163,43,49),new(1590,-132,27,34));
                }
                else for(int s=-1;s<=1;s+=2)
                    Loft(hair,s*68,18,0,new(1516,-21,46,25,.86f),new(1552,-10,65,30),
                        new(1647,-8,79,25),new(1702,-9,63,16));
            }
            if(style==5 && !alternate)Oval(hair,-87,1693,0,62,59,61,1,20);
            if(style==5 && alternate)
            {
                Oval(hair,-76,1628,0,63,98,89,1,18);
                for(int s=-1;s<=1;s+=2)
                    Loft(hair,s*71,16,0,new(1542,-53,46,18),new(1572,-47,63,24),
                        new(1631,-23,73,28),new(1680,-7,57,20));
            }
        }

        void Portrait()
        {
            joint=Joint.Head;
            HeadSurface();
            Lips();
            for(int s=-1;s<=1;s+=2)
            {
                Details(s);
                Glasses(s);
            }
            Hair();
        }
    }
}
