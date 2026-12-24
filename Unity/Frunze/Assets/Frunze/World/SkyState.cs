using UnityEngine;
using static UnityEngine.Mathf;

namespace Frunze
{
    // Art-directed summer light. Preserve the existing daylight keyframes.
    // A low west-northwest sun gives way to a high, cool directional light.
    // Intermediate values are also used in the window and lamp shaders.
    internal readonly struct SkyState
    {
        readonly struct Key
        {
            public readonly float hour,warmth,haze;
            public readonly Vector3 ray;
            public Key(float time,float east,float up,float north,float temperature,float fog)
            {
                hour=time;ray=new Vector3(east,up,north).normalized;
                warmth=temperature;haze=fog;
            }
        }
        static readonly Key[] keys={
            new(0, 0,.59f,-.808f,.64f,.00341f),
            new(3, -.66f,.41f,-.58f,.70f,.00376f),
            new(4.4f,.75f,.125f,.64f,1.39f,.00437f),
            new(6, .97f,.32f,.25f,1.06f,.00374f),
            new(8, .74f,.68f,-.46f,.68f,.0032f),
            new(11.5f, .035f,.93f,-.73f,.73f,.00263f),
            new(14, -.71f,.855f,-.49f,.84f,.00256f),
            new(19, -.83f,.47f,.16f,1.34f,.00332f),
            new(20.8f, -.79f,.126f,.59f,1.45f,.00383f),
            new(21.75f,-.54f,.127f,.89f,1.31f,.00377f),
            new(23,.23f,.55f,-.72f,.75f,.0034f),
            new(24,0,.59f,-.808f,.64f,.00341f)
        };

        static readonly int Solar=Shader.PropertyToID("_Solar"), Warmth=Shader.PropertyToID("_Warmth"),
            Haze=Shader.PropertyToID("_Haze"), Phase=Shader.PropertyToID("_FrunzeNight"),
            TimeOfDay=Shader.PropertyToID("_FrunzeClock"), Moon=Shader.PropertyToID("_FrunzeMoon");
        internal readonly int preset;
        internal readonly float night,lights;
        readonly float warmth,haze,dusk,occupancy,tint,power;
        readonly Vector3 sun,moon;

        static float Fade(float a,float b,float hour)=>SmoothStep(0,1,InverseLerp(a,b,hour));
        public SkyState(float hour)
        {
            preset=hour<5.5f||hour>=21.5f ? 3 : hour<11 ? 0 : hour<17 ? 1 : 2;
            int i=1;
            while(i<keys.Length-1 && hour>keys[i].hour)i++;
            Key a=keys[i-1],b=keys[i];
            float t=InverseLerp(a.hour,b.hour,hour);
            // Keep the moon on its own arc so it never appears inside the
            // setting sun. Blend the shadow direction during the blue hour.
            float arc=(hour>12?hour-24:hour)*.25f;
            moon=new Vector3(-Sin(arc),Cos(arc)*.59f,-Cos(arc)*.808f).normalized;
            float lunar=Max(Fade(21.4f,22.83f,hour),1-Fade(3.05f,4.52f,hour));
            sun=Vector3.Slerp(Vector3.Slerp(a.ray,b.ray,t),moon,lunar).normalized;
            // Buttons reflect four named periods. Illumination is continuous.
            float low=1-Fade(4.4f,8,hour)+Fade(14,19,hour);
            tint=.76f*(1-Fade(4.4f,8,hour))+.38f*(Fade(8,14,hour)+Fade(14,19,hour));
            power=1.22f-.14f*low;
            warmth=Lerp(a.warmth,b.warmth,t);haze=Lerp(a.haze,b.haze,t);
            night=Max(Fade(19,22.76f,hour),1-Fade(3.08f,6.35f,hour));
            dusk=Max(Fade(19,20.74f,hour)*(1-Fade(20.74f,21.93f,hour)),
                     Fade(3.82f,4.75f,hour)*(1-Fade(4.75f,6.53f,hour))*.76f);
            lights=Max(Fade(19.79f,21.16f,hour),1-Fade(4.06f,5.62f,hour));
            // Households settle down at different times. Match across midnight.
            occupancy=hour>12 ? Lerp(.52f,.19f,Fade(21.81f,24,hour)) :
                Lerp(.19f,.043f,Fade(0,2.1f,hour))+.16f*Fade(4.14f,6.31f,hour);
        }

        public void Apply(Light key,Material sky,Material surfaces,Material markings)
        {
            key.transform.rotation=Quaternion.LookRotation(-sun);
            Color daylight=Color.Lerp(new Color(1,.988f,.959f),new Color(1,.785f,.56f),tint);
            key.color=Color.Lerp(daylight,new Color(.57f,.703f,1f),night);
            key.intensity=Lerp(power,.28f,night);
            sky.SetVector(Solar,sun);
            sky.SetFloat(Warmth,warmth);
            Sync(surfaces);Sync(markings);
            Shader.SetGlobalFloat(Phase,night);
            Shader.SetGlobalVector(Moon,moon);
            Shader.SetGlobalVector(TimeOfDay,new Vector4(lights,dusk,occupancy,night*night));
        }

        void Sync(Material material)
        {
            material.SetVector(Solar,sun);
            material.SetFloat(Warmth,warmth);
            material.SetFloat(Haze,haze);
        }

        public static void Reset()
        {
            Shader.SetGlobalFloat(Phase,0);
            Shader.SetGlobalVector(Moon,Vector4.zero);
            Shader.SetGlobalVector(TimeOfDay,Vector4.zero);
        }
    }
}
