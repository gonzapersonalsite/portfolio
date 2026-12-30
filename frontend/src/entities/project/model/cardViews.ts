import type { ProjectVideo } from './types.ts'

export type CardView = 'view' | 'video' | 'architecture'

export const cardViewsFor = (video: ProjectVideo | undefined): readonly CardView[] =>
  video ? ['view', 'video', 'architecture'] : ['view', 'architecture']

// #a-project-video-is-one-more-view-of-its-card
export const shownCardView = (chosen: CardView, offered: readonly CardView[]): CardView =>
  offered.includes(chosen) ? chosen : 'view'
