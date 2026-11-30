import { describe, expect, it } from 'vitest'
import { PROJECT_LINK_KINDS, toProjectLinkKind } from './projectLinks'
import { PROJECT_TYPES, toProjectImages, toProjectType, type ProjectImage } from './types'

describe('toProjectImages', () => {
  const image = (base: string): ProjectImage => ({ base, fullWidth: 800, altEn: base, altEs: base })

  it('keeps every image in order, the cover first', () => {
    const images = [image('/images/projects/demo/1-cover'), image('/images/projects/demo/2-detail')]
    expect(toProjectImages(images, 'demo')).toEqual(images)
  })

  it('rejects a project without images, naming it', () => {
    expect(() => toProjectImages([], 'demo')).toThrow('Project without images in the project data: demo')
  })
})

describe('toProjectType', () => {
  it.each(PROJECT_TYPES)('accepts the known type %s', (type) => {
    expect(toProjectType(type)).toBe(type)
  })

  it.each(['web', 'GAME', ''])('rejects the unknown type "%s"', (value) => {
    expect(() => toProjectType(value)).toThrow(`Unknown project type in the project data: ${value}`)
  })
})

describe('toProjectLinkKind', () => {
  it.each(Object.keys(PROJECT_LINK_KINDS))('accepts the registered kind %s', (kind) => {
    expect(toProjectLinkKind(kind)).toBe(kind)
  })

  it.each(['appStore', 'toString', ''])('rejects the unregistered kind "%s"', (value) => {
    expect(() => toProjectLinkKind(value)).toThrow(`Unknown project link kind in the project data: ${value}`)
  })
})
