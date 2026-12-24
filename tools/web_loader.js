// Unity still handles progress, decompression, WebAssembly and the file system.
// Keep its fetch binding local to this player. WebKit can reject a single
// large blob URL even after it has read and verified every data part.
window.createUnityInstance = (function () {
  function bindLoader(fetch) {
    /* UNITY_LOADER */
    return createUnityInstance;
  }

  function launch(canvas, settings, progress) {
    const chunks = settings.dataUrl;
    const request = globalThis.fetch.bind(globalThis);
    if (!Array.isArray(chunks)) return bindLoader(request)(canvas, settings, progress);

    const key = "frunze:district.data.unityweb";
    const total = chunks.reduce((sum, chunk) => sum + chunk.byteLength, 0);
    let consumed = false;
    async function read(input, init) {
      if (input !== key) return request(input, init);
      if (consumed) throw new Error("District data already read");
      consumed = true;
      let index = 0;
      const stream = new ReadableStream({
        pull(controller) {
          if (index === chunks.length) {
            chunks.length = 0;
            controller.close();
            return;
          }
          controller.enqueue(chunks[index]);
          chunks[index++] = null;
        },
        cancel() { chunks.length = 0; }
      });
      return new Response(stream, {headers: {
        "Content-Type": "application/octet-stream", "Content-Length": String(total)
      }});
    }
    return bindLoader(read)(canvas, {...settings, dataUrl:key}, progress);
  }
  launch.frunzeChunks = true;
  return launch;
})();
