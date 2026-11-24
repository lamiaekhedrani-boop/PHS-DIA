import type { ComponentPropsWithRef, ReactNode } from 'react'
import { Button } from './Button'
import styles from './IconButton.module.css'

type IconButtonProps = Omit<ComponentPropsWithRef<'button'>, 'children' | 'aria-label'> & {
  label: string
  icon: ReactNode
}

export function IconButton({ label, icon, className, ref, ...props }: IconButtonProps) {
  return (
    <Button {...props} ref={ref} variant="secondary" aria-label={label} className={[styles.icon, className].filter(Boolean).join(' ')}>
      <span aria-hidden="true">{icon}</span>
    </Button>
  )
}
