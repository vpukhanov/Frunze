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
        readonly List<bool> reverse=new List<bool>();
        public void Set(IReadOnlyList<Vector2> path,float scale,ExitGuide departure=null)
        {
            points.Clear();
            reverse.Clear();
            if(departure!=null)
                for(int j=1;j<path.Count;j++)reverse.Add(departure.Backing(j-1));
            if(path!=null)for(int j=0;j<path.Count;j++)points.Add(path[j]*scale);
            SetVerticesDirty();
        }
        protected override void OnPopulateMesh(VertexHelper v)
        {
            v.Clear();
            // Give the driving guide a dark edge on pale pavement. Cache
            // the gear here because UI geometry can rebuild after dismount.
            if(reverse.Count!=0)Paint(v,lineWidth+3,true);
            Paint(v,lineWidth,false);
        }
        void Paint(VertexHelper v,float width,bool border)
        {
            for(int k=1;k<points.Count;k++)
            {
                Color ink=border?new Color32(29,41,52,255):
                    reverse.Count!=0 && reverse[k-1]?new Color32(255,123,97,255):color;
                var a=points[k-1];var b=points[k];
                var d=(b-a).normalized;
                if(d.sqrMagnitude<.01f)continue;
                var s=new Vector2(-d.y,d.x)*width*.5f;
                a-=d*.6f;b+=d*.6f;
                int id=v.currentVertCount;
                v.AddVert(a+s,ink,Vector2.zero);
                v.AddVert(b+s,ink,Vector2.zero);
                v.AddVert(b-s,ink,Vector2.zero);
                v.AddVert(a-s,ink,Vector2.zero);
                v.AddTriangle(id,id+1,id+2);
                v.AddTriangle(id,id+2,id+3);
            }
        }
    }
}
