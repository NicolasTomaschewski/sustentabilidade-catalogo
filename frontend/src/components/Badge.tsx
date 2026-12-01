import { FORMAT_LABELS, THEME_LABELS } from '../labels'
import type { Format, Theme } from '../types'

type BadgeProps = { kind: 'theme'; value: Theme } | { kind: 'format'; value: Format }

/**
 * Selo de tema ou formato. O texto sempre identifica o valor; a cor do tema
 * é um reforço visual, nunca a única informação.
 */
export function Badge(props: BadgeProps) {
  const label = props.kind === 'theme' ? THEME_LABELS[props.value] : FORMAT_LABELS[props.value]
  const prefix = props.kind === 'theme' ? 'Tema' : 'Formato'
  return (
    <span className={`badge badge--${props.kind} badge--${props.value}`}>
      {/* O prefixo só é lido por leitores de tela: "Tema: Água". */}
      <span className="visually-hidden">{prefix}: </span>
      {label}
    </span>
  )
}
