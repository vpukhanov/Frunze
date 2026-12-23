using UnityEngine;
using UnityEngine.EventSystems;

namespace Frunze
{
    /// <summary>A transparent background below the buttons. Pressing a HUD
    /// control cannot also lock the pointer or pan the view.</summary>
    public sealed class SurfaceInput : MonoBehaviour,IPointerClickHandler,IDragHandler,IBeginDragHandler
    {
        public Journey game;
        public void OnPointerClick(PointerEventData evt)
        {
            if(!game.touch && !evt.dragging && evt.button==PointerEventData.InputButton.Left)game.Capture();
        }
        public void OnBeginDrag(PointerEventData evt){evt.eligibleForClick=false;}
        public void OnDrag(PointerEventData evt){game.Drag(evt.delta);}
    }
}
