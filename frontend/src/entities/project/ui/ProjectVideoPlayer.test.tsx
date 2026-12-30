import { createRef } from 'react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { fireEvent, render, screen } from '@testing-library/react'
import { i18n } from '@/shared/config'
import type { ProjectVideo } from '../model/types'
import ProjectVideoPlayer from './ProjectVideoPlayer'

const video: ProjectVideo = {
  base: '/videos/projects/demo/demo_tour-en',
  width: 1080,
  height: 1920,
  label: 'A tour of the demo',
  transcript: 'A blue elephant waves and says hello.',
}

const renderPlayer = () => render(<ProjectVideoPlayer video={video} playerRef={createRef()} />)

const player = () => screen.getByLabelText<HTMLVideoElement>(video.label)

// jsdom has no media loader to call.
const stubLoad = () => vi.spyOn(HTMLMediaElement.prototype, 'load').mockImplementation(() => {})

describe('ProjectVideoPlayer', () => {
  beforeEach(async () => {
    await i18n.changeLanguage('en')
  })

  afterEach(() => {
    vi.restoreAllMocks()
  })

  it('waits for the visitor with the browser controls and the poster of the video', () => {
    renderPlayer()

    expect(player().getAttribute('src')).toBe('/videos/projects/demo/demo_tour-en.mp4')
    expect(player().getAttribute('poster')).toBe('/videos/projects/demo/demo_tour-en-poster.webp')
    expect(player().getAttribute('preload')).toBe('metadata')
    expect(player().controls).toBe(true)
    expect(player().autoplay).toBe(false)
    expect(player().hasAttribute('playsinline')).toBe(true)
  })

  it('keeps the place of the video before it loads', () => {
    renderPlayer()

    expect(player().style.getPropertyValue('--project-video-ratio')).toBe(String(1080 / 1920))
    expect(getComputedStyle(player()).aspectRatio).toBe('var(--project-video-ratio)')
  })

  it('writes down what the video says and shows', () => {
    renderPlayer()

    const transcript = screen.getByText(video.transcript).closest('details')
    expect(transcript?.querySelector('summary')?.textContent).toBe('Transcript')
  })

  it('says that the video could not be loaded, asks for it again only on request and leaves playing to the visitor', () => {
    const load = stubLoad()
    renderPlayer()
    expect(screen.queryByRole('alert')).toBeNull()

    fireEvent.error(player())
    expect(screen.getByRole('alert').textContent).toBe('This video could not be loaded.')
    expect(load).not.toHaveBeenCalled()

    fireEvent.click(screen.getByRole('button', { name: 'Try again' }))
    expect(load).toHaveBeenCalledOnce()
    expect(player().autoplay).toBe(false)
    expect(screen.queryByRole('alert')).toBeNull()

    fireEvent.error(player())
    expect(screen.getByRole('alert').textContent).toBe('This video could not be loaded.')
  })

  it('hands the keyboard over to the player when the retry button goes away', () => {
    stubLoad()
    renderPlayer()
    fireEvent.error(player())
    const retry = screen.getByRole('button', { name: 'Try again' })
    retry.focus()
    fireEvent.click(retry)

    expect(document.activeElement).toBe(player())
  })

  it('prints an open transcript and none of its controls', () => {
    renderPlayer()
    fireEvent.error(player())

    expect(screen.getByText(video.transcript).closest('.wb-no-print')).toBeNull()
    expect(screen.getByText('Transcript').closest('.wb-no-print')).not.toBeNull()
    expect(screen.getByRole('alert').closest('.wb-no-print')).not.toBeNull()
    expect(screen.getByRole('button', { name: 'Try again' }).closest('.wb-no-print')).not.toBeNull()
  })

  it('speaks the language of the page', async () => {
    await i18n.changeLanguage('es')
    renderPlayer()
    fireEvent.error(player())

    expect(screen.getByText('Transcripción')).not.toBeNull()
    expect(screen.getByRole('alert').textContent).toBe('No se ha podido cargar este vídeo.')
    expect(screen.getByRole('button', { name: 'Reintentar' })).not.toBeNull()
  })
})
