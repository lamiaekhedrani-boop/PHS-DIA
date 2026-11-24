import { useId } from 'react'
import type { ComponentPropsWithoutRef } from 'react'
import styles from './Input.module.css'

type InputProps = ComponentPropsWithoutRef<'input'> & { label: string }

export function Input({ label, id, className, ...props }: InputProps) {
  const generatedId = useId()
  const inputId = id ?? generatedId

  return (
    <div className={styles.field}>
      <label htmlFor={inputId}>{label}</label>
      <input {...props} id={inputId} className={[styles.input, className].filter(Boolean).join(' ')} />
    </div>
  )
}
