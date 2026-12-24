import { beforeEach, describe, expect, it } from 'vitest'
import { fireEvent, render, screen, within } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { Navbar } from '@/widgets/navbar'
import { LanguageProvider } from '@/features/language-switch'
import { ThemeProvider } from '@/features/theme-switch'
import { i18n } from '@/shared/config'

const renderNavbar = (path: string) =>
  render(
    <MemoryRouter initialEntries={[path]}>
      <LanguageProvider>
        <ThemeProvider>
          <Navbar />
        </ThemeProvider>
      </LanguageProvider>
    </MemoryRouter>,
  )

describe('Navbar', () => {
  beforeEach(async () => {
    window.localStorage.clear()
    await i18n.changeLanguage('en')
  })

  it.each(['/en/skills', '/en/skills/', '/EN/SKILLS/'])(
    'marks the current page in the desktop navigation at %s',
    (path) => {
      renderNavbar(path)

      const nav = within(screen.getByRole('banner')).getByRole('navigation', { name: 'Main navigation' })
      const links = within(nav).getAllByRole('link')
      expect(links.map((link) => link.textContent)).toEqual([
        'Home',
        'About',
        'Skills',
        'Experience',
        'Projects',
        'Contact',
      ])
      expect(
        links.filter((link) => link.getAttribute('aria-current') === 'page').map((link) => link.textContent),
      ).toEqual(['Skills'])
      expect(within(nav).getByRole('link', { current: 'page' }).getAttribute('href')).toBe('/en/skills')
    },
  )

  it.each(['/en/projects', '/en/projects/', '/EN/PROJECTS/'])(
    'marks the current page in the native mobile dialog drawer at %s',
    (path) => {
      renderNavbar(path)
      const menuButton = screen.getByRole('button', { name: 'Open menu' })
      expect(menuButton.getAttribute('aria-expanded')).toBe('false')

      fireEvent.click(menuButton)

      expect(menuButton.getAttribute('aria-expanded')).toBe('true')
      const drawer = screen.getByRole('dialog', { name: 'Menu' })
      expect(drawer.tagName).toBe('DIALOG')
      expect(menuButton.getAttribute('aria-controls')).toBe(drawer.id)
      expect(drawer.querySelector('p')?.textContent).toBe('GONZALO MARTÍNEZ GARCÍA')
      const current = within(within(drawer).getByRole('navigation')).getByRole('link', { current: 'page' })
      expect(current.textContent).toBe('Projects')
      expect(current.getAttribute('href')).toBe('/en/projects')
    },
  )

  // #brand-accent-marks-the-surname
  it('accents both surnames of the brand and leaves the first name in the text colour', () => {
    renderNavbar('/en')

    const brand = within(screen.getByRole('banner')).getByRole('link', { name: 'GONZALO MARTÍNEZ GARCÍA' })
    expect(brand.querySelector('.site-brand__surname')?.textContent).toBe('MARTÍNEZ GARCÍA')
  })

  it('points navigation links to root paths and marks the current page when viewing Spanish routes', async () => {
    await i18n.changeLanguage('es')
    renderNavbar('/skills')

    const nav = within(screen.getByRole('banner')).getByRole('navigation', { name: 'Navegación principal' })
    const current = within(nav).getByRole('link', { current: 'page' })
    expect(current.textContent).toBe('Habilidades')
    expect(current.getAttribute('href')).toBe('/skills')
    expect(within(nav).getByRole('link', { name: 'Inicio' }).getAttribute('href')).toBe('/')
  })

  it('does not mark a page for an unknown address sharing a route prefix', () => {
    renderNavbar('/projects/missing')

    const nav = within(screen.getByRole('banner')).getByRole('navigation', { name: 'Main navigation' })
    expect(within(nav).queryByRole('link', { current: 'page' })).toBeNull()
  })

  it.each(['Escape', 'navigation', 'backdrop'] as const)(
    'closes the mobile drawer cleanly and restores focus via %s',
    (action) => {
      renderNavbar('/skills')
      const menuButton = screen.getByRole('button', { name: 'Open menu' })
      menuButton.focus()
      fireEvent.click(menuButton)

      const drawer = screen.getByRole('dialog', { name: 'Menu' })
      expect(drawer.contains(document.activeElement)).toBe(true)

      if (action === 'Escape') {
        fireEvent.keyDown(drawer, { key: 'Escape' })
      } else if (action === 'backdrop') {
        fireEvent.click(drawer)
      } else {
        fireEvent.click(within(drawer).getByRole('link', { name: 'About' }))
      }

      expect(menuButton.getAttribute('aria-expanded')).toBe('false')
      expect(drawer.hasAttribute('open')).toBe(false)
      expect(document.activeElement).toBe(menuButton)
    },
  )
})
