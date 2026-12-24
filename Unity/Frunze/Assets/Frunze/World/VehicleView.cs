using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Frunze
{
    /// <summary>Close-up instancing for both traffic and parked cars. Wheels
    /// articulate in the shader. Only the very nearest vehicles need a cabin.
    /// Everything here belongs to StreetLife and is released on survey reload.</summary>
    internal sealed partial class VehicleView : System.IDisposable
    {
        sealed class Model
        {
            public StreetBatch opaque,clear;
        }
        readonly Dictionary<string,Model> models=new();
        readonly Mesh shade;
        readonly StreetBatch ground;
        readonly Material paint,glazing,shadeMaterial;
        MotorLights headlights;
        public MotorLights Beams { get; private set; }
        public readonly BusBody Coach;
        public Material Signage=>paint;
        TransitStop driverStop;
        float near2;
        static readonly int Readings=Shader.PropertyToID("_Readings"),Solar=Shader.PropertyToID("_Solar"),Warmth=Shader.PropertyToID("_Warmth"),
            Detail=Shader.PropertyToID("_Detail"),Haze=Shader.PropertyToID("_Haze");

        public VehicleView(District district)
        {
            var views=Resources.Load<Texture2DArray>("Frunze/Lanes");
            if(!views || views.depth!=12)throw new System.InvalidOperationException("Missing district vehicle reflections");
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
                    m.SetTexture("_Views",views);
                    m.SetTexture("_Plates",plates);
                    if(m.HasProperty("_Signs"))m.SetTexture("_Signs",district.surfaces.GetTexture("_Signs"));
                }
                return m;
            }
            paint=Create("Bodywork");
            paint.SetTexture("_Dials",Resources.Load<Texture2D>("Frunze/Dials"));
            paint.SetTexture("_Chart",district.map);
            glazing=Create("Cabin");
            var signage=Resources.Load<Texture2D>("Frunze/Line49");
            if(!signage || signage.width!=1024 || signage.height!=512)
                throw new System.InvalidOperationException("Missing line 49 destination atlas");
            paint.SetTexture("_Service",signage);
            glazing.SetTexture("_Service",signage);
            shadeMaterial=Create("Contact");
            shade=new Mesh{name="Tyre contact",hideFlags=HideFlags.DontSave};
            shade.vertices=new[]{new Vector3(-1.11f,.038f,-1.61f),new Vector3(-1.11f,.038f,1.61f),
                new Vector3(1.11f,.038f,1.61f),new Vector3(1.11f,.038f,-1.61f)};
            shade.triangles=new[]{0,1,2,0,2,3};
            ground=new StreetBatch(shade,false);
            Coach=new BusBody(district.street);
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

        public void Begin(float altitude,bool fine,bool showPeople,Driving drive,Vector2 eye,bool illuminate)
        {
            Beams=illuminate ? (headlights??=new MotorLights()) : null;
            Beams?.Begin(eye);
            paint.SetVector(Readings,drive?.Instruments??default);
            Mirrors(drive,fine);
            occupied=showPeople;
            cabinHigh2=fine?14*14:8*8;
            foreach(var batch in seated)batch?.Clear();
            float reach=altitude>24?0:fine?22.5f:13.5f;
            near2=reach*reach;
            foreach(var model in models.Values)
            {
                model.opaque.Clear();
                model.clear.Clear();
            }
            ground.Clear();
            driverStop=drive?.ServiceStop;
            Coach.Clear();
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

        public bool Add(VehicleSpec spec,in Matrix4x4 transform,Vector4 tint,Vector4 motor,float d,bool driver=false,float opening=0,bool inside=false,float speed=0)
        {
            Contact(spec,transform,d);
            if(driver)Beams?.Add(spec,transform,motor.w>.875f,motor.w<-.7f,true);
            if(spec.Bus)
            {
                if(d>BusBody.DetailRange*BusBody.DetailRange && !driver)return false;
                Coach.Add(transform.GetColumn(3),transform.rotation,-motor.x*.493f,(int)tint.w,
                    driver?driverStop:null,motor.w>.875f,opened:opening,steering:motor.y,inside:inside,speed:speed);
                return true;
            }
            if((!driver && d>=near2) || !models.TryGetValue(spec.key,out var model))return false;
            // The integer is the registration index. The fraction is
            // the speedometer in thousands of kilometres per hour.
            tint.w+=Abs(speed)*.0036f+(inside?128:0);
            model.opaque.Add(transform,tint,motor);
            if(inside)tint.w=-1;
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
            Beams?.Submit();
            UpdateLighting(paint);
            UpdateLighting(glazing);
            ground.Submit(shadeMaterial);
            foreach(var model in models.Values)
            {
                model.opaque.Submit(paint);
                model.clear.Submit(glazing);
            }
            Coach.Submit(paint,glazing);
            foreach(var batch in seated)batch?.Submit(source);
        }

        public void Dispose()
        {
            ReleaseMirrors();
            static void Release(Object item)
            {
                if(!item)return;
                if(Application.isPlaying)Object.Destroy(item);
                else Object.DestroyImmediate(item);
            }
            foreach(var model in people)Release(model);
            headlights?.Dispose();
            Release(shade);
            Release(paint);
            Release(glazing);
            Release(shadeMaterial);
        }
    }
}
