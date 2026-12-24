using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;
using TMPro;

namespace Frunze
{
    public enum Command { Begin,Back,Menu,Welcome,Restart,Map,Compare,Controls,Settings,Jetpack,
        Clean,Audio,FullScreen,Place,SelectView,Travel,Route,Clear,Panorama,View,OpenCurrent,
        Previous,Next,CloseView,Light,Quality,Traffic,People,Motion,Touch,Mini,Quit,Nothing,FindCar,UseVehicle,Horn,Buildings,Transit,Language,Clock,Cycle,MapGroup }

    [RequireComponent(typeof(Button))]
    public sealed class HudButton : MonoBehaviour,IPointerEnterHandler,IPointerExitHandler,IPointerDownHandler,IPointerUpHandler
    {
        public Command command;
        public int value;
        public Image icon;
        public TextMeshProUGUI label;
        public Image plate;
        public bool changeStyle;
        public bool pressScale=true;
        FrunzeHud hud;
        Button button;
        float goal=1;
        bool inside;

        void Awake()
        {
            hud=GetComponentInParent<FrunzeHud>(true);
            button=GetComponent<Button>();
            button.onClick.AddListener(Invoke);
        }
        void OnDestroy()
        {
            if (button)button.onClick.RemoveListener(Invoke);
        }
        void Invoke(){hud.Dispatch(command,value);}
        public void OnPointerEnter(PointerEventData e){inside=true;goal=1.018f;}
        public void OnPointerExit(PointerEventData e){inside=false;goal=1;}
        public void OnPointerDown(PointerEventData e){goal=.965f;}
        public void OnPointerUp(PointerEventData e){goal=inside?1.018f:1;}
        void OnDisable()
        {
            goal=1;inside=false;
            if(pressScale)transform.localScale=Vector3.one;
        }
        void Update()
        {
            if(!pressScale || Mathf.Abs(transform.localScale.x-goal)<.0005f)return;
            transform.localScale=Vector3.one*Mathf.Lerp(transform.localScale.x,goal,1-Mathf.Exp(-Time.unscaledDeltaTime*25));
        }
        public void Selected(bool active)
        {
            if(!changeStyle)return;
            var fg=active?hud.ink:hud.white;
            plate.color=active?hud.gold:hud.inset;
            if(label)label.color=fg;
            if(icon)icon.color=fg;
        }
    }
}
