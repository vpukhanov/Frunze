using UnityEngine;
using static UnityEngine.Mathf;

namespace Frunze
{
    // Presented by the same contextual action on keyboard, touch and controller.
    public enum Pickup { Ready, FlagDown, Stopping, GetCloser, Passengers }

    internal sealed partial class Traffic
    {
        const float StopRate=5.2f;
        Car requested;
        float releaseAt,stoppingDistance;

        public bool IsRequested(int index)=>requested!=null && requested.serial==index;
        public bool DoorClosing(int index)
        {
            var car=cars[index];
            return car.Servicing && car.Berth.opening>.012f;
        }
        public bool Exchanging(int index)
        {
            var car=cars[index];
            return car.Servicing && car.Berth.Busy;
        }

        public bool FlagDown(int index,Vector2 observer)
        {
            if(disposed || hidden || driver.HasValue || (uint)index>=(uint)cars.Count)return false;
            var v=cars[index];
            if(v.taken || v.Servicing || v.pass.Backing || (v.point-observer).sqrMagnitude>33*33)return false;
            // Stop parallel to the caller on the pavement. Where there is too
            // little road to do that, brake normally and wait just beyond them.
            float projected=Vector2.Dot(observer-v.point,v.axis);
            float required=v.speed*v.speed/(2*StopRate);
            float run=Max(required,projected);
            // A scheduled bus already approaching this platform serves it
            // before handing the wheel to the player.
            if(v.Berth!=null && v.remaining<36 && v.remaining<projected+9)
                run=v.remaining;
            Vector2 end=v.point+v.axis*run;
            var obstacles=journey?journey.Player?.Obstacles:null;
            if(obstacles!=null && !obstacles.Inside(end))return false;
            requested=v;
            stoppingDistance=run;
            releaseAt=elapsed+Max(13,run/Max(2,v.speed)+11);
            return true;
        }
    }
}
