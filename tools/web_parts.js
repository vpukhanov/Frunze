// Static distribution for large Unity data files. Fetch a small number
// of parts at once and give the standard decompressor one complete Blob.
// Every URL is relative to this release. An interrupted request retries
// only its own part. No service worker or account is required.
async function launchFrunze(canvas, settings, progress) {
  const parts = JSON.parse(document.getElementById("frunze-parts").textContent);
  const total = parts.reduce((sum, part) => sum + part.size, 0);
  const data = new Array(parts.length);
  const stop = new AbortController();
  let queued = 0, finished = 0, url;
  const checksum = async bytes => {
    const digest = await crypto.subtle.digest("SHA-256", bytes);
    return Array.from(new Uint8Array(digest), b => b.toString(16).padStart(2,"0")).join("");
  };
  async function read(part, attempt) {
    const request = new AbortController();
    const cancel = () => request.abort();
    stop.signal.addEventListener("abort", cancel, {once:true});
    const timer = setTimeout(cancel, 90000);
    try {
      const res = await fetch(part.name, {
        signal:request.signal, cache:attempt ? "reload" : "default",
        credentials:"omit", mode:"same-origin"
      });
      if (!res.ok) throw new Error("Data part HTTP " + res.status);
      const bytes = await res.arrayBuffer();
      if (bytes.byteLength !== part.size) throw new Error("Incomplete data part");
      if (globalThis.crypto?.subtle && await checksum(bytes) !== part.sha256)
        throw new Error("Incorrect data part");
      return new Blob([bytes]);
    } finally {
      clearTimeout(timer);
      stop.signal.removeEventListener("abort", cancel);
    }
  }
  async function worker() {
    while (queued < parts.length && !stop.signal.aborted) {
      const i = queued++, part = parts[i];
      for (let attempt = 0; !stop.signal.aborted; attempt++) {
        try {
          data[i] = await read(part, attempt);
          finished += part.size;
          progress(.68 * finished / total);
          break;
        } catch (error) {
          if (attempt >= 2 || stop.signal.aborted) throw error;
          await new Promise(resolve => setTimeout(resolve, 500 * (attempt + 1)));
        }
      }
    }
  }
  try {
    await Promise.all(Array.from({length: Math.min(4, parts.length)}, worker));
    url = URL.createObjectURL(new Blob(data, {type:"application/octet-stream"}));
    data.length = 0;
    settings.dataUrl = url;
    return await createUnityInstance(canvas, settings, n => progress(.68 + .32*n));
  } finally {
    stop.abort();
    if (url) URL.revokeObjectURL(url);
  }
}
