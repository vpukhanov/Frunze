// Author the Frunze canvas in Edit mode. Every control remains an ordinary,
// editable uGUI object. This builder only regenerates its own named canvas.
using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.UI;
using UnityEngine.InputSystem.OnScreen;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine.SceneManagement;
using TMPro;
using Frunze;
using Object=UnityEngine.Object;
using Image=UnityEngine.UI.Image;
using Button=UnityEngine.UI.Button;
using Slider=UnityEngine.UI.Slider;
using Cmd=Frunze.Command;

public static class HudBuilder
{
    const string folder="Assets/Frunze/";
    const string title="Frunze • Interface";
    static readonly Vector2 TL=new Vector2(0,1), TR=Vector2.one, BL=Vector2.zero, BR=new Vector2(1,0),
        C=new Vector2(.5f,.5f), TC=new Vector2(.5f,1), BC=new Vector2(.5f,0), CL=new Vector2(0,.5f), CR=new Vector2(1,.5f);
    static int theme;
    static FrunzeHud ui;
    static Journey game;
    static Dictionary<string,Sprite> icons;
    static TMP_FontAsset bold,body,mono;
    static Color ink,card,pale,gold,inset,white,stroke,muted,glass;
    static readonly List<Image> sounds=new List<Image>();
    const TextAlignmentOptions L=TextAlignmentOptions.MidlineLeft, M=TextAlignmentOptions.Midline, R=TextAlignmentOptions.MidlineRight;

    static T Load<T>(string file)where T:Object
    {
        var a=AssetDatabase.LoadAssetAtPath<T>(folder+file);
        if(!a)throw new InvalidOperationException("Missing asset "+file);
        return a;
    }
    static T Add<T>(GameObject node)where T:Component => node.TryGetComponent<T>(out var t)?t:node.AddComponent<T>();
    static T Add<T>(Component node)where T:Component => Add<T>(node.gameObject);
    static Color Hex(string rgb,float alpha=1)
    {
        if(!ColorUtility.TryParseHtmlString("#"+rgb,out var c))throw new ArgumentException(rgb);
        c.a=alpha;return c;
    }
    static void Palette(int style)
    {
        theme=style;
        bool basic=theme==0;
        ink=Hex(basic?"1C2325":"10181B");
        card=Hex(basic?"20272B":"151F23",.985f);
        inset=Hex(basic?"344045":"263337");
        pale=Hex("DCE5E4");
        white=Hex("FCFCF7");
        gold=Hex(basic?"EDD5A0":"FFC15A");
        muted=Hex(basic?"CED3D6":"A6B9BA");
        glass=Hex(basic?"172125":"0B151B",basic?.95f:.89f);
        stroke=Hex("FFFFFF",.135f);
        bold=Load<TMP_FontAsset>("Fonts/ManropeBold SDF.asset");
        body=Load<TMP_FontAsset>("Fonts/ManropeText SDF.asset");
        mono=Load<TMP_FontAsset>("Fonts/PlexMono SDF.asset");
        icons=new Dictionary<string,Sprite>();
        sounds.Clear();
    }
    static Sprite Sprite(string id)
    {
        if(!icons.TryGetValue(id,out var s))icons[id]=s=Load<Sprite>("Interface/Glyphs/"+id+".png");
        return s;
    }
    static RectTransform Anchor(Transform parent,string name,Vector2 anchor,Vector2 pivot,float x,float y,float w,float h)
    {
        var t=new GameObject(name,typeof(RectTransform)).GetComponent<RectTransform>();
        if(parent)t.SetParent(parent,false);
        t.anchorMin=t.anchorMax=anchor;t.pivot=pivot;
        t.sizeDelta=new Vector2(w,h);
        t.anchoredPosition=new Vector2(x,y);
        return t;
    }
    static RectTransform Box(Transform p,string name,float x,float y,float w,float h) => Anchor(p,name,TL,C,x+w*.5f,-y-h*.5f,w,h);
    static RectTransform Fill(Transform p,string name)
    {
        var t=Anchor(p,name,BL,C,0,0,0,0);
        Stretch(t);
        return t;
    }
    static void Stretch(RectTransform t)
    {
        t.anchorMin=BL;t.anchorMax=TR;
        t.offsetMin=t.offsetMax=Vector2.zero;
    }
    static Image Art(RectTransform rect,Color color,string key=null,bool raycast=false)
    {
        var image=Add<Image>(rect);
        image.color=color;
        image.raycastTarget=raycast;
        if(key!=null)
        {
            bool round=key=="card"||key=="small"||key=="chip"||key=="pill";
            if(!(round&&theme==0))image.sprite=Sprite(key);
            if(round&&theme>0)
            {
                image.type=Image.Type.Sliced;
                image.pixelsPerUnitMultiplier=2;
            }
        }
        return image;
    }
    static Image Icon(Transform p,string key,float x,float y,float size,Color c)
        =>Art(Box(p,key,x,y,size,size),c,key);
    static Image Panel(Transform p,string name,float x,float y,float w,float h,Color c,string shape="small")
        =>Art(Box(p,name,x,y,w,h),c,shape);
    static TextMeshProUGUI Text(Transform p,string name,string value,float x,float y,float w,float h,float size,Color c,
        TMP_FontAsset font=null,TextAlignmentOptions align=L,float spacing=0)
    {
        var t=Box(p,name,x,y,w,h);
        var label=Add<TextMeshProUGUI>(t);
        label.font=font?font:body;
        label.fontSize=theme>0 && size<20?size+1:size;
        label.color=c;
        label.alignment=align;
        label.textWrappingMode=TextWrappingModes.NoWrap;
        label.overflowMode=TextOverflowModes.Ellipsis;
        label.richText=false;
        label.characterSpacing=spacing;
        label.raycastTarget=false;
        // Fixed controls keep their target size. Longer labels can shrink within
        // the same region in either language, without clipping adjacent buttons.
        label.fontSizeMax=label.fontSize;
        label.fontSizeMin=label.fontSize*.77f;
        label.enableAutoSizing=true;
        GameText.Bind(ui.captions,label,value);
        return label;
    }
    static void Outline(TextMeshProUGUI t,float strength=1)
    {
        if(theme==0)return;
        var s=Add<Shadow>(t);
        s.useGraphicAlpha=true;
        s.effectColor=new Color(0,.014f,.02f,.78f);
        s.effectDistance=new Vector2(0,-1.55f*strength);
    }
    static HudButton Wire(RectTransform rect,Image surface,Cmd cmd,int code=0)
    {
        surface.raycastTarget=true;
        var bt=Add<Button>(rect);
        bt.targetGraphic=surface;
        var c=bt.colors;
        c.normalColor=Color.white;
        c.highlightedColor=new Color(1.12f,1.12f,1.12f);
        c.selectedColor=new Color(1.04f,1.04f,1.04f);
        c.pressedColor=new Color(.79f,.82f,.85f);
        c.fadeDuration=.08f;
        bt.colors=c;
        var u=Add<HudButton>(rect);u.command=cmd;u.value=code;u.plate=surface;
        return u;
    }
    static HudButton Control(Transform p,string name,Cmd cmd,float x,float y,float w,float h,string caption,string glyph=null,
        bool primary=false,int value=0,float size=21,bool left=false,Color? fill=null)
    {
        var rect=Box(p,name,x,y,w,h);
        var bg=Art(rect,fill??(primary?gold:inset),"small",true);
        var t=Wire(rect,bg,cmd,value);
        var fg=primary?ink:white;
        bool empty=string.IsNullOrEmpty(caption);
        float iconSize=empty?Mathf.Min(h*.51f,30):Mathf.Min(25,h*.52f);
        if(glyph!=null)t.icon=Icon(rect,glyph,empty?(w-iconSize)*.5f:17,(h-iconSize)*.5f,iconSize,fg);
        if(!empty)
        {
            float offset=glyph!=null?iconSize+28:left?18:8;
            t.label=Text(rect,"Label",caption,offset,0,w-offset-8,h,size,fg,bold,glyph!=null||left?L:M);
        }
        return t;
    }
    static Button Focus(HudButton b,Page page)
    {
        var bt=b.GetComponent<Button>();
        ui.focus[(int)page]=bt;
        return bt;
    }
    static void Key(Transform p,string text,float x,float y,float width=29,float h=28)
    {
        var bg=Panel(p,"Key "+text,x,y,width,h,Hex("FFFFFF",.137f),"chip");
        Text(bg.transform,"Key",text,0,0,width,h,15,white,mono,M);
    }
    static GameObject Child(Transform parent,string name)
    {
        var t=parent.Find(name); if(t)return t.gameObject;
        var go=new GameObject(name);go.transform.SetParent(parent,false);return go;
    }
    static AudioSource Source(Transform root,string channel,string clip=null)
    {
        var a=Add<AudioSource>(Child(root,channel));
        a.playOnAwake=false;
        a.spatialBlend=0;
        a.loop=clip!=null;
        if(clip!=null)a.clip=Load<AudioClip>("Survey/Audio/"+clip+".wav");
        return a;
    }
    static Soundscape Sound()
    {
        var node=Child(game.transform,"Street sound");
        var s=Add<Soundscape>(node);
        s.game=game;
        s.avenue=Source(node.transform,"Avenue","Avenue");
        s.jet=Source(node.transform,"Jetpack","Turbine");
        s.wind=Source(node.transform,"Airspeed","Wind");
        s.engine=Source(node.transform,"Engine","Engine");
        s.road=Source(node.transform,"Tyres","Road");
        s.shoes=Source(node.transform,"Footfalls");
        s.feedback=Source(node.transform,"Interface");
        s.steps=Enumerable.Range(1,6).Select(i=>Load<AudioClip>("Survey/Audio/Pavement"+i+".wav")).ToArray();
        s.click=Load<AudioClip>("Survey/Audio/Click.wav");
        s.pin=Load<AudioClip>("Survey/Audio/Mark.wav");
        s.arrival=Load<AudioClip>("Survey/Audio/Arrival.wav");
        s.travel=Load<AudioClip>("Survey/Audio/Start.wav");
        s.ignition=Load<AudioClip>("Survey/Audio/Ignition.wav");
        s.horn=Load<AudioClip>("Survey/Audio/Horn.wav");
        s.busHorn=Load<AudioClip>("Survey/Audio/BusHorn.wav");
        s.door=Load<AudioClip>("Survey/Audio/Door.wav");
        s.bump=Load<AudioClip>("Survey/Audio/Bump.wav");
        s.pressure=Load<AudioClip>("Survey/Audio/Pressure.wav");
        EditorUtility.SetDirty(s);
        return s;
    }

    static EventSystem Input()
    {
        var active=Object.FindObjectsByType<EventSystem>(FindObjectsInactive.Include);
        if(active.Length>1)throw new Exception("Multiple event systems in scene");
        var ev=active.Length==1?active[0]:new GameObject("EventSystem",typeof(EventSystem)).GetComponent<EventSystem>();
        var mod=Add<InputSystemUIInputModule>(ev);
        var asset=game.GetComponent<ExplorerInput>().actions;
        var all=AssetDatabase.LoadAllAssetsAtPath(AssetDatabase.GetAssetPath(asset)).OfType<InputActionReference>().ToArray();
        InputActionReference Ref(string key)=>all.First(x=>x.action!=null && x.action.id==asset.FindAction("UI/"+key,true).id);
        mod.actionsAsset=asset;
        mod.point=Ref("Point");
        mod.leftClick=Ref("Click");
        mod.middleClick=Ref("MiddleClick");
        mod.rightClick=Ref("RightClick");
        mod.scrollWheel=Ref("ScrollWheel");
        mod.move=Ref("Navigate");
        mod.cancel=Ref("Cancel");
        mod.submit=Ref("Submit");
        EditorUtility.SetDirty(mod);
        return ev;
    }

    static void Tall(Component item,float x,float y,float scale=1,float width=-1,float height=-1)
    {
        var rt=(RectTransform)item.transform;
        ui.layout.items.Add(new PortraitLayout.Item{target=rt,position=new Vector2(x,y),scale=scale,
            size=new Vector2(width<0?rt.sizeDelta.x:width,height<0?rt.sizeDelta.y:height)});
    }
    // Group siblings into one reflowable column without changing their normal positions.
    static RectTransform Column(RectTransform parent,string name,int first,float x,float y,float w,float h)
    {
        var col=Anchor(parent,name,TL,TL,x,-y,w,h);
        while(parent.GetChild(first)!=col)
        {
            var rect=(RectTransform)parent.GetChild(first);
            rect.SetParent(col,false);
            rect.anchoredPosition-=new Vector2(x,-y);
        }
        return col;
    }

    static void Welcome(RectTransform p)
    {
        var cover=Fill(p,"Left gradient");
        cover.anchorMax=new Vector2(.785f,1);
        Art(cover,Hex("061219",theme==0?.71f:.98f),"shade");
        var top=Anchor(p,"Controls",TR,TR,-44,-38,244,56);
        sounds.Add(Control(top,"Sound",Cmd.Audio,0,0,54,54,"","volume",fill:glass).icon);
        Control(top,"How to play",Cmd.Controls,63,0,54,54,"","help",fill:glass);
        Control(top,"Settings",Cmd.Settings,126,0,54,54,"","sliders",fill:glass);
        Control(top,"Full screen",Cmd.FullScreen,189,0,54,54,"","full",fill:glass);
        var deck=Anchor(p,"Title",CL,CL,84,4,640,404);
        Tall(cover,0,0,1,530);
        Tall(top,-54,-54,2.1f);
        Tall(deck,78,28,2.06f);
        var stamp=Panel(deck,"Emblem",0,9,53,53,gold,"small");
        Icon(stamp.transform,"skyline",8,8,37,ink);
        Text(deck,"Region","YAROSLAVL  /  RUSSIA",72,10,453,51,20,white,mono,L,3);
        Text(deck,"District","Frunze",-5,30,650,216,theme==0?114:143,white,bold,L,-4);
        Text(deck,"Subtitle","Walk, drive or fly through the district.",3,220,600,48,25,pale,body);
        var button=Control(deck,"Start",Cmd.Begin,2,312,272,72,"Start exploring",null,true,0,24,true);
        button.label.rectTransform.anchoredPosition+=new Vector2(10,0);
        Icon(button.transform,"arrow",217,21,30,ink);
        Focus(button,Page.Welcome);
        Control(deck,"District map",Cmd.Map,290,312,211,72,"District map","map",false,0,22,false,glass);
        Control(deck,"Drive",Cmd.FindCar,517,312,140,72,"Drive","car",false,0,22,false,glass);
        var footer=Anchor(p,"Survey credits",BL,BL,86,39,750,64);
        Tall(footer,80,71,1.78f);
        Text(footer,"Geography","57.5780° N   39.9130° E",0,0,680,30,18,pale,mono);
        Text(footer,"Attribution","Map data © OpenStreetMap contributors  ·  Elevation GEDTM30",0,33,720,28,15,muted);
    }

    static RectTransform Sheet(RectTransform p,string header,float w,float h,float slim=0,float height=0)
    {
        var sheet=Anchor(p,header,C,C,0,0,w,h);
        Art(sheet,card,"card",true);
        var title=Text(sheet,"Heading",header,36,22,w-128,58,35,white,bold,L,-1);
        var close=Control(sheet,"Close",Cmd.Back,w-80,23,50,50,"","close");
        var rule=Panel(sheet,"Rule",32,92,w-64,1,stroke,null);
        if(slim>0)
        {
            Tall(sheet,0,0,1,slim,height);
            Tall(title,36+(slim-128)*.5f,-51,1,slim-128);
            Tall(close,slim-55,-48);
            Tall(rule,slim*.5f,-92.5f,1,slim-64);
        }
        return sheet;
    }

    static void Pause(RectTransform p)
    {
        var sheet=ui.layout.pause=Sheet(p,"Paused",492,728);
        int offset=118;
        HudButton Item(string label,Cmd cmd,string icon,bool first=false)
        {
            var b=Control(sheet,label,cmd,32,offset,428,59,label,icon,first,0,21);
            offset+=72;
            return b;
        }
        Focus(Item("Continue",Cmd.Begin,"play",true),Page.Pause);
        Item("Find a car",Cmd.FindCar,"car");
        Item("District map",Cmd.Map,"map");
        Item("Controls",Cmd.Controls,"keyboard");
        Item("Settings",Cmd.Settings,"sliders");
        Item("Reset to the bus stop",Cmd.Restart,"reset");
        Item("Return to title",Cmd.Welcome,"back");
        ui.exitButton=Item("Quit game",Cmd.Quit,"exit").gameObject;
        ui.exitButton.SetActive(false);
    }

    static void Help(RectTransform p)
    {
        var panel=ui.layout.controls=Sheet(p,"Controls",1092,690);
        string[] headers={"Action","Keyboard & mouse","Gamepad"};
        float[] x={44,359,742};
        for(int i=0;i<3;i++)Text(panel,headers[i],headers[i].ToUpperInvariant(),x[i],105,305,32,17,gold,mono,L,2);
        string[] rows={
            "Move / drive|W A S D  /  arrows|Left stick",
            "Look around|Click street or drag|Right stick",
            "Run or boost|Hold Shift|Right trigger",
            "Jump / rise|Space  /  E in flight|A  /  right bumper",
            "Descend|Q  /  C|Left bumper",
            "Jetpack / land|J|Y",
            "Stop, enter or exit|E facing a vehicle|Right bumper",
            "Ride bus / leave queue|T at a shelter|Left trigger",
            "Brake / reverse|Space  /  hold S|A  /  stick down",
            "Camera, seat / horn|C  /  Q|Y  /  left bumper",
            "District map|M|X  /  View",
            "Street references|V|D-pad up",
            "Reset walk / vehicle|R|D-pad down",
            "Hide interface|H|Press right stick",
            "Menu / release mouse|Esc  /  Tab|Start  /  B"
        };
        for(int i=0;i<rows.Length;i++)
        {
            var fields=rows[i].Split('|');
            float y=144+i*29;
            if(i%2==0)Panel(panel,"Row "+i,32,y,1028,29,Hex("FFFFFF",.038f));
            for(int j=0;j<3;j++)Text(panel,fields[j],fields[j],x[j],y, j==1?361:311,29,18,j==0?white:pale,j==0?bold:body);
        }
        Text(panel,"Travel help","Hold the brake at a marked bus stop to board passengers.\nB   Building tour     [  ]   Previous or next view",44,592,798,60,18,muted);
        Focus(Control(panel,"Return",Cmd.Back,872,596,185,58,"Got it",null,true),Page.Controls);
    }

    static RawImage Plan(Transform parent,string name,float x,float y,float width,float height,float span)
    {
        var t=Box(parent,name,x,y,width,height);
        var img=Add<RawImage>(t);
        img.texture=game.district.map;
        img.uvRect=new Rect(.5f-span*.5f,.5f-span*.5f,span,span);
        img.raycastTarget=false;
        return img;
    }
    static PathInk Ink(Transform p,Color color)
    {
        var line=Add<PathInk>(Fill(p,"Route"));
        line.raycastTarget=false;
        line.color=color;
        return line;
    }
    static RectTransform Arrow(Transform parent,float size)
    {
        var stem=Anchor(parent,"Heading",C,C,0,0,size,size);
        Art(stem,ink,"disc");
        Icon(stem,"nav",size*.18f,size*.14f,size*.64f,gold);
        return stem;
    }
    static void Atlas(RectTransform p)
    {
        const float w=1180,h=750;
        var sheet=ui.layout.atlas=Sheet(p,"District map",w,h,666,1444);
        var hint=Text(sheet,"Map hint","Select a place or click inside the boundary.",344,27,559,50,19,muted);
        var data=game.district.Data;
        ui.clearRoute=Control(sheet,"Clear route",Cmd.Clear,914,24,169,48,"Clear route","close",false,0,17).gameObject;
        Tall(hint,0,0,0);
        Tall(ui.clearRoute.transform,464,-48);
        var img=ui.map=Plan(sheet,"Explore map",31,112,604,604,.875f);
        img.raycastTarget=true;
        Add<PlanInput>(img).hud=ui;
        Add<RectMask2D>(img);
        ui.line=Ink(img.transform,gold);
        ui.playerArrow=Arrow(img.transform,32);
        int stopColumn=sheet.childCount;
        ui.mapGroups=new[]{
            Control(sheet,"Landmarks",Cmd.MapGroup,662,112,237,44,"Landmarks","map",false,0,19),
            Control(sheet,"Outings",Cmd.MapGroup,907,112,237,44,"Courtyards & life","walk",false,1,19)
        };
        foreach(var tab in ui.mapGroups){tab.changeStyle=true;tab.pressScale=false;}
        var places=data.Destinations;
        ui.stops=new HudButton[places.Length];
        ui.pins=new HudButton[places.Length];
        for(int i=0;i<places.Length;i++)
        {
            var stop=places[i];
            var uv=FrunzeHud.MapPosition(img,stop.Point);
            int row=i<data.landmarks.Length?i:i-data.landmarks.Length;
            var b=ui.stops[i]=Control(sheet,stop.name,Cmd.Place,662,163+38*row,482,36,stop.name,stop.icon,false,i,19);
            b.changeStyle=true;
            b.pressScale=false;
            float sz=i<data.landmarks.Length?38:34;
            var n=ui.pins[i]=Control(img.transform,stop.name,Cmd.Place,302+uv.x-sz*.5f,302-uv.y-sz*.5f,sz,sz,"",stop.icon,false,i,18);
            if(i>=data.landmarks.Length){b.gameObject.SetActive(false);n.gameObject.SetActive(false);}
            n.plate.type=Image.Type.Simple;
            n.plate.sprite=Sprite("disc");
            n.pressScale=false;
            n.changeStyle=true;
        }
        ui.selection=Anchor(img.transform,"User pin",C,C,0,0,42,42);
        Art(ui.selection,gold,"disc");
        Icon(ui.selection,"pin",8,8,26,ink);
        ui.destination=Text(sheet,"Destination","Frunze Avenue",664,553,283,40,23,white,bold);
        ui.routeLabel=Text(sheet,"Distance","",950,555,194,38,15,gold,mono,R);
        ui.subline=Text(sheet,"Landmark","",665,596,472,37,18,muted);
        ui.routeAction=Control(sheet,"Plan walk",Cmd.Route,663,654,227,62,"Route here","route",false,0,20);
        ui.travelAction=Control(sheet,"Travel",Cmd.Travel,902,654,242,62,"Go here","nav",true,0,20);
        Focus(ui.stops[0],Page.Map);
        Tall(Column(sheet,"Destinations",stopColumn,662,112,482,604),65,-742,1.11f);
        var legend=Panel(img.transform,"Legend",11,537,282,56,glass);
        Text(legend.transform,"Area","PLAYABLE AREA",41,1,215,26,14,gold,mono);
        Panel(legend.transform,"Boundary",14,13,17,3,gold,null);
        Text(legend.transform,"Credit","© OpenStreetMap contributors",14,25,262,26,15,pale);
    }


    static void References(RectTransform p)
    {
        var panel=ui.layout.photos=Sheet(p,"Street references",1150,716,660,1360);
        var views=game.district.Data.views;
        ui.shots=new HudButton[views.Length];
        Tall(Text(panel,"Info","Choose a camera to compare with a dated panorama.",388,26,595,49,19,muted),0,0,0);
        for(int i=0;i<views.Length;i++)
        {
            int rows=(views.Length+1)/2;
            int j=i%rows,k=i/rows;
            var item=views[i];
            var b=ui.shots[i]=Control(panel,item.name,Cmd.SelectView,34+k*300,121+j*59,290,53,item.name,"camera",false,i,18);
            b.changeStyle=true;
            b.pressScale=false;
        }
        var previewColumn=panel.childCount;
        ui.sourcePlan=Plan(panel,"Viewpoint",660,121,454,314,.314f);
        ui.sourceArrow=Arrow(ui.sourcePlan.transform,46);
        ui.sourceTitle=Text(panel,"View",views[0].name,662,459,363,44,27,white,bold);
        ui.sourceNumber=Text(panel,"Index","01   /   "+views.Length,976,460,136,41,16,muted,mono,R);
        ui.sourceInfo=Text(panel,"Detail",views[0].detail,663,508,455,36,19,pale);
        ui.sourceCredit=Text(panel,"Provider","",663,550,457,34,17,gold,mono);
        Control(panel,"Open link",Cmd.Panorama,661,613,236,66,"Open panorama","external",false,0,19);
        Control(panel,"Set view",Cmd.View,910,613,204,66,"Go to view","camera",true,0,20);
        Tall(Column(panel,"Comparison",previewColumn,660,121,454,558),58,-655,1.19f);
        var note=Text(panel,"External link notice","Panoramas open online.",36,617,278,58,18,muted);
        var tour=Control(panel,"Building tour",Cmd.Buildings,322,616,302,60,"Building tour     B","camera",false,0,20);
        Tall(note,170,-610);
        Tall(tour,475,-610);
        Focus(ui.shots[0],Page.Compare);
    }

    static Slider Bar(Transform p,string name,float x,float y,float from,float to,float value,out TMP_Text result)
    {
        Text(p,name+" heading",name,x,y,289,36,20,white,bold);
        result=Text(p,"Value","",x+269,y,133,36,18,gold,mono,R);
        return Track(p,name,x,y+36,403,from,to,value);
    }
    static Slider Track(Transform p,string name,float x,float y,float width,float from,float to,float value)
    {
        var area=Box(p,name,x,y,width,48);
        Art(area,Color.clear,null,true);
        var slider=Add<Slider>(area);
        slider.minValue=from;
        slider.maxValue=to;
        Panel(area,"Track",10,20,width-20,8,Hex("3F5055"),"chip");
        var track=Box(area,"Range",10,20,width-20,8);
        var color=Art(Fill(track,"Fill"),gold,"chip");
        var line=Box(area,"Travel",10,11,width-20,26);
        var handle=Art(Anchor(line,"Handle",CL,C,0,0,26,0),white,"disc",true);
        slider.fillRect=color.rectTransform;
        slider.handleRect=handle.rectTransform;
        slider.targetGraphic=handle;
        slider.direction=Slider.Direction.LeftToRight;
        slider.SetValueWithoutNotify(value);
        return slider;
    }

    static void Settings(RectTransform p)
    {
        var sheet=ui.layout.settings=Sheet(p,"Settings",970,698,510,1210);
        int first=sheet.childCount;
        ui.worldGain=Bar(sheet,"Street ambience",42,129,0,1,.65f,out ui.worldValue);
        ui.effectGain=Bar(sheet,"Sound effects",42,235,0,1,.68f,out ui.effectValue);
        ui.lookGain=Bar(sheet,"Look sensitivity",42,341,.4f,2,1,out ui.lookValue);
        ui.angleGain=Bar(sheet,"Field of view",42,447,50,88,66,out ui.angleValue);
        Tall(Column(sheet,"Audio and camera",first,42,129,403,402),53,-118);
        first=sheet.childCount;
        Text(sheet,"Time of day","Time of day",504,117,137,43,20,white,bold);
        ui.localTime=Text(sheet,"Current time","",642,117,72,43,20,gold,mono,M);
        Control(sheet,"Auto cycle",Cmd.Cycle,729,117,196,43,"Day in 24 min",null,false,0,18).changeStyle=true;
        ui.timeSlider=Track(sheet,"Time slider",504,160,421,0,287,168);
        ui.timeSlider.wholeNumbers=true;
        string[] days={"Morning","Afternoon","Evening","Night"};
        for(int j=0;j<days.Length;j++)
            Control(sheet,days[j],Cmd.Light,504+j*107,208,100,47,days[j],null,false,j,18).changeStyle=true;
        Text(sheet,"Scenery","Street detail",504,264,420,38,20,white,bold);
        Control(sheet,"Balanced",Cmd.Quality,504,308,207,52,"Balanced",null,false,0,19).changeStyle=true;
        Control(sheet,"Detailed",Cmd.Quality,720,308,205,52,"Detailed",null,false,1,19).changeStyle=true;
        var commands=new[]{Cmd.Traffic,Cmd.People,Cmd.Motion,Cmd.Mini,Cmd.Touch};
        var labels=new[]{"Traffic","Pedestrians","Head motion","Minimap","Touch controls"};
        for(int j=0;j<5;j++)Control(sheet,labels[j],commands[j],504+216*(j%2),397+61*(j/2),j==4?421:207,51,labels[j],null,false,j,19).changeStyle=true;
        Tall(Column(sheet,"World settings",first,504,127,421,440),44,-542);
        var language=Text(sheet,"Language","Language",43,557,130,48,20,white,bold);
        Tall(language,103,-1011,1,112);
        for(int n=0;n<2;n++)
        {
            var label=n==0?"Русский":"English";
            var pick=Control(sheet,label,Cmd.Language,175+140*n,557,132,48,label,null,false,n,18);
            pick.changeStyle=true;
            Tall(pick,236+145*n,-1011);
        }
        var choice=Text(sheet,"Choice","Highlighted options are enabled.",43,619,587,44,18,muted);
        Tall(choice,256,-1071,1,420);
        var done=Control(sheet,"Return",Cmd.Back,725,594,200,63,"Done",null,true);
        Tall(done,255,-1140,1,200);
        Focus(done,Page.Settings);
    }

    static void TouchControl(RectTransform container,string label,string glyph,int x,int y,int size,string key,out Image icon,bool primary=false)
    {
        var bg=Panel(container,label,x,y,size,size,primary?gold:glass,"disc");
        bg.raycastTarget=true;
        var btn=Add<OnScreenButton>(bg);
        btn.controlPath="<Gamepad>/"+key;
        icon=Icon(bg.transform,glyph,size*.25f,size*.25f,size*.5f,primary?ink:white);
    }
    static void Touch(RectTransform p)
    {
        var panel=Fill(p,"Touch controls");
        ui.touchPad=panel.gameObject;
        var move=Anchor(panel,"Movement",BL,BL,65,48,206,206);
        Art(move,Hex("11191B",.44f),"disc");
        Art(Fill(move,"Stick perimeter"),Hex("ffffff",.55f),"rim");
        var stick=Panel(move,"Thumb",57,57,92,92,Hex("FFFFFF",.63f),"disc");
        stick.raycastTarget=true;
        var input=Add<OnScreenStick>(stick);
        input.movementRange=61;
        input.controlPath="<Gamepad>/leftStick";
        input.behaviour=OnScreenStick.Behaviour.RelativePositionWithStaticOrigin;
        var buttons=Anchor(panel,"Action pad",BR,BR,-46,40,352,252);
        ui.touchMove=move.gameObject;
        TouchControl(buttons,"Boost","run",17,141,100,"rightTrigger",out var run);
        ui.touchRun=run.transform.parent.gameObject;
        TouchControl(buttons,"Jump or ascend","jump",222,117,121,"buttonSouth",out var jump,true);
        ui.touchJump=jump;
        ui.upHint=Text(buttons,"Action","Jump",209,205,146,25,16,ink,bold,M);
        TouchControl(buttons,"Down","sink",122,139,94,"leftShoulder",out var down);
        ui.touchDown=down.transform.parent.gameObject;
        ui.touchDescend=down;
        var jet=Control(buttons,"Flight",Cmd.Jetpack,148,15,103,103,"","fly",false,0,20,false,glass);
        jet.plate.sprite=Sprite("disc");jet.plate.type=Image.Type.Simple;
        ui.touchJet=jet.icon;
    }

    static void MiniMap(RectTransform p)
    {
        var holder=Anchor(p,"Pocket map",BL,BL,34,32,202,202);
        var baseLayer=Art(holder,glass,"disc",true);
        var btn=Wire(holder,baseLayer,Cmd.Map);btn.pressScale=false;
        var mini=ui.mini=Add<PocketMap>(holder);
        mini.journey=game;
        var clip=mini.circle=Box(holder,"Map circle",6,6,190,190);
        Art(clip,white,"disc");
        Add<Mask>(clip).showMaskGraphic=false;
        mini.dial=Fill(clip,"Pivot");
        mini.paper=Plan(mini.dial,"Street plan",-10,-10,210,210,.158f);
        mini.route=Ink(mini.dial,gold);
        mini.busStop=Anchor(mini.dial,"Next stop",C,C,0,0,30,30);
        Art(mini.busStop,gold,"disc");
        Art(Anchor(mini.busStop,"Bus",C,C,0,0,20,20),ink,"bus");
        mini.busStop.gameObject.SetActive(false);
        mini.destination=Anchor(mini.dial,"Destination",C,C,0,0,17,17);
        Art(mini.destination,gold,"disc");
        mini.north=Anchor(mini.dial,"North",C,C,0,76,31,31);
        Art(mini.north,glass,"disc");
        Text(mini.north,"North","N",0,0,31,31,17,white,mono,M);
        mini.nav=Arrow(clip,39).GetComponent<Image>();
        Art(Fill(clip,"Silver edge"),Hex("F5F6F7",.41f),"rim");
    }


    static void Street(RectTransform root)
    {
        var drag=Fill(root,"Look surface");
        Art(drag,Color.clear,null,true);
        Add<SurfaceInput>(drag).game=game;
        ui.inputZone=drag.gameObject;
        var p=Fill(root,"In-game overlay");
        ui.hud=p.gameObject;
        for(int i=0;i<2;i++)
        {
            var fade=Anchor(p,i==0?"Sky shade":"Street shade",i==0?TC:BC,i==0?TC:BC,0,0,0,224);
            fade.anchorMin=new Vector2(0,i==0?1:0);
            fade.anchorMax=new Vector2(1,i==0?1:0);
            Art(fade,Hex("071115",theme==0?.54f:.53f),"edge");
            if(i==1)fade.localScale=new Vector3(1,-1,1);
            if(i==1)
            {
                fade.pivot=TC;
                fade.anchoredPosition=Vector2.zero;
            }
        }

        var brand=Anchor(p,"Current location",TL,TL,35,-28,456,77);
        var badge=Panel(brand,"Skyline",0,9,54,54,gold,"small");
        Icon(badge.transform,"skyline",8,8,38,ink);
        ui.place=Text(brand,"Place","Frunze Avenue",72,0,393,41,28,white,bold,L,-1);
        ui.coordinates=Text(brand,"Position","",73,44,388,29,16,pale,mono);
        Outline((TextMeshProUGUI)ui.place);
        Outline((TextMeshProUGUI)ui.coordinates);
        var nav=Anchor(p,"Heading",TC,TC,0,-22,314,50);
        var compass=ui.compass=Add<Frunze.Compass>(nav);
        nav.pivot=C;
        nav.anchoredPosition=new Vector2(0,-47);
        compass.color=white;compass.marker=gold;compass.raycastTarget=false;
        compass.labels=new TextMeshProUGUI[5];
        for(int i=0;i<5;i++)
        {
            var label=compass.labels[i]=Text(nav,"Bearing "+i,"",0,0,68,27,17,white,mono,M);
            label.rectTransform.anchorMin=label.rectTransform.anchorMax=C;
            Outline(label);
        }
        var hd=Control(nav,"Heading and time",Cmd.Clock,77,43,160,38,"",fill:glass);
        compass.degrees=Text(hd.transform,"Degrees","351°",0,0,73,38,17,gold,mono,M);
        Panel(hd.transform,"Separator",73,10,1,18,Hex("FFFFFF",.31f),"chip");
        ui.clock=Text(hd.transform,"Clock","",75,0,85,38,17,white,mono,M);
        Panel(nav,"Index",155,27,4,16,gold,"chip");

        var top=Anchor(p,"Quick actions",TR,TR,-34,-33,384,56);
        var map=Control(top,"Map",Cmd.Map,-38,0,168,56,"Map","map",false,0,19,false,glass);
        map.label.rectTransform.sizeDelta=new Vector2(66,56);
        map.label.rectTransform.anchoredPosition=new Vector2(86,-28);
        Key(map.transform,"M",127,14);
        Control(top,"Street references",Cmd.Compare,139,0,55,56,"","camera",fill:glass);
        sounds.Add(Control(top,"Sound",Cmd.Audio,203,0,55,56,"","volume",fill:glass).icon);
        Control(top,"Settings",Cmd.Settings,267,0,55,56,"","sliders",fill:glass);
        Control(top,"Menu",Cmd.Menu,331,0,55,56,"","pause",fill:glass);
        var sight=Anchor(p,"Centre dot",C,C,0,0,5,5);
        Art(sight,Hex("FFFFFF",.87f),"disc");
        ui.sight=sight.gameObject;
        MiniMap(p);

        var route=Anchor(p,"Guidance",TC,TC,0,-113,366,68);
        ui.routePanel=route.gameObject;
        Art(route,glass,"small");
        Icon(route,"route",17,21,27,gold);
        ui.routeName=Text(route,"Name","",58,7,235,31,20,white,bold);
        ui.range=Text(route,"Distance","",58,37,115,25,16,gold,mono);
        ui.travelMode=Text(route,"Mode","",161,37,138,25,15,pale,mono);
        Control(route,"Clear",Cmd.Clear,310,10,46,48,"","close");

        var keys=Anchor(p,"Keyboard",BR,BR,-34,34,538,66);
        ui.quickKeys=keys.gameObject;
        var walk=Box(keys,"On foot",0,2,318,60);
        ui.walkHints=walk.gameObject;
        var air=Box(keys,"In flight",0,2,318,60);
        ui.airHints=air.gameObject;
        Art(walk,glass,"small");
        Key(walk,"Shift",15,16,64);
        Text(walk,"Run","Run",89,0,62,60,19,white,bold);
        Key(walk,"Space",153,16,69);
        Text(walk,"Jump","Jump",234,0,82,60,19,white,bold);
        Art(air,glass,"small");
        Key(air,"Shift",13,16,62);
        Text(air,"Boost","Boost",84,0,77,60,18,white,bold);
        Key(air,"E",163,16);Icon(air,"rise",197,19,21,white);
        Key(air,"Q",235,16);Icon(air,"sink",272,19,21,white);
        var driving=Box(keys,"At the wheel",0,2,318,60);
        ui.drivingHints=driving.gameObject;
        Art(driving,glass,"small");
        Key(driving,"Space",14,16,68);
        Text(driving,"Brake","Brake",92,0,76,60,18,white,bold);
        Key(driving,"Q",181,16);
        Text(driving,"Horn","Horn",224,0,76,60,18,white,bold);
        var jet=Control(keys,"Jetpack",Cmd.Jetpack,332,2,206,60,"Jetpack","fly",true,0,20);
        ui.packLabel=jet.label;ui.jetSymbol=jet.icon;
        ui.packLabel.rectTransform.sizeDelta=new Vector2(98,60);
        ui.packLabel.rectTransform.anchoredPosition=new Vector2(103,-30);
        ui.packLabel.fontSizeMin=14;
        var field=Panel(jet.transform,"Binding",160,15,31,30,Hex("121D22",.155f),"chip");
        ui.packHint=Text(field.transform,"Key","J",0,0,31,30,17,ink,mono,M);
        var guide=Anchor(p,"Look prompt",BC,BC,0,43,256,45);
        ui.mouseGuide=guide.gameObject;
        Art(guide,glass,"small");
        Icon(guide,"mouse",14,11,23,pale);
        ui.pointerHint=Text(guide,"Mouse","Click street to look",47,0,201,45,18,white,body);

        var use=Anchor(p,"Vehicle",BC,BC,-40,36,256,61);
        var door=ui.door=Control(use,"Door",Cmd.UseVehicle,0,0,256,61,"Drive liftback","car",true,0,20);
        var key=Panel(door.transform,"Binding",209,15,31,31,Hex("121D22",.155f),"chip");
        Text(key.transform,"Key","E",0,0,31,31,17,ink,mono,M);
        ui.doorKey=key.gameObject;
        door.label.rectTransform.sizeDelta=new Vector2(147,61);
        var trip=ui.transit=Control(use,"Ride",Cmd.Transit,0,-71,256,61,"Ride to Leskova","bus",false,0,18,false,glass);
        ui.transitKey=Panel(trip.transform,"Binding",209,15,31,31,Hex("FFFFFF",.16f),"chip").gameObject;
        Text(ui.transitKey.transform,"Key","T",0,0,31,31,17,white,mono,M);
        trip.label.rectTransform.sizeDelta=new Vector2(147,61);
        trip.label.rectTransform.anchoredPosition=new Vector2(127,trip.label.rectTransform.anchoredPosition.y);
        trip.icon.color=gold;
        Tall(use,0,204,1.6f);
        var meter=Anchor(p,"Altitude and speed",CR,CR,-34,0,184,148);
        ui.flight=meter.gameObject;
        Art(meter,glass,"card");
        ui.speedIcon=Icon(meter,"fly",16,15,24,gold);
        ui.flightState=Text(meter,"Status","HOVER",52,12,119,29,17,gold,mono,L,1);
        ui.altitude=Text(meter,"Above ground","3.8 m",16,41,153,41,25,white,bold);
        var line=Panel(meter,"Range",17,87,150,5,Hex("FFFFFF",.24f),"chip");
        ui.altitudeBar=Fill(line.transform,"Height");
        Art(ui.altitudeBar,gold,"chip");
        ui.velocity=Text(meter,"Velocity","0.0 m/s",16,99,155,39,19,pale,mono);
        ui.velocity.fontSizeMin=12;
        ui.flightState.fontSizeMin=12;

        var panel=Anchor(p,"Street reference",BC,BC,0,123,542,79);
        ui.referenceBar=panel.gameObject;
        Art(panel,glass,"card");
        Control(panel,"Previous",Cmd.Previous,13,13,53,53,"","previous");
        ui.compareTitle=Text(panel,"Address","",84,6,258,37,23,white,bold);
        ui.compareSource=Text(panel,"Reference","",84,43,257,27,16,pale,mono);
        ui.compareSource.enableAutoSizing=true;
        ui.compareSource.fontSizeMin=11;
        ui.compareSource.fontSizeMax=16;
        ui.compareTitle.enableAutoSizing=true;
        ui.compareTitle.fontSizeMin=16;
        ui.compareTitle.fontSizeMax=23;
        ui.comparisonIcon=Control(panel,"Panorama or return to viewpoint",Cmd.OpenCurrent,345,13,54,53,"","external").icon;
        ui.openPhoto=ui.comparisonIcon.sprite;
        Control(panel,"Next",Cmd.Next,409,13,53,53,"","next");
        Control(panel,"Dismiss",Cmd.CloseView,474,13,53,53,"","close");
        Touch(p);
        Tall(brand,37,-40,1.48f);
        Tall(top,-46,-42,1.6f);
        Tall(nav,0,-217,1.53f);
        Tall(route,0,-310,1.60f);
        Tall(keys,-40,53,1.54f);
        Tall(guide,0,205,1.5f);
        Tall(meter,-40,0,1.58f);
        Tall(panel,0,214,1.46f);
        ui.fly=Sprite("fly");ui.land=Sprite("land");ui.stopLanding=Sprite("pause");
        ui.jump=Sprite("jump");ui.climb=Sprite("rise");
        ui.car=Sprite("car");ui.bus=Sprite("bus");ui.cameraIcon=Sprite("camera");
        ui.brake=Sprite("brake");ui.horn=Sprite("horn");ui.downIcon=Sprite("sink");
    }

    static object Build(int style)
    {
        Scene scene=SceneManager.GetActiveScene();
        if(scene.path!="Assets/Scenes/Frunze.unity" || EditorApplication.isPlaying)
            throw new InvalidOperationException("Open Frunze in Edit mode.");
        game=Object.FindAnyObjectByType<Journey>();
        if(!game)throw new Exception("Run PlayerRig first");
        game.district.ReadSurvey();
        var existing=scene.GetRootGameObjects().FirstOrDefault(o=>o.name==title);
        if(existing && !existing.GetComponent<FrunzeHud>())throw new Exception("Unrecognised canvas");
        GameText.Load();
        Palette(style);
        var root=new GameObject("Interface authoring",typeof(RectTransform),typeof(Canvas),typeof(CanvasScaler),typeof(GraphicRaycaster));
        root.SetActive(false);
        try
        {
            var canvas=root.GetComponent<Canvas>();
            canvas.renderMode=RenderMode.ScreenSpaceOverlay;
            canvas.sortingOrder=5;
            var scaler=root.GetComponent<CanvasScaler>();
            scaler.uiScaleMode=CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution=new Vector2(1440,810);
            scaler.screenMatchMode=CanvasScaler.ScreenMatchMode.Expand;
            ui=Add<FrunzeHud>(root);
            ui.game=game;
            ui.audioRig=Sound();
            ui.events=Input();
            ui.ink=ink;ui.gold=gold;ui.white=white;ui.inset=inset;
            ui.on=Sprite("volume");ui.off=Sprite("mute");
            ui.curtain=Art(Fill(root.transform,"Dimmer"),Hex("040E12",.62f),null,true).gameObject;
            ui.curtain.SetActive(false);
            ui.safe=Fill(root.transform,"Safe area");
            int count=Enum.GetValues(typeof(Page)).Length;
            ui.pages=new GameObject[count];
            ui.focus=new Button[count];
            foreach(Page state in Enum.GetValues(typeof(Page)))
            {
                var layer=Fill(ui.safe,state.ToString());
                ui.pages[(int)state]=layer.gameObject;
                switch(state)
                {
                    case Page.Welcome:Welcome(layer);break;
                    case Page.Street:Street(layer);break;
                    case Page.Pause:Pause(layer);break;
                    case Page.Map:Atlas(layer);break;
                    case Page.Compare:References(layer);break;
                    case Page.Controls:Help(layer);break;
                    case Page.Settings:Settings(layer);break;
                }
                layer.gameObject.SetActive(false);
            }
            ui.speakers=sounds.ToArray();
            var toast=Anchor(ui.safe,"Notice",TC,TC,0,-208,471,58);
            Art(toast,glass,"card");
            Tall(toast,0,-465,1.6f);
            ui.toast=Add<CanvasGroup>(toast);ui.toast.alpha=0;ui.toast.blocksRaycasts=false;
            ui.notice=Text(toast,"Message","",8,0,455,58,20,white,bold,M);
            ui.fadeImage=Art(Fill(root.transform,"Transition"),ink);
            ui.fade=Add<CanvasGroup>(ui.fadeImage);ui.fade.alpha=0;ui.fade.blocksRaycasts=false;
            ui.events.firstSelectedGameObject=ui.focus[(int)Page.Welcome].gameObject;
            // Keep hover feedback and keyboard focus distinct on dark sheets.
            ui.pages[0].SetActive(true);
            root.SetActive(true);
            if(existing)Undo.DestroyObjectImmediate(existing);
            root.name=title;
            EditorUtility.SetDirty(ui.events);
            EditorUtility.SetDirty(ui);
            EditorSceneManager.MarkSceneDirty(scene);
            if(!EditorSceneManager.SaveScene(scene))throw new Exception("Could not save Frunze");
            return new{pages=count,style,buttons=root.GetComponentsInChildren<Button>(true).Length,
                labels=root.GetComponentsInChildren<TextMeshProUGUI>(true).Length,
                mixer=ui.audioRig.GetComponentsInChildren<AudioSource>().Length,saved=scene.path};
        }
        catch
        {
            if(root && root.name=="Interface authoring")Object.DestroyImmediate(root);
            throw;
        }
    }

    public static object Layout()=>Build(0);
    public static object Theme()=>Build(1);
    public static object Apply()=>Build(2);
}
