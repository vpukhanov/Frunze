using System;
using System.Collections.Generic;
using Unity.Localization;
using static Frunze.GameText;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace Frunze
{
    [DefaultExecutionOrder(90)]
    public sealed class FrunzeHud : MonoBehaviour
    {
        public Journey game;
        public List<GameText.Caption> captions=new();
        public Soundscape audioRig;
        public RectTransform safe;
        public PortraitLayout layout=new PortraitLayout();
        public EventSystem events;
        public GameObject[] pages;
        public Button[] focus;
        public CanvasGroup fade;
        public GameObject curtain, sight, hud, inputZone, touchPad, mouseGuide, quickKeys;
        public Image fadeImage;
        public Image[] speakers;
        public Sprite on,off,fly,land,stopLanding;
        public Color ink,gold,white,inset;

        [Header("Live navigation")]
        public PocketMap mini;
        public Compass compass;
        public TMP_Text place,coordinates,travelMode,routeName,range,velocity,altitude,flightState;
        public TMP_Text packLabel, packHint, pointerHint,notice,upHint;
        public Image jetSymbol,touchJet,touchJump;
        public Sprite jump,climb;
        public RectTransform altitudeBar;
        public GameObject flight,walkHints,airHints,routePanel,touchDown,referenceBar;
        public TMP_Text compareTitle,compareSource;
        public Image comparisonIcon;
        public Sprite openPhoto;
        public CanvasGroup toast;

        [Header("Vehicle controls")]
        public HudButton door,transit;
        public GameObject transitKey,touchMove,touchRun;
        bool offerTrip,queue,earlyExit,stopBlocked,showExit,following;
        public GameObject drivingHints,doorKey;
        public Image speedIcon,touchDescend;
        public Sprite car,bus,cameraIcon,brake,horn,downIcon;
        string lastVehicle;
        bool wasDriving;
        Color velocityInk;
        Pickup lastOffer;
        bool serving,waitingSeat;

        [Header("Destination selection")]
        public RawImage map,sourcePlan;
        public RectTransform playerArrow,selection,sourceArrow;
        public PathInk line;
        public TMP_Text destination,subline,routeLabel;
        public TMP_Text sourceTitle,sourceInfo,sourceCredit,sourceNumber;
        public HudButton[] stops,shots,pins,mapGroups;
        public HudButton routeAction,travelAction;
        public GameObject clearRoute;

        [Header("Settings")]
        public Slider worldGain,effectGain,angleGain,lookGain,timeSlider;
        public TMP_Text clock,localTime;
        int displayedMinute=-1;
        public TMP_Text worldValue,effectValue,angleValue,lookValue;
        public TMP_Text performance,skyName;
        public GameObject exitButton;
        HudButton[] buttons;
        Rect lastSafe;
        int lastWidth,lastHeight;
        float lastChange=-3,started=-1;
        float noticeStart=-10, lastPosition=-1;
        int chosen,source;
        Vector2 pin;
        bool wasCaptured;
        Survey Data=>game.district.Data;
        Explorer Actor=>game.Player;
        public int SelectedView=>source;
        public int SelectedStop=>chosen;
        public Vector2 PinPoint=>pin;

        void Awake()
        {
            velocityInk=velocity.color;
            buttons=GetComponentsInChildren<HudButton>(true);
            ApplyLanguage();
            LocalizationSettings.SelectedLocaleChanged+=LanguageChanged;
            game.Changed+=Present;
            game.Refresh+=Refresh;
            game.Message+=Notify;
            game.Pick+=Next;
            worldGain.onValueChanged.AddListener(v=>{audioRig.ambience=v;Gains();});
            effectGain.onValueChanged.AddListener(v=>{audioRig.effects=v;Gains();});
            angleGain.onValueChanged.AddListener(v=>{game.fieldOfView=v;Gains();});
            lookGain.onValueChanged.AddListener(v=>{game.sensitivity=v;Gains();});
            timeSlider.onValueChanged.AddListener(v=>{
                game.district.SetTime(v/12f);
                Refresh();
            });
            SafeArea();
        }

        void ReadClock()
        {
            int minutes=game.district.LocalMinutes;
            if(minutes==displayedMinute)return;
            displayedMinute=minutes;
            string value=(minutes/60).ToString("00")+":"+(minutes%60).ToString("00");
            clock.text=localTime.text=value;
        }

        void ApplyLanguage()
        {
            GameText.Load();
            foreach(var caption in captions)caption.Refresh();
            foreach(var b in buttons)
                if(b.command==Command.Quality && b.value==1 && b.label)b.label.text=Text(DesktopQuality.HighLabel);
            compass.SetDirections();
        }
        void LanguageChanged(Locale locale)
        {
            ApplyLanguage();
            noticeStart=-10;
            if(game.State==Page.Map)
            {
                if(chosen>=0)SelectStop(chosen);
                else ChoosePin(pin);
            }
            if(game.State==Page.Compare)SelectSource(source);
            Refresh();
        }
        void OnDestroy()
        {
            LocalizationSettings.SelectedLocaleChanged-=LanguageChanged;
            if(!game)return;
            game.Changed-=Present;
            game.Refresh-=Refresh;
            game.Message-=Notify;
            game.Pick-=Next;
        }
        void Start()
        {
            Present(game.State);
            fade.alpha=1;
            toast.alpha=0;
        }
        bool ExitVisible=>Application.platform!=RuntimePlatform.WebGLPlayer && !Application.isEditor;
        void PositionMini()
        {
            var rect=(RectTransform)mini.transform;
            rect.localScale=Vector3.one*(game.touch?.77f:layout.tall?1.48f:1);
            rect.anchorMin=rect.anchorMax=rect.pivot=new Vector2(0,game.touch?1:0);
            rect.anchoredPosition=game.touch?new Vector2(30,layout.tall?-297:-122):new Vector2(34,32);
        }
        void SafeArea()
        {
            Rect r=Screen.safeArea;
            int w=Screen.width,h=Screen.height;
            if(w<1 || h<1 || r.width<1 || r.height<1 || lastWidth==w && lastHeight==h && r==lastSafe)return;
            safe.anchorMin=new Vector2(r.xMin/w,r.yMin/h);
            safe.anchorMax=new Vector2(r.xMax/w,r.yMax/h);
            safe.offsetMin=safe.offsetMax=Vector2.zero;
            lastSafe=r;lastWidth=w;lastHeight=h;
        }
        public void Present(Page state)
        {
            lastChange=Time.unscaledTime;
            if(state==Page.Street)started=lastChange;
            noticeStart=-10;
            curtain.SetActive(state!=Page.Street && state!=Page.Welcome);
            for(int i=0;i<pages.Length;i++)pages[i].SetActive((int)state==i);
            events.sendNavigationEvents=state!=Page.Street;
            events.SetSelectedGameObject(null);
            if(state==Page.Map)
            {
                if(game.Guide.Active)
                {
                    int landmark=Array.FindIndex(Data.Destinations,l=>
                        l.name==game.Guide.Name && (l.Point-game.Guide.Goal).sqrMagnitude<2);
                    if(landmark>=0)SelectStop(landmark);else ChoosePin(game.Guide.Goal);
                }
                else SelectStop(chosen<0?0:chosen);
                playerArrow.anchoredPosition=MapPosition(map,Actor.Point);
                playerArrow.localRotation=Quaternion.Euler(0,0,-Actor.Yaw);
                // Keep the player's bearing visible even at a landmark.
                playerArrow.SetAsLastSibling();
                clearRoute.SetActive(game.Guide.Active);
            }
            if(state==Page.Compare)SelectSource(game.Comparison>=0?game.Comparison:source);
            if(state==Page.Settings)Gains();
            if(state==Page.Pause && exitButton)exitButton.SetActive(ExitVisible);
            Refresh();
            var button=focus[(int)state];
            if(button && button.isActiveAndEnabled)events.SetSelectedGameObject(button.gameObject);
        }

        void Active(HudButton b,bool value)
        {
            b.Selected(value);
        }

        public void Refresh()
        {
            foreach(var s in speakers)s.sprite=game.sound?on:off;
            var flightMode=Actor.Flight;
            bool aerial=flightMode!=Pack.Off;
            bool landingNow=flightMode==Pack.Landing;
            bool clean=game.Clean;
            hud.SetActive(!clean);
            bool driving=game.Driving,ride=game.Riding;
            sight.SetActive(!clean && !game.touch && !driving && !ride);
            touchMove.SetActive(!ride);
            touchRun.SetActive(!ride);
            touchJump.transform.parent.gameObject.SetActive(!ride);
            upHint.gameObject.SetActive(!ride);
            touchPad.SetActive(!clean && game.touch);
            inputZone.SetActive(true);
            quickKeys.SetActive(!game.touch);
            mini.gameObject.SetActive(game.minimap);
            PositionMini();
            flight.SetActive(aerial || driving || ride || game.Trip.Waiting);
            velocity.color=velocityInk;
            speedIcon.sprite=ride||game.Trip.Waiting?bus:driving?game.Drive.Bus?bus:car:fly;
            walkHints.SetActive(!aerial && !driving && !ride);
            drivingHints.SetActive(driving);
            DoorPrompt(true);
            airHints.SetActive(aerial);
            touchDown.SetActive(aerial || driving);
            touchDescend.sprite=driving?horn:downIcon;
            touchJump.sprite=driving?brake:aerial?climb:jump;
            upHint.text=Text(driving?"Brake":aerial?"Up":"Jump");
            jetSymbol.sprite=touchJet.sprite=driving||ride?cameraIcon:!aerial?fly:landingNow?stopLanding:land;
            packLabel.text=Text(ride?"Seat":driving?"View":!aerial?"Jetpack":landingNow?"Hover":"Land");
            packHint.text=ride||driving?"C":"J";
            routePanel.SetActive(game.Guide.Active || game.Drive.Departure.Active);
            referenceBar.SetActive(game.Comparison>=0 || game.Building>=0);
            comparisonIcon.sprite=game.Building>=0?cameraIcon:openPhoto;
            if(game.Building>=0)
            {
                var view=BuildingView.All[game.Building];
                compareTitle.text=Text(view.name);
                compareSource.text=(game.Building+1)+" / "+BuildingView.All.Length+"   "+Text(view.detail);
            }
            else if(game.Comparison>=0)
            {
                var shot=Data.views[game.Comparison];
                compareTitle.text=Text(shot.name);
                compareSource.text=Text(shot.provider)+"  ·  "+shot.year;
            }
            pointerHint.text=Text(game.MouseCaptured?"Tab   Release mouse":"Click street to look");
            if(game.State==Page.Settings)
            {
                foreach(var b in buttons)
                    switch(b.command)
                    {
                        case Command.Mini:Active(b,game.minimap);break;
                        case Command.Touch:Active(b,game.touch);break;
                        case Command.Traffic:Active(b,game.street.traffic);break;
                        case Command.People:Active(b,game.street.people);break;
                        case Command.Motion:Active(b,game.headMotion);break;
                        case Command.Language:Active(b,b.value==(GameText.Code=="ru"?0:1));break;
                        case Command.Cycle:Active(b,game.district.Cycle);break;
                        case Command.Light:Active(b,b.value==game.district.afternoon);break;
                        case Command.Quality:Active(b,b.value==(game.street.fine?1:0));break;
                    }
                if(performance)performance.text=Text(game.street.fine?DesktopQuality.HighLabel:"Balanced");
                ReadClock();
                timeSlider.SetValueWithoutNotify(Mathf.Min(287,game.district.LocalMinutes/5));
                if(skyName)skyName.text=Text(new[]{"Morning","Afternoon","Evening","Night"}[game.district.afternoon]);
            }
            lastPosition=-1;
        }
        public void Notify(string text)
        {
            notice.text=Text(text);
            noticeStart=Time.unscaledTime;
        }

        public void Dispatch(Command command,int index=0)
        {
            switch(command)
            {
                case Command.Begin: game.Begin();return;
                case Command.Menu:game.Show(Page.Pause);return;
                case Command.Welcome:game.Welcome();return;
                case Command.Back:game.Back();return;
                case Command.Restart:game.Restart();return;
                case Command.Map:game.Show(Page.Map);return;
                case Command.Compare:game.Show(Page.Compare);return;
                case Command.Controls:game.Show(Page.Controls);return;
                case Command.Settings:game.Show(Page.Settings);return;
                case Command.Clean:game.ToggleClean();return;
                case Command.Audio:game.ToggleSound();audioRig.SetGains();return;
                case Command.FullScreen:game.FullScreen();return;
                case Command.Jetpack:
                    if(game.Driving)game.Drive.ToggleCamera();else game.TogglePack();
                    return;
                case Command.UseVehicle:game.Interact();return;
                case Command.Transit:game.ContextAction();return;
                case Command.FindCar:game.Drive.FindCar();return;
                case Command.Horn:game.Drive.Horn();return;
                case Command.MapGroup:SelectStop(index==0?0:Data.landmarks.Length);break;
                case Command.Place:SelectStop(index);break;
                case Command.SelectView:SelectSource(index);break;
                case Command.Route:game.Pin(pin,chosen>=0?Data.Destinations[chosen].name:"Map pin");return;
                case Command.Travel:
                    if(chosen>=0)game.Travel(Data.Destinations[chosen]);
                    else game.Travel(new Survey.Stop{name=Places.At(Data,pin),x=pin.x,y=pin.y,heading=Actor.Yaw});
                    return;
                case Command.Clear:game.ClearPin();clearRoute.SetActive(false);line.Set(null,1);return;
                case Command.Panorama:game.Link(source);return;
                case Command.Buildings:game.BuildingTour();return;
                case Command.OpenCurrent:
                    if(game.Building>=0)game.GoToBuilding(game.Building);
                    else game.Link(game.Comparison);
                    return;
                case Command.View:game.Compare(source);return;
                case Command.Previous:game.Index(-1);return;
                case Command.Next:game.Index(1);return;
                case Command.CloseView:game.LeaveComparison();return;
                case Command.Language:GameText.Select(index==0?"ru":"en");break;
                case Command.Light:game.district.SetSun(index);break;
                case Command.Clock:game.district.SetSun((game.district.afternoon+1)%4);break;
                case Command.Cycle:game.district.Cycle=!game.district.Cycle;break;
                case Command.Quality:game.SetDetail(index==1);break;
                case Command.Traffic:
                    if(game.street.traffic && (game.Riding || game.Trip.Waiting))game.Trip.Return();
                    game.street.traffic=!game.street.traffic;
                    break;
                case Command.People:game.street.people=!game.street.people;break;
                case Command.Motion:game.headMotion=!game.headMotion;break;
                case Command.Touch:game.touch=!game.touch;break;
                case Command.Mini:game.minimap=!game.minimap;break;
                case Command.Quit:if(!Application.isEditor)Application.Quit();return;
                default:return;
            }
            game.Play();
            Refresh();
        }


        public static Vector2 MapPosition(RawImage image,Vector2 p)
        {
            var uv=new Vector2(.5f,.5f)+p/1280;
            var norm=Rect.PointToNormalized(image.uvRect,uv);
            return Vector2.Scale(image.rectTransform.rect.size,norm-new Vector2(.5f,.5f));
        }
        string Coordinate(Vector2 p)
        {
            return Format("{0:F5}° N   {1:F5}° E",Data.Latitude(p),Data.Longitude(p));
        }

        public void SelectStop(int index)
        {
            bool outing=index>=Data.landmarks.Length;
            bool moving=game.State==Page.Map && !stops[index].isActiveAndEnabled;
            chosen=index;
            var stop=Data.Destinations[index];
            for(int i=0;i<stops.Length;i++)
            {
                bool visible=(i>=Data.landmarks.Length)==outing;
                stops[i].gameObject.SetActive(visible);
                pins[i].gameObject.SetActive(visible);
            }
            mapGroups[0].Selected(!outing);
            mapGroups[1].Selected(outing);
            focus[(int)Page.Map]=stops[index].GetComponent<Button>();
            if(moving)events.SetSelectedGameObject(stops[index].gameObject);
            // Match Guide.Set on the 1 m footpath grid. Go here keeps the
            // original, more precise camera location from the survey.
            if(!game.Guide.TryPin(stop.Point,out pin))pin=stop.Point;
            destination.text=Text(stop.name);
            subline.text=Text(stop.label);
            SelectPoint();
        }
        public void ChoosePin(Vector2 p)
        {
            if(!Actor.Obstacles.Inside(p)){Notify("Choose a point inside the amber boundary");return;}
            if(!game.Guide.TryPin(p,out var snapped)){Notify("No footpath nearby");return;}
            pin=snapped;
            chosen=-1;
            destination.text=Text(Places.At(Data,pin));
            subline.text=Coordinate(pin);
            SelectPoint();
        }
        readonly System.Collections.Generic.List<Vector2> preview=new System.Collections.Generic.List<Vector2>();
        void SelectPoint()
        {
            for(int j=0;j<stops.Length;j++)
            {
                if(!stops[j].gameObject.activeSelf)continue;
                stops[j].Selected(j==chosen);
                pins[j].Selected(j==chosen);
                pins[j].transform.localScale=Vector3.one*(j==chosen?1.16f:1);
            }
            selection.anchoredPosition=MapPosition(map,pin);
            selection.gameObject.SetActive(chosen<0);
            preview.Clear();
            bool air=!game.Driving && (Actor.Flight!=Pack.Off || Actor.Altitude>2.5f || !game.Guide.Preview(Actor.Point,pin,preview));
            if(air)game.Guide.PreviewFlight(Actor.Point,pin,preview);
            if(game.Driving){preview.Add(Actor.Point);preview.Add(pin);}
            float length=0;
            for(int i=1;i<preview.Count;i++)length+=Vector2.Distance(preview[i-1],preview[i]);
            routeLabel.text=preview.Count==0?Text("No route"):Format("{0} m  ·  {1}",Mathf.RoundToInt(length),
                Text(game.Driving?"Bearing":air?"Fly":"On foot"));
            line.Set(preview,map.rectTransform.rect.width/(1280*map.uvRect.width));
        }

        public void SelectSource(int index)
        {
            source=index;
            var item=Data.views[source];
            sourceTitle.text=Text(item.name);
            sourceInfo.text=Text(item.detail);
            sourceCredit.text=Text(item.provider).ToUpperInvariant()+"   /   "+item.year;
            sourceNumber.text=(index+1).ToString("00")+"   /   "+shots.Length;
            for(int j=0;j<shots.Length;j++)shots[j].Selected(j==source);
            float span=.314f;
            Vector2 center=new Vector2(.5f,.5f)+item.Point/1280;
            sourcePlan.uvRect=new Rect(center.x-span*.5f,center.y-span*.346f,span,span*.692f);
            sourceArrow.localRotation=Quaternion.Euler(0,0,-item.heading);
        }
        void Next(int delta)
        {
            if(game.State==Page.Map)SelectStop((chosen+delta+stops.Length)%stops.Length);
            else if(game.State==Page.Compare)SelectSource((source+delta+shots.Length)%shots.Length);
        }

        void Gains()
        {
            audioRig.SetGains();
            worldGain.SetValueWithoutNotify(audioRig.ambience);
            effectGain.SetValueWithoutNotify(audioRig.effects);
            lookGain.SetValueWithoutNotify(game.sensitivity);
            angleGain.SetValueWithoutNotify(game.fieldOfView);
            worldValue.text=Mathf.RoundToInt(audioRig.ambience*100)+"%";
            effectValue.text=Mathf.RoundToInt(audioRig.effects*100)+"%";
            angleValue.text=Mathf.RoundToInt(game.fieldOfView)+"°";
            lookValue.text=Mathf.RoundToInt(game.sensitivity*100)+"%";
        }

        void DoorPrompt(bool force=false)
        {
            var drive=game.Drive;
            var trip=game.Trip;
            bool stepOut=trip.CanStepOut;
            string model=game.Riding?(stepOut?"Bus":null):drive.Model;
            bool driving=drive.Active;
            bool offer=trip.Available && game.Building<0 && game.Comparison<0 && !driving;
            bool exit=drive.CanGuide && !drive.Leaving && !drive.Departure.Active && Mathf.Abs(drive.Speed)<1.1f;
            if(force || showExit!=exit || following!=drive.Departure.Active || queue!=trip.Waiting || offerTrip!=offer || stopBlocked!=trip.Blocked || earlyExit!=stepOut || model!=lastVehicle)
            {
                force=true;
                earlyExit=stepOut;
                stopBlocked=trip.Blocked;
                queue=trip.Waiting;
                offerTrip=offer;
                showExit=exit;
                following=drive.Departure.Active;
                routePanel.SetActive(game.Guide.Active || following);
                lastPosition=-1;
                transit.gameObject.SetActive(offer || exit);
                if(offer || exit)
                {
                    transit.icon.sprite=exit?car:bus;
                    transit.label.text=Text(exit?"Find exit":stopBlocked?"Stop blocked":queue?"Leave queue":"Ride to "+trip.Name);
                    transitKey.SetActive(!game.touch);
                    var p=(RectTransform)transit.transform;
                    p.anchoredPosition=new Vector2(p.anchoredPosition.x,30.5f+(model==null?0:71)-61);
                }
                flight.SetActive(Actor.Flight!=Pack.Off || driving || game.Riding || queue);
                speedIcon.sprite=queue||game.Riding?bus:driving?drive.Bus?bus:car:fly;
            }
            if(!force && model==lastVehicle && driving==wasDriving && lastOffer==drive.Offer && serving==drive.Serving && waitingSeat==drive.Reserved)return;
            wasDriving=driving;lastVehicle=model;lastOffer=drive.Offer;serving=drive.Serving;waitingSeat=drive.Reserved;
            door.gameObject.SetActive(model!=null);
            if(model==null)return;
            doorKey.SetActive(!game.touch && !serving);
            door.icon.sprite=serving?bus:driving?land:model=="Bus"?bus:car;
            door.label.text=Text(stepOut?"Get off":serving?"At the stop":driving?"Get out":waitingSeat?"Cancel drive":drive.Offer switch
            {
                Pickup.FlagDown=>model=="Bus"?"Stop bus":"Flag down",
                Pickup.Stopping=>"Stopping…",
                Pickup.GetCloser=>"Move closer",
                Pickup.Passengers=>"Take wheel",
                _=>"Drive "+model.ToLowerInvariant()
            });
            var rect=door.label.rectTransform;
            rect.anchoredPosition=new Vector2(game.touch||serving?139:127,rect.anchoredPosition.y);
        }

        void Instruments(Driving drive)
        {
            var light=drive.Approach;
            Color tint=gold;
            if(light.aspect==Traffic.Aspect.None)
                flightState.text=Text(drive.Serving?drive.Aligning?"DOCKING":drive.Closing?"CLOSING":"BOARDING":
                    drive.AtStop?"BUS STOP":drive.Leaving?"PARKING":drive.Braking?"BRAKING":drive.Gear<0?"REVERSE":"DRIVE");
            else
            {
                string text;
                switch(light.aspect)
                {
                    case Traffic.Aspect.Green:
                        tint=new Color32(115,245,180,255);
                        text="GREEN {0:0} m";
                        break;
                    case Traffic.Aspect.Amber:text="AMBER {0:0} m";break;
                    case Traffic.Aspect.Prepare:text="READY  {0:0} s";break;
                    default:
                        tint=new Color32(255,145,126,255);
                        text="RED  {0:0} m";
                        break;
                }
                bool stopped=light.aspect==Traffic.Aspect.Red && (light.distance<3 || Mathf.Abs(drive.Speed)<.6f);
                if(stopped)text="RED   {0:0} s";
                flightState.SetText(Text(text),stopped || light.aspect==Traffic.Aspect.Prepare?light.seconds:Mathf.Round(light.distance));
            }
            flightState.color=speedIcon.color=tint;
        }

        void LateUpdate()
        {
            SafeArea();
            if(layout.Fit(safe.rect.size,ExitVisible))PositionMini();
            float time=Time.unscaledTime;
            float fadeT=Mathf.Clamp01((time-lastChange)/.29f);
            fade.alpha=(1-fadeT)*(1-fadeT)*(game.Exploring?1:.7f);
            float t=time-noticeStart;
            toast.alpha=game.Clean?0:Mathf.Min(Mathf.Clamp01(t*11),Mathf.Clamp01((2.1f-t)*3.8f));
            if(!game.Exploring || game.Clean)return;
            if(wasCaptured!=game.MouseCaptured)
            {
                wasCaptured=game.MouseCaptured;
                pointerHint.text=Text(wasCaptured?"Tab   Release mouse":"Click street to look");
            }
            DoorPrompt();
            bool aircraft=Actor.Flight!=Pack.Off;
            bool route=game.Guide.Active;
            mouseGuide.SetActive(!offerTrip && !game.Riding && !game.touch && !game.Driving && !game.Drive.Available && !route && game.Comparison<0 && game.Building<0 && !aircraft && time-started<8 && Actor.Distance<8);
            compass.Turn(Actor.Yaw);
            ReadClock();
            if(!game.Driving)flightState.color=speedIcon.color=gold;
            if(game.Riding || queue)
            {
                var trip=game.Trip;
                var arrival=trip.Arrival;
                flightState.text=Text(queue?arrival.state switch
                {
                    Traffic.Phase.Ready=>"ARRIVING",
                    Traffic.Phase.Boarding=>"BOARDING",
                    Traffic.Phase.Closing=>"DEPARTING",
                    Traffic.Phase.Delayed=>"DELAYED",
                    _=>"49 WAITING"
                }:trip.Boarding?"BOARDING":trip.Arriving?"ARRIVING":"NEXT STOP");
                altitude.text=Text(trip.Name);
                velocity.color=velocityInk;
                if(!queue)velocity.SetText(Text("{0:0} m left"),Mathf.Round(trip.Remaining));
                else if(arrival.state==Traffic.Phase.Running)
                    velocity.SetText(Text("~{0:0}s  {1:0} m"),arrival.seconds,Mathf.Round(arrival.metres));
                else velocity.SetText(Text("Bus  {0:0} m"),Mathf.Round(arrival.metres));
                float amount=queue?1-Mathf.Clamp01(arrival.metres/420):1-trip.Remaining/Mathf.Max(.1f,trip.Length);
                altitudeBar.anchorMax=new Vector2(.06f+.94f*amount,1);
            }
            else if(game.Driving)
            {
                var drive=game.Drive;
                Instruments(drive);
                altitude.SetText(Text("{0:0} km/h"),Mathf.Round(Mathf.Abs(drive.Speed)*3.6f));
                velocity.color=drive.NearObstacle?(drive.ParkingClearance<.55f?new Color32(255,134,112,255):gold):velocityInk;
                if(drive.Serving)velocity.SetText(Text("{0:0} on  {1:0} off"),drive.On,drive.Off);
                else if(drive.AtStop)velocity.text=Text("Hold brake");
                else if(drive.NearObstacle)
                {
                    if(drive.ParkingClearance<.1f)velocity.text=Text(drive.Gear<0?"Rear · Stop":"Front · Stop");
                    else Tenths(velocity,drive.Gear<0?"Rear {0:0}.{1:0} m":"Front {0:0}.{1:0} m",drive.ParkingClearance,true);
                }
                else if(drive.HasStop)velocity.SetText(Text("Stop  {0:0} m"),Mathf.Round(drive.StopDistance));
                else if(drive.Gear<0)velocity.text="R";
                else
                {
                    int hectometres=Mathf.RoundToInt(drive.Odometer*.01f);
                    velocity.SetText(Text("D{0:0}  {1:0}.{2:0} km"),drive.Gear,hectometres/10,hectometres%10);
                }
                altitudeBar.anchorMax=new Vector2(.06f+.94f*(drive.Serving?drive.Doors:drive.Revs),1);
            }
            else if(aircraft)
            {
                flightState.text=Text(Actor.Flight==Pack.Landing?"LANDING":Actor.Boosting?"BOOST":Actor.Vertical>1?"RISING":Actor.Vertical< -1?"DESCENT":"HOVER");
                float airspeed=Mathf.Sqrt(Actor.Speed*Actor.Speed+Actor.Vertical*Actor.Vertical);
                Tenths(velocity,"{0:0}.{1:0} m/s",airspeed);
                Tenths(altitude,"{0:0}.{1:0} m",Actor.Altitude);
                altitudeBar.anchorMax=new Vector2(Mathf.Clamp01(Actor.Altitude/Explorer.MaxAltitude),1);
            }
            if(time-lastPosition>.15f || lastPosition<0)
            {
                lastPosition=time;
                place.text=Text(Places.At(Data,Actor.Point));
                coordinates.text=Coordinate(Actor.Point);
                if(route)
                {
                    routeName.text=Text(game.Guide.Name);
                    if(game.Guide.Arrived)range.text=Text("Arrived");
                    else range.SetText(Text("{0:0} m"),Mathf.Round(game.Guide.Length));
                    travelMode.text=Text(game.Guide.Mode).ToUpperInvariant();
                }
                else if(game.Drive.Departure.Active)
                {
                    var line=game.Drive.Departure;
                    routeName.text=Text("Frunze Avenue");
                    range.SetText(Text("{0:0} m"),Mathf.Round(line.Remaining));
                    if(line.Reverse)travelMode.SetText(Text("REVERSE {0:0} m"),Mathf.Ceil(line.Leg));
                    else if(line.Leg+1<line.Remaining && line.Leg<18)
                        travelMode.SetText(Text("AHEAD {0:0} m"),Mathf.Ceil(line.Leg));
                    else travelMode.text=Text("DRIVE");
                }
            }
        }
    }
}
