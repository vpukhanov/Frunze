using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Frunze
{
    /// <summary>Close-up instancing for both traffic and parked cars. Wheels
    /// articulate in the shader. Only the very nearest vehicles need a cabin.
    /// Everything here belongs to StreetLife and is released on survey reload.</summary>
    internal sealed class VehicleView : System.IDisposable
    {
        sealed class Model
        {
            public StreetBatch opaque,clear;
        }
        readonly Dictionary<string,Model> models=new();
        readonly Mesh shade,bus;
        readonly StreetBatch ground;
        readonly Material paint,glazing,shadeMaterial;
        BusBody coach;
        float near2;
        static readonly int Solar=Shader.PropertyToID("_Solar"),Warmth=Shader.PropertyToID("_Warmth"),
            Detail=Shader.PropertyToID("_Detail"),Haze=Shader.PropertyToID("_Haze");

        public VehicleView(District district)
        {
            var building=district.GetComponent<Architecture.BuildingLight>();
            var views=building && building.storefront?building.storefront.GetTexture("_Views"):null;
            var plates=Resources.Load<Texture2D>("Frunze/Plates");
            var horizon=district.surfaces.GetTexture("_Horizon");
            Material Create(string name)
            {
                var template=Resources.Load<Material>("Frunze/"+name+" template");
                if(!template || !template.enableInstancing)throw new System.InvalidOperationException("Missing instanced vehicle material "+name);
                var m=new Material(template){enableInstancing=true,hideFlags=HideFlags.DontSave};
                if(name!="Contact")
                {
                    m.SetTexture("_Horizon",horizon);
                    if(views)m.SetTexture("_Views",views);
                    m.SetTexture("_Plates",plates);
                }
                return m;
            }
            paint=Create("Bodywork");
            glazing=Create("Cabin");
            shadeMaterial=Create("Contact");
            shade=new Mesh{name="Tyre contact",hideFlags=HideFlags.DontSave};
            shade.vertices=new[]{new Vector3(-1.11f,.038f,-1.61f),new Vector3(-1.11f,.038f,1.61f),
                new Vector3(1.11f,.038f,1.61f),new Vector3(1.11f,.038f,-1.61f)};
            shade.triangles=new[]{0,1,2,0,2,3};
            ground=new StreetBatch(shade,false);
            bus=district.street.Get("Bus");
            foreach(var part in district.street.entries)
            {
                if(!part.key.StartsWith("Drive ",System.StringComparison.Ordinal))continue;
                string k=part.key.Substring(6);
                models.Add(k,new Model{
                    opaque=new StreetBatch(part.mesh,true,true,32),
                    clear=new StreetBatch(district.street.Get("Glass "+k),false,false,32)
                });
            }
        }

        public void Begin(float altitude,bool fine)
        {
            float reach=altitude>24?0:fine?22.5f:13.5f;
            near2=reach*reach;
            foreach(var model in models.Values)
            {
                model.opaque.Clear();
                model.clear.Clear();
            }
            ground.Clear();
            coach?.Clear();
        }

        public void Contact(VehicleSpec spec,in Matrix4x4 transform,float d)
        {
            if(d>98*98)return;
            // The axes retain the survey's local road grade and size variation.
            float x=spec.halfLength,z=spec.halfWidth;
            Matrix4x4 s=transform;
            s.SetColumn(0,s.GetColumn(0)*x);
            s.SetColumn(2,s.GetColumn(2)*z);
            ground.Add(s,new Vector4(x,z,spec.axle,z-.121f));
        }

        public bool Add(VehicleSpec spec,in Matrix4x4 transform,Vector4 tint,Vector4 motor,float d,bool driver=false,float opening=0)
        {
            Contact(spec,transform,d);
            if(spec.Bus)
            {
                if((d>105*105 && !driver) || !bus.isReadable)return false;
                coach??=new BusBody(bus);
                coach.Add(transform.GetColumn(3),transform.rotation,-motor.x*.493f,motor.w>.875f,opened:opening);
                return true;
            }
            if((!driver && d>=near2) || !models.TryGetValue(spec.key,out var model))return false;
            model.opaque.Add(transform,tint,motor);
            model.clear.Add(transform,tint);
            return true;
        }

        public void Submit(Material source)
        {
            void UpdateLighting(Material m)
            {
                m.SetVector(Solar,source.GetVector(Solar));
                m.SetFloat(Warmth,source.GetFloat(Warmth));
                m.SetFloat(Haze,source.GetFloat(Haze));
                m.SetFloat(Detail,source.GetFloat(Detail));
            }
            UpdateLighting(paint);
            UpdateLighting(glazing);
            ground.Submit(shadeMaterial);
            foreach(var model in models.Values)
            {
                model.opaque.Submit(paint);
                model.clear.Submit(glazing);
            }
            coach?.Submit(source);
        }

        public void Dispose()
        {
            coach?.Dispose();
            if(shade)Object.Destroy(shade);
            if(paint)Object.Destroy(paint);
            if(glazing)Object.Destroy(glazing);
            if(shadeMaterial)Object.Destroy(shadeMaterial);
        }
    }
}
