// src/pages/places/usePlaceFilters.ts
import { computed, reactive } from 'vue'
import type { PlacesPlacesListData } from '@/api/client'

export interface PlaceFilters {
  search: string
  name: string
  type: number | null
  tags: number[]
  verified: boolean | null
  min_rating: number | null
  max_rating: number | null
  min_review_count: number | null
  max_review_count: number | null
}

export const emptyFilters = (): PlaceFilters => ({
  search: '', name: '', type: null, tags: [], verified: null,
  min_rating: null, max_rating: null, min_review_count: null, max_review_count: null,
})

type ListQuery = NonNullable<PlacesPlacesListData['query']>

export function usePlaceFilters() {
  const filters = reactive<PlaceFilters>(emptyFilters())

  // conditional spreads instead of `key: undefined` (also compiles with exactOptionalPropertyTypes)
  const filterQuery = computed<ListQuery>(() => ({
    ...(filters.search ? { search: filters.search } : {}),
    ...(filters.name ? { name: filters.name } : {}),
    ...(filters.type !== null ? { type: filters.type } : {}),
    ...(filters.tags.length ? { tags: [...filters.tags] } : {}),
    ...(filters.verified !== null ? { verified: filters.verified } : {}),
    ...(filters.min_rating !== null ? { min_rating: filters.min_rating } : {}),
    ...(filters.max_rating !== null ? { max_rating: filters.max_rating } : {}),
    ...(filters.min_review_count !== null ? { min_review_count: filters.min_review_count } : {}),
    ...(filters.max_review_count !== null ? { max_review_count: filters.max_review_count } : {}),
  }))

  const reset = () => Object.assign(filters, emptyFilters())
  return { filters, filterQuery, reset }
}