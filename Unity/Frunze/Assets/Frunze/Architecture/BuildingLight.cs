using UnityEngine;

namespace Frunze.Architecture
{
    /// <summary>Share the district's sunlight and detail controls without
    /// modifying its materials or writing to the project during a walk.</summary>
    [DisallowMultipleComponent, RequireComponent(typeof(District)), DefaultExecutionOrder(550)]
    public sealed class BuildingLight : MonoBehaviour
    {
        public Material envelope, storefront;
        // xy = survey position, z = fixture height above grade, w = spill.
        // Collected from the actual light and shop-sign mesh faces in Edit mode.
        [HideInInspector] public Vector4[] fittings;
        District district;
        Material session, panes;
        static readonly int Solar=Shader.PropertyToID("_Solar");
        static readonly int Haze=Shader.PropertyToID("_Haze");
        static readonly int Warmth=Shader.PropertyToID("_Warmth");
        static readonly int Detail=Shader.PropertyToID("_Detail");
        Vector4 previous;
        float previousDetail;

        void Awake()
        {
            district=GetComponent<District>();
            session=Instantiate(envelope);
            if (storefront) panes=Instantiate(storefront);
            foreach (var renderer in GetComponentsInChildren<MeshRenderer>(true)){
                if (renderer.sharedMaterial==envelope) renderer.sharedMaterial=session;
                else if (storefront && renderer.sharedMaterial==storefront) renderer.sharedMaterial=panes;
            }
            LateUpdate();
        }

        void LateUpdate()
        {
            var source=district.surfaces;
            var sun=source.GetVector(Solar);
            float detail=source.GetFloat(Detail);
            if (previous==sun && previousDetail==detail) return;
            previous=sun;
            previousDetail=detail;
            Sync(session,source,sun,detail);
            if (panes) Sync(panes,source,sun,detail);
        }

        static void Sync(Material material,Material source,Vector4 sun,float detail)
        {
            material.SetVector(Solar,sun);
            material.SetFloat(Warmth,source.GetFloat(Warmth));
            material.SetFloat(Haze,source.GetFloat(Haze));
            material.SetFloat(Detail,detail);
        }

        void OnDestroy()
        {
            if (session) Destroy(session);
            if (panes) Destroy(panes);
        }
    }
}
