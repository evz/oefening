import { creditFor, isNpo } from '../data/credit'
import { useSources } from '../data/load'

function NpoCredit({ src }: { src: string }) {
  const { data } = useSources()
  const text = creditFor(src, data)
  return text ? <span className="muted credit">{text}</span> : null
}

/** Source line under a sentence taken from NPO subtitles; renders nothing for other sources. */
export function Credit({ src }: { src?: string }) {
  return isNpo(src) ? <NpoCredit src={src} /> : null
}
