const icons={
 hand:'<path d="M7 12V5a1.7 1.7 0 0 1 3.4 0v5M10.4 6V3.8a1.7 1.7 0 0 1 3.4 0V10m0-4.6a1.7 1.7 0 0 1 3.4 0v5.8m0-3.7a1.7 1.7 0 0 1 3.4 0V14c0 5.2-2.5 8-7.6 8-3.1 0-4.7-1.1-6.7-4L3 12.8c-1-1.7 1-3.5 2.4-2.3L7 12v1.7"/>',
 pin:'<path d="M19.5 10c0 5-7.5 12-7.5 12S4.5 15 4.5 10a7.5 7.5 0 1 1 15 0Z"/><circle cx="12" cy="10" r="2.6"/>',
 area:'<path d="M6.5 6 17 4.2M19 6l1 10M18.5 18.5l-12 1M4.5 17.5V8"/><rect x="2.5" y="4" width="4" height="4" rx=".6"/><rect x="17" y="2" width="4" height="4" rx=".6"/><rect x="18" y="16" width="4" height="4" rx=".6"/><rect x="2.5" y="17.5" width="4" height="4" rx=".6"/>',
 extension:'<path d="M9 20H5a1 1 0 0 1-1-1v-4m0-4V7m2-3h4m4 0h5a1 1 0 0 1 1 1v4M12 16h9m-4.5-4.5v9"/>',
 search:'<circle cx="10.5" cy="10.5" r="7"/><path d="m16 16 5 5"/>',
 reviews:'<path d="M20.8 14.5a3.4 3.4 0 0 1-3.4 3.4H10L4 22V6.4A3.4 3.4 0 0 1 7.4 3h10a3.4 3.4 0 0 1 3.4 3.4Z"/><path d="M8.5 8.5H16m-7.5 4H13"/>',
 layers:'<path d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5"/>',
 fit:'<path d="M3 9V5a2 2 0 0 1 2-2h4m6 0h4a2 2 0 0 1 2 2v4m0 6v4a2 2 0 0 1-2 2h-4m-6 0H5a2 2 0 0 1-2-2v-4"/><circle cx="12" cy="12" r="3.5"/>',
 more:'<path stroke-width="3.5" d="M5 12h.01M12 12h.01M19 12h.01"/>',
 plus:'<path d="M5 12h14M12 5v14"/>',minus:'<path d="M5 12h14"/>', close:'<path d="m6 6 12 12M6 18 18 6"/>',
 left:'<path d="m15 6-6 6 6 6"/>',right:'<path d="m9 6 6 6-6 6"/>',down:'<path d="m6 9 6 6 6-6"/>',
 copy:'<rect x="8" y="8" width="12.5" height="13" rx="2"/><path d="M15 5V4a1 1 0 0 0-1-1H5a2 2 0 0 0-2 2v9a1 1 0 0 0 1 1h1"/>',
 download:'<path d="M12 3v12m-5-5 5 5 5-5M4 16v3a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-3"/>',
 upload:'<path d="M12 15V3M7 8l5-5 5 5M4 16v3a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-3"/>',
 help:'<circle cx="12" cy="12" r="9.2"/><path d="M9.4 9a2.7 2.7 0 1 1 4.2 2.1c-1 .7-1.6 1.1-1.6 2.4m0 3h.01"/>',
 undo:'<path d="M8 5 3 10l5 5m-5-5h12a5 5 0 0 1 0 10h-4"/>',
 check:'<path d="m4 12 5 5L20 6"/>',
 trash:'<path d="M3 6h18M6 6l1 14a1 1 0 0 0 1 1h8a1 1 0 0 0 1-1l1-14m-8 4v7m4-7v7M9 6V3h6v3"/>',
 external:'<path d="M13 4h7v7m0-7L10 14m-1-9H6a2 2 0 0 0-2 2v11a2 2 0 0 0 2 2h11a2 2 0 0 0 2-2v-3"/>',
 focus:'<circle cx="12" cy="12" r="7"/><path d="M2 12h4m6-10v4m10 6h-4m-6 10v-4"/>',
 building:'<path d="M2 21h20M4 21V5l10-3v19m0-12h6v12M8 8h2m-2 4h2m-2 4h2"/>',
 flag:'<path d="M5 21V4c5-4 9 4 15 0v10c-5 4-10-4-15 0"/>',
 address:'<path d="m2 6 7-3 6 3 7-3v15l-7 3-6-3-7 3zM9 3v15m6-12v15"/>',
 zoom:'<circle cx="10.5" cy="10.5" r="7"/><path d="m16 16 5 5M7.5 10.5h6m-3-3v6"/>',
 clock:'<circle cx="12" cy="12" r="9"/><path d="M12 6v6l4 2"/>',
 arrow:'<path d="M20 12H4m7-7-7 7 7 7"/>'
}
export function icon(name,size=18) {
  return '<svg width="'+size+'" height="'+size+'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+icons[name]+'</svg>'
}
export function putIcons() {
  for(const el of document.querySelectorAll('[data-icon]')) {
    el.insertAdjacentHTML('afterbegin',icon(el.dataset.icon,el.dataset.size||19))
  }
}

