import { Fragment, type ReactNode } from 'react'

/** Fill {placeholders} in an already translated sentence with elements, so the translator controls the word order. */
export function rich(text: string, parts: Record<string, ReactNode>): ReactNode {
  return text.split(/(\{\w+\})/).map((chunk, i) => {
    const m = /^\{(\w+)\}$/.exec(chunk)
    return <Fragment key={i}>{m && m[1] in parts ? parts[m[1]] : chunk}</Fragment>
  })
}
