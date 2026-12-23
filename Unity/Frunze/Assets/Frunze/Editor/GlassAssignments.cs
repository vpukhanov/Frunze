using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor.AssetImporters;
using UnityEngine;

namespace Frunze.Editor
{
    // Assign once per pane in the importer so the shader needs no search,
    // extra vertices or per-building draw calls. Source .frmesh files keep
    // Blender's original finish codes and remain editable without the atlas.
    sealed class GlassAssignments
    {
        struct Range
        {
            public int start,end,size,index;
        }

        readonly Dictionary<string,List<Range>> ranges=new();
        readonly bool shop;
        readonly int count;
        GlassAssignments(AssetImportContext ctx,string catalog)
        {
            shop=catalog=="Storefronts";
            string path=Path.GetDirectoryName(ctx.assetPath).Replace('\\','/')+"/GlassViews.csv";
            ctx.DependsOnSourceAsset(path);
            int n=0;
            foreach(string row in File.ReadLines(path))
            {
                if(row.StartsWith(shop?"Shop,":"Home,",StringComparison.Ordinal)){ n++;continue; }
                if(!row.StartsWith(catalog+",",StringComparison.Ordinal))continue;
                var v=row.Split(',');
                if(!ranges.TryGetValue(v[1],out var group)) ranges.Add(v[1],group=new List<Range>());
                group.Add(new Range {
                    start=int.Parse(v[2]),end=int.Parse(v[3]),size=int.Parse(v[4]),index=int.Parse(v[5])
                });
            }
            if(n<1 || n>(shop?32:64)) throw new InvalidDataException("Invalid reflection station count");
            count=n;
        }

        public static GlassAssignments Read(AssetImportContext ctx,string catalog) =>
            ctx.assetPath.StartsWith("Assets/Frunze/Architecture/",StringComparison.Ordinal)
            && (catalog=="Envelopes" || catalog=="Joinery" || catalog=="Storefronts")
                ? new GlassAssignments(ctx,catalog) : null;

        public void Apply(string key,Color32[] colors)
        {
            if(!ranges.TryGetValue(key,out var group))return;
            int last=0;
            foreach(Range r in group){
                if(colors.Length!=r.size || r.start<last || r.end>r.size || r.end<=r.start ||
                    r.index<0 || r.index>=count)
                    throw new InvalidDataException("Refresh tools/architecture/reflections.py for "+key);
                last=r.end;
                for(int j=r.start;j<r.end;j++){
                    int k=colors[j].a;
                    // 64+2*station+[residential,flat] or
                    // 64+3*station+[clear,dark,frosted] on the separate shop mesh.
                    if(shop && k>=51 && k<=53) colors[j].a=(byte)(64+3*r.index+k-51);
                    if(!shop && (k==12 || k==14)) colors[j].a=(byte)(64+2*r.index+(k==12?0:1));
                }
            }
        }
    }
}
