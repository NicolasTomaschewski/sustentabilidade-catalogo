import type { ReactNode } from 'react'

interface StatusMessageProps {
  variant: 'loading' | 'error' | 'empty'
  title: string
  children?: ReactNode
  onRetry?: () => void
}

/**
 * Bloco visual para os estados de carregamento, erro e ausência de resultados.
 * O anúncio para leitores de tela é feito pela região role="status" da página;
 * este bloco não é uma região "live", para evitar anúncios duplicados.
 */
export function StatusMessage({ variant, title, children, onRetry }: StatusMessageProps) {
  return (
    <div className={`status-message status-message--${variant}`}>
      <p className="status-message__title">{title}</p>
      {children}
      {onRetry && (
        <button type="button" className="button button--primary" onClick={onRetry}>
          Tentar novamente
        </button>
      )}
    </div>
  )
}
