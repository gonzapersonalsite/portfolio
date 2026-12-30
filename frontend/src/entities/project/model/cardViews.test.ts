import { describe, expect, it } from 'vitest'
import { cardViewsFor, shownCardView } from './cardViews'
import type { ProjectVideo } from './types'

const video: ProjectVideo = {
  base: '/videos/projects/demo/demo_tour-en',
  width: 1080,
  height: 1920,
  label: 'A tour of the demo',
  transcript: 'Hello.',
}

describe('cardViewsFor', () => {
  it('offers the video beside the preview and the architecture when there is one', () => {
    expect(cardViewsFor(video)).toEqual(['view', 'video', 'architecture'])
  })

  it('offers only the preview and the architecture without a video', () => {
    expect(cardViewsFor(undefined)).toEqual(['view', 'architecture'])
  })
})

describe('shownCardView', () => {
  it('shows the chosen view while the card offers it', () => {
    expect(shownCardView('video', cardViewsFor(video))).toBe('video')
    expect(shownCardView('architecture', cardViewsFor(undefined))).toBe('architecture')
  })

  it('goes back to the preview when the chosen view is gone', () => {
    expect(shownCardView('video', cardViewsFor(undefined))).toBe('view')
  })
})
