using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using static UnityEngine.Mathf;

namespace Frunze
{
    /// <summary>One camera-local light field for every moving vehicle and
    /// the player. The rear camera reads the same texture. No additional
    /// realtime lights, shadow maps or per-car render targets.</summary>
    internal sealed class MotorLights : System.IDisposable
    {
        const int Size=288;
        const float Step=.625f,Span=Size*Step;
        static readonly int Beams=Shader.PropertyToID("_FrunzeBeams");
        static readonly int Window=Shader.PropertyToID("_FrunzeBeamWindow");
        struct LampPair
        {
            public Vector2 center,axis;
            public float half,width;
            public bool bus,player,braking,reverse;
        }
        readonly Color32[] data=new Color32[Size*Size];
        readonly Texture2D field;
        readonly Mesh optics;
        readonly Material lampGlass;
        readonly List<Vector3> vertices=new(960);
        readonly List<Color32> colors=new(960);
        readonly List<Vector2> uv=new(960);
        readonly List<Vector4> axis=new(960);
        readonly List<int> indices=new(1440);
        readonly List<LampPair> cars=new(64);
        readonly float[] limits=new float[9];
        readonly ObstacleMap obstructions;
        Vector2 focus,origin;
        public int Count=>cars.Count;

        public MotorLights()
        {
            var game=Object.FindAnyObjectByType<Journey>();
            obstructions=game?game.Player?.Obstacles:null;
            field=new Texture2D(Size,Size,TextureFormat.RGBA32,false,true) {
                name="Dipped beams and brake lights",hideFlags=HideFlags.DontSave,
                wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Bilinear
            };
            Shader.SetGlobalTexture(Beams,field);
            optics=new Mesh{name="Motor lamp lenses",hideFlags=HideFlags.DontSave};
            optics.MarkDynamic();
            lampGlass=new Material(Resources.Load<Shader>("Frunze/LampGlass")) {
                name="Vehicle lamps",hideFlags=HideFlags.DontSave
            };
        }

        public void Begin(Vector2 eye)
        {
            focus=eye;
            // Lock texels to the road. Camera rotation never moves the beam.
            origin=new Vector2(Floor(eye.x/Step)*Step,Floor(eye.y/Step)*Step)-Vector2.one*(Span*.5f);
            cars.Clear();
            vertices.Clear();colors.Clear();uv.Clear();axis.Clear();indices.Clear();
        }

        void Lens(Vector3 p,Vector2 direction,Color32 color,float radius)
        {
            int index=vertices.Count;
            for(int i=0;i<4;i++)
            {
                vertices.Add(p);colors.Add(color);
                uv.Add(new Vector2(i==1||i==2?1:-1,i>=2?1:-1));
                axis.Add(new Vector4(direction.x,direction.y,radius,0));
            }
            indices.Add(index);indices.Add(index+1);indices.Add(index+2);
            indices.Add(index);indices.Add(index+2);indices.Add(index+3);
        }

        public void Add(VehicleSpec spec,in Matrix4x4 pose,bool braking,bool reverse,bool player)
        {
            var east=(Vector3)pose.GetColumn(0);
            Vector2 forward=Survey.Plan(east).normalized;
            var center=Survey.Plan(pose.GetColumn(3));
            float distance=(center-focus).sqrMagnitude;
            if(distance>160*160 || spec.halfLength<1)return;
            bool bus=spec.Bus;
            if(distance<123*123)cars.Add(new LampPair{
                center=center,axis=forward,bus=bus,half=spec.halfLength*east.magnitude,
                width=spec.halfWidth*pose.GetColumn(2).magnitude,player=player,braking=braking,reverse=reverse
            });
            Color32 lamp=bus?new Color32(251,228,184,255):new Color32(217,232,255,255);
            Color32 red=braking?new Color32(255,52,31,255):new Color32(174,35,20,255);
            if(reverse)red=new Color32(244,219,193,255);
            float y=bus?.721f:spec.Belt*.78f;
            for(int sign=-1;sign<=1;sign+=2)
            {
                float z=(bus?.875f:spec.halfWidth*.73f)*sign;
                float nose=spec.halfLength+(bus?-.052f:.005f);
                Lens(pose.MultiplyPoint3x4(new Vector3(nose,y,z)),forward,lamp,.73f);
                Lens(pose.MultiplyPoint3x4(new Vector3(-spec.halfLength-.01f,bus?.955f:spec.Belt,z*1.055f)),-forward,red,braking?.62f:.413f);
            }
        }

        // Clip to nearby traffic, and fan a small set of rays into the collision
        // map for the player's car, which can leave the normal driving lanes.
        void Occlusion(int id,in LampPair source,Vector2 tip,Vector2 right)
        {
            for(int i=0;i<limits.Length;i++)limits[i]=29;
            for(int i=0;i<cars.Count;i++)
            {
                if(i==id)continue;
                var car=cars[i];
                var v=car.center-tip;
                float forward=Vector2.Dot(v,source.axis),side=Vector2.Dot(v,right);
                if(forward<0 || forward>34 || Abs(side)>12)continue;
                float c=Abs(Vector2.Dot(car.axis,source.axis)),s=Abs(Vector2.Dot(car.axis,right));
                float front=Max(0,forward-car.half*c-car.width*s);
                float width=car.width*c+car.half*s;
                for(int b=0;b<limits.Length;b++)
                {
                    float x=(b-4)*(.081f*front+.183f);
                    if(Abs(x-side)<width+.18f)limits[b]=Min(limits[b],front+1.25f);
                }
            }
            if(!source.player || obstructions==null)return;
            for(int i=0;i<limits.Length;i++)
            {
                for(float z=.645f;z<limits[i];z+=1.17f)
                {
                    Vector2 p=tip+source.axis*z+right*((i-4)*(.081f*z+.183f));
                    if(obstructions.Clear(p))continue;
                    limits[i]=Min(limits[i],z+1.4f);
                    break;
                }
            }
        }

        void Project(int id)
        {
            var car=cars[id];
            Vector2 front=car.axis,right=new(front.y,-front.x);
            Vector2 tip=car.center+car.half*front;
            Occlusion(id,car,tip,right);
            Vector2 a=tip-front*(car.half*2+3.5f),b=tip+front*29;
            Vector2 lo=(Vector2.Min(a,b)-Vector2.one*10-origin)/Step;
            Vector2 hi=(Vector2.Max(a,b)+Vector2.one*10-origin)/Step;
            int x0=Max(0,FloorToInt(lo.x)),y0=Max(0,FloorToInt(lo.y));
            int x1=Min(Size,CeilToInt(hi.x)),y1=Min(Size,CeilToInt(hi.y));
            for(int y=y0;y<y1;y++)
            for(int x=x0;x<x1;x++)
            {
                float u=origin.x+(x+.5f)*Step-tip.x,v=origin.y+(y+.5f)*Step-tip.y;
                float z=u*front.x+v*front.y,side=u*right.x+v*right.y;
                float width=Abs(side),rear=-z-2*car.half;
                int i=x+Size*y;
                if(z>-.35f && z<29)
                {
                    float half=.88f+.287f*z;
                    if(width>half+1.07f)continue;
                    float row=Clamp(side/(.183f+.081f*z)+4,0,7.999f);
                    int c=(int)row;
                    float limit=Lerp(limits[c],limits[c+1],row-c);
                    float falloff=Clamp01((limit-z)*.685f)*Clamp01((29-z)*.134f);
                    float radial=(width-car.width*.72f)/half;
                    float strength=Clamp01(1-radial*radial)*falloff*Clamp01((z+.125f)*1.06f);
                    strength*=1/(1+.0053f*z*z);
                    data[i].r=(byte)Min(255,data[i].r+RoundToInt(216*strength));
                }
                else if(rear>-.3f && rear<3.5f)
                {
                    float delta=width-car.width*.78f;
                    float reach=Clamp01(1-rear*.288f-delta*delta*.547f);
                    if(car.reverse)data[i].r=(byte)Max(data[i].r,RoundToInt(96*reach));
                    else data[i].g=(byte)Max(data[i].g,RoundToInt((car.braking?189:66)*reach));
                }
                else if(car.bus && width<1.98f && rear<0)
                {
                    // The lit bus interior follows the moving vehicle. The
                    // edge falls across the kerb under the saloon windows.
                    data[i].b=(byte)Max(data[i].b,RoundToInt(243*Clamp01((1.98f-width)*1.25f)));
                }
            }
        }
        public void Submit()
        {
            System.Array.Clear(data,0,data.Length);
            for(int i=0;i<cars.Count;i++)Project(i);
            field.SetPixelData(data,0);
            field.Apply(false,false);
            Shader.SetGlobalVector(Window,new Vector4(origin.x,origin.y,1f/Span,1));
            if(vertices.Count==0)return;
            optics.Clear();
            optics.SetVertices(vertices);
            optics.SetUVs(0,uv);optics.SetUVs(1,axis);
            optics.SetColors(colors);optics.SetTriangles(indices,0);
            var args=new RenderParams(lampGlass) {
                shadowCastingMode=ShadowCastingMode.Off,receiveShadows=false,
                lightProbeUsage=LightProbeUsage.Off,reflectionProbeUsage=ReflectionProbeUsage.Off,
                motionVectorMode=MotionVectorGenerationMode.ForceNoMotion,renderingLayerMask=1
            };
            Graphics.RenderMesh(args,optics,0,Matrix4x4.identity);
        }

        public void Dispose()
        {
            Shader.SetGlobalTexture(Beams,null);Shader.SetGlobalVector(Window,Vector4.zero);
            Object.Destroy(field);Object.Destroy(optics);Object.Destroy(lampGlass);
        }
    }
}
