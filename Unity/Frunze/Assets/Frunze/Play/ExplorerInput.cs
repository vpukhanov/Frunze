using UnityEngine;
using UnityEngine.InputSystem;

namespace Frunze
{
    [RequireComponent(typeof(Journey))]
    public sealed class ExplorerInput : MonoBehaviour
    {
        public InputActionAsset actions;
        Journey game;
        InputActionMap player;

        void OnEnable()
        {
            game=GetComponent<Journey>();
            player=actions.FindActionMap("Player",true);
            foreach(var action in player.actions)
            {
                action.performed+=Read;
                action.canceled+=Read;
            }
            player.Enable();
        }
        void OnDisable()
        {
            if(player==null)return;
            foreach(var action in player.actions)
            {
                action.performed-=Read;
                action.canceled-=Read;
            }
            if(game)game.ResetControls();
        }
        void Read(InputAction.CallbackContext ctx)
        {
            if(game.Player==null)return;
            bool press=ctx.performed;
            var action=ctx.action.name;
            // Clicks go through uGUI exclusively. The gameplay map only
            // consumes locomotion while the walk has focus.
            if(game.Exploring)
            {
                switch(action)
                {
                    case "Move":game.Move=ctx.ReadValue<Vector2>();return;
                    case "Look":game.Axis=ctx.ReadValue<Vector2>();return;
                    case "MouseLook":
                        if(game.MouseCaptured)game.MouseDelta=ctx.ReadValue<Vector2>();
                        return;
                    case "Sprint":game.Sprint=press;return;
                    case "Jump":
                        game.JumpHeld=press;
                        if(press)game.Jump();
                        return;
                    case "Lift":
                        if(game.Player.Flight!=Pack.Off)game.Up=press;
                        else if(press)game.Interact();
                        if(!press)game.Up=false;
                        return;
                    case "Descend":
                        if(game.Riding)
                        {
                            if(press && ctx.control.name=="c")game.Trip.SwitchSeat();
                        }
                        else if(game.Driving)
                        {
                            if(press) {
                                if(ctx.control.name=="c")game.Drive.ToggleCamera();
                                else game.Drive.Horn();
                            }
                        }
                        else game.Down=press;
                        return;
                    case "PitchUp":game.Tilt=press?1:0;return;
                    case "PitchDown":game.Tilt=press?-1:0;return;
                }
            }
            if(!press || game.JustChanged)return;
            switch(action)
            {
                case "Pause":game.Back();break;
                case "Pointer":game.TogglePointer();break;
                case "FullScreen":game.FullScreen();break;
                case "Hide":game.ToggleClean();break;
                case "Restart":
                    if(game.Exploring)
                    {
                        if(game.Riding)game.Trip.Return();
                        else if(game.Driving)game.Drive.Recover();
                        else game.Restart();
                    }
                    break;
                case "Transit":game.ContextAction();break;
                case "Jetpack":
                    if(game.Exploring && game.Driving)game.Drive.ToggleCamera();
                    else game.TogglePack();
                    break;
                case "Map":if(game.Exploring || game.State==Page.Map || game.State==Page.Welcome)game.Show(Page.Map);break;
                case "Buildings":game.BuildingTour();break;
                case "Compare":if(game.Exploring || game.State==Page.Compare)game.Show(Page.Compare);break;
                case "Controls":if(game.Exploring || game.State==Page.Controls || game.State==Page.Welcome)game.Show(Page.Controls);break;
                case "Previous":if(game.Exploring || ctx.control.device is Keyboard)game.Index(-1);break;
                case "Next":if(game.Exploring || ctx.control.device is Keyboard)game.Index(1);break;
            }
        }
    }
}
