using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Frunze
{
    [RequireComponent(typeof(CanvasRenderer))]
    public sealed class Compass : MaskableGraphic
    {
        public TextMeshProUGUI[] labels;
        public TextMeshProUGUI degrees;
        public float stride=2.05f;
        public Color marker;
        string[] names;
        public void SetDirections()
        {
            names=GameText.Text("N NE E SE S SW W NW").Split(' ');
            angle=-800;
        }
        float angle=-800;
        int heading=-100;
        public void Turn(float yaw)
        {
            if(names==null)SetDirections();
            if(Mathf.Abs(yaw-angle)<.045f)return;
            angle=yaw;
            int nearest=Mathf.RoundToInt(yaw/45);
            for(int i=0;i<labels.Length;i++)
            {
                int id=nearest+i-labels.Length/2;
                float x=(id*45f-yaw)*stride;
                labels[i].text=names[(id+16)%8];
                labels[i].rectTransform.anchoredPosition=new Vector2(x,9);
                var c=id%8==0?marker:color;
                c.a*=1-Mathf.SmoothStep(0,1,Mathf.InverseLerp(110,152,Mathf.Abs(x)));
                labels[i].color=c;
            }
            int next=Mathf.RoundToInt(yaw)%360;
            if(heading!=next)
            {
                heading=next;
                degrees.text=heading.ToString("000")+"°";
            }
            SetVerticesDirty();
        }
        protected override void OnPopulateMesh(VertexHelper v)
        {
            v.Clear();
            int center=Mathf.RoundToInt(angle/5);
            for(int j=center-15;j<=center+15;j++)
            {
                float x=(j*5f-angle)*stride;
                if(Mathf.Abs(x)>151)continue;
                float length=j%9==0?8:j%3==0?6:3;
                float alpha=(j%9==0?1:.65f)*(1-Mathf.SmoothStep(0,1,Mathf.InverseLerp(108,151,Mathf.Abs(x))));
                var c=color;c.a*=alpha;
                int k=v.currentVertCount;
                v.AddVert(new Vector2(x-.75f,-12),c,Vector2.zero);
                v.AddVert(new Vector2(x-.75f,-12+length),c,Vector2.zero);
                v.AddVert(new Vector2(x+.75f,-12+length),c,Vector2.zero);
                v.AddVert(new Vector2(x+.75f,-12),c,Vector2.zero);
                v.AddTriangle(k,k+1,k+2);v.AddTriangle(k,k+2,k+3);
            }
        }
    }
}
