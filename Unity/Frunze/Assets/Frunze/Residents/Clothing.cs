using UnityEngine;
using static UnityEngine.Mathf;

namespace Frunze
{
    internal sealed partial class ResidentMesh
    {
        // Keep folds on the cloth. Avoid the zipper, pocket edges and sole.
        void Drape(ref Vector3 p,Ring row,float a,bool trousers,ref float shade)
        {
            float c=Cos(a),s=Sin(a),y=p.y*.001f;
            bool sleeve=joint==Joint.Arm;
            float zone=trousers?
                .35f+.65f*Bell(y,.5f,.097f)+.53f*Bell(y,.17f,.062f):
                sleeve?.41f+.59f*Bell(y,1.13f,.088f)+.37f*Bell(y,.93f,.074f):
                (.28f+.72f*Bell(y,1.055f,.11f)+.25f*Bell(y,1.36f,.070f))*(1-.93f*Clamp01((c-.61f)*3));
            float asym=style*2+Sign(p.z)*.56f;
            float ridge=Sin(a*6+y*10+asym)+.5f*Cos(a*4-y*8)+.43f*Sin(a*2+y*84+asym);
            float f=zone*ridge;
            float lift=trousers?2.55f:sleeve?2.46f:3.33f;
            p+=new Vector3(c*lift*f,1.55f*f,s*lift*f);
            shade*=Clamp(1+.045f*f,.82f,1.075f);
        }

        void Trunk()
        {
            joint=Joint.Hips;
            float waist=slim?137:style==4?174:160, hip=slim?184:177, depth=style==4?132:slim?100:119;
            float hem=style==1?956:style==4?888:927;
            // Continuous seat behind the two trouser legs.
            Loft(pants,0,20,.35f,new(830,-20,70,100,.8f),new(867,-12,101,162,.89f),
                new(915,-8,118,hip),new(1006,-9,102,waist));
            var shirt=new Ring[]{new(hem,-9,129,hip+9,.75f),new(hem+14,-9,131,hip+10,.89f),
                new(hem+25,-9,129,hip+7),new(1025,0,depth+7,waist+7,.9f),new(1050,-4,depth+10,waist+10),
                new(1080,2,depth,waist,.94f),new(1092,2,depth+1,waist+2),
                new(1132,0,depth,waist),new(1220,2,depth+4,waist+11),
                new(1308,slim?19:7,slim?128:136,shoulder-5),new(1370,4,124,shoulder+2),
                new(1417,-4,104,shoulder+9),new(1451,-3,83,shoulder-16),new(1485,2,65,80,.88f)};
            Shirt(shirt);
            joint=Joint.Chest;
            Loft(skin,0,16,0,new(1440,5,61,58,.68f),new(1518,12,53,50,.78f),new(1588,23,53,48,.89f));
            Loft(cloth,0,20,0,new(1466,0,86,97,.8f),new(1485,2,80,86,.87f),
                new(slim?1490:1514,7,71,72,.93f),new(slim?1491:1515,7,60,62,.64f));
            if(alternate && slim)
            {
                int lining=style==3?0x714539:style==5?0x4c3855:0x244239;
                Loft(lining,0,20,0,new(1439,-4,93,118,.67f),new(1472,0,98,123),
                    new(1486,-3,95,117,.91f),new(1506,1,76,96),new(1507,1,63,78,.74f));
                if(fine)Cord(0xcdac89,2.6f,new(86,1462,-55),new(102,1474,0),new(84,1487,50));
            }

            if(!slim || style>=6)
            {
                // Zip front, hood or storm collar, front yoke and a backpack.
                joint=Joint.Hips;
                Cord(Ink,5,new(122,hem+4,0),new(depth+10,1025,0),new(depth+9,1050,0),new(depth+4,1080,0),new(depth+2,1132,0),
                    new(depth+9,1220,0),new(145,1308,0),new(130,1370,0),new(102,1417,0),new(76,1490,0));
                joint=Joint.Chest;
                Oval(0xb9b7ac,126,1392,0,4,13,6);
                if(style==2)
                {
                    Oval(cloth,-85,1435,0,87,64,143,.91f);
                    for(int s=-1;s<=1;s+=2)
                        Cord(Cream,3,new(76,1488,s*40),new(113,1406,s*47),new(140,1320,s*49));
                }
                int bag=style==6?0x3b7191:style==7?0xc46251:alternate?0x583e36:style==4?0x544038:0x333d48;
                Loft(bag,0,16,1,new(1022,-165,48,113,.74f),new(1048,-174,75,130),
                    new(1130,-184,83,136),new(1330,-169,74,129),new(1396,-151,62,100),new(1410,-140,46,87,.83f));
                Loft(bag,0,12,1,new(1060,-249,26,95,.8f),new(1080,-252,36,109,1.15f),
                    new(1199,-245,33,105,1.17f),new(1211,-242,28,101,.76f));
                Oval(0xb28e62,-289,1136,0,3,16,24);
                for(int s=-1;s<=1;s+=2)
                {
                    Strap(shirt,bag,44,s*1.02f,s*.60f,s*.68f);
                    if(!fine)continue;
                    Cord(bag,6,new(-260,1101,s*104),new(-264,1266,s*101),new(-216,1372,s*80),new(-199,1391,0));
                }
            }
            else if(style!=3)
            {
                joint=Joint.Hips;
                Strap(shirt,Leather,25,1.15f,.07f,-.65f);
                Loft(Leather,180,14,1,new(855,-44,94,31,.74f),new(873,-45,116,44),
                    new(1017,-45,118,48),new(1045,-41,104,39,1.2f));
                Cord(0xcb9563,4,new(-151,965,207),new(-108,959,226),new(17,959,226),new(69,965,207));
                Oval(0xdcbc87,-35,969,229,13,11,3);
                if(fine && style==1)
                {
                    Oval(0xf4c389,148,1308,0,4,5,5);
                    Oval(0xf4c389,116,1237,0,4,5,5);
                    Oval(0xf4c389,105,1160,0,4,5,5);
                }
            }
        }

        // Interpolate the pattern itself so knit stripes share the surface
        // and normal of the blouse. No coplanar decals or extra materials.
        void Shirt(Ring[] rows)
        {
            if(style!=3 || alternate){ Loft(cloth,0,24,.38f,rows);return; }
            var cuts=new System.Collections.Generic.List<Ring>();
            var dye=new System.Collections.Generic.List<int>();
            int stripe=cloth;
            for(int i=0;i<rows.Length;i++)
            {
                Ring r=rows[i];
                if(i>0)for(int j=0;j<14;j++)
                {
                    float y=1120+j/2*39+(j%2)*13;
                    if(y<=rows[i-1].y || y>r.y)continue;
                    cuts.Add(At(rows,y-1));dye.Add(stripe);
                    stripe=stripe==cloth?0x395567:cloth;
                    cuts.Add(At(rows,y));dye.Add(stripe);
                }
                cuts.Add(r);dye.Add(stripe);
            }
            int count=fine?24:12;
            int start=colors.Count;
            Loft(cloth,0,24,.38f,cuts.ToArray());
            for(int i=0;i<cuts.Count;i++)if(dye[i]!=cloth)
                for(int j=0;j<count;j++)colors[start+i*count+j]=new Color32(57,85,103,Knit);
        }

        static Ring At(Ring[] rows,float y)
        {
            int i=1;
            while(i<rows.Length-1 && rows[i].y<y)i++;
            var a=rows[i-1];var b=rows[i];
            float t=Mathf.InverseLerp(a.y,b.y,y);
            return new Ring(y,Mathf.Lerp(a.x,b.x,t),Mathf.Lerp(a.depth,b.depth,t),Mathf.Lerp(a.width,b.width,t));
        }

        void Strap(Ring[] rows,int color,float width,float start,float middle,float end)
        {
            joint=Joint.Hips;
            // Parameterize around the same elliptical section as the shirt.
            // The front and back halves meet above the sloping shoulder.

            int count=fine?20:12;
            for(int i=0;i<=count*2;i++)
            {
                float t=1-Mathf.Abs(i-count)/(float)count;
                float y=Mathf.Lerp(slim?1027:1100,1465,t);
                var row=At(rows,y);
                float angle=t<.5f?Mathf.Lerp(start,middle,t*2):Mathf.Lerp(middle,end,2*t-1);
                for(int j=-1;j<=1;j++)
                {
                    float a=angle+j*width*.5f/row.width;
                    float u=Mathf.Cos(a),v=Mathf.Sin(a);
                    float k=1.055f+.38f*u*u*v*v;
                    float x=row.x+(i==count?0:(i<count?1:-1))*row.depth*k*u;
                    Point(new Vector3(x,i==count?1480:y,row.width*k*v),color,j==0?1.05f:.83f);
                    int n=vertices.Count-1;
                    if(i==0||j==-1)continue;
                    Tri(n-4,n-1,n-3);Tri(n-3,n-1,n);
                }
            }
            if(!slim || style>=6)
            {
                int s=start>0?1:-1;
                Cord(color,17,new(84,1100,s*157),new(0,1100,s*175),new(-172,1103,s*110));
            }
        }

        static readonly Ring tread=new(1,53,129,50,.63f);
        static readonly Ring welt=new(6,54,139,56,.9f);
        const float SoleShape=.85f;
        const int SoleCount=16;

        // The IK solver uses the very same perimeter as the outsole.
        public static Vector3[] Sole(float ankle)
        {
            var samples=new Vector3[SoleCount*2];
            for(int i=0;i<samples.Length;i++)
            {
                float angle=(i%SoleCount)*2*Mathf.PI/SoleCount;
                var ring=i<SoleCount?tread:welt;
                samples[i]=.001f*ring.At(angle,SoleShape)-Vector3.up*ankle;
            }
            return samples;
        }

        void Leg(int s)
        {
            joint=Joint.Thigh;
            float z=s*89,w=slim?51:62;
            Loft(pants,z,14,.3f,new(119,-4,w+9,w,.65f),new(134,-4,w+10,w+1,.92f),new(151,0,w+8,w),
                new(166,-6,w+12,w+1,.86f),new(199,0,w+3,w-2),new(229,-4,w+7,w+2,.97f),new(303,-10,w+11,w+3),
                new(380,-13,w+17,w+7),new(444,-3,68,63,.94f),new(466,1,70,65),
                new(473,-1,68,63,.93f),new(493,4,73,67),new(517,5,71,66,.95f),
                new(529,4,74,67),new(552,0,73,67,.97f),new(581,2,78,70),new(661,0,87,76),
                new(793,-6,102,89),new(873,-12,108,90,.95f),new(932,-14,96,78,.73f));
            if(fine)
            {
                Cord(pants,3,new(-13,132,z+s*w),new(-15,382,z+s*(w+8)),new(-4,520,z+s*67),
                    new(-17,670,z+s*77),new(-28,816,z+s*89));
                Cord(pants,4,new(62,482,z-24),new(74,498,z),new(65,506,z+31));
            }
            joint=Joint.Foot;
            // Recessed outsole, welt, toe box, instep, tongue and a contrasting heel tab.
            Loft(style==0||style==4?Ink:0xd4cfc2,z,SoleCount,SoleShape,tread,welt,
                new(24,54,141,57),new(29,54,139,56,.82f));
            Loft(shoe,z,16,.8f,new(26,54,138,55,.89f),new(48,53,138,55),new(67,44,127,54),
                new(81,19,100,53),new(116,-5,72,51),new(146,-14,57,48,.79f));
            if(!fine)return;
            for(int i=0;i<4;i++)
            {
                float x=120-i*14,y=83+i*10;
                Cord(style==0||style==4?Ink:Cream,2.7f,new(x-7,y-6,z-30),new(x+1,y,z),new(x-10,y-3,z+30));
            }
            Cord(cloth,7,new(-84,40,z),new(-81,87,z),new(-70,140,z));
            Cord(0xb7ad9c,3,new(-39,75,z+s*51),new(51,52,z+s*56),new(99,63,z+s*53));
        }

        void Arm(int s)
        {
            joint=Joint.Arm;
            float z=s*(shoulder+38);
            if(slim && !alternate)
            {
                Loft(cloth,z,16,0,new(1210,-5,52,49,.72f),new(1223,-5,55,52,.95f),new(1231,-5,54,51),
                    new(1276,-4,58,51,1,-6*s),new(1377,-4,64,56,1,-23*s),new(1422,-3,56,53,1,-36*s),
                    new(1452,-3,41,40,1,-48*s),new(1461,-6,18,12,1,-52*s));
                Loft(skin,z,12,0,new(853,0,29,23,.88f),new(908,0,31,26),new(1026,0,41,36),
                    new(1085,-2,43,38),new(1134,-5,41,37,.93f),new(1170,-3,45,40),new(1244,-2,46,43,.79f));
            }
            else
            {
                Loft(cloth,z,16,0,new(853,0,40,37,.66f),new(864,0,43,38,.84f),new(899,-2,43,40,.81f),
                    new(906,3,50,44),new(935,-1,51,42,.93f),new(949,-1,52,44),
                    new(979,-4,52,45,.96f),new(1026,-1,53,47),
                    new(1086,1,55,49),new(1102,-3,54,48,.88f),new(1118,-5,58,50),
                    new(1134,-7,55,49,.91f),new(1170,-3,60,52),new(1276,-4,67,56,1,-6*s),
                    new(1377,-4,70,64,1,-23*s),new(1422,-3,67,60,1,-36*s),new(1452,-3,42,41,1,-48*s),new(1461,-6,18,12,1,-52*s));
            }
            if(s==1 && style!=1 && style<6)
            {
                bool bare=slim && !alternate;
                Loft(Ink,z,12,0,new(857,0,bare?33:44,bare?28:41),new(878,0,bare?34:46,bare?29:42));
                Oval(0xcdc2ae,0,868,z+(bare?29:42),17,17,6);
                Oval(0x394958,0,868,z+(bare?32:45),14,14,5);
            }
            joint=Joint.Hand;
            Loft(skin,z,12,0,new(769,2,36,15,.84f),new(790,2,41,18),
                new(824,3,37,21),new(848,0,30,23),new(886,0,26,21,.9f));
            Cord(skin,12,new(26,826,z-9*s),new(45,791,z-19*s),new(44,763,z-26*s));
            if(fine)
            {
                for(int i=0;i<4;i++)
                {
                    float x=28-18*i, end=707+5*(i-1)*(i-1);
                    Cord(skin,9-i*.4f,new(x,784,z),new(x,748+i*2,z-5*s),new(x+2,end+14,z-17*s),new(x+3,end,z-32*s));
                    Oval(skin,x+3,end,z-32*s,8,8,8,.9f,6);
                }
            }
            else Oval(skin,0,744,z-10*s,35,43,17);
        }
    }
}
