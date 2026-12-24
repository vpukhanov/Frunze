# Frunze on Apple Silicon

The player starts in Russian. Choose **Настройки → Язык → English** to follow the English labels below. **Максимальная** is the full quality preset.

Open **Frunze.app** on the Mac that built it. The native player starts at **Full quality**. Select the full-screen icon in the top right to fill the display. Open **Settings → Street detail** to switch between **Full quality** and **Balanced** during a walk. Use **Settings → Time of day** to compare morning and night, or start **Day in 24 min** and watch the light change on your walk.

| [Leskova Street](Images/MacLeskova.jpg) | [Above the junction](Images/MacAerial.jpg) |
| --- | --- |
| ![The platform looking towards the city centre](Images/MacLeskova.jpg) | ![The district and the more distant blocks](Images/MacAerial.jpg) |

## First walk

* **Walk.** Choose **Start exploring**. Use **WASD**, drag to look, and hold **Shift** to run. **M** opens the map.
* **Visit a courtyard.** Choose **M → Courtyards & life**, then select a [destination and time](StreetLife.md). Watch families at the gate at 08:00 and compare the same walk after sunset.
* **Inspect the buildings.** On foot press **B**, then **[** or **]** to change views. **H** hides the interface. **V** opens the street references.
* **Fly.** Press **J**, hold **Space** to climb or **Q** to descend, and hold **Shift** to boost. Press **J** again to land.
* **Drive.** Choose **Drive**, press **E** beside the car and **T** to find the way out. Use **C** for the driver's view, **S** to brake or reverse, and **E** to step outside.
* **Take the bus.** Press **T** at a departure shelter. **C** changes seats. After one stop you get off automatically. See the [controls](README.md#controls) for other ways to play.

## Build a local copy

Use Unity 6000.7.1f1 with an active Editor licence, URP 17.7.0, a configured Unity CLI, the Apple command line tools and Python 3. Run from the repository root and choose a new or empty output directory.

```sh
python3 tools/mac.py --out Builds/Local
open Builds/Local/Frunze.app
```

The [build script](../tools/mac.py) makes a temporary copy of **Assets**, **Packages** and **ProjectSettings**. It compiles the standalone player, checks for arm64, signs locally with an ad hoc identity, then extracts **Frunze Mac.zip** and verifies its signature and contents. Keep the app and its **Contents** folder together. The archive is for local testing. It has no Apple Developer ID or notarization. The Web release is available [online](https://frunze.pukhanov.ru/) and [offline](https://github.com/vpukhanov/Frunze/releases/latest).

## What changes in Full quality

| Setting | Full quality | Balanced |
| --- | --- | --- |
| Internal image | Native resolution or higher, up to 1.5× per axis | Native resolution |
| Edge smoothing | 4× MSAA and high SMAA | High SMAA |
| Sun shadows | Four cascades over 260 m with an 8192 px atlas where supported, otherwise 4096 px | Four cascades over 150 m with a 4096 px atlas |
| Contact shading | Full-resolution ambient occlusion on opaque surfaces | Off |
| Textures and geometry | At least 8× anisotropic filtering and extended detail distances | Lower filtering and earlier model changes |

Both modes support HDR rendering and a 960 × 320 rear camera for mirrors and reversing. This is internal HDR processing and does not require an HDR display. Full quality targets about 6.5 million internal pixels for smaller windows, recalculating on resize. On a large display it keeps at least one internal pixel per screen pixel. Use Balanced or a smaller window if the GPU cannot keep up.

### Native player checks

The 1.7.0 test player ran on an M3 Ultra using Metal. At 2484 × 1702, Full quality used an internal scale of 1.24×, 4× MSAA, high SMAA, HDR and the 8192 px shadow atlas. Each of 28 Full quality views was sampled for 3.2 seconds after settling. The samples ranged from 59.4 to 60.0 fps under a 60 fps cap. The largest 95th percentile frame time was 17.2 ms, aboard the night bus. Checks included the title, the four playgrounds, the map, the restored windows, sunset, headlights, apartment and shop lighting, and both bus rides. An additional Balanced sample at Leskova measured 59.7 fps. These short samples describe one machine at one window size.

The [Mac graphics code](Frunze/Assets/Frunze/Play/DesktopQuality.cs) uses a runtime volume to reconstruct normals from the district's depth pass. Tests at Frunze 51 showed no change in contact shadows with the default depth-and-normals source. The depth source shaded the door surround, treads and underside of the awning. A radius of 0.30 m and intensity of 0.30 keep the existing model shading visible. Window glass draws afterwards. The sun, ambient palette, [afternoon look](Design.md) and Web renderer are unchanged by this setting.

| [Frunze 51](Images/MacPorch.jpg) | [Shopping centre at 43/30](Images/MacShoppingCentre.jpg) |
| --- | --- |
| ![Tiled steps and door surround beneath the awning](Images/MacPorch.jpg) | ![Shop fascias, signs and entrance at the corner](Images/MacShoppingCentre.jpg) |

The images above are full-size JPEG copies of native player captures. Follow the links to inspect individual frames.

The release build excludes the test recorder. The clean app and a freshly extracted copy passed signature checks. The release executable initialized Metal with no error records during a muted launch test. The test flag only affects that invocation. See [gameplay and Web checks](Verification.md) for the rest of the verification.

Technical references include [Unity macOS player settings](https://docs.unity3d.com/6000.7/Documentation/Manual/PlayerSettings-macOS.html), [URP quality controls](https://docs.unity3d.com/Packages/com.unity.render-pipelines.universal@17.7/api/UnityEngine.Rendering.Universal.UniversalRenderPipelineAsset.html), [anti-aliasing](https://docs.unity3d.com/6000.7/Documentation/Manual/urp/anti-aliasing.html) and [screen-space ambient occlusion](https://docs.unity3d.com/6000.7/Documentation/Manual/urp/ssao-renderer-feature-reference.html).
