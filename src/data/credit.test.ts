import { describe, expect, it } from 'vitest'
import { creditFor, isNpo, type Sources } from './credit'

const sources: Sources = {
  AT_1: { show: 'Flikken Maastricht', season: 14, episode: 1, title: 'De roof', broadcaster: 'AVROTROS / NPO' },
  AT_2: { show: 'Flikken Rotterdam', season: 2, episode: null, title: null, broadcaster: 'AVROTROS / NPO' },
}

describe('creditFor', () => {
  it('formats show, season/episode, title and broadcaster', () => {
    expect(creditFor('npo:AT_1:52', sources)).toBe('Flikken Maastricht · S14E1 · “De roof” · AVROTROS / NPO')
  })
  it('copes with a missing episode number and title', () => {
    expect(creditFor('npo:AT_2:7.1', sources)).toBe('Flikken Rotterdam · S2 · AVROTROS / NPO')
  })
  it('returns null for other sources or unknown episodes', () => {
    expect(creditFor('tatoeba:123', sources)).toBeNull()
    expect(creditFor('npo:AT_9:1', sources)).toBeNull()
    expect(creditFor('npo:AT_1:1', null)).toBeNull()
    expect(isNpo('npo:AT_1:1')).toBe(true)
    expect(isNpo('cv:5')).toBe(false)
  })
})
