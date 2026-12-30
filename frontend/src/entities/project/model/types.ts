import type { ProjectLink } from './projectLinks.ts'

export const PROJECT_TYPES = ['WEB', 'DESKTOP', 'MOBILE', 'OTHER'] as const

export type ProjectType = (typeof PROJECT_TYPES)[number]

// The JSON types every project type as a plain string; this narrows it at the data boundary.
export const toProjectType = (value: string): ProjectType => {
  const type = PROJECT_TYPES.find((known) => known === value)
  if (type === undefined) throw new Error(`Unknown project type in the project data: ${value}`)
  return type
}

export interface ProjectImage {
  // Path without the variant suffix; the files are `<base>-thumb.webp`, `<base>-800.webp`
  // and `<base>-full.webp` (see projectImages.ts).
  base: string
  // Intrinsic width of the -full file, so the cover can offer it in its srcset.
  fullWidth: number
  altEn: string
  altEs: string
}

// The first image is the card's cover, so a project carries at least one.
export type ProjectImages = [ProjectImage, ...ProjectImage[]]

// The JSON types the images as a plain list; this narrows it at the data boundary.
export const toProjectImages = (images: ProjectImage[], projectId: string): ProjectImages => {
  const [cover, ...rest] = images
  if (cover === undefined) throw new Error(`Project without images in the project data: ${projectId}`)
  return [cover, ...rest]
}

export interface ProjectVideo {
  // Path without the file suffix; the files are `<base>.mp4` and `<base>-poster.webp`
  // (see projectVideos.ts).
  base: string
  // Intrinsic size of both files, so the player keeps its place before it loads.
  width: number
  height: number
  label: string
  transcript: string
}

// #a-project-video-is-one-more-view-of-its-card
export interface ProjectVideos {
  en?: ProjectVideo
  es?: ProjectVideo
}

export interface ProjectArchitectureSpec {
  label: string
  detail: string
}

export interface Project {
  id: string
  titleEn: string
  titleEs: string
  descriptionEn: string
  descriptionEs: string
  architectureEn: ProjectArchitectureSpec[]
  architectureEs: ProjectArchitectureSpec[]
  technologies: string[]
  images: ProjectImages
  videos: ProjectVideos
  links: ProjectLink[]
  type: ProjectType
  featured: boolean
  order: number
}
