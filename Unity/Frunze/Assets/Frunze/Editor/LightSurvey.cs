using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
using Frunze.Architecture;

namespace Frunze.Editor
{
    // Sample the actual lamp faces. Cluster the triangles of one lens and the
    // individual letters of illuminated shop signs before saving the field.
    public static class LightSurvey
    {
        sealed class Cluster
        {
            public Vector3 centre;
            public int vertices;
            public bool sign;
        }

        public static int Bake(BuildingLight lighting)
        {
            var district=lighting.GetComponent<District>();
            district.ReadSurvey();
            var lights=new List<Vector4>();
            var seen=new List<Cluster>();
            var colors=new List<Color32>();
            var points=new List<Vector3>();
            var houses=district.GetComponentsInChildren<Address>(true);
            System.Array.Sort(houses,(a,b)=>a.wayId.CompareTo(b.wayId));
            foreach(var house in houses)
            {
                seen.Clear();
                foreach(var filter in house.GetComponentsInChildren<MeshFilter>())
                {
                    var renderer=filter.GetComponent<MeshRenderer>();
                    if(!renderer || renderer.sharedMaterial!=lighting.envelope || !filter.sharedMesh)continue;
                    var mesh=filter.sharedMesh;
                    mesh.GetColors(colors);
                    mesh.GetVertices(points);
                    for(int v=0;v<colors.Count;v++)
                    {
                        var tint=colors[v];
                        bool sign=tint.a==56;
                        if(!sign && (tint.a!=16 || tint.g<149 || tint.r<162))continue;
                        var world=filter.transform.TransformPoint(points[v]);
                        float radius=sign?2.36f:.57f;
                        Cluster group=null;
                        foreach(var entry in seen)
                        {
                            if(entry.sign!=sign || (world-entry.centre).sqrMagnitude>radius*radius)continue;
                            group=entry;
                            break;
                        }
                        if(group==null){group=new Cluster{sign=sign};seen.Add(group);}
                        group.centre+=(world-group.centre)/(++group.vertices);
                    }
                }
                foreach(var entry in seen)
                {
                    var p=Survey.Plan(entry.centre);
                    float h=entry.centre.y-district.Terrain.Ground(p);
                    if(h<1.85f || h>7.25f)continue;
                    // Entrances have a concentrated beam down to the step.
                    // A sign casts broader, weaker light onto the shopfront.
                    lights.Add(new Vector4(p.x,p.y,h,entry.sign?.53f:1.08f));
                }
            }
            lighting.fittings=lights.ToArray();
            EditorUtility.SetDirty(lighting);
            return lights.Count;
        }
    }
}
