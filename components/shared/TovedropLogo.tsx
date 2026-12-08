import React from 'react'
import { cn } from '@/lib/utils'

interface TovedropLogoProps {
  /** Pixel size of the square logo mark */
  iconSize?: number
  /** Whether to render the TOVEDROP wordmark beside the icon */
  showText?: boolean
  /** Wordmark color variant */
  variant?: 'default' | 'on-brand' | 'light'
  className?: string
  iconClassName?: string
  textClassName?: string
}

/**
 * Reusable TOVEDROP brand mark and wordmark lockup.
 */
export function TovedropLogo({
  iconSize = 32,
  showText = true,
  variant = 'default',
  className,
  iconClassName,
  textClassName,
}: TovedropLogoProps) {
  const toveColor =
    variant === 'on-brand'
      ? 'text-white'
      : variant === 'light'
        ? 'text-black'
        : 'text-foreground'

  const dropColor =
    variant === 'on-brand'
      ? 'text-white/90'
      : variant === 'light'
        ? 'text-orange-600'
        : 'text-orange-brand'

  return (
    <span className={cn('inline-flex items-center gap-2 select-none', className)}>
      <img
        src="/logo.png"
        alt="TOVEDROP logo"
        width={iconSize}
        height={iconSize}
        style={{ width: iconSize, height: iconSize }}
        className={cn(
          'shrink-0 rounded-[22%] object-contain bg-white ring-1 ring-black/10 dark:ring-white/15',
          iconClassName
        )}
      />
      {showText && (
        <span
          className={cn('font-black tracking-tight leading-none', textClassName)}
          style={{ letterSpacing: '-0.025em' }}
        >
          <span className={toveColor}>TOVE</span>
          <span className={dropColor}>DROP</span>
        </span>
      )}
    </span>
  )
}
