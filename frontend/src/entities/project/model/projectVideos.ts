import type { ProjectVideo } from './types.ts'

export const projectVideoUrl = (video: ProjectVideo): string => `${video.base}.mp4`

export const projectVideoPosterUrl = (video: ProjectVideo): string => `${video.base}-poster.webp`
