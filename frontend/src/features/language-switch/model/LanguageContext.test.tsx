import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest'
import { renderHook, act } from '@testing-library/react'
import React from 'react'
import { BrowserRouter, MemoryRouter, useLocation } from 'react-router-dom'
import { useLanguage, LanguageProvider } from '@/features/language-switch'
import { APP_ROUTES, i18n } from '@/shared/config'

const renderLanguage = (initialEntry = '/') =>
  renderHook(
    () => ({
      ...useLanguage(),
      pathname: useLocation().pathname,
      search: useLocation().search,
    }),
    {
      wrapper: ({ children }: { children: React.ReactNode }) => (
        <MemoryRouter initialEntries={[initialEntry]}>
          <LanguageProvider>{children}</LanguageProvider>
        </MemoryRouter>
      ),
    },
  )

describe('LanguageProvider', () => {
  beforeEach(async () => {
    window.localStorage.clear()
    await i18n.changeLanguage('en')
  })

  afterEach(() => {
    vi.restoreAllMocks()
  })

  it('starts with the language i18n resolved and sets the document language', () => {
    const { result } = renderLanguage()

    expect(result.current.language).toBe('en')
    expect(document.documentElement.lang).toBe('en')
  })

  it('does not save the language of the address, which the visitor did not choose', () => {
    renderLanguage('/en/about')

    expect(window.localStorage.getItem('language')).toBeNull()
  })

  it('applies, saves and reflects in the URL the language the visitor chooses', () => {
    const { result } = renderLanguage('/en/projects')

    act(() => result.current.setLanguage('es'))

    expect(result.current.language).toBe('es')
    expect(result.current.pathname).toBe('/projects')
    expect(i18n.language).toBe('es')
    expect(document.documentElement.lang).toBe('es')
    expect(window.localStorage.getItem('language')).toBe('es')

    act(() => result.current.setLanguage('en'))

    expect(result.current.language).toBe('en')
    expect(result.current.pathname).toBe('/en/projects')
    expect(window.localStorage.getItem('language')).toBe('en')
  })

  it('switches the language and path prefix on an unknown 404 route', () => {
    const { result } = renderLanguage('/en/missing-page')

    act(() => result.current.setLanguage('es'))

    expect(result.current.language).toBe('es')
    expect(result.current.pathname).toBe('/missing-page')
  })

  it('starts in English when the visitor lands on a /en route', async () => {
    await i18n.changeLanguage('es')
    const { result } = renderLanguage('/en/about')

    expect(result.current.language).toBe('en')
    expect(result.current.pathname).toBe('/en/about')
    expect(document.documentElement.lang).toBe('en')
  })

  it('saves the language of a ?lang= link, rewrites to the localized route and drops the parameter', () => {
    const { result } = renderLanguage('/about?lang=en&ref=cv')

    expect(window.localStorage.getItem('language')).toBe('en')
    expect(result.current.pathname).toBe('/en/about')
    expect(result.current.search).toBe('?ref=cv')
  })

  it('drops an unsupported ?lang= value without saving it', () => {
    const { result } = renderLanguage('/?lang=fr')

    expect(window.localStorage.getItem('language')).toBeNull()
    expect(result.current.search).toBe('')
  })

  it('keeps working when the browser blocks site data', () => {
    vi.spyOn(window, 'localStorage', 'get').mockImplementation(() => {
      throw new DOMException('Access is denied for this document.', 'SecurityError')
    })
    const { result } = renderLanguage()

    act(() => result.current.setLanguage('es'))

    expect(result.current.language).toBe('es')
  })

  it('throws when used outside provider', () => {
    const spy = vi.spyOn(console, 'error').mockImplementation(() => {})
    expect(() => renderHook(() => useLanguage())).toThrow('useLanguage must be used within a LanguageProvider')
    spy.mockRestore()
  })
})

// i18n resolves the language of a visit when its module loads, so each visit loads the modules again.
const visit = async (address: string) => {
  window.history.replaceState(null, '', address)
  vi.resetModules()
  const site = await import('@/features/language-switch')

  return renderHook(() => ({ language: site.useLanguage().language, pathname: useLocation().pathname }), {
    wrapper: ({ children }: { children: React.ReactNode }) => (
      <BrowserRouter>
        <site.LanguageProvider>{children}</site.LanguageProvider>
      </BrowserRouter>
    ),
  })
}

describe('a visit from an English browser', () => {
  beforeEach(() => {
    window.localStorage.clear()
    vi.spyOn(window.navigator, 'language', 'get').mockReturnValue('en-US')
  })

  afterEach(() => {
    vi.restoreAllMocks()
  })

  it.each(APP_ROUTES)('stays at the Spanish address $path, in Spanish', async ({ path }) => {
    const { result } = await visit(path)

    expect(result.current).toEqual({ language: 'es', pathname: path })
    expect(document.documentElement.lang).toBe('es')
  })

  it('goes from a Spanish address to the English one when the visitor chose English before', async () => {
    window.localStorage.setItem('language', 'en')

    const { result } = await visit('/about')

    expect(result.current).toEqual({ language: 'en', pathname: '/en/about' })
  })
})
