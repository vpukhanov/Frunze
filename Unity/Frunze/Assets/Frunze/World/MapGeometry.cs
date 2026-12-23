using UnityEngine;

namespace Frunze
{
    public static class MapGeometry
    {
        public static bool Inside(Vector2 p, Vector2[] ring)
        {
            bool inside=false;
            for(int i=0,j=ring.Length-1;i<ring.Length;j=i++)
            {
                Vector2 a=ring[i],b=ring[j];
                if ((a.y>p.y)!=(b.y>p.y) && p.x < a.x+(b.x-a.x)*(p.y-a.y)/(b.y-a.y))
                    inside=!inside;
            }
            return inside;
        }

        public static Vector2 DistanceVector(Vector2 p,Vector2 a,Vector2 b)
        {
            var edge=b-a;
            float length=edge.sqrMagnitude;
            return p-a-edge*(length>0 ? Mathf.Clamp01(Vector2.Dot(p-a,edge)/length) : 0);
        }
    }
}
