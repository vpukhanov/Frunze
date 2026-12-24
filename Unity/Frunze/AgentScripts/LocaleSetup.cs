// Use LocaleSetup.Apply before rebuilding the authored HUD with HudBuilder.Apply.
// Unity 6.7's built-in resource tables are included with the player, including file:// Web.
using System;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
using Unity.Localization;
using Unity.Localization.Editor;

public static class LocaleSetup
{
    const string Folder="Assets/Localization", Collection="Frunze";
    public static object Apply()
    {
        if(EditorApplication.isPlaying)throw new InvalidOperationException("Use Edit mode.");
        var rows=File.ReadAllLines("AgentScripts/Frunze.tsv").Skip(1)
            .Where(l=>l.Length>0).Select(l=>l.Replace("\\n","\n").Split('\t')).ToList();
        var keys=new HashSet<string>(StringComparer.Ordinal);
        var originals=new HashSet<string>(StringComparer.Ordinal);
        foreach(var row in rows)
        {
            if(row.Length!=4 || row.Any(string.IsNullOrWhiteSpace) ||
                !keys.Add(row[0]) || !originals.Add(row[1]))
                throw new InvalidDataException("Missing or repeated text at "+row[0]);
            string Slots(string text)=>string.Join("|",Regex.Matches(text,@"\{\d+[^}]*\}")
                .Cast<Match>().Select(m=>m.Value).OrderBy(v=>v));
            if(Slots(row[1])!=Slots(row[2]))throw new InvalidDataException("Changed placeholders in "+row[0]);
        }
        if(rows.Count==0)throw new InvalidDataException("Empty translation catalog.");
        if(!AssetDatabase.IsValidFolder(Folder))AssetDatabase.CreateFolder("Assets","Localization");
        var settings=LocalizationEditorSettings.ActiveSettings;
        if(!settings)
        {
            var matches=AssetDatabase.FindAssets("t:LocalizationSettings",new[]{"Assets"});
            if(matches.Length>1)throw new InvalidOperationException("Select an active localization settings asset.");
            if(matches.Length==1)settings=AssetDatabase.LoadAssetAtPath<LocalizationSettings>(AssetDatabase.GUIDToAssetPath(matches[0]));
            if(!settings)
            {
                settings=ScriptableObject.CreateInstance<LocalizationSettings>();
                AssetDatabase.CreateAsset(settings,Folder+"/Frunze Settings.asset");
            }
            LocalizationEditorSettings.ActiveSettings=settings;
        }
        Locale Add(string code,string name)
        {
            var found=settings.GetLocale(code);
            if(found!=null)return found;
            var locale=new Locale(code,name);
            settings.AddLocale(locale);
            return locale;
        }
        var ru=Add("ru","Русский");
        var en=Add("en","English");
        settings.ProjectLocale=ru;
        settings.StartupSelectors.Clear();
        settings.StartupSelectors.Add(new SpecificLocaleSelector{LocaleId=ru.Identifier});
        LocalizationSettings.PreferredLoading=LoadingPreference.Synchronous;
        LocalizationSettings.SelectedLocale=ru;
        EditorUtility.SetDirty(settings);
        AssetDatabase.SaveAssets();
        var catalog=LocalizationEditorSettings.GetCollections().FirstOrDefault(c=>c.TableCollectionName==Collection)
                    ??LocalizationEditorSettings.CreateCollection(Folder,Collection);
        if(!catalog)throw new InvalidOperationException("Could not register the local resource tables.");
        foreach(var locale in new[]{en,ru})
        {
            var t=catalog.GetTable(locale.Identifier)??LocalizationEditorSettings.AddTable(catalog,locale);
            foreach(var row in rows)
            {
                t.AddStringEntry(row[0],locale==en?row[1]:row[2],false);
                if(locale!=en)continue;
                var meta=catalog.SharedData.GetEntry(row[0]).Metadata;
                var comment=meta.Entries.OfType<Comment>().FirstOrDefault();
                if(comment==null)meta.AddMetadata(new Comment{CommentText=row[3]});
                else comment.CommentText=row[3];
            }
            EditorUtility.SetDirty(t);
        }
        EditorUtility.SetDirty(catalog.SharedData);
        EditorUtility.SetDirty(catalog);
        EditorUtility.SetDirty(settings);
        AssetDatabase.SaveAssets();
        return new{locales=settings.AvailableLocales.Select(l=>l.Code).ToArray(),
            active=LocalizationSettings.SelectedLocale.Code,catalog=catalog.TableCollectionName,
            rows=rows.Count,provider=catalog.ProviderId,tableCount=catalog.Tables.Count};
    }
}
