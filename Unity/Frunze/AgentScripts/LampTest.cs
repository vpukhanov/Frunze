using Frunze;
using Frunze.Architecture;
using UnityEngine;
using UnityEditor;
using System;
using System.Linq;
using UnityEditor.SceneManagement;

public static class LampTest
{
    public static object Bake()
    {
        var b=UnityEngine.Object.FindAnyObjectByType<BuildingLight>();
        if(Application.isPlaying || b==null || b.gameObject.scene.name!="Frunze")
            throw new InvalidOperationException("Open the district in Edit mode.");
        int count=Frunze.Editor.LightSurvey.Bake(b);
        if(count<=0)throw new InvalidOperationException("No lamps found.");
        EditorSceneManager.MarkSceneDirty(b.gameObject.scene);
        int doors=b.fittings.Count(p=>p.w>1);
        return new{count,doors,signs=count-doors};
    }
}
