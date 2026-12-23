using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Frunze
{
    /// <summary>Reusable instanced submissions, small enough for WebGL 2 UBOs.</summary>
    internal sealed class StreetBatch
    {
        const int Size = 120;
        static readonly int Paint=Shader.PropertyToID("_Paint");
        static readonly int Gait=Shader.PropertyToID("_Gait");

        sealed class Slice
        {
            public readonly Matrix4x4[] matrices;
            public readonly Vector4[] paint, gait;
            public readonly MaterialPropertyBlock block = new MaterialPropertyBlock();
            public int used;
            public bool dirty;

            public Slice(int count,bool animated)
            {
                matrices=new Matrix4x4[count];
                paint=new Vector4[count];
                if(animated) gait=new Vector4[count];
            }

            public void Upload()
            {
                block.SetVectorArray(Paint,paint);
                if(gait!=null) block.SetVectorArray(Gait,gait);
                dirty=false;
            }
        }

        readonly List<Slice> slices=new List<Slice>();
        readonly int capacity;
        readonly bool animated;
        readonly Mesh mesh;
        readonly bool shadows;
        int head;
        public int Count { get; private set; }

        public StreetBatch(Mesh mesh,bool shadows=true,bool animated=false,int capacity=Size)
        {
            this.mesh=mesh;
            this.shadows=shadows;
            this.animated=animated;
            this.capacity=Mathf.Clamp(capacity,1,Size);
        }

        public void Clear()
        {
            for(int i=0; i<slices.Count; i++) slices[i].used=0;
            head=0;
            Count=0;
        }

        public void Add(in Matrix4x4 matrix,Vector4 tint,Vector4 gait=default)
        {
            if(head==slices.Count) slices.Add(new Slice(capacity,animated));
            var s=slices[head];
            s.matrices[s.used]=matrix;
            s.paint[s.used]=tint;
            if (animated) s.gait[s.used]=gait;
            s.dirty=true;
            s.used++;
            Count++;
            if (s.used==capacity) head++;
        }

        public void Submit(Material material)
        {
            if (Count==0) return;
            var settings=new RenderParams(material)
            {
                shadowCastingMode=shadows ? ShadowCastingMode.On : ShadowCastingMode.Off,
                receiveShadows=true,
                lightProbeUsage=LightProbeUsage.Off,
                reflectionProbeUsage=ReflectionProbeUsage.Off,
                motionVectorMode=MotionVectorGenerationMode.ForceNoMotion,
                renderingLayerMask=1
            };
            foreach(var slice in slices)
            {
                if(slice.used==0) break;
                if(slice.dirty) slice.Upload();
                settings.matProps=slice.block;
                Graphics.RenderMeshInstanced(settings,mesh,0,slice.matrices,slice.used);
            }
        }
    }
}
