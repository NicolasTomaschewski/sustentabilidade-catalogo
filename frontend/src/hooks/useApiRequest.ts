// Executa uma chamada à API e expõe o estado da requisição.
// Usado pelas duas páginas, para que carregamento, erro e "tentar novamente"
// funcionem do mesmo jeito em toda a interface.
import { useCallback, useEffect, useState } from 'react'
import { ApiError } from '../services/api'

export type RequestState<T> =
  | { status: 'loading' }
  | { status: 'error'; error: ApiError }
  | { status: 'success'; data: T }

/** Função de carga: recebe o argumento da chamada e o sinal de cancelamento. */
export type Loader<A, T> = (arg: A, signal: AbortSignal) => Promise<T>

/** Resultado concluído, junto com o argumento e a tentativa a que pertence. */
interface Settled<A, T> {
  arg: A
  attempt: number
  state: RequestState<T>
}

/**
 * @param load função de carga definida fora do componente (não muda entre
 *   renderizações).
 * @param arg valor primitivo que identifica a chamada (ex.: id do recurso).
 *   Quando muda, uma nova chamada é feita.
 */
export function useApiRequest<A extends string | number | null, T>(
  load: Loader<A, T>,
  arg: A,
): { state: RequestState<T>; retry: () => void } {
  const [attempt, setAttempt] = useState(0)
  const [settled, setSettled] = useState<Settled<A, T> | null>(null)

  useEffect(() => {
    // Cancela a requisição anterior se o argumento mudar antes da resposta,
    // evitando que um resultado antigo sobrescreva o atual.
    const controller = new AbortController()
    const settle = (state: RequestState<T>) => setSettled({ arg, attempt, state })
    load(arg, controller.signal)
      .then((data) => settle({ status: 'success', data }))
      .catch((error: unknown) => {
        if (controller.signal.aborted) return
        settle({
          status: 'error',
          error:
            error instanceof ApiError
              ? error
              : new ApiError('Ocorreu um erro inesperado. Tente novamente.', null),
        })
      })
    return () => controller.abort()
  }, [load, arg, attempt])

  // "Carregando" é derivado: enquanto o resultado guardado não for do argumento
  // e da tentativa atuais, a resposta ainda não chegou.
  const state: RequestState<T> =
    settled && settled.arg === arg && settled.attempt === attempt
      ? settled.state
      : { status: 'loading' }

  const retry = useCallback(() => setAttempt((n) => n + 1), [])
  return { state, retry }
}
