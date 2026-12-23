using System;
using UnityEngine;
using UnityEditor;
using Frunze;

// Reproduce the terrain import performed during a boundary update. No asset edits.
public static class SurveyReloadTest
{
    public static object Run()
    {
        if(Application.isPlaying)throw new InvalidOperationException("Edit mode only");
        var d=UnityEngine.Object.FindAnyObjectByType<District>();
        d.ReadSurvey();
        var was=d.Terrain;
        var spot=new Vector2(389.75f,-157.92f);
        float before=was.Feet(spot);
        string source=AssetDatabase.GetAssetPath(d.field);
        AssetDatabase.ImportAsset(source, ImportAssetOptions.ForceSynchronousImport|ImportAssetOptions.ForceUpdate);
        d.ReadSurvey();
        if(d.Terrain==was)throw new InvalidOperationException("Pavement was not rebuilt");
        var after=d.Terrain.Feet(spot);
        if(Mathf.Abs(before-after)>.0001f)throw new InvalidOperationException("Survey changed after reimport");
        SceneView.RepaintAll();
        return new {source,before,after,groups=d.Data.groups.Length,stops=d.Data.landmarks.Length};
    }
}
