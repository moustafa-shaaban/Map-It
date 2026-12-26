// src/utils/drf.ts
import { isAxiosError } from 'axios'

// Flatten any DRF error shape (string | string[] | nested object) into one message
export function flatten(e: unknown): string {
  if (typeof e === 'string') return e
  if (Array.isArray(e)) return e.map(flatten).filter(Boolean).join(' ')
  if (e && typeof e === 'object') return Object.values(e).map(flatten).filter(Boolean).join(' ')
  return ''
}

// Zod issues (objects with .message) and server strings -> one display string
export const errText = (errors: unknown[]) =>
  errors
    .map((e) => (typeof e === 'string' ? e : (e as { message?: string } | undefined)?.message))
    .filter(Boolean)
    .join(', ')

// DRF 400 -> { fields: { name: '...' }, form?: '...' }, the shape TanStack Form's onSubmitAsync expects
export function toFormErrors(err: unknown): { form?: string; fields: Record<string, string> } {
  if (isAxiosError(err) && err.response?.status === 400 && err.response.data && typeof err.response.data === 'object') {
    const { non_field_errors, detail, ...rest } = err.response.data as Record<string, unknown>
    const fields: Record<string, string> = {}
    for (const [k, v] of Object.entries(rest)) fields[k] = flatten(v)
    const form = flatten(non_field_errors) || flatten(detail)
    return { fields, ...(form ? { form } : {}) }
  }
  return { fields: {}, form: 'Unexpected server error. Please try again.' }
}