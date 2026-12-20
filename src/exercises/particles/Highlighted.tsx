import { splitAround } from './cards'

/** A sentence with the particle marked. */
export function Highlighted({ sentence, particle }: { sentence: string; particle: string }) {
  const parts = splitAround(sentence, particle)
  if (!parts) return <>{sentence}</>
  return (
    <>
      {parts.before}
      <mark>{parts.match}</mark>
      {parts.after}
    </>
  )
}
