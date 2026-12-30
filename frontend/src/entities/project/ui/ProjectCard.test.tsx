import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { act, fireEvent, render, screen, within } from '@testing-library/react'
import { getAllProjects } from '../api/projectApi'
import { i18n } from '@/shared/config'
import type { Project, ProjectVideo } from '../model/types'
import ProjectCard, { type ProjectCardProps } from './ProjectCard'

const kanban = getAllProjects().find((project) => project.links.length > 1)!

const spanishVideo: ProjectVideo = {
  base: '/videos/projects/demo/demo_tour-es',
  width: 1080,
  height: 1920,
  label: 'Un paseo por la demo',
  transcript: 'Un elefante azul saluda.',
}
const englishVideo: ProjectVideo = {
  ...spanishVideo,
  base: '/videos/projects/demo/demo_tour-en',
  label: 'A tour of the demo',
}

// A project with a video only for the readers of Spanish.
const filmed: Project = { ...kanban, videos: { es: spanishVideo } }

const renderCard = (props: Pick<ProjectCardProps, 'titleComponent'> = {}) =>
  render(<ProjectCard project={kanban} {...props} />)

describe('ProjectCard', () => {
  beforeEach(async () => {
    window.localStorage.clear()
    await i18n.changeLanguage('en')
  })

  afterEach(() => {
    document.documentElement.style.removeProperty('font-size')
    vi.restoreAllMocks()
    vi.unstubAllGlobals()
  })

  it('follows the interface language', async () => {
    if (!kanban) throw new Error('expected a project with several links')
    renderCard({ titleComponent: 'h2' })

    const card = screen.getByRole('article', { name: kanban.titleEn })
    expect(within(card).getByRole('heading', { level: 2 }).textContent).toBe(kanban.titleEn)
  })

  it('uses h3 when configured under a section heading', async () => {
    if (!kanban) throw new Error('expected a project with several links')
    await i18n.changeLanguage('es')
    renderCard({ titleComponent: 'h3' })

    expect(screen.getByRole('heading', { level: 3 }).textContent).toBe(kanban.titleEs)
  })

  it('links each external action to its own url and binds it to the card heading', () => {
    if (!kanban) throw new Error('expected a project with several links')
    renderCard({ titleComponent: 'h3' })

    const links = screen.getAllByRole('link')
    expect(links.map((link) => link.getAttribute('href'))).toEqual(kanban.links.map((link) => link.url))
    const titleId = screen.getByRole('heading', { level: 3 }).id
    expect(links.every((link) => link.getAttribute('aria-describedby') === titleId)).toBe(true)
  })

  it('draws its high-contrast focus ring on the cover overlay without a redundant outer outline', () => {
    if (!kanban) throw new Error('expected a project with several links')
    const { container } = renderCard()
    const cover = screen.getByRole('button', { name: new RegExp(kanban.titleEn) })

    cover.focus()
    const originalMatches = cover.matches.bind(cover)
    Object.defineProperty(cover, 'matches', {
      configurable: true,
      value: (selector: string) => selector === ':focus-visible' || originalMatches(selector),
    })

    const overlay = getComputedStyle(container.querySelector<HTMLElement>('.preview-overlay')!)
    expect([overlay.outline, overlay.outlineOffset]).toEqual(['3px solid white', '-3px'])
    expect(overlay.boxShadow).toBe('inset 0 0 0 5px rgba(0, 0, 0, 0.87)')
    expect(getComputedStyle(cover).outline).toBe('none')
  })

  it("grows the gallery count mark with the reader's font size, like its number", () => {
    if (!kanban) throw new Error('expected a project with several links')
    document.documentElement.style.fontSize = '24px'
    const { container } = renderCard()

    const badge = container.querySelector('.project-card__gallery-badge')!
    const mark = badge.querySelector('svg')!
    expect(badge.textContent).toBe(String(kanban.images.length))
    expect(getComputedStyle(mark).fontSize).toBe('24px')
  })

  it('switches cleanly between Preview and Architecture Breakdown', () => {
    renderCard()

    const previewBtn = screen.getByRole('button', { name: 'Preview' })
    const archBtn = screen.getByRole('button', { name: 'Architecture' })
    expect(previewBtn.getAttribute('aria-pressed')).toBe('true')
    expect(archBtn.getAttribute('aria-pressed')).toBe('false')

    fireEvent.click(archBtn)

    expect(previewBtn.getAttribute('aria-pressed')).toBe('false')
    expect(archBtn.getAttribute('aria-pressed')).toBe('true')
    expect(screen.getByText('Architecture Breakdown')).toBeTruthy()
    const [firstSpec] = kanban.architectureEn
    if (!firstSpec) throw new Error('expected a project with an architecture breakdown')
    expect(screen.getByText(firstSpec.label)).toBeTruthy()
    expect(screen.getByText(firstSpec.detail)).toBeTruthy()
  })

  it('offers the video of the project as one more view, and leaves the screenshots at hand', async () => {
    await i18n.changeLanguage('es')
    render(<ProjectCard project={filmed} />)
    expect(screen.queryByLabelText('Un paseo por la demo')).toBeNull()

    fireEvent.click(screen.getByRole('button', { name: 'Vídeo' }))

    expect(screen.getByRole('button', { name: 'Vídeo' }).getAttribute('aria-pressed')).toBe('true')
    expect(screen.getByRole('button', { name: 'Vista' }).getAttribute('aria-pressed')).toBe('false')
    expect(screen.getByLabelText('Un paseo por la demo').tagName).toBe('VIDEO')
    expect(screen.getByRole('button', { name: `Ver capturas (${kanban.images.length})` })).toBeTruthy()

    fireEvent.click(screen.getByRole('button', { name: 'Vista' }))
    expect(screen.queryByLabelText('Un paseo por la demo')).toBeNull()
  })

  it('offers no video to a reader of a language it does not speak', () => {
    render(<ProjectCard project={filmed} />)

    expect(screen.getByRole('button', { name: 'Preview' })).toBeTruthy()
    expect(screen.queryByRole('button', { name: 'Video' })).toBeNull()
  })

  it('goes back to the preview when the page changes to a language without the video', async () => {
    await i18n.changeLanguage('es')
    render(<ProjectCard project={filmed} />)
    fireEvent.click(screen.getByRole('button', { name: 'Vídeo' }))

    await act(() => i18n.changeLanguage('en'))

    expect(screen.getByRole('button', { name: 'Preview' }).getAttribute('aria-pressed')).toBe('true')
    expect(screen.getByRole('button', { name: `Open image gallery for ${kanban.titleEn}` })).toBeTruthy()
  })

  it('starts afresh with the video of the other language when there is one in each', async () => {
    await i18n.changeLanguage('es')
    render(<ProjectCard project={{ ...filmed, videos: { es: spanishVideo, en: englishVideo } }} />)
    fireEvent.click(screen.getByRole('button', { name: 'Vídeo' }))
    fireEvent.error(screen.getByLabelText('Un paseo por la demo'))
    expect(screen.getByRole('alert')).toBeTruthy()

    await act(() => i18n.changeLanguage('en'))

    expect(screen.getByLabelText('A tour of the demo').tagName).toBe('VIDEO')
    expect(screen.queryByRole('alert')).toBeNull()
  })

  it('pauses the video when the gallery opens over it', async () => {
    vi.stubGlobal(
      'ResizeObserver',
      class {
        observe() {}
        disconnect() {}
      },
    )
    const pause = vi.spyOn(HTMLMediaElement.prototype, 'pause').mockImplementation(() => {})
    await i18n.changeLanguage('es')
    render(<ProjectCard project={filmed} />)
    fireEvent.click(screen.getByRole('button', { name: 'Vídeo' }))
    expect(pause).not.toHaveBeenCalled()

    fireEvent.click(screen.getByRole('button', { name: `Ver capturas (${kanban.images.length})` }))

    expect(screen.getByRole('dialog')).toBeTruthy()
    expect(pause).toHaveBeenCalledOnce()
  })
})
