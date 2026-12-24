using UnityEngine;

namespace Frunze
{
    [DefaultExecutionOrder(-500)]
    public sealed class District : MonoBehaviour
    {
        [Header("Survey files")]
        public TextAsset district;
        public TextAsset footpaths;
        public Texture2D field;
        public Texture2D map;
        public MeshCatalog architecture;
        public MeshCatalog ground;
        public MeshCatalog street;
        [Header("Rendering")]
        public Light sunlight;
        public Material surfaces;
        public Material markings;
        public Material sky;
        [Range(0,3)] public int afternoon = 1;
        public float LocalHour { get; private set; } = 14f;
        public int LocalMinutes => (int)(LocalHour*60.0f+.001f)%1440;
        public float Night { get; private set; }
        public bool Cycle { get; set; }
        public bool LampsOn { get; private set; }
        public const float RealSecondsPerDay=24*60;
        double minutes;
        int lastLightingStep=-1;
        StreetLights lighting;
        public int LampCount=>lighting?.LampCount??0;
        [field:System.NonSerialized] public Survey Data { get; private set; }
        [field:System.NonSerialized] public Pavement Terrain { get; private set; }

        public void ReadSurvey()
        {
            if (Data != null && Terrain != null) return;
            Data = Survey.Read(district);
            Terrain = new Pavement(Data.relief, field);
        }

        #if UNITY_EDITOR
        // Drop the cached district after the Editor replaces any survey inputs.
        public void InvalidatePreview()
        {
            if(Application.IsPlaying(gameObject))return;
            Data=null;
            Terrain=null;
        }
        #endif

        void Awake()
        {
            ReadSurvey();
            // Use session materials so adjusting the light in Play mode leaves
            // the user's saved materials and the edit-time scene unchanged.
            var baseLayer=surfaces;
            var paintLayer=markings;
            originalSky = sky;
            sky = Instantiate(sky);
            surfaces = Instantiate(surfaces);
            markings = Instantiate(markings);
            foreach (var r in GetComponentsInChildren<MeshRenderer>(true))
                {
                if (r.sharedMaterial==baseLayer) r.sharedMaterial=surfaces;
                else if (r.sharedMaterial==paintLayer) r.sharedMaterial=markings;
            }
            RenderSettings.skybox=sky;
            SetSun(afternoon);
        }

        Material originalSky;
        void OnDestroy()
        {
            if (!originalSky) return;
            if (RenderSettings.skybox==sky) RenderSettings.skybox=originalSky;
            lighting?.Dispose();
            SkyState.Reset();
            Destroy(surfaces);
            Destroy(markings);
            Destroy(sky);
        }

        // Manual presets, the time slider and the optional clock all go
        // through one path. Transport keeps its own real-time simulation.
        public void SetSun(int index)=>SetTime(index switch{0=>8f,1=>14f,2=>19f,_=>23f});

        public void SetTime(float hour)
        {
            if(!float.IsFinite(hour))return;
            minutes=(Mathf.Repeat(hour,24f)*60.0)%1440.0;
            ApplyTime();
        }

        public void AdvanceClock(float dt)
        {
            if(!Cycle || dt<=0 || !float.IsFinite(dt))return;
            minutes=(minutes+dt*(1440.0/RealSecondsPerDay))%1440.0;
            // Throttle updates to the light matrices and shadow setup. At
            // normal speed each step is under a hundredth of a degree.
            if((int)(minutes*20)!=lastLightingStep)ApplyTime();
        }

        void ApplyTime()
        {
            lastLightingStep=(int)(minutes*20);
            LocalHour=Mathf.Min((float)(minutes/60.0),23.99998f);
            var state=new SkyState(LocalHour);
            Night=state.night;
            LampsOn=state.lights>0;
            afternoon=state.preset;
            state.Apply(sunlight,sky,surfaces,markings);
            if(!Application.IsPlaying(gameObject))return;
            if(state.lights>0 && lighting==null)lighting=new StreetLights(this);
            lighting?.Switch(state.lights>0);
        }

        public void Detail(bool fine)
        {
            surfaces.SetFloat("_Detail",fine ? 2 : 1);
            markings.SetFloat("_Detail",fine ? 2 : 1);
        }
    }
}
