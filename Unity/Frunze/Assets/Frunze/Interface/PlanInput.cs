using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace Frunze
{
    public sealed class PlanInput : MonoBehaviour,IPointerClickHandler
    {
        public FrunzeHud hud;
        public void OnPointerClick(PointerEventData evt)
        {
            var rect=(RectTransform)transform;
            if(!RectTransformUtility.ScreenPointToLocalPointInRectangle(rect,evt.position,evt.pressEventCamera,out var p))return;
            var norm=Rect.PointToNormalized(rect.rect,p);
            var id=GetComponent<RawImage>().uvRect;
            hud.ChoosePin((Rect.NormalizedToPoint(id,norm)-Vector2.one*.5f)*1280);
        }
    }
}
