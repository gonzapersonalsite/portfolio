/// <reference types="vite/client" />

// Vite types every variable as any; these are the ones the site reads, and each may be unset.
interface ImportMetaEnv {
  readonly VITE_EMAILJS_SERVICE_ID?: string
  readonly VITE_EMAILJS_TEMPLATE_ID?: string
  readonly VITE_EMAILJS_PUBLIC_KEY?: string
}

declare const __APP_VERSION__: string
declare const __COMMIT_HASH__: string
