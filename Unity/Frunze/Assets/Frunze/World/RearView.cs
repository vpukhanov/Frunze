using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Frunze
{
    internal sealed partial class VehicleView
    {
        // One wide rear camera feeds all three mirrors and the reverse screen.
        // On WebGL a texture must never be sampled from its active framebuffer.
        // Only publish a completed buffer, then render to the opposite one.
        static readonly int Rear=Shader.PropertyToID("_Rear"),RearOn=Shader.PropertyToID("_RearOn");
        static readonly int Guide=Shader.PropertyToID("_RearGuide");
        Camera reverseCamera;
        readonly RenderTexture[] buffers=new RenderTexture[2];
        int completed=-1;
        float nextFrame;
        RoadVehicle owner;
        bool failed;

        void CreateMirrors()
        {
            if(failed || reverseCamera)return;
            var holder=new GameObject("Rear observation"){hideFlags=HideFlags.HideAndDontSave};
            reverseCamera=holder.AddComponent<Camera>();
            reverseCamera.enabled=false;
            reverseCamera.depth=-12f;
            reverseCamera.clearFlags=CameraClearFlags.Skybox;
            reverseCamera.backgroundColor=new Color(.59f,.704f,.79f);
            reverseCamera.nearClipPlane=.12f;
            reverseCamera.farClipPlane=155;
            reverseCamera.fieldOfView=64;
            reverseCamera.cullingMask=~(1<<5);
            reverseCamera.allowHDR=reverseCamera.allowMSAA=false;
            var options=reverseCamera.GetUniversalAdditionalCameraData();
            options.renderShadows=options.renderPostProcessing=false;
            options.requiresColorOption=options.requiresDepthOption=CameraOverrideOption.Off;
            int height=DesktopQuality.Mac?320:160;
            for(int i=0;i<2;i++)
            {
                buffers[i]=new RenderTexture(3*height,height,24,RenderTextureFormat.Default){
                    name="Rear view "+i,hideFlags=HideFlags.HideAndDontSave,
                    antiAliasing=1,filterMode=FilterMode.Bilinear,wrapMode=TextureWrapMode.Clamp
                };
                if(!buffers[i].Create())
                {
                    failed=true;
                    ReleaseMirrors();
                    return;
                }
            }
            RenderPipelineManager.endCameraRendering+=Rendered;
        }

        void Rendered(ScriptableRenderContext context,Camera camera)
        {
            if(camera==reverseCamera && owner!=null)
                completed=camera.targetTexture==buffers[0]?0:1;
        }

        void Mirrors(Driving drive,bool fine)
        {
            RoadVehicle seat=drive!=null && drive.Active && drive.Cabin?drive.fleet.seat:null;
            if(reverseCamera)reverseCamera.enabled=false;
            if(seat!=owner)
            {
                owner=seat;
                completed=-1;
                nextFrame=0;
                paint.SetTexture(Rear,Texture2D.blackTexture);
            }
            if(seat==null || failed)
            {
                paint.SetFloat(RearOn,0);
                return;
            }
            CreateMirrors();
            if(!reverseCamera)return;
            if(completed!=-1)paint.SetTexture(Rear,buffers[completed]);
            bool backing=drive.Gear<0;
            paint.SetFloat(RearOn,completed<0?0:backing?2:1);
            if(backing)paint.SetVector(Guide,drive.RearGuide);
            float now=Time.unscaledTime;
            if(now<nextFrame)return;
            // Cap the extra draw rate and disable it entirely outside the cab.
            nextFrame=now+(DesktopQuality.Mac && fine ? (backing?.032f:.048f)
                :backing?(fine?.064f:.1f):fine?.1f:.167f);
            Vector3 p=seat.matrix.MultiplyPoint3x4(new Vector3(
                -seat.spec.halfLength-.068f,seat.spec.Bus?2.123f:seat.spec.height*.807f,0));
            reverseCamera.transform.SetPositionAndRotation(p,seat.matrix.rotation*Quaternion.Euler(10,-90,0));
            reverseCamera.targetTexture=buffers[completed==0?1:0];
            reverseCamera.aspect=3;
            reverseCamera.enabled=true;
        }

        void ReleaseMirrors()
        {
            RenderPipelineManager.endCameraRendering-=Rendered;
            if(reverseCamera)
            {
                reverseCamera.enabled=false;
                reverseCamera.targetTexture=null;
                Object.Destroy(reverseCamera.gameObject);
            }
            foreach(var t in buffers)
                if(t){t.Release();Object.Destroy(t);}
        }
    }
}
