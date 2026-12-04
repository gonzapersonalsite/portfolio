import { afterEach, describe, expect, it, vi } from 'vitest'
import { act, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { Link, MemoryRouter, Outlet } from 'react-router-dom'
import { i18n } from '@/shared/config'
import { ErrorBoundary } from '@/shared/ui'
import AppRouter from './AppRouter'

vi.mock('../layouts', () => ({
  PublicLayout: () => (
    <>
      <Link to="/projects">Projects</Link>
      <Link to="/about">About</Link>
      <Outlet />
    </>
  ),
}))

vi.mock('@/pages/home', () => ({ default: () => <h1>Home page</h1> }))
vi.mock('@/pages/about', () => {
  throw new Error('Page chunk unavailable')
})
vi.mock('@/pages/skills', () => ({ default: () => <h1>Skills page</h1> }))
vi.mock('@/pages/experience', () => ({ default: () => <h1>Experience page</h1> }))
vi.mock('@/pages/projects', () => ({ default: () => <h1>Projects page</h1> }))
vi.mock('@/pages/contact', () => ({ default: () => <h1>Contact page</h1> }))
vi.mock('@/pages/not-found', () => ({ default: () => <h1>Not found page</h1> }))

afterEach(() => {
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
})

describe('AppRouter intent prefetch', () => {
  it('warms a page on hover or focus and reports speculative failures without disrupting the page', async () => {
    const requestIdleCallback = vi.fn<(callback: IdleRequestCallback) => number>().mockReturnValue(1)
    vi.stubGlobal('requestIdleCallback', requestIdleCallback)
    const warning = vi.spyOn(console, 'warn').mockImplementation(() => undefined)
    const error = vi.spyOn(console, 'error').mockImplementation(() => undefined)

    render(
      <ErrorBoundary>
        <MemoryRouter>
          <AppRouter />
        </MemoryRouter>
      </ErrorBoundary>,
    )
    expect(await screen.findByRole('heading', { name: 'Home page' })).toBeTruthy()
    expect(requestIdleCallback).not.toHaveBeenCalled()
    expect(warning).not.toHaveBeenCalled()

    fireEvent.pointerOver(screen.getByRole('link', { name: 'About' }))

    // expect.any is typed any: held as unknown, it keeps the matcher without letting any spread.
    const anError: unknown = expect.any(Error)
    await waitFor(() =>
      expect(warning).toHaveBeenCalledWith({ event: 'page-prefetch-failed', route: '/about', error: anError }),
    )
    expect(screen.getByRole('heading', { name: 'Home page' })).toBeTruthy()

    fireEvent.focusIn(screen.getByRole('link', { name: 'About' }))
    await waitFor(() => expect(warning).toHaveBeenCalledTimes(2))

    fireEvent.click(screen.getByRole('link', { name: 'Projects' }))
    expect(await screen.findByRole('heading', { name: 'Projects page' })).toBeTruthy()

    fireEvent.click(screen.getByRole('link', { name: 'About' }))
    expect(await screen.findByRole('heading', { name: i18n.t('common.errorBoundaryTitle') })).toBeTruthy()
    expect(error).toHaveBeenCalledWith('ErrorBoundary caught an error:', expect.any(Error), expect.any(Object))
  })

  it('does not warm a page when saveData is enabled on navigator.connection', async () => {
    const warning = vi.spyOn(console, 'warn').mockImplementation(() => undefined)
    Object.defineProperty(window.navigator, 'connection', {
      configurable: true,
      value: { saveData: true, effectiveType: '4g' },
    })

    render(
      <MemoryRouter>
        <AppRouter />
      </MemoryRouter>,
    )
    expect(await screen.findByRole('heading', { name: 'Home page' })).toBeTruthy()

    fireEvent.pointerOver(screen.getByRole('link', { name: 'About' }))
    // The rejected chunk import would settle on a microtask; let a task go by and confirm
    // the prefetch never started.
    await act(async () => {
      await new Promise((resolve) => setTimeout(resolve, 20))
    })
    expect(warning).not.toHaveBeenCalled()

    Object.defineProperty(window.navigator, 'connection', {
      configurable: true,
      value: undefined,
    })
  })

  it('renders the custom 404 page inside PublicLayout for unknown routes', async () => {
    render(
      <MemoryRouter initialEntries={['/unknown-route']}>
        <AppRouter />
      </MemoryRouter>,
    )

    expect(await screen.findByRole('heading', { name: 'Not found page' })).toBeTruthy()
    expect(screen.getByRole('link', { name: 'Projects' })).toBeTruthy()
  })
})
