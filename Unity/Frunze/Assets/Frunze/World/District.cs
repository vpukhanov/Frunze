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
        [Range(0,2)] public int afternoon = 1;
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
            Destroy(surfaces);
            Destroy(markings);
            Destroy(sky);
        }

        public void SetSun(int index)
        {
            afternoon=Mathf.Clamp(index,0,2);
            var source = (afternoon==0 ? new Vector3(.74f,.68f,-.46f) :
                     afternoon==1 ? new Vector3(-.71f,.855f,-.49f) : new Vector3(-.83f,.47f,.16f)).normalized;
            float warmth = afternoon==0 ? .68f : afternoon==1 ? .84f : 1.34f;
            float haze = afternoon==0 ? .0032f : afternoon==1 ? .00256f : .00332f;
            sunlight.transform.rotation=Quaternion.LookRotation(-source);
            sunlight.color=Color.Lerp(new Color(1,.988f,.959f),new Color(1,.785f,.56f),afternoon*.38f);
            sunlight.intensity = afternoon==2 ? 1.08f : 1.22f;
            sky.SetVector("_Solar",source);
            sky.SetFloat("_Warmth",warmth);
            foreach (var material in new[]{surfaces,markings})
            {
                material.SetVector("_Solar",source);
                material.SetFloat("_Warmth",warmth);
                material.SetFloat("_Haze",haze);
            }
        }

        public void Detail(bool fine)
        {
            surfaces.SetFloat("_Detail",fine ? 2 : 1);
            markings.SetFloat("_Detail",fine ? 2 : 1);
        }
    }
}
