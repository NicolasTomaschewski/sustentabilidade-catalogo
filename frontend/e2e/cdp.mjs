// Cliente mínimo do Chrome DevTools Protocol, sem dependências.
// Abre um Chrome headless e permite navegar, executar JavaScript, simular
// teclado, emular tamanhos de tela e interceptar requisições.
import { spawn } from 'node:child_process'
import { once } from 'node:events'
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms))

/** Inicia o Chrome. O executável pode ser indicado em CHROME_PATH. */
export async function launchChrome(port = 9333) {
  const profile = mkdtempSync(join(tmpdir(), 'catalogo-e2e-'))
  const executable = process.env.CHROME_PATH ?? 'google-chrome'
  const proc = spawn(
    executable,
    [
      '--headless=new',
      `--remote-debugging-port=${port}`,
      `--user-data-dir=${profile}`,
      '--no-first-run',
      '--no-default-browser-check',
      'about:blank',
    ],
    { stdio: 'ignore' },
  )
  proc.on('error', () => {
    console.error(`Não foi possível iniciar o Chrome ("${executable}"). Defina CHROME_PATH.`)
    process.exit(2)
  })
  for (let i = 0; i < 75; i++) {
    try {
      const pages = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()
      const page = pages.find((p) => p.type === 'page')
      if (page) {
        // Encerra o Chrome e apaga o perfil temporário. O Chrome é fechado pelo
        // próprio protocolo (Browser.close), que encerra também os processos
        // filhos; a limpeza da pasta é tolerante a falhas e nunca altera o
        // resultado dos testes.
        const close = async (browser) => {
          await browser?.send('Browser.close').catch(() => {})
          if (proc.exitCode === null && proc.signalCode === null) {
            const exited = once(proc, 'exit')
            const timeout = sleep(5000).then(() => proc.kill())
            await Promise.race([exited, timeout])
          }
          try {
            rmSync(profile, { recursive: true, force: true, maxRetries: 10, retryDelay: 200 })
          } catch {
            console.warn(`Aviso: não foi possível apagar o perfil temporário ${profile}.`)
          }
        }
        return { page, close }
      }
    } catch {
      // o Chrome ainda está iniciando
    }
    await sleep(200)
  }
  throw new Error('O Chrome não respondeu a tempo.')
}

/** Conecta à página e devolve funções de alto nível para os testes. */
export async function connect(wsUrl) {
  const ws = new WebSocket(wsUrl)
  await new Promise((resolve, reject) => {
    ws.onopen = resolve
    ws.onerror = reject
  })
  let nextId = 0
  const pending = new Map()
  const listeners = []
  ws.onmessage = (event) => {
    const msg = JSON.parse(event.data)
    if (msg.id && pending.has(msg.id)) {
      const { resolve, reject } = pending.get(msg.id)
      pending.delete(msg.id)
      if (msg.error) reject(new Error(msg.error.message))
      else resolve(msg.result)
    } else if (msg.method) {
      listeners.forEach((listener) => listener(msg))
    }
  }
  const send = (method, params = {}) =>
    new Promise((resolve, reject) => {
      const id = ++nextId
      pending.set(id, { resolve, reject })
      ws.send(JSON.stringify({ id, method, params }))
    })

  const browser = {
    send,
    on: (listener) => listeners.push(listener),
    close: () => ws.close(),

    async eval(expression) {
      const result = await send('Runtime.evaluate', {
        expression,
        awaitPromise: true,
        returnByValue: true,
      })
      if (result.exceptionDetails) {
        throw new Error(result.exceptionDetails.exception?.description ?? 'erro de JavaScript')
      }
      return result.result.value
    },

    async waitFor(expression, timeout = 5000) {
      const start = Date.now()
      while (Date.now() - start < timeout) {
        if (await browser.eval(`Boolean(${expression})`)) return
        await sleep(50)
      }
      throw new Error(`Tempo esgotado esperando: ${expression}`)
    },

    async goto(url) {
      await send('Page.navigate', { url })
      await browser.waitFor(`document.readyState === 'complete'`)
    },

    async key(key, code, keyCode, modifiers = 0) {
      const base = {
        key,
        code,
        windowsVirtualKeyCode: keyCode,
        nativeVirtualKeyCode: keyCode,
        modifiers,
      }
      await send('Input.dispatchKeyEvent', { type: 'rawKeyDown', ...base })
      if (key === 'Enter') await send('Input.dispatchKeyEvent', { type: 'char', text: '\r', ...base })
      await send('Input.dispatchKeyEvent', { type: 'keyUp', ...base })
    },
    tab: (shift = false) => browser.key('Tab', 'Tab', 9, shift ? 8 : 0),
    enter: () => browser.key('Enter', 'Enter', 13),
    type: (text) => send('Input.insertText', { text }),

    viewport: (width, height) =>
      send('Emulation.setDeviceMetricsOverride', {
        width,
        height,
        deviceScaleFactor: 1,
        mobile: width < 600,
      }),

    async screenshot(path) {
      const shot = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true })
      writeFileSync(path, Buffer.from(shot.data, 'base64'))
    },

    /** Descrição curta do elemento em foco: "tag: rótulo ou texto". */
    focused: () =>
      browser.eval(`(() => {
        const el = document.activeElement
        if (!el || el === document.body) return 'body'
        const label = el.labels?.[0]?.textContent ?? el.getAttribute('aria-label') ?? el.textContent
        return el.tagName.toLowerCase() + ': ' + (label ?? '').trim().replace(/\\s+/g, ' ').slice(0, 60)
      })()`),
  }
  return browser
}
