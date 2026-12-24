using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Frunze
{
    public sealed class PocketMap : MonoBehaviour
    {
        public Journey journey;
        public RectTransform circle, dial, north, destination, busStop;
        public RawImage paper;
        public PathInk route;
        public TMP_Text scale;
        public Image nav;
        public float footRadius=96;
        float zoom;
        void LateUpdate()
        {
            if(!journey.Exploring)return;
            var actor=journey.Player;
            var p=actor.Point;
            var guide=journey.Guide;
            float a=actor.Yaw;
            float r=footRadius+Mathf.Min(180,actor.Altitude*1.5f);
            var departure=journey.Drive.Departure;
            if(departure.Active)r=48+Mathf.Min(45,Mathf.Abs(journey.Drive.Speed)*3.5f);
            if(zoom<1)zoom=r;
            zoom=Mathf.Lerp(zoom,r,1-Mathf.Exp(-Time.unscaledDeltaTime*4));
            float radius=circle.rect.width*.5f;
            float units=radius/zoom;
            float span=paper.rectTransform.rect.width/(1280*units);
            Vector2 uv=new Vector2(.5f,.5f)+p/1280;
            paper.uvRect=new Rect(uv.x-span*.5f,uv.y-span*.5f,span,span);
            dial.localRotation=Quaternion.Euler(0,0,a);
            north.localRotation=Quaternion.Euler(0,0,-a);
            route.rectTransform.anchoredPosition=-p*units;
            if(departure.Active)route.Set(departure.Points,units,departure);
            else route.Set(guide.Active?guide.Points:null,units);
            destination.gameObject.SetActive(guide.Active);
            if(guide.Active)
            {
                destination.anchoredPosition=(guide.Rim(zoom*.87f)-p)*units;
                destination.localRotation=Quaternion.Euler(0,0,-a);
            }
            if(busStop)
            {
                bool show=journey.Riding || journey.Drive!=null && journey.Drive.HasStop && !journey.Drive.Serving;
                if(busStop.gameObject.activeSelf!=show)busStop.gameObject.SetActive(show);
                if(show)
                {
                    var to=(journey.Riding?journey.Trip.NextStop:journey.Drive.NextStop)-p;
                    busStop.anchoredPosition=Vector2.ClampMagnitude(to*units,radius*.806f);
                    busStop.localRotation=Quaternion.Euler(0,0,-a);
                }
            }
            if(scale)scale.SetText(GameText.Text("{0:0} m"),Mathf.Round(zoom));
        }
    }
}
