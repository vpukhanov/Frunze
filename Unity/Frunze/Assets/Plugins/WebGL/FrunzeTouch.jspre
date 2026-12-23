// Unity 6000.7.1f1 enters a suspending Wasm touch callback synchronously.
// On devices with a touchscreen, use Unity's WebGL fallback for this module.
// Shadow the namespace only inside Emscripten's player closure. No browser
// globals or callbacks outside the game are changed.
var WebAssembly = globalThis.WebAssembly;
if (typeof navigator !== "undefined" && (navigator.maxTouchPoints > 0 ||
    "ontouchstart" in globalThis || (typeof matchMedia !== "undefined" && matchMedia("(pointer: coarse)").matches)) &&
    typeof WebAssembly["promising"] === "function") {
    WebAssembly = Object.create(WebAssembly, {
        "promising": {value: undefined, writable: true},
        "Suspending": {value: undefined, writable: true}
    });
}
