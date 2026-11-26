import { withSentryConfig } from '@sentry/nextjs/config'
import withPWAInit from 'next-pwa'

const securityHeaders = [
  {
    key: 'X-Content-Type-Options',
    value: 'nosniff',
  },
  {
    key: 'X-Frame-Options',
    value: 'SAMEORIGIN',
  },
  {
    key: 'Referrer-Policy',
    value: 'strict-origin-when-cross-origin',
  },
  {
    key: 'Content-Security-Policy',
    value: "default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval'; style-src 'self' 'unsafe-inline'; img-src 'self' data: https:; font-src 'self' data:; connect-src 'self' https: wss:; frame-ancestors 'none';",
  }
];

/** @type {import('next').NextConfig} */
const nextConfig = {
  poweredByHeader: false,
  serverExternalPackages: ['@prisma/client', 'bcryptjs'],
  typescript: {
    ignoreBuildErrors: true,
  },
  images: {
    unoptimized: true,
  },
  turbopack: {},
  async redirects() {
    return [
      { source: '/login', destination: '/auth', permanent: false },
      { source: '/signin', destination: '/auth', permanent: false },
      { source: '/signup', destination: '/auth?tab=signup', permanent: false },
      { source: '/register', destination: '/auth?tab=signup', permanent: false },
      { source: '/app', destination: '/dashboard', permanent: false },
      { source: '/home', destination: '/', permanent: false },
      { source: '/trips', destination: '/dashboard', permanent: false },
    ]
  },
  async headers() {
    return [
      {
        source: '/(.*)',
        headers: securityHeaders,
      },
    ]
  },
}

const withPWA = withPWAInit({
  dest: 'public',
  register: true,
  skipWaiting: true,
  sw: 'sw-custom.js',          // Use our hand-crafted service worker
  disable: false,              // Always register SW so push works in all envs
  buildExcludes: [/.*\.map$/, /.*\.js\.map$/, /middleware-manifest\.json$/],
  publicExcludes: ['!noprecache/**/*', '!*.map', '!**/*.map'],
})

export default withSentryConfig(
  withPWA(nextConfig),
  {
    silent: true,
    org: "tovedrop",
    project: "tovedrop-web",
  },
  {
    widenClientFileUpload: true,
    transpileClientSDK: true,
    hideSourceMaps: true,
    disableLogger: true,
    automaticVercelMonitors: true,
  }
)
