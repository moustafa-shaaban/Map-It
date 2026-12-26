<!-- src/pages/places/PlacesPage.vue -->
<script setup lang="ts">
import { computed, reactive, ref, watch } from 'vue'
import { useQuasar, type QTableProps } from 'quasar'
import { useMutation, useQuery, useQueryClient, keepPreviousData } from '@tanstack/vue-query'

import type { Place, PlacesPlacesListData } from '@/api/client'
import {
  placesPlacesListOptions,
  placesPlacesListQueryKey,
  placesPlacesDestroyMutation,
  placesTypesListOptions,
  placesTagsListOptions,
} from '@/api/client/@tanstack/vue-query.gen'
import PlaceForm from '@/components/places/PlaceForm.vue'
import { confirmDialog } from '@/utils'

const $q = useQuasar()
const qc = useQueryClient()

/* ------------------------------ Dialog state ----------------------- */
const dialogOpen = ref(false)
const editing = ref<Place | null>(null)
function openDialog(row?: Place) {
  editing.value = row ?? null
  dialogOpen.value = true
}

/* ------------------------------ Filters + paging ------------------- */
const page = ref(1)
const rowsPerPage = ref(10)

interface Filters {
  search: string
  type: number | null
  tags: number[]
  verified: boolean | null
  min_rating: number | null
  min_review_count: number | null
}
const emptyFilters = (): Filters => ({
  search: '', type: null, tags: [], verified: null, min_rating: null, min_review_count: null,
})
const filters = reactive<Filters>(emptyFilters())
watch(filters, () => { page.value = 1 }, { flush: 'sync' })
const toNum = (v: string | number | null) => (v === '' || v === null ? null : Number(v))

type ListQuery = NonNullable<PlacesPlacesListData['query']>
const listQuery = computed<ListQuery>(() => ({
  limit: rowsPerPage.value,
  offset: (page.value - 1) * rowsPerPage.value,
  ...(filters.search ? { search: filters.search } : {}),
  ...(filters.type !== null ? { type: filters.type } : {}),
  ...(filters.tags.length ? { tags: [...filters.tags] } : {}),
  ...(filters.verified !== null ? { verified: filters.verified } : {}),
  ...(filters.min_rating !== null ? { min_rating: filters.min_rating } : {}),
  ...(filters.min_review_count !== null ? { min_review_count: filters.min_review_count } : {}),
}))

/* ------------------------------ Queries ---------------------------- */
const placesQuery = useQuery(
  computed(() => ({
    ...placesPlacesListOptions({ query: listQuery.value }),
    placeholderData: keepPreviousData,
  })),
)
const typesQuery = useQuery({ ...placesTypesListOptions({ query: { limit: 1000 } }), staleTime: 5 * 60_000 })
const tagsQuery = useQuery({ ...placesTagsListOptions({ query: { limit: 1000 } }), staleTime: 5 * 60_000 })

const typeOptions = computed(() => (typesQuery.data.value?.results ?? []).map((t) => ({ label: t.name, value: t.id })))
const tagOptions = computed(() => (tagsQuery.data.value?.results ?? []).map((t) => ({ label: t.name, value: t.id })))
const typeName = (id: number) => typesQuery.data.value?.results.find((t) => t.id === id)?.name ?? id
const tagName = (id: number) => tagsQuery.data.value?.results.find((t) => t.id === id)?.name ?? id

/* ------------------------------ Delete ----------------------------- */
const deleteMutation = useMutation({
  ...placesPlacesDestroyMutation(),
  onSuccess: () => {
    if ((placesQuery.data.value?.results.length ?? 0) === 1 && page.value > 1) page.value--
    return qc.invalidateQueries({ queryKey: placesPlacesListQueryKey() })
  },
  onError: () => $q.notify({ type: 'negative', message: 'Could not delete place' }),
})

function confirmDelete(row: Place) {
  confirmDialog({
    title: 'Delete place',
    message: `Are you sure you want to delete "${row.name}"?`,
    okLabel: 'Delete',
    okColor: 'negative',
    okIcon: 'delete',
    successMessage: 'Place Deleted Successfully',
    onConfirm: async () => {
      await deleteMutation.mutateAsync({ path: { id: row.id } });
    },
  });
}

/* ------------------------------ Table ------------------------------ */
const columns: QTableProps['columns'] = [
  { name: 'name', label: 'Name', field: 'name', align: 'left' },
  { name: 'type', label: 'Type', field: 'type', align: 'left' },
  { name: 'tags', label: 'Tags', field: 'tags', align: 'left' },
  { name: 'phone', label: 'Phone', field: 'phone', align: 'left' },
  { name: 'verified', label: 'Verified', field: 'verified', align: 'center' },
  { name: 'rating', label: 'Rating', field: 'avg_rating', align: 'right', format: (v: number | null) => (v === null ? '—' : v.toFixed(1)) },
  { name: 'reviews', label: 'Reviews', field: 'review_count', align: 'right' },
  { name: 'actions', label: '', field: 'id', align: 'right' },
]

const pagination = computed({
  get: () => ({
    page: page.value,
    rowsPerPage: rowsPerPage.value,
    rowsNumber: placesQuery.data.value?.count ?? 0,
  }),
  set: (p) => {
    page.value = p.page
    rowsPerPage.value = p.rowsPerPage
  },
})
const onRequest: QTableProps['onRequest'] = ({ pagination: p }) => {
  page.value = p.page
  rowsPerPage.value = p.rowsPerPage
}

const verifiedOptions = [
  { label: 'All', value: null },
  { label: 'Verified', value: true },
  { label: 'Not verified', value: false },
]
</script>

<template>
  <q-page padding>
    <div class="row q-col-gutter-sm q-mb-md items-center">
      <div class="col-12 col-md-3">
        <q-input v-model="filters.search" debounce="400" clearable dense outlined label="Search name or description">
          <template #prepend><q-icon name="search" /></template>
        </q-input>
      </div>
      <div class="col-6 col-md-2">
        <q-select v-model="filters.type" :options="typeOptions" label="Type" emit-value map-options clearable dense outlined />
      </div>
      <div class="col-6 col-md-3">
        <q-select v-model="filters.tags" :options="tagOptions" label="Tags" multiple use-chips emit-value map-options clearable dense outlined />
      </div>
      <div class="col-6 col-md-2">
        <q-select v-model="filters.verified" :options="verifiedOptions" label="Verified" emit-value map-options dense outlined />
      </div>
      <div class="col-3 col-md-1">
        <q-input :model-value="filters.min_rating" type="number" min="0" max="5" step="0.5" label="Min ★" clearable dense outlined
          @update:model-value="(v) => (filters.min_rating = toNum(v as string | number | null))" />
      </div>
      <div class="col-3 col-md-1">
        <q-input :model-value="filters.min_review_count" type="number" min="0" label="Min reviews" clearable dense outlined
          @update:model-value="(v) => (filters.min_review_count = toNum(v as string | number | null))" />
      </div>
      <div class="col-auto">
        <q-btn flat icon="filter_alt_off" label="Clear" @click="Object.assign(filters, emptyFilters())" />
      </div>
    </div>

    <q-table
      title="Places"
      row-key="id"
      :rows="placesQuery.data.value?.results ?? []"
      :columns="columns"
      :loading="placesQuery.isFetching.value"
      v-model:pagination="pagination"
      :rows-per-page-options="[5, 10, 25, 50]"
      no-data-label="No places match your filters"
      flat
      bordered
      @request="onRequest"
    >
      <template #top-right>
        <q-btn color="primary" icon="add" label="New place" @click="openDialog()" />
      </template>

      <template #body-cell-type="props">
        <q-td :props="props">{{ typeName(props.row.type) }}</q-td>
      </template>
      <template #body-cell-tags="props">
        <q-td :props="props">
          <q-chip v-for="t in props.row.tags" :key="t" dense size="sm">{{ tagName(t) }}</q-chip>
        </q-td>
      </template>
      <template #body-cell-verified="props">
        <q-td :props="props">
          <q-icon :name="props.row.verified ? 'verified' : 'remove'" :color="props.row.verified ? 'positive' : 'grey'" />
        </q-td>
      </template>
      <template #body-cell-actions="props">
        <q-td :props="props">
          <q-btn flat round dense icon="edit" @click="openDialog(props.row)" />
          <q-btn flat round dense icon="delete" color="negative" @click="confirmDelete(props.row)" />
        </q-td>
      </template>
    </q-table>

    <q-banner v-if="placesQuery.isError.value" class="bg-negative text-white q-mt-md">Failed to load places.</q-banner>

    <PlaceForm v-model="dialogOpen" :place="editing" />
  </q-page>
</template>