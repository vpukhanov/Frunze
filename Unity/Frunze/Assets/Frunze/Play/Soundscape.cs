using UnityEngine;

namespace Frunze
{
    /// <summary>All sounds use two local gain controls. Nothing is streamed.</summary>
    public sealed class Soundscape : MonoBehaviour
    {
        public Journey game;
        public AudioSource avenue,jet,wind,shoes,feedback,engine,road;
        public AudioClip[] steps;
        public AudioClip click,pin,arrival,travel,ignition,door,horn,busHorn,bump,pressure;
        [Range(0,1)] public float ambience=.65f,effects=.68f;
        int count;
        float thrust,air,motor,rolling;
        bool braking;

        // Opt in per automated run. Leave the mixer levels, player preferences
        // and other applications alone. The game UI still exercises both gains.
#if UNITY_EDITOR || UNITY_STANDALONE_OSX
        void Awake()
        {
#if UNITY_EDITOR
            const string key="Frunze.SilentTest";
            if(!UnityEditor.SessionState.GetBool(key,false))return;
            UnityEditor.SessionState.EraseBool(key);
#else
            if(System.Array.IndexOf(System.Environment.GetCommandLineArgs(),"-frunze-silent")<0)return;
#endif
            foreach(var channel in new[]{avenue,jet,wind,shoes,feedback,engine,road})
                if(channel)channel.mute=true;
        }
#endif

        void OnEnable()
        {
            game.Sound+=PlayCue;
            if(game.Player!=null)game.Player.Step+=Footfall;
        }
        void OnDisable()
        {
            game.Sound-=PlayCue;
            if(game.Player!=null)game.Player.Step-=Footfall;
        }
        static bool Ready(AudioClip clip)
        {
            if(!clip)return false;
            if(clip.loadState==AudioDataLoadState.Unloaded)clip.LoadAudioData();
            return clip.loadState==AudioDataLoadState.Loaded;
        }
        void Start()
        {
            SetGains();
            // Web Audio decodes asynchronously. Each loop can start as soon
            // as its own clip is available without holding up movement.
            StartCoroutine(Loop(avenue));
            StartCoroutine(Loop(wind));
            StartCoroutine(Loop(jet));
            StartCoroutine(Loop(engine));
            StartCoroutine(Loop(road));
            foreach(var clip in steps)Ready(clip);
            Ready(click);Ready(pin);Ready(arrival);Ready(travel);Ready(ignition);
            Ready(door);Ready(horn);Ready(busHorn);Ready(bump);Ready(pressure);
        }
        System.Collections.IEnumerator Loop(AudioSource channel)
        {
            var clip=channel.clip;
            while(!Ready(clip))
            {
                if(!clip || clip.loadState==AudioDataLoadState.Failed)yield break;
                yield return null;
            }
            channel.Play();
        }

        void Footfall(bool fast)
        {
            if(!game.sound || steps.Length==0)return;
            // Alternate left and right and vary them across three steps.
            var clip=steps[count++%steps.Length];
            if(!Ready(clip))return;
            shoes.pitch=(fast?1.085f:.975f)+.032f*Mathf.Sin(count*1.352f);
            float grass=game.district.Terrain.Sample(game.Player.Point).g;
            if(grass>1)shoes.pitch*=.88f;
            shoes.PlayOneShot(clip,grass>1?.49f:fast?.82f:.65f);
        }
        public void PlayCue(Cue cue)
        {
            if(!game.sound)return;
            var clip=cue switch
            {
                Cue.Arrival=>arrival, Cue.Travel=>travel, Cue.Pin=>pin,
                Cue.Landing=>steps[1], Cue.Lift=>ignition, Cue.Door=>door,
                Cue.Horn=>horn, Cue.BusHorn=>busHorn, Cue.Bump=>bump,
                Cue.AirBrake=>pressure, _=>click
            };
            if(!Ready(clip))return;
            feedback.PlayOneShot(clip,cue==Cue.Click?.35f:cue==Cue.Landing?.7f:.55f);
        }

        void LateUpdate()
        {
            var p=game.Player;
            float dt=Time.unscaledDeltaTime;
            bool active=game.Exploring;
            var drive=game.Drive;
            bool driving=active && drive!=null && drive.Active;
            float speed=driving?Mathf.Abs(drive.Speed):0;
            float engineLevel=0;
            if(driving)
            {
                float rev=drive.Revs;
                // Distinct idle, acceleration and overrun. The pitch drops
                // when the automatic gearbox advances, even at full power.
                float tone=drive.Bus?.81f:drive.Model=="Courier"?.935f:1;
                float rate=tone*(.625f+1.38f*rev+.056f*drive.Throttle);
                engine.pitch=Mathf.Lerp(engine.pitch,rate,1-Mathf.Exp(-14*dt));
                road.pitch=.72f+Mathf.Min(speed*.026f,.82f);
                engineLevel=(.34f+.33f*rev+.23f*drive.Throttle)*(drive.Hood?.83f:1);
                if(braking && drive.Bus && speed<.48f)PlayCue(Cue.AirBrake);
                if(speed<.48f || !drive.Braking)braking=false;
                else if(speed>1.75f)braking=true;
            }
            else if(active && game.Riding)
            {
                speed=game.Trip.Speed;
                engine.pitch=Mathf.Lerp(engine.pitch,.61f+Mathf.Min(.43f,speed*.035f),1-Mathf.Exp(-9*dt));
                road.pitch=.76f+Mathf.Min(.59f,speed*.03f);
                engineLevel=.195f+Mathf.Min(.23f,speed*.016f);
                if(braking && speed<.5f)PlayCue(Cue.AirBrake);
                if(speed<.5f)braking=false;
                else if(speed>2)braking=true;
            }
            else braking=false;
            motor=Mathf.Lerp(motor,engineLevel,1-Mathf.Exp(-dt*14));
            rolling=Mathf.Lerp(rolling,Mathf.Clamp01(speed*.049f),1-Mathf.Exp(-dt*9));
            float acceleration=active && p.Flight!=Pack.Off
                ? Mathf.Clamp01(.4f+Mathf.Abs(p.Vertical)*.02f+p.Speed*.013f) : 0;
            thrust=Mathf.Lerp(thrust,acceleration,1-Mathf.Exp(-dt*10));
            float rushing=active && !driving && !game.Riding?Mathf.Clamp01((p.Speed-4)*.032f+Mathf.Abs(p.Vertical)*.023f+p.Altitude*.0021f):0;
            air=Mathf.Lerp(air,rushing,1-Mathf.Exp(-dt*6));
            jet.pitch=.91f+.53f*thrust;
            wind.pitch=.84f+.36f*air;
            SetGains();
        }

        public void SetGains()
        {
            float master=game.sound?1:0;
            float fx=master*effects;
            float bed=master*ambience;
            var p=game.Player;
            float alongRoad=Mathf.Abs(Vector2.Dot(p.Point,new Vector2(.8412f,.5407f))-92);
            float traffic=.35f+.65f*Mathf.Exp(-alongRoad*.013f);
            float distanceVolume=traffic/Mathf.Sqrt(1+p.Altitude*.058f);
            avenue.volume=bed*(game.Exploring?distanceVolume*.67f:.17f);
            jet.volume=fx*thrust*.79f;
            wind.volume=bed*air*.68f;
            engine.volume=fx*motor;
            road.volume=fx*rolling*.52f;
            shoes.volume=fx;
            feedback.volume=fx;
        }
    }
}
