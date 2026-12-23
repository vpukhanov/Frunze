using UnityEngine;
using UnityEditor;
using UnityEngine.InputSystem;
using System.IO;
using System.Linq;

public static class InputBindings
{
    public static object Apply()
    {
        const string path="Assets/InputSystem_Actions.inputactions";
        var asset=InputActionAsset.FromJson(File.ReadAllText(path));
        try
        {
            var map=asset.FindActionMap("Player",true);
            var look=map.FindAction("Look",true);
            // A touch controlling the move stick must never rotate the view.
            for(int i=look.bindings.Count-1;i>=0;i--)
                if(look.bindings[i].path=="<Pointer>/delta")look.ChangeBinding(i).Erase();

            void Bind(InputAction action,string binding)
            {
                if(action.bindings.Any(x=>x.path==binding))return;
                action.AddBinding(binding,groups:binding.StartsWith("<Gamepad>")?"Gamepad":"Keyboard&Mouse");
            }
            void Buttons(string name,params string[] bindings)
            {
                var a=map.FindAction(name)??map.AddAction(name,InputActionType.Button,expectedControlLayout:"Button");
                foreach(var b in bindings)Bind(a,b);
            }
            var delta=map.FindAction("MouseLook")??map.AddAction("MouseLook",InputActionType.PassThrough,expectedControlLayout:"Vector2");
            Bind(delta,"<Mouse>/delta");
            Buttons("Jetpack","<Keyboard>/j","<Gamepad>/buttonNorth");
            Buttons("Lift","<Keyboard>/e","<Gamepad>/rightShoulder");
            Buttons("Descend","<Keyboard>/q","<Keyboard>/c","<Gamepad>/leftShoulder");
            Buttons("Sprint","<Keyboard>/rightShift","<Gamepad>/rightTrigger");
            Buttons("Map","<Keyboard>/m","<Gamepad>/buttonWest","<Gamepad>/select");
            Buttons("Transit","<Keyboard>/t","<Gamepad>/leftTrigger");
            Buttons("Buildings","<Keyboard>/b");
            Buttons("Compare","<Keyboard>/v","<Gamepad>/dpad/up");
            Buttons("Restart","<Keyboard>/r","<Gamepad>/dpad/down");
            Buttons("Pause","<Keyboard>/escape","<Gamepad>/start","<Gamepad>/buttonEast");
            Buttons("Pointer","<Keyboard>/tab");
            Buttons("Hide","<Keyboard>/h","<Gamepad>/rightStickPress");
            Buttons("Controls","<Keyboard>/slash","<Keyboard>/f1");
            Buttons("FullScreen","<Keyboard>/f");
            Buttons("Previous","<Keyboard>/leftBracket","<Gamepad>/dpad/left");
            Buttons("Next","<Keyboard>/rightBracket","<Gamepad>/dpad/right");
            Buttons("PitchUp","<Keyboard>/pageUp");
            Buttons("PitchDown","<Keyboard>/pageDown");
            // All input edits are serialized by the installed Input System package.
            var updated=asset.ToJson();
            if(File.ReadAllText(path)!=updated)
            {
                File.WriteAllText(path,updated);
                AssetDatabase.ImportAsset(path,ImportAssetOptions.ForceSynchronousImport);
            }
        }
        finally { UnityEngine.Object.DestroyImmediate(asset); }
        var inspect=AssetDatabase.LoadAssetAtPath<InputActionAsset>(path);
        return new { player=inspect.FindActionMap("Player").actions.Count,
                     ui=inspect.FindActionMap("UI").actions.Count,
                     mouse=inspect.FindAction("Player/MouseLook").bindings[0].path,
                     local=EditorBuildSettings.TryGetConfigObject<InputActionAsset>("com.unity.input.settings.actions",out var global) && global==inspect };
    }
}
