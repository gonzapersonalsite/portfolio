import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { describe, it, expect } from 'vitest'
import { SUPPORTED_LANGUAGES } from '@/shared/config'
import { PROJECT_LINK_KINDS } from '../model/projectLinks'
import {
  PROJECT_COVER_RATIO,
  PROJECT_IMAGE_VARIANT_WIDTH,
  projectImageUrl,
  type ProjectImageVariant,
} from '../model/projectImages'
import { projectVideoPosterUrl, projectVideoUrl } from '../model/projectVideos'
import { getAllProjects } from './projectApi'

const projects = getAllProjects()
const videos = projects.flatMap((project) =>
  SUPPORTED_LANGUAGES.flatMap((language) => {
    const video = project.videos[language]
    return video ? [{ projectId: project.id, language, video }] : []
  }),
)
const publicImages = new Set(Object.keys(import.meta.glob('/public/images/**/*')))
const publicVideos = Object.keys(import.meta.glob('/public/videos/**/*'))
const VARIANTS: readonly ProjectImageVariant[] = ['thumb', 'card', 'full']
const MAX_ALT_LENGTH = 250

const publicFile = (url: string): Buffer => readFileSync(resolve(import.meta.dirname, `../../../../public${url}`))

// Size from the WebP header: lossy (VP8), lossless (VP8L) and extended (VP8X) files.
const webpSize = (url: string): { width: number; height: number } => {
  const bytes = publicFile(url)
  const format = bytes.toString('ascii', 12, 16)
  if (format === 'VP8 ') return { width: bytes.readUInt16LE(26) & 0x3fff, height: bytes.readUInt16LE(28) & 0x3fff }
  if (format === 'VP8L') {
    const bits = bytes.readUInt32LE(21)
    return { width: (bits & 0x3fff) + 1, height: ((bits >>> 14) & 0x3fff) + 1 }
  }
  if (format === 'VP8X') return { width: bytes.readUIntLE(24, 3) + 1, height: bytes.readUIntLE(27, 3) + 1 }
  throw new Error(`not a WebP file: ${url}`)
}
const webpWidth = (url: string): number => webpSize(url).width

// Size from the track headers of an MP4 file, as 16.16 fixed point: the picture's is the one that has a size.
const mp4Size = (url: string): { width: number; height: number } => {
  const bytes = publicFile(url)
  for (let header = bytes.indexOf('tkhd'); header !== -1; header = bytes.indexOf('tkhd', header + 1)) {
    const size = header + (bytes[header + 4] === 1 ? 92 : 80)
    const width = bytes.readUInt32BE(size) / 0x10000
    if (width > 0) return { width, height: bytes.readUInt32BE(size + 4) / 0x10000 }
  }
  throw new Error(`no picture track in ${url}`)
}

describe('static project content', () => {
  it('has at least one project', () => {
    expect(projects.length).toBeGreaterThan(0)
  })

  it('satisfies the field contract', () => {
    for (const project of projects) {
      expect(project.id).toMatch(/^[a-z0-9]+(-[a-z0-9]+)*$/)
      expect(project.titleEn.length).toBeGreaterThan(0)
      expect(project.titleEs.length).toBeGreaterThan(0)
      expect(project.descriptionEn.length).toBeGreaterThan(0)
      expect(project.descriptionEs.length).toBeGreaterThan(0)
      expect(project.architectureEn.length).toBeGreaterThan(0)
      expect(project.architectureEs.length).toBe(project.architectureEn.length)
      for (const spec of [...project.architectureEn, ...project.architectureEs]) {
        expect(spec.label.length).toBeGreaterThan(0)
        expect(spec.detail.length).toBeGreaterThan(0)
      }
      expect(project.technologies.length).toBeGreaterThan(0)
      expect(['WEB', 'DESKTOP', 'MOBILE', 'OTHER']).toContain(project.type)
      expect(typeof project.featured).toBe('boolean')
      expect(typeof project.order).toBe('number')
    }
  })

  it('lists every technology once per project', () => {
    for (const project of projects) {
      expect(new Set(project.technologies).size, `duplicate technology in ${project.id}`).toBe(
        project.technologies.length,
      )
    }
  })

  it('keeps each image in the project folder, numbered by its gallery position', () => {
    for (const project of projects) {
      project.images.forEach((image, index) => {
        const position = String(index).padStart(2, '0')
        expect(image.base, project.id).toMatch(new RegExp(`^/images/projects/${project.id}/${position}-[\\w-]+$`))
      })
    }
  })

  it('ships the thumb, card and full variant of every image', () => {
    for (const project of projects) {
      for (const image of project.images) {
        for (const variant of VARIANTS) {
          const url = projectImageUrl(image, variant)
          expect(publicImages.has(`/public${url}`), `missing on disk: ${url}`).toBe(true)
        }
      }
    }
  })

  it('ships no project image that no project shows', () => {
    const shown = new Set(
      projects.flatMap((project) =>
        project.images.flatMap((image) => VARIANTS.map((variant) => `/public${projectImageUrl(image, variant)}`)),
      ),
    )
    const shipped = [...publicImages].filter((path) => path.startsWith('/public/images/projects/'))
    expect(shipped.filter((path) => !shown.has(path))).toEqual([])
  })

  it('records the real width of each image and never upscales a variant', () => {
    for (const project of projects) {
      for (const image of project.images) {
        expect(webpWidth(projectImageUrl(image, 'full')), image.base).toBe(image.fullWidth)
        expect(webpWidth(projectImageUrl(image, 'card')), image.base).toBe(
          Math.min(PROJECT_IMAGE_VARIANT_WIDTH.card, image.fullWidth),
        )
        expect(webpWidth(projectImageUrl(image, 'thumb')), image.base).toBe(
          Math.min(PROJECT_IMAGE_VARIANT_WIDTH.thumb, image.fullWidth),
        )
      }
    }
  })

  it('composes every cover at the card ratio, so the card never crops it', () => {
    for (const project of projects) {
      const cover = project.images[0]
      for (const variant of VARIANTS) {
        const { width, height } = webpSize(projectImageUrl(cover, variant))
        expect(width * PROJECT_COVER_RATIO.height, `${cover.base} ${variant}: ${width}x${height}`).toBe(
          height * PROJECT_COVER_RATIO.width,
        )
      }
    }
  })

  it('describes every image in both languages', () => {
    for (const project of projects) {
      for (const image of project.images) {
        for (const alt of [image.altEn, image.altEs]) {
          expect(alt.trim().length, image.base).toBeGreaterThan(0)
          expect(alt.length, `alt too long: ${image.base}`).toBeLessThanOrEqual(MAX_ALT_LENGTH)
        }
        expect(image.altEn, image.base).not.toBe(image.altEs)
      }
    }
  })

  it.each(videos)('keeps the $language video of $projectId in its folder, by language', (listed) => {
    const { projectId, language, video } = listed
    expect(video.base).toMatch(new RegExp(`^/videos/projects/${projectId}/[\\w-]+-${language}$`))
  })

  it('ships the file and the poster of every video, and no other', () => {
    const shown = videos.flatMap(({ video }) => [projectVideoUrl(video), projectVideoPosterUrl(video)])
    expect([...publicVideos].sort()).toEqual(shown.map((url) => `/public${url}`).sort())
  })

  it.each(videos)('records the real size of the $language video of $projectId and of its poster', ({ video }) => {
    const { width, height } = video
    expect(mp4Size(projectVideoUrl(video))).toEqual({ width, height })
    expect(webpSize(projectVideoPosterUrl(video))).toEqual({ width, height })
  })

  // A player that finds the index at the end has to go and look for it before it can start.
  it.each(videos)('ships the $language video of $projectId with its index first', ({ video }) => {
    const bytes = publicFile(projectVideoUrl(video))
    expect(bytes.indexOf('moov')).toBeGreaterThan(-1)
    expect(bytes.indexOf('moov')).toBeLessThan(bytes.indexOf('mdat'))
  })

  it.each(videos)('names the $language video of $projectId and writes down what it says', ({ video }) => {
    expect(video.label.trim().length).toBeGreaterThan(0)
    expect(video.label.length).toBeLessThanOrEqual(MAX_ALT_LENGTH)
    expect(video.transcript.length).toBeGreaterThan(video.label.length)
  })

  it('only links known kinds over https, each address once per project', () => {
    for (const project of projects) {
      for (const link of project.links) {
        expect(Object.keys(PROJECT_LINK_KINDS), `${project.id}: ${link.kind}`).toContain(link.kind)
        expect(new URL(link.url).protocol, link.url).toBe('https:')
      }
      const urls = project.links.map((link) => link.url)
      expect(new Set(urls).size, `duplicate link in ${project.id}`).toBe(urls.length)
    }
  })

  it('is sorted by ascending order', () => {
    const orders = projects.map((p) => p.order)
    const sorted = [...orders].sort((a, b) => a - b)
    expect(orders).toEqual(sorted)
  })

  it('has no duplicate ids', () => {
    const ids = projects.map((p) => p.id)
    expect(new Set(ids).size).toBe(ids.length)
  })
})
