using UnityEditor;
using UnityEngine;
using System;
using System.IO;

// Only this project's player settings. No account or Editor preferences.
public static class LocalPlayerSettings
{
    public static object Apply()
    {
        if(EditorApplication.isPlaying)throw new InvalidOperationException("Use Edit mode");
        if(!string.IsNullOrEmpty(Application.cloudProjectId))throw new InvalidOperationException("Unexpected cloud project ID");
        UnityEditor.Analytics.AnalyticsSettings.initializeOnStartup=false;
        var asset=AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/ProjectSettings.asset")[0];
        var settings=new SerializedObject(asset);
        settings.Update();
        var submit=settings.FindProperty("submitAnalytics");
        if(submit==null)throw new InvalidOperationException("Missing analytics flag");
        submit.boolValue=false;
        settings.ApplyModifiedPropertiesWithoutUndo();
        AssetDatabase.SaveAssets();
        return new {cloud=Application.cloudProjectId, submit=submit.boolValue,
            onStartup=UnityEditor.Analytics.AnalyticsSettings.initializeOnStartup,
            saved=File.ReadAllText("ProjectSettings/ProjectSettings.asset").Contains("submitAnalytics: 0")};
    }
}
