using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Frunze
{
    [ExecuteAlways, DefaultExecutionOrder(450), RequireComponent(typeof(District))]
    public sealed class StreetLife : MonoBehaviour
    {
        [Header("Street activity")]
        public bool traffic=true, people=true, groundCover=true;
        public bool fine=true, preview=true;
        public Camera observer;
        public int PropsVisible { get; private set; }
        public int CarsVisible { get; private set; }
        public int PeopleVisible { get; private set; }
        public int GrassTufts { get; private set; }
        public int Prepared { get; private set; }
        public bool Frozen { get; set; }

        struct Placement
        {
            public Vector2 p;
            public Matrix4x4 matrix;
            public Vector4 color;
        }
        sealed class Band
        {
            public string key;
            public StreetBatch batch;
            public List<Placement> items=new List<Placement>();
            public float begin, end;
        }
        readonly HashSet<string> vehicles=new HashSet<string>
            { "Wagon","Saloon","Crossover","Courier","Compact","City","SUV","Estate","Liftback" };
        readonly HashSet<string> graded=new HashSet<string> { "Manhole","Drain","Fence","Bondarny gate","Park fence","Rail","Hoard","Cross rail","Yard railing","Lane sheet","Blue works fence","Works store","Stacked slabs","Stacked shutters" };
        readonly List<Band> scenery=new List<Band>();
        District district;
        Pavement preparedTerrain;
        Vector2 center;
        bool oldFine,oldAir;
        Traffic flow;
        Band signals;
        VehicleView vehicleView;
        internal Driving driver;
#if UNITY_EDITOR
        VehicleFleet reviewCars;
        // A comparison should show the actual parked models without starting
        // an interactive game. This transient fleet owns no saved scene data.
        public void PreviewParkedCars(bool show)
        {
            if(Application.IsPlaying(gameObject))
                throw new System.InvalidOperationException("Use the live fleet in Play mode");
            if(!show){reviewCars=null;return;}
            var owner=GetComponent<District>();
            owner.ReadSurvey();
            reviewCars=new VehicleFleet(owner,this,new ObstacleMap(owner));
        }
        VehicleFleet Parked=>driver?.fleet??reviewCars;
#else
        VehicleFleet Parked=>driver?.fleet;
#endif
        internal bool ResidentInside(in VehicleHull box)=>locals!=null && locals.Inside(box);
        internal bool ResidentNear(Vector2 p,float range)=>locals!=null && locals.Near(p,range);
        bool fleetPrepared;
        public int PassengersVisible=>flow?.PassengersVisible??0;
        public int ParkedVisible {get; private set;}
        public int NightVehicles=>vehicleView?.Beams?.Count??0;
        Residents locals;
        Meadow meadow;
        CourtyardScene courtyards;

        Band Lane(string key,float from,float to,bool shadow=true)
        {
            var band = new Band { key=key,begin=from,end=to,batch=new StreetBatch(district.street.Get(key),shadow) };
            scenery.Add(band);
            return band;
        }

        void Prepare()
        {
            district=GetComponent<District>();
            district.ReadSurvey();
            Prepared=0;
            fleetPrepared=Parked!=null;
            scenery.Clear();
            signals=null;
            var remoteGarage=Lane("Distant bay",160,700,false);
            var remoteCar=Lane("Distant car",92,388,false);
            var remoteWagon=Lane("Distant wagon",92,388,false);
            var field=preparedTerrain=district.Terrain;
            courtyards=CourtyardScene.Read();
            foreach(var group in district.Data.groups)
            {
                string key=group.key;
                bool tree=key.StartsWith("Tree"), garage=key.StartsWith("Garage"), car=vehicles.Contains(key);
                if(car && fleetPrepared)
                {
                    Prepared+=group.items.Length;
                    continue;
                }
                bool tilt=garage || car || graded.Contains(key);
                float full=(key=="Rosebay" || key=="Bent grass") ? 84 : key.StartsWith("Dunayka plants ",System.StringComparison.Ordinal) ? 104 : tree ? 88 : car ? 92 : garage ? 160 : key.Contains("light") ? 452 : 272;
                var near=Lane(key,0,full);
                if(key=="Signal")signals=near;
                var distant=tree?Lane("Grove"+key.Substring(4),full,key=="Tree4"?192:510) : null;
                foreach(var row in group.items)
                {
                    if(courtyards!=null && courtyards.Replaces(key,row))
                    {
                        Prepared++;
                        continue;
                    }
                    Vector2 p=row.Point;
                    float z=field.Ground(p)+(tree?.055f:garage?0:Mathf.Max(0,field.Kerb(p)-.06f));
                    var rot=tilt ? field.Grade(p,row.yaw) : Quaternion.Euler(0,row.yaw,0);
                    Vector3 pos=Survey.World(p,z);
                    var place=new Placement{p=p,color=row.Color,matrix=Matrix4x4.TRS(pos,rot,row.scale)};
                    near.items.Add(place);
                    Prepared++;
                    if (tree) distant.items.Add(place);
                    else if (garage)
                    {
                        float depth=int.Parse(key.Substring(6,2))/60f;
                        place.matrix=Matrix4x4.TRS(pos,rot,new Vector3(1,1,depth));
                        remoteGarage.items.Add(place);
                    }
                    else if (car)
                    {
                        var size=row.scale;
                        if(key=="City"||key=="Compact") size.x*=.86f;
                        if(key=="Courier") size.y*=1.22f;
                        place.matrix=Matrix4x4.TRS(pos,rot,size);
                        bool tall=key=="Wagon"||key=="Crossover"||key=="Courier"||key=="SUV"||key=="Estate";
                        (tall?remoteWagon:remoteCar).items.Add(place);
                    }
                }
            }
            // Include similar positions in each draw for frustum culling.
            foreach(var band in scenery)
                band.items.Sort((x,y)=>Cell(x.p).CompareTo(Cell(y.p)));
            center=Vector2.positiveInfinity;
            flow?.Dispose();
            vehicleView?.Dispose();
            vehicleView=null;
            flow=new Traffic(district);
            driver?.fleet.Connect(flow);
            locals?.Dispose();
            locals=new Residents(district);
            locals.AtLights(district.Data,flow);
            meadow?.Dispose();
            meadow=new Meadow(district,flow.OnPlatform);
        }

        static int Cell(Vector2 p) => Mathf.FloorToInt(p.y/48)*4096+Mathf.FloorToInt(p.x/48);

        void Refresh(Vector2 p,bool air)
        {
            center=p;
            oldFine=fine;
            oldAir=air;
            PropsVisible=0;
            foreach(var band in scenery)
            {
                var batch=band.batch;
                batch.Clear();
                float range=DesktopQuality.ViewRange(fine,air);
                float hi=band.end*range,lo=band.begin*range;
                if(!fine)
                {
                    // LOD thresholds remain continuous between matching near/far bins.
                    if (band.end==88 || band.end==92) hi*=.64f;
                    if (band.begin==88 || band.begin==92) lo*=.64f;
                }
                foreach(var item in band.items)
                {
                    float delta=(item.p-p).sqrMagnitude;
                    if(delta<hi*hi && delta>=lo*lo) batch.Add(item.matrix,item.color);
                }
                PropsVisible+=batch.Count;
            }
        }

        void SignalLamps(Material mat)
        {
            if(signals==null)return;
            bool changed=false;
            var items=signals.items;
            for(int i=0;i<items.Count;i++)
            {
                var item=items[i];
                var phase=flow.Lamps(item.p,Mathf.Abs(item.matrix.m22)<.7f);
                if(phase==item.color)continue;
                item.color=phase;
                items[i]=item;
                changed=true;
            }
            if(changed)
            {
                var batch=signals.batch;
                batch.Clear();
                float range=signals.end*DesktopQuality.ViewRange(fine,oldAir);
                foreach(var item in items)
                    if((item.p-center).sqrMagnitude<range*range)batch.Add(item.matrix,item.color);
            }
            signals.batch.Submit(mat);
        }

        #if UNITY_EDITOR
        void OnEnable()
        {
            RenderPipelineManager.beginContextRendering += EditPreview;
        }

        void EditPreview(ScriptableRenderContext context,List<Camera> cameras)
        {
            if(UnityEditor.EditorApplication.isUpdating || UnityEditor.EditorApplication.isCompiling)return;
            if(preview && !Application.IsPlaying(gameObject) && cameras.Count>0
               && cameras[0].cameraType!=CameraType.Preview) Draw(false);
        }
        #endif

        void LateUpdate()
        {
            if(Application.IsPlaying(gameObject)) Draw(true);
        }

        void Draw(bool playing)
        {
            if(!observer) observer=Camera.main;
            if(!observer) return;
            if(!district || district.Terrain==null || preparedTerrain!=district.Terrain || flow==null || fleetPrepared!=(Parked!=null)) Prepare();
            var loc=observer.transform.position;
            Vector2 p=Survey.Plan(loc);
            float clearance=loc.y-district.Terrain.Feet(p)-1.67f;
            bool air=clearance>30;
            if((center-p).sqrMagnitude>81 || fine!=oldFine || air!=oldAir) Refresh(p,air);
            var mat=district.surfaces;
            foreach(var band in scenery)if(band!=signals)band.batch.Submit(mat);
            courtyards?.Draw(loc,fine,mat);
            float dt=playing && !Frozen?Mathf.Min(.15f,Time.deltaTime):0;
            var parked=Parked;
            if(parked!=null)vehicleView??=new VehicleView(district);
            vehicleView?.Begin(clearance,fine,people,driver,p,playing && district.LampsOn);
            ParkedVisible=parked?.Draw(p,air,fine,mat,driver?.Motion??default,vehicleView)??0;
            flow.nearVehicles=vehicleView;
            flow.ShowPassengers=people && playing;
            flow.WalkersVisible=people;
            if(!traffic)flow.Hide();
            CarsVisible=traffic?flow.Draw(p,clearance,dt,mat):0;
            SignalLamps(mat);
            vehicleView?.Submit(mat);
            if(!people)locals.Hide();
            PeopleVisible=people?locals.Draw(p,clearance,dt,mat,fine,playing):0;
            GrassTufts=groundCover&&fine&&clearance<18?meadow.Draw(p,mat):0;
        }

        void OnDisable()
        {
            #if UNITY_EDITOR
            RenderPipelineManager.beginContextRendering -= EditPreview;
            reviewCars=null;
            #endif
            scenery.Clear();
            driver?.fleet.Connect(null);
            flow?.Dispose();
            flow=null;
            vehicleView?.Dispose();
            vehicleView=null;
            preparedTerrain=null;
            courtyards=null;
            locals?.Dispose();
            locals=null;
            meadow?.Dispose();
            meadow=null;
        }
    }
}
