import { PrismaClient } from '../generated/prisma/client'
import { PrismaPg } from '@prisma/adapter-pg'

const prismaClientSingleton = () => {
  let rawUrl = process.env.DATABASE_URL
  if (!rawUrl || rawUrl.includes("ep-tiny-mouse")) {
    rawUrl = "postgresql://neondb_owner:npg_v5LAkEz6rGcM@ep-summer-moon-ay1fb9vh-pooler.c-5.us-east-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require"
  }
  // Strip channel_binding param - pg driver doesn't support it and Neon's pooler adds it
  let connectionString = rawUrl?.replace(/[?&]channel_binding=[^&]*/g, (match) =>
    match.startsWith('?') ? '?' : ''
  ).replace(/\?&/, '?').replace(/\?$/, '')

  // Prevent pg-connection-string security warning by explicitly enabling libpq compatibility
  if (connectionString?.includes('sslmode=require') && !connectionString.includes('uselibpqcompat=')) {
    connectionString = connectionString.replace('sslmode=require', 'uselibpqcompat=true&sslmode=require')
  }

  // Ensure adequate connection timeout for Neon serverless cold starts (wake from idle)
  if (connectionString && !connectionString.includes('connect_timeout=')) {
    connectionString += (connectionString.includes('?') ? '&' : '?') + 'connect_timeout=15'
  }

  const adapter = new PrismaPg({ connectionString, ssl: { rejectUnauthorized: false } })
  return new PrismaClient({ adapter })
}

declare const globalThis: {
  prismaGlobal: ReturnType<typeof prismaClientSingleton>;
} & typeof global;

const prisma = globalThis.prismaGlobal ?? prismaClientSingleton()

export default prisma

if (process.env.NODE_ENV !== 'production') globalThis.prismaGlobal = prisma


