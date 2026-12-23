using System;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using Unity.Cinemachine;
using UnityEngine.InputSystem;
using Frunze;

public static class PlayerRig
{
    static T Ensure<T>(GameObject g)where T:Component => g.TryGetComponent<T>(out var c)?c:g.AddComponent<T>();
    static GameObject Create(string name, Transform parent=null)
    {
        var t=parent?parent.Find(name):GameObject.Find(name)?.transform;
        if(t)return t.gameObject;
        var go=new GameObject(name);
        go.transform.SetParent(parent,false);
        return go;
    }

    public static object Apply()
    {
        var scene=SceneManager.GetActiveScene();
        if(scene.path!="Assets/Scenes/Frunze.unity" || EditorApplication.isPlaying)
            throw new InvalidOperationException("Open the Frunze scene in Edit mode.");
        var district=UnityEngine.Object.FindAnyObjectByType<District>();
        district.ReadSurvey();
        var street=Ensure<StreetLife>(district.gameObject);
        var camera=Camera.main;
        street.observer=camera;
        var root=Create("Exploration");
        var rig=Create("First person",root.transform);
        var eyes=Create("Eye line",root.transform).transform;
        var arrival=district.Data.landmarks[0];
        eyes.SetPositionAndRotation(Survey.World(arrival.Point,district.Terrain.Feet(arrival.Point)+Explorer.EyeLevel),
            Quaternion.Euler(-arrival.pitch,arrival.heading,0));
        rig.transform.SetPositionAndRotation(eyes.position,eyes.rotation);
        var brain=Ensure<CinemachineBrain>(camera.gameObject);
        brain.UpdateMethod=CinemachineBrain.UpdateMethods.LateUpdate;
        brain.DefaultBlend=new CinemachineBlendDefinition(CinemachineBlendDefinition.Styles.Cut,0);
        var lens=Ensure<CinemachineCamera>(rig);
        lens.Follow=eyes;
        lens.Lens.FieldOfView=66;
        lens.Lens.NearClipPlane=.067f;
        lens.Lens.FarClipPlane=1430;
        Ensure<CinemachineHardLockToTarget>(rig).Damping=0;
        Ensure<CinemachineRotateWithFollowTarget>(rig).Damping=0;
        var game=Ensure<Journey>(root);
        game.district=district;
        game.street=street;
        game.eyes=eyes;
        game.lens=lens;
        game.vista=new Vector3(182,24,-121);
        game.bearing=new Vector2(347,-7);
        game.vistaFov=49;
        var input=Ensure<ExplorerInput>(root);
        input.actions=AssetDatabase.LoadAssetAtPath<InputActionAsset>("Assets/InputSystem_Actions.inputactions");
        if(!input.actions)throw new Exception("Project-wide actions unavailable");
        foreach(var item in new UnityEngine.Object[]{street,brain,lens,game,input})EditorUtility.SetDirty(item);
        EditorSceneManager.MarkSceneDirty(scene);
        EditorSceneManager.SaveScene(scene);
        return new{camera=camera.name,controller=lens.name,maps=input.actions.actionMaps.Count,
                   input=input.actions.name,rig=lens.Follow.name,colliders=district.GetComponentsInChildren<MeshCollider>().Length};
    }
}
