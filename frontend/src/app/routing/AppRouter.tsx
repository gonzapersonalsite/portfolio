import React, { Suspense, useEffect } from 'react'
import { Routes, Route } from 'react-router-dom'
import { PublicLayout } from '../layouts'
import { APP_ROUTES, findAppRoute, localizedPath, type Language, type RouteId } from '@/shared/config'
import {
  AboutSkeleton,
  ContactSkeleton,
  ExperienceSkeleton,
  HomeSkeleton,
  NotFoundSkeleton,
  ProjectsSkeleton,
  SkillsSkeleton,
} from '@/shared/ui'

type PageModule = { default: React.ComponentType }

interface NetworkInformationLike {
  readonly saveData?: boolean
  readonly effectiveType?: string
}

const isConstrainedConnection = (): boolean => {
  if (typeof navigator !== 'undefined' && /Android|iPhone|iPad|iPod|Mobi/i.test(navigator.userAgent)) {
    return true
  }
  const connection = (navigator as Navigator & { connection?: NetworkInformationLike }).connection
  if (!connection) return false
  if (connection.saveData === true) return true
  return (
    connection.effectiveType === 'slow-2g' || connection.effectiveType === '2g' || connection.effectiveType === '3g'
  )
}

// Each page chunk is loaded from one place: React.lazy renders it and the intent prefetch warms it.
const PAGE_LOADERS: Record<RouteId, () => Promise<PageModule>> = {
  home: () => import('@/pages/home'),
  about: () => import('@/pages/about'),
  skills: () => import('@/pages/skills'),
  experience: () => import('@/pages/experience'),
  projects: () => import('@/pages/projects'),
  contact: () => import('@/pages/contact'),
}

const PAGE_SKELETONS: Record<RouteId, React.ReactNode> = {
  home: <HomeSkeleton />,
  about: <AboutSkeleton />,
  skills: <SkillsSkeleton />,
  experience: <ExperienceSkeleton />,
  projects: <ProjectsSkeleton />,
  contact: <ContactSkeleton />,
}

const PAGES = APP_ROUTES.map((route) => ({ ...route, Page: React.lazy(PAGE_LOADERS[route.id]) }))
const NotFoundPage = React.lazy(() => import('@/pages/not-found'))

// Warm a page's lazy chunk only when the visitor hovers or focuses its link
// (`#intent-based-page-prefetch`). Constrained mobile networks (saveData / 2G / 3G)
// preload nothing, so this never competes with critical resources.
function useIntentPrefetch() {
  useEffect(() => {
    if (isConstrainedConnection()) {
      return undefined
    }

    const warmed = new Set<RouteId>()
    const prefetch = (id: RouteId, path: string) => {
      if (warmed.has(id)) return
      warmed.add(id)
      void PAGE_LOADERS[id]().catch((error: unknown) => {
        // A speculative failure must not interrupt the current page, and forgetting the
        // route lets a later hover retry it. Navigation still uses React.lazy, which
        // sends a load failure to the error boundary.
        warmed.delete(id)
        console.warn({ event: 'page-prefetch-failed', route: path, error })
      })
    }

    const onIntent = (event: Event) => {
      const target = event.target
      if (!(target instanceof Element)) return
      const anchor = target.closest('a[href]')
      if (!(anchor instanceof HTMLAnchorElement) || anchor.origin !== window.location.origin) return
      const relatedTarget = event.type === 'pointerover' ? (event as PointerEvent).relatedTarget : null
      if (relatedTarget instanceof Node && anchor.contains(relatedTarget)) return
      const route = findAppRoute(anchor.pathname)
      if (route) prefetch(route.id, route.path)
    }

    document.addEventListener('pointerover', onIntent)
    document.addEventListener('focusin', onIntent)
    return () => {
      document.removeEventListener('pointerover', onIntent)
      document.removeEventListener('focusin', onIntent)
    }
  }, [])
}

const renderRoutes = (language: Language) =>
  PAGES.map(({ id, path, Page }) => {
    const element = (
      <Suspense fallback={PAGE_SKELETONS[id]}>
        <Page />
      </Suspense>
    )
    const routePath = localizedPath(path, language)
    return routePath === '/' ? (
      <Route key={`${language}-${id}`} index element={element} />
    ) : (
      <Route key={`${language}-${id}`} path={routePath} element={element} />
    )
  })

export default function AppRouter() {
  useIntentPrefetch()

  return (
    <Routes>
      <Route path="/" element={<PublicLayout />}>
        {renderRoutes('en')}
        {renderRoutes('es')}
        <Route
          path="*"
          element={
            <Suspense fallback={<NotFoundSkeleton />}>
              <NotFoundPage />
            </Suspense>
          }
        />
      </Route>
    </Routes>
  )
}
