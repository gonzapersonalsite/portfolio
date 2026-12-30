import React, { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { RichTextRenderer } from '@/shared/ui'
import { projectVideoPosterUrl, projectVideoUrl } from '../model/projectVideos'
import type { ProjectVideo } from '../model/types'
import './ProjectVideoPlayer.css'

interface ProjectVideoPlayerProps {
  readonly video: ProjectVideo
  // The card's own: it pauses the video when something covers it.
  readonly playerRef: React.RefObject<HTMLVideoElement | null>
}

const ProjectVideoPlayer: React.FC<ProjectVideoPlayerProps> = ({ video, playerRef }) => {
  const { t } = useTranslation()
  const [failed, setFailed] = useState(false)

  const ratio: React.CSSProperties & { '--project-video-ratio': number } = {
    '--project-video-ratio': video.width / video.height,
  }

  const retry = () => {
    const player = playerRef.current
    if (!player) return
    setFailed(false)
    // The retry button is about to go: the keyboard stays with what it asked for.
    player.focus()
    player.load()
  }

  return (
    <div className="project-video">
      <video
        ref={playerRef}
        className="project-video__player"
        style={ratio}
        src={projectVideoUrl(video)}
        poster={projectVideoPosterUrl(video)}
        width={video.width}
        height={video.height}
        aria-label={video.label}
        controls
        playsInline
        preload="metadata"
        tabIndex={0}
        onError={() => setFailed(true)}
      />
      {failed ? (
        <div className="project-video__failure wb-no-print">
          <p role="alert">{t('projects.video.loadError')}</p>
          <button type="button" className="wb-btn-secondary" onClick={retry}>
            {t('projects.video.retry')}
          </button>
        </div>
      ) : null}
      <details className="project-video__transcript">
        <summary className="wb-no-print">{t('projects.video.transcript')}</summary>
        <RichTextRenderer text={video.transcript} variant="body2" />
      </details>
    </div>
  )
}

export default ProjectVideoPlayer
