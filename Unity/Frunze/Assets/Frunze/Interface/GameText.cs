using System;
using System.Collections.Generic;
using System.Globalization;
using TMPro;
using Unity.Localization;
using UnityEngine;

namespace Frunze
{
    /// <summary>One local resource collection. The survey, vehicle and route
    /// identifiers stay invariant, even while the player changes languages.</summary>
    [Unity.Scripting.LifecycleManagement.NoAutoStaticsCleanup] // Load resets the cache on every HUD startup.
    public static class GameText
    {
        const string Collection="Frunze";
        static readonly Dictionary<string,string> phrases=new(StringComparer.Ordinal);
        static readonly Dictionary<string,string> keys=new(StringComparer.Ordinal);
        static ResourceTable table;
        static NumberFormatInfo numbers;

        public static string Code=>LocalizationSettings.SelectedLocale.Code;
        public static void Select(string code)=>
            LocalizationSettings.SelectedLocale=LocalizationSettings.Instance.GetLocale(code);

        // Called once during HUD authoring, then at startup and on locale changes.
        // Use direct references, so Play, Web and the offline player have identical tables.
        public static void Load()
        {
            var db=LocalizationSettings.ResourceDatabase;
            var source=db.GetTable(Collection,LocalizationSettings.Instance.GetLocale("en"));
            table=db.GetTable(Collection);
            phrases.Clear();
            keys.Clear();
            foreach(var row in source.SharedData.Entries)
            {
                var original=source.GetEntry<IStringEntry>(row.Id).Value;
                var translated=table.GetEntry<IStringEntry>(row.Id)?.Value;
                keys.Add(original,row.Key);
                phrases.Add(original,string.IsNullOrEmpty(translated)?original:translated);
            }
            numbers=(NumberFormatInfo)CultureInfo.InvariantCulture.NumberFormat.Clone();
            if(Code=="ru")numbers.NumberDecimalSeparator=",";
        }

        // Use the stable Unity key on authored labels. Index dynamic source phrases
        // by their exact English value. Never match substrings of a proper name.
        [Serializable]
        public struct Caption
        {
            public TMP_Text label;
            public string key;
            public void Refresh()=>label.text=table.GetEntry<IStringEntry>(key).Value;
        }

        public static void Bind(List<Caption> list,TMP_Text label,string source)
        {
            label.text=Text(source);
            if(source!=null && keys.TryGetValue(source,out var key))list.Add(new Caption{label=label,key=key});
        }

        public static string Text(string original)=>
            original!=null && phrases.TryGetValue(original,out var value)?value:original;

        public static string Format(string original,object a)=>string.Format(numbers,Text(original),a);
        public static string Format(string original,object a,object b)=>string.Format(numbers,Text(original),a,b);

        // TMP's numeric formatter uses a period in every locale. Split whole
        // and fractional parts so the decimal separator lives in the table.
        public static void Tenths(TMP_Text label,string format,float value,bool truncate=false)
        {
            int n=truncate?Mathf.FloorToInt(value*10):Mathf.RoundToInt(value*10);
            label.SetText(Text(format),n/10,n%10);
        }
    }
}
