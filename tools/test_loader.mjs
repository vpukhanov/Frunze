// Exercise the static player transport without Unity, a network or a browser.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import test from 'node:test'
import {runInNewContext} from 'node:vm'

const source = name => readFileSync(new URL(name, import.meta.url), 'utf8')

function player() {
  const requests = []
  const fetch = async (url, init) => {
    requests.push({url, init})
    return new Response('ordinary response')
  }
  const env = {fetch, Response, ReadableStream}
  env.window = env
  // The stub exposes the loader's lexical fetch binding as a test handle.
  const stub = `function createUnityInstance(canvas, config, onProgress) {
    onProgress(1)
    return {config, read: fetch, canvas}
  }`
  runInNewContext(source('web_loader.js').replace('/* UNITY_LOADER */', stub), env)
  assert.equal(env.fetch, fetch)
  assert.equal(env.createUnityInstance.frunzeChunks, true)
  return {env, requests, fetch}
}

test('a district larger than 100 MiB reaches Unity in order and releases its buffers', async () => {
  const {env, requests, fetch} = player()
  const mb = 1024 * 1024
  const chunks = Array.from({length: 13}, (_, i) => new Uint8Array((i === 12 ? 5 : 8) * mb).fill(i))
  const settings = {dataUrl: chunks, codeUrl: 'runtime', frameworkUrl: 'framework'}
  const values = []
  const game = env.createUnityInstance('canvas', settings, n => values.push(n))
  assert.equal(game.config.codeUrl, 'runtime')
  assert.equal(game.canvas, 'canvas')
  assert.deepEqual(values, [1])
  assert.equal(settings.dataUrl, chunks)
  const response = await game.read(game.config.dataUrl)
  assert.equal(response.headers.get('Content-Length'), String(101 * mb))
  assert.equal(response.headers.get('Content-Type'), 'application/octet-stream')
  const reader = response.body.getReader()
  for (let i = 0; i < 13; ++i) {
    const {value, done} = await reader.read()
    assert.equal(done, false)
    assert.equal(value.byteLength, (i === 12 ? 5 : 8) * mb)
    assert.equal(value[0], i)
    assert.equal(value.at(-1), i)
    assert.ok(!chunks[i])
  }
  assert.equal((await reader.read()).done, true)
  assert.equal(chunks.length, 0)
  await assert.rejects(game.read(game.config.dataUrl), /already read/)
  assert.deepEqual(requests, [])
  const init = {cache: 'no-store'}
  assert.equal(await (await game.read('runtime', init)).text(), 'ordinary response')
  assert.deepEqual(requests, [{url: 'runtime', init}])
  assert.equal(env.fetch, fetch)
})

test('cancelling a stream frees just its own pieces', async () => {
  const {env, requests} = player()
  const a = [Uint8Array.of(1), Uint8Array.of(2), Uint8Array.of(3)]
  const b = [Uint8Array.of(4, 5), Uint8Array.of(6)]
  const launch = dataUrl => env.createUnityInstance('canvas', {dataUrl}, () => {})
  const x = launch(a), y = launch(b)
  const response = await x.read(x.config.dataUrl)
  await response.body.cancel()
  assert.equal(a.length, 0)
  assert.equal(b.length, 2)
  const bytes = await (await y.read(y.config.dataUrl)).arrayBuffer()
  assert.deepEqual(new Uint8Array(bytes), Uint8Array.of(4, 5, 6))
  assert.equal(b.length, 0)
  assert.deepEqual(requests, [])
})

test('ordinary single-file data keeps the original loader behaviour', async () => {
  const {env, requests, fetch} = player()
  const settings = {dataUrl: 'district.data.unityweb'}
  const game = env.createUnityInstance(null, settings, () => {})
  assert.equal(game.config, settings)
  assert.equal(await (await game.read(settings.dataUrl)).text(), 'ordinary response')
  assert.equal(requests[0].url, settings.dataUrl)
  assert.equal(env.fetch, fetch)
})
