using System;
using System.Collections.Generic;
using UnityEngine;

namespace Frunze
{
    /// <summary>Rearrange the existing controls in a narrow desktop pane.
    /// The same controls keep their focus, map route and slider values across resizes.</summary>
    [Serializable]
    public sealed class PortraitLayout
    {
        [Serializable] public sealed class Item
        {
            public RectTransform target;
            public Vector2 size, position;
            public float scale=1;
            [NonSerialized] Vector2 normalSize,normalPos;
            [NonSerialized] Vector3 normalScale;
            [NonSerialized] bool measured;

            public void Place(bool tall)
            {
                if(!target)return;
                if(!measured)
                {
                    normalSize=target.sizeDelta;
                    normalPos=target.anchoredPosition;
                    normalScale=target.localScale;
                    measured=true;
                }
                target.sizeDelta=tall?size:normalSize;
                target.anchoredPosition=tall?position:normalPos;
                target.localScale=tall?new Vector3(scale,scale,1):normalScale;
            }
        }
        public List<Item> items=new List<Item>();
        public RectTransform pause,atlas,photos,settings,controls;
        [NonSerialized] public bool tall;
        [NonSerialized] bool applied;
        [NonSerialized] Vector2 last;

        public bool Fit(Vector2 size, bool hasExit)
        {
            if(size.x<10 || size.y<10 || applied && last==size)return false;
            last=size;
            applied=true;
            tall=size.x<size.y*.94f;
            foreach(var item in items)item.Place(tall);
            if(pause)pause.sizeDelta=new Vector2(492,hasExit?728:656);
            // Intermediate tablet proportions still have room for two columns.
            // Tall panes get one column and extra space for reading.
            void FitSheet(RectTransform rect, float limit)
            {
                if(!rect)return;
                float k=Mathf.Min(limit,Mathf.Min((size.x-76)/rect.sizeDelta.x,(size.y-62)/rect.sizeDelta.y));
                if(size.x/size.y>=1.43f)k=Mathf.Min(1,k);
                rect.localScale=new Vector3(k,k,1);
            }
            FitSheet(pause,2.04f);
            FitSheet(atlas,2.05f);
            FitSheet(photos,2.05f);
            FitSheet(settings,2.3f);
            FitSheet(controls,1.24f);
            return true;
        }
    }
}
