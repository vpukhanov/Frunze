using UnityEngine;
using UnityEngine.UI;
using System.Collections.Generic;

namespace Frunze
{
    /// <summary>Route geometry in the same map plane as the printed streets.</summary>
    [RequireComponent(typeof(CanvasRenderer))]
    public sealed class PathInk : MaskableGraphic
    {
        public float lineWidth=3;
        readonly List<Vector2> points=new List<Vector2>();
        public void Set(IReadOnlyList<Vector2> path,float scale)
        {
            points.Clear();
            if(path!=null)for(int j=0;j<path.Count;j++)points.Add(path[j]*scale);
            SetVerticesDirty();
        }
        protected override void OnPopulateMesh(VertexHelper v)
        {
            v.Clear();
            for(int k=1;k<points.Count;k++)
            {
                var a=points[k-1];var b=points[k];
                var d=(b-a).normalized;
                if(d.sqrMagnitude<.01f)continue;
                var s=new Vector2(-d.y,d.x)*lineWidth*.5f;
                a-=d*.6f;b+=d*.6f;
                int id=v.currentVertCount;
                v.AddVert(a+s,color,Vector2.zero);
                v.AddVert(b+s,color,Vector2.zero);
                v.AddVert(b-s,color,Vector2.zero);
                v.AddVert(a-s,color,Vector2.zero);
                v.AddTriangle(id,id+1,id+2);
                v.AddTriangle(id,id+2,id+3);
            }
        }
    }
}
