const artwork={
 previous:'<path d="m15 6-6 6 6 6"/>',
 external:'<path d="M6 18 18 6M7 6h11v11"/>',
 camera:'<path d="M3 6.5h4l2-3h6l2 3h4v14H3z"/><circle cx="12" cy="13" r="4"/>',
 fly:'<path d="M8.5 14.5c.7-4.6 4.4-10 12.1-11.1-.6 6.7-5.6 11.3-11.1 12.1zm0-4.9-3.3.6-3.1 3.3 5.7.2M14.4 15l-.5 3.8-3.2 3.1-.8-5.2M6.5 17.4l-3 3M4.6 16.5l-1.8 1.8m4.7 1.2-1.7 1.7"/><circle cx="15.7" cy="8.3" r="1.65"/>',
 land:'<path d="M12 3v13m-5-5 5 5 5-5M3 17v3h18v-3"/>',
 rise:'<path d="M12 20V4m-6 6 6-6 6 6"/>',
 sink:'<path d="M12 4v16m-6-6 6 6 6-6"/>',
 skyline:'<path fill="currentColor" stroke="none" d="M2 20V9l5-2v13zm6.6 0V5.3L15 2v18zm8 0V7.2l5.4 2V20z"/><path stroke="#ffc055" stroke-width="1" d="M11 8h1m-1 3h1m-1 3h1m-1 3h1M4.5 11h.25m-.25 3h.25m-.25 3h.25M19 11h.25M19 14h.25M19 17h.25"/>',
 map:'<path d="m2 5 6-2.3L16 5l6-2v16l-6 2-8-2.4L2 21zm6-2v15m8-13v15.5"/>',
 mute:'<path d="M3 9h4l5-4v14l-5-4H3zM16.5 9.5l5 5m0-5-5 5"/>',
 volume:'<path d="M2.5 9h4l5-4v14l-5-4h-4zm13-.5a5 5 0 0 1 0 7M18 5a9 9 0 0 1 0 14"/>',
 sliders:'<path d="M3 5h3m4 0h11M3 12h11m4 0h3M3 19h4m4 0h10"/><circle cx="8" cy="5" r="2"/><circle cx="16" cy="12" r="2"/><circle cx="9" cy="19" r="2"/>',
 full:'<path d="M4 9V4h5m6 0h5v5m0 6v5h-5M9 20H4v-5"/>',
 exit:'<path d="M9 4v5H4m16 0h-5V4m0 16v-5h5M4 15h5v5"/>',
 pin:'<path d="M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.7"/>',
 mouse:'<rect x="5" y="2" width="14" height="20" rx="7"/><path d="M12 6v4"/>',
 keyboard:'<rect x="2" y="5" width="20" height="14" rx="2.5"/><path d="M5.5 9h.1m4.2 0h.1m4.2 0h.1m4.2 0h.1m-13 3h.1m4.2 0h.1m4.2 0h.1m4.2 0h.1M8 15.5h8"/>',
 nav:'<path fill="currentColor" d="M12 2 3.5 21 12 17l8.5 4Z"/>',
 close:'<path d="m6 6 12 12M6 18 18 6"/>',
 run:'<circle cx="16" cy="4" r="2"/><path d="m5 11 3-4 5 1 3 4 4-1M13 8l-3 6 5 2v5m-5-7-4 5-4-1"/>',
 bus:'<rect x="4" y="3" width="16" height="16" rx="3"/><path d="M4 12h16M4 7h16M7 19v2m10-2v2M8 15h.1m7.9 0h.1"/>',
 building:'<path d="M3 21h18M5 20V3h10v17m0-12h4v12M8 7h.3m3.4 0h.3m-4 4h.3m3.4 0h.3m-4 4h.3m3.4 0h.3"/>',
 sign:'<path d="M12 2v20M3 5h16l3 3-3 3H3zm18 9H5l-3 3 3 3h16z"/>',
 garage:'<path d="M3 21V8l9-5 9 5v13M6 21V10h12v11M6 14h12M6 17h12"/>',
 cart:'<path d="M2 4h3l3 12h11l3-9H6"/><circle cx="9" cy="20" r="1"/><circle cx="18" cy="20" r="1"/>',
 tree:'<path d="M12 22v-8M8 18a5 5 0 0 1-2-9 6 6 0 0 1 12 0 5 5 0 0 1-2 9z"/>',
 pizza:'<path d="M3 5q9-5 18 0l-9 17zM5 8q7-4 14 0M10 10h.1M14 12h.1M11 15h.1"/>',
 next:'<path d="m9 6 6 6-6 6"/>'
}
export const icon=k=>'<svg viewBox="0 0 24 24" aria-hidden="true">'+artwork[k]+'</svg>'
export function icons(){for(const el of document.querySelectorAll('[data-icon]'))el.innerHTML=icon(el.dataset.icon)}

