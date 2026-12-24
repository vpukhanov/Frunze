using System;
using Unity.Cinemachine;
using UnityEngine;

namespace Frunze
{
    public enum Page { Welcome, Street, Pause, Map, Compare, Settings, Controls }
    public enum Cue { Click, Travel, Lift, Landing, Arrival, Pin, Door, Horn, BusHorn, Bump, AirBrake }

    /// <summary>Owns the current walk. UI, sound, route drawing and future game
    /// mechanics observe this object instead of having their own play state.</summary>
    [DefaultExecutionOrder(-180)]
    public sealed class Journey : MonoBehaviour
    {
        public District district;
        public StreetLife street;
        public Transform eyes;
        public CinemachineCamera lens;
        [Header("Camera")]
        [Range(50,88)] public float fieldOfView=66;
        [Range(.4f,2)] public float sensitivity=1;
        public bool headMotion=true;
        [Header("Opening view")]
        public Vector3 vista=new Vector3(182,24,-121);
        public Vector2 bearing=new Vector2(347,-7);
        public float vistaFov=49;
        [Header("Session")]
        public bool touch;
        public bool sound=true;
        public bool minimap=true;

        public Page State {get; private set;}=Page.Welcome;
        public bool Exploring=>State==Page.Street;
        public bool Clean {get;private set;}
        public bool Started {get;private set;}
        public bool MouseCaptured=>Cursor.lockState==CursorLockMode.Locked;
        public Explorer Player {get;private set;}
        public Driving Drive {get;private set;}
        public BusTrip Trip {get;private set;}
        public bool Riding=>Trip!=null && Trip.Active;
        public bool Driving=>Drive!=null && Drive.Active;
        public Itinerary Guide {get;private set;}
        public int Comparison {get;private set;}=-1;
        public int Building {get;private set;}=-1;
        int lastBuilding;
        public event Action<Page> Changed;
        public event Action<string> Message;
        public event Action<Cue> Sound;
        public event Action<int> Pick;
        public event Action Refresh;

        Page back=Page.Welcome;
        float titleTime,lastEdge=-10;
        bool reached,queueOnArrival;
        DesktopQuality desktop;
        int changedFrame=-1;
        public bool JustChanged=>Time.frameCount==changedFrame;
        public Vector2 Move {get;set;}
        public Vector2 Axis {get;set;}
        public bool Sprint {get;set;}
        public bool Up {get;set;}
        public bool Down {get;set;}
        public bool JumpHeld {get;set;}
        public float Tilt {get;set;}
        public Vector2 MouseDelta {get;set;}

        void Awake()
        {
            district.ReadSurvey();
            Player=new Explorer(district);
            Drive=new Driving(this);
            Trip=new BusTrip(this);
            street.driver=Drive;
            Guide=new Itinerary(new FootpathAtlas(district.footpaths,Player.Obstacles));
            Player.Boundary+=Edge;
            Player.ModeChanged+=Mode;
            Player.Landed+=()=>Play(Cue.Landing);
            touch=Application.isMobilePlatform;
            bool lean=touch || Application.platform==RuntimePlatform.WebGLPlayer;
            if(DesktopQuality.Mac)desktop=new DesktopQuality(transform);
            street.fine=!lean;
            SetDetail(street.fine);
            CursorFree();
            TitlePose(0);
        }

        void Start()
        {
            if(Application.platform!=RuntimePlatform.WebGLPlayer)Application.targetFrameRate=60;
            Changed?.Invoke(State);
        }

        void OnDisable()
        {
            CursorFree();
        }
        void OnDestroy()=>desktop?.Release();

        void Mode(Pack next)
        {
            if(!Exploring)return;
            if(next==Pack.Hover)
            {
                Message?.Invoke("Hover engaged");
                Play(Cue.Lift);
            }
            else if(next==Pack.Landing) Message?.Invoke("Descending");
            else Message?.Invoke("Landed");
            Refresh?.Invoke();
        }

        void Edge()
        {
            if(Time.unscaledTime-lastEdge<3)return;
            lastEdge=Time.unscaledTime;
            Message?.Invoke("Edge of the mapped area");
        }

        public void Play(Cue cue= Cue.Click) => Sound?.Invoke(cue);
        public void ResetControls()
        {
            MouseDelta=Move=Axis=Vector2.zero;
            Tilt=0;
            Up=Down=JumpHeld=Sprint=false;
        }
        public void Begin()
        {
            if(!Started)Player.Reset(district.Data.landmarks[0]);
            SetPage(Page.Street);
        }
        public void Restart()
        {
            queueOnArrival=false;
            Trip.Clear();
            Drive.LeaveForTravel();
            Player.Reset(district.Data.landmarks[0]);
            Guide.Clear();
            Building=Comparison=-1;
            SetPage(Page.Street);
            lastEdge=-10;
            Play(Cue.Travel);
            Message?.Invoke(district.Data.landmarks[0].name);
        }
        public void Welcome()
        {
            queueOnArrival=false;
            Trip.Clear();
            Drive.LeaveForTravel();
            Started=false;
            titleTime=0;
            Guide.Clear();
            Building=Comparison=-1;
            Player.Reset(district.Data.landmarks[0]);
            SetPage(Page.Welcome);
            TitlePose(0);
        }
        public void Show(Page page)
        {
            if(page==State){Back();return;}
            back=State;
            SetPage(page);
        }
        public void Back()
        {
            if(State==Page.Welcome)return;
            if(Exploring)
            {
                if(Clean){ToggleClean();return;}
                Show(Page.Pause);
            }
            else if(State==Page.Pause)SetPage(Page.Street);
            else SetPage(back==Page.Pause||back==Page.Welcome?back:Page.Street);
        }
        void SetPage(Page page)
        {
            ResetControls();
            Clean=false;
            State=page;
            changedFrame=Time.frameCount;
            if(Exploring)
            {
                Started=true;
                Aim(0,true);
                if(Guide.Active)Guide.Follow(Player);
            }
            else CursorFree();
            street.Frozen=Started && !Exploring;
            Changed?.Invoke(page);
            Play();
        }
        public void TogglePointer()
        {
            if(!Exploring||touch)return;
            if(MouseCaptured)CursorFree();else Capture();
        }
        public void Capture()
        {
            if(!Exploring||touch||MouseCaptured)return;
            MouseDelta=Vector2.zero;
            Cursor.lockState=CursorLockMode.Locked;
            Cursor.visible=false;
        }
        public void CursorFree()
        {
            Cursor.lockState=CursorLockMode.None;
            Cursor.visible=true;
            MouseDelta=Vector2.zero;
        }
        public void ToggleClean()
        {
            if(!Exploring)return;
            Clean=!Clean;
            Refresh?.Invoke();
        }
        internal void Notify(string text)=>Message?.Invoke(text);

        internal void VehicleChanged()
        {
            ResetControls();
            Building=Comparison=-1;
            if(Guide.Active)Guide.Follow(Player);
            Aim(0,true);
            Refresh?.Invoke();
        }

        public void Interact()
        {
            if(!Exploring || JustChanged)return;
            if(Riding)Trip.Exit();
            else Drive.Interact();
        }

        public void TogglePack()
        {
            if(!Exploring || Driving)return;
            if(Riding)Trip.SwitchSeat();
            else Player.TogglePack();
        }
        public void Jump()
        {
            if(Exploring && !JustChanged && !Driving && !Riding)Player.Jump();
        }
        [UnityEngine.Scripting.Preserve]
        public void EnableTouch()
        {
            touch=true;
            CursorFree();
            Refresh?.Invoke();
        }

        public void ToggleSound()
        {
            sound=!sound;
            Play();
            Refresh?.Invoke();
        }
        #if UNITY_WEBGL && !UNITY_EDITOR
        [UnityEngine.Scripting.Preserve]
        public void UseDesktopDetail()
        {
            SetDetail(true);
            Refresh?.Invoke();
        }
        #endif

        public void SetDetail(bool detailed)
        {
            #if UNITY_WEBGL && !UNITY_EDITOR
            // WebGL shares the mobile pipeline. Raise the actual render
            // scale as well as the mesh and material settings on desktop.
            if(UnityEngine.Rendering.GraphicsSettings.currentRenderPipeline is UnityEngine.Rendering.Universal.UniversalRenderPipelineAsset rp)
            {
                rp.renderScale=detailed?1f:.91f;
                rp.msaaSampleCount=detailed?4:1;
            }
            #endif
            desktop?.Select(detailed);
            street.fine=detailed;
            district.Detail(detailed);
            if(street.observer)street.observer.allowMSAA=detailed;
        }
        public void FullScreen()
        {
            if(Application.isEditor)Message?.Invoke("Full screen is available in the player");
            else Screen.fullScreen=!Screen.fullScreen;
        }

        public void ContextAction()
        {
            if(!Exploring)return;
            if(!Driving){Trip.Select();return;}
            if(Drive.Departure.Active){Drive.Departure.Hide();Refresh?.Invoke();return;}
            if(!Drive.CanGuide || !Drive.Departure.Start(Drive.Position))return;
            Notify("Route to Frunze Avenue  ·  Watch for traffic");
            Refresh?.Invoke();
            Play(Cue.Pin);
        }

        public void Pin(Vector2 goal,string caption)
        {
            if(!Guide.Set(goal,caption)) {Message?.Invoke("Choose a point closer to a path");return;}
            Drive.Departure.Hide();
            reached=false;
            Building=Comparison=-1;
            Guide.Follow(Player);
            SetPage(Page.Street);
            Play(Cue.Pin);
        }
        public void ClearPin()
        {
            Drive.Departure.Hide();
            Guide.Clear();Refresh?.Invoke();Play();
        }
        public void Travel(Survey.Stop stop,int reference=-1,int building=-1)
        {
            if(Driving)
            {
                if(!Player.Obstacles.FindWalkable(stop.Point,out _)){Notify("Choose a nearby street");return;}
                Drive.LeaveForTravel();
            }
            if(!Player.Travel(stop)){Message?.Invoke("Choose a nearby street");return;}
            queueOnArrival=false;
            Trip.Clear();
            Guide.Clear();
            Comparison=reference;
            Building=building;
            if(building>=0)lastBuilding=building;
            SetPage(Page.Street);
            Play(Cue.Travel);
            if(building<0)Message?.Invoke(stop.name);
        }

        // WebGL SendMessage accepts a fixed set of places or numeric WGS84
        // coordinates in the page fragment. No feedback file or note text is read.
        [UnityEngine.Scripting.Preserve]
        public void VisitMap(string address)
        {
            if(string.IsNullOrEmpty(address) || address.Length>96)return;
            // Optional lighting prefix keeps the destination format stable.
            // #night, #night-windows, #night-ride and #dawn-view=entry51
            // all use the same travel path as normal daytime addresses.
            int separator=address.IndexOf('-');
            string period=separator<0?address:address.Substring(0,separator);
            float hour=period switch {"dawn"=>4.85f,"morning"=>8,"day"=>14,"sunset"=>20.75f,"night"=>23,_=>-1};
            if(hour>=0)
            {
                district.SetTime(hour);
                address=separator<0?"avenue":address.Substring(separator+1);
            }
            if(address.StartsWith("view=",StringComparison.Ordinal))
            {
                int view=BuildingView.Index(address.Substring(5));
                if(view>=0)GoToBuilding(view);
                return;
            }
            var outing=Outings.Find(address);
            if(outing!=null){Travel(outing);return;}
            if(address=="avenue")
            {
                Travel(new Survey.Stop{x=154,y=-43,heading=342,pitch=-8,agl=11,name="Frunze Avenue"});
                return;
            }
            if(address=="windows")
            {
                Travel(new Survey.Stop{x=365.059f,y=-142.193f,heading=321.227f,pitch=-28.077f,agl=49.4f,name="Dunayka bridge"});
                return;
            }
            if(address=="drive"){Drive.FindCar();return;}
            if(address=="lot"){Drive.FindInLot();return;}
            if(address=="shinko"){Drive.FindAtWorkshop();return;}
            if(address=="leskova")
            {
                Travel(new Survey.Stop{x=-67.49f,y=333.82f,heading=351,pitch=1,name="Leskova  ·  City-bound stop"});
                return;
            }
            if(address=="bus" || address=="ride" || address=="ride-back")
            {
                Travel(address=="ride-back"
                    ?new Survey.Stop{x=-47.144f,y=231.064f,heading=114,pitch=-2,name="Leskova  ·  Bus stop"}
                    :new Survey.Stop{x=156.35f,y=-11.65f,heading=294,pitch=-2,name="Dyadkovo  ·  Bus stop"});
                // The Web launcher can select a stop before the first
                // street draw. Wait for its traffic to be connected.
                queueOnArrival=address!="bus";
                return;
            }
            if(address=="frunze53")
            {
                int view=Array.FindIndex(district.Data.views,item=>item.name=="Frunze 53");
                if(view>=0)Compare(view);
                return;
            }
            if(address=="residents")
            {
                Travel(new Survey.Stop{x=328.55f,y=-56.26f,heading=326,pitch=-3,name="Ilyinskaya Street"});
                return;
            }
            string place=address switch {
                "bridge"=>"Dunayka bridge","workshop"=>"Yaroslavskaya Street","court"=>"Ilyinskaya Street",_=>null };
            if(place!=null)
            {
                var stop=Array.Find(district.Data.landmarks,item=>item.name==place);
                if(stop!=null)Travel(stop);
                return;
            }
            if(ReviewLocation.Resolve(address,district.Data,Player,Guide,out var visit))Travel(visit);
        }

        public void Compare(int index)
        {
            int count=district.Data.views.Length;
            index=(index+count)%count;
            Travel(district.Data.views[index],index);
        }
        public void BuildingTour()
        {
            if(Exploring && Building>=0)LeaveComparison();
            else if(State==Page.Compare || State==Page.Welcome || (Exploring && !Driving && !Riding))
                GoToBuilding(lastBuilding);
        }
        public void GoToBuilding(int index)
        {
            var views=BuildingView.All;
            int i=(index%views.Length+views.Length)%views.Length;
            Travel(views[i].Stop,-1,i);
        }
        public void Index(int offset)
        {
            if(Exploring && Building>=0)GoToBuilding(Building+offset);
            else if(Exploring && Comparison>=0)Compare(Comparison+offset);
            else if(State==Page.Map || State==Page.Compare) Pick?.Invoke(offset);
        }
        public void LeaveComparison()
        {
            Building=Comparison=-1;Refresh?.Invoke();
        }
        public void Link(int index)
        {
            if(index<0 || index>=district.Data.views.Length)return;
            var url=district.Data.views[index].url;
            if(!Uri.TryCreate(url,UriKind.Absolute,out var uri) || uri.Scheme!="https" ||
               (uri.Host!="yandex.ru" && uri.Host!="www.google.com"))return;
            CursorFree();
            Application.OpenURL(url);
        }

        public void Drag(Vector2 delta)
        {
            if(!Exploring || MouseCaptured)return;
            Turn(delta*(sensitivity*144/Mathf.Max(1,Screen.height)));
        }
        void Turn(Vector2 delta)
        {
            if(Riding)Trip.Look(delta);
            else if(Driving)Drive.Look(delta);
            else Player.Look(delta);
        }

        void TitlePose(float dt)
        {
            titleTime+=dt;
            Vector3 slide=new Vector3(-1.8f, .35f,1.2f)*Mathf.Sin(titleTime*.083f);
            eyes.SetPositionAndRotation(vista+slide,Quaternion.Euler(-bearing.y,bearing.x+.72f*Mathf.Sin(titleTime*.083f),0));
            lens.Lens.FieldOfView=vistaFov;
        }
        void Aim(float dt,bool cut=false)
        {
            if(Driving)
            {
                Drive.Camera(dt,cut);
                eyes.SetPositionAndRotation(Drive.CameraPoint,Drive.CameraAim);
            }
            else if(Riding)eyes.SetPositionAndRotation(Trip.CameraPoint,Trip.CameraAim);
            else eyes.SetPositionAndRotation(Player.Eye,Player.Aim);
            float fov=Driving?Drive.Fov:Riding?fieldOfView+8:(Building>=0?BuildingView.All[Building].verticalFov:fieldOfView)+(Player.Boosting?Player.Flight!=Pack.Off?5:2:0);
            lens.Lens.FieldOfView=cut?fov:Mathf.Lerp(lens.Lens.FieldOfView,fov,1-Mathf.Exp(-dt*6.8f));
            if(cut)lens.PreviousStateIsValid=false;
        }

        void Update()
        {
            desktop?.Resize();
            float dt=Mathf.Min(.117f,Time.deltaTime);
            if(!Started){TitlePose(dt);return;}
            if(!Exploring)return;
            district.AdvanceClock(dt);
            Vector2 turn=Axis*(dt*126);
            turn.y=turn.y*.8f+Tilt*dt*74;
            if(MouseCaptured)turn+=Vector2.ClampMagnitude(MouseDelta,680)*.122f;
            MouseDelta=Vector2.zero;
            Turn(turn*sensitivity);
            if(Riding)Trip.Advance(dt);
            else if(Driving)Drive.Advance(dt,Move,Sprint,JumpHeld);
            else
            {
                Player.Bob=headMotion;
                Player.Advance(dt,Move,Sprint,(Up||JumpHeld?1:0)-(Down?1:0));
                Drive.OnFoot();
                Trip.OnFoot();
                if(queueOnArrival && (!street.traffic || Drive.fleet.ActiveFlow!=null))
                {
                    queueOnArrival=false;
                    if(!street.traffic)Notify("Turn on traffic to ride a bus");
                    else if(Trip.Available && !Trip.Waiting)Trip.Select();
                }
            }
            if(Guide.Active)
            {
                Guide.Follow(Player);
                if(Guide.Arrived && !reached)
                {
                    reached=true;
                    Message?.Invoke("You’ve arrived");
                    Play(Cue.Arrival);
                }
                if(Guide.Length>7) reached=false;
            }
            Aim(dt);
        }
        void OnApplicationFocus(bool focus)
        {
            if(!focus && Player!=null)
            {
                ResetControls();
                CursorFree();
            }
        }
    }
}
