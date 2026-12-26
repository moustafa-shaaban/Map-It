<!-- src/pages/places/TypesPage.vue -->
<script setup lang="ts">
import { computed, ref } from 'vue'
import { useQuasar, type QTableProps } from 'quasar'
import { useMutation, useQuery, useQueryClient, keepPreviousData } from '@tanstack/vue-query'
import { useForm } from '@tanstack/vue-form'

import type { Type, TypeRequest } from '@/api/client'
import { zTypeRequest } from '@/api/client/zod.gen'
import {
  placesTypesListOptions,
  placesTypesListQueryKey,
  placesTypesCreateMutation,
  placesTypesUpdateMutation,
  placesTypesDestroyMutation,
} from '@/api/client/@tanstack/vue-query.gen'
import { errText, toFormErrors } from '@/utils/drf'

const $q = useQuasar()
const qc = useQueryClient()

/* ------------------------------ List ------------------------------- */
const page = ref(1)
const rowsPerPage = ref(10)

const typesQuery = useQuery(
  computed(() => ({
    ...placesTypesListOptions({ query: { limit: rowsPerPage.value, offset: (page.value - 1) * rowsPerPage.value } }),
    placeholderData: keepPreviousData,
  })),
)

const columns: QTableProps['columns'] = [
  { name: 'id', label: 'ID', field: 'id', align: 'left' },
  { name: 'name', label: 'Name', field: 'name', align: 'left' },
  { name: 'actions', label: '', field: 'id', align: 'right' },
]

const pagination = computed({
  get: () => ({ page: page.value, rowsPerPage: rowsPerPage.value, rowsNumber: typesQuery.data.value?.count ?? 0 }),
  set: (p) => { page.value = p.page; rowsPerPage.value = p.rowsPerPage },
})
const onRequest: QTableProps['onRequest'] = ({ pagination: p }) => {
  page.value = p.page
  rowsPerPage.value = p.rowsPerPage
}


/* ------------------------------ Mutations -------------------------- */
const invalidate = () => qc.invalidateQueries({ queryKey: placesTypesListQueryKey() })
const createMutation = useMutation({ ...placesTypesCreateMutation(), onSuccess: invalidate })
const updateMutation = useMutation({ ...placesTypesUpdateMutation(), onSuccess: invalidate })
const deleteMutation = useMutation({
  ...placesTypesDestroyMutation(),
  onSuccess: () => {
    $q.notify({ type: 'positive', message: 'Type deleted' })
    if ((typesQuery.data.value?.results.length ?? 0) === 1 && page.value > 1) page.value--
    return invalidate()
  },
  onError: () => $q.notify({ type: 'negative', message: 'Could not delete type (is it used by a place?)' }),
})

/* ------------------------------ Form ------------------------------- */
const dialogOpen = ref(false)
const editingId = ref<number | null>(null)
const empty: TypeRequest = { name: '' }

const form = useForm({
  defaultValues: empty,
  validators: {
    onChange: zTypeRequest,
    onSubmitAsync: async ({ value }) => {
      try {
        if (editingId.value === null) await createMutation.mutateAsync({ body: value })
        else await updateMutation.mutateAsync({ path: { id: editingId.value }, body: value })
        return null
      } catch (err) {
        return toFormErrors(err)
      }
    },
  },
  onSubmit: () => {
    $q.notify({ type: 'positive', message: editingId.value === null ? 'Type created' : 'Type updated' })
    dialogOpen.value = false
  },
})

function openDialog(row?: Type) {
  editingId.value = row?.id ?? null
  form.reset(row ? { name: row.name } : empty)
  dialogOpen.value = true
}

function confirmDelete(row: Type) {
  $q.dialog({ title: 'Delete type', message: `Delete "${row.name}"?`, cancel: true, persistent: true }).onOk(() =>
    deleteMutation.mutate({ path: { id: row.id } }),
  )
}
</script>

<template>
  <q-page padding>
    <q-table
      title="Types"
      row-key="id"
      :rows="typesQuery.data.value?.results ?? []"
      :columns="columns"
      :loading="typesQuery.isFetching.value"
      v-model:pagination="pagination"
      :rows-per-page-options="[5, 10, 25, 50]"
      no-data-label="No types match your filters"
      flat
      bordered
      @request="onRequest"
    >
      <template #top-right>
        <q-btn color="primary" icon="add" label="New type" @click="openDialog()" />
      </template>
      <template #body-cell-actions="props">
        <q-td :props="props">
          <q-btn flat round dense icon="edit" @click="openDialog(props.row)" />
          <q-btn flat round dense icon="delete" color="negative" @click="confirmDelete(props.row)" />
        </q-td>
      </template>
    </q-table>

    <q-dialog v-model="dialogOpen" persistent>
      <q-card style="min-width: 360px">
        <q-card-section class="text-h6">{{ editingId === null ? 'New type' : 'Edit type' }}</q-card-section>

        <form @submit.prevent.stop="form.handleSubmit()">
          <q-card-section>
            <form.Field name="name">
              <template #default="{ field }">
                <q-input :model-value="field.state.value" label="Name *" outlined dense autofocus
                  :error="field.state.meta.errors.length > 0" :error-message="errText(field.state.meta.errors)"
                  @update:model-value="(v) => field.handleChange(String(v ?? ''))" @blur="field.handleBlur" />
              </template>
            </form.Field>

            <form.Subscribe>
              <template #default="{ errorMap }">
                <div v-if="typeof errorMap.onSubmit === 'string'" class="text-negative text-caption q-mt-sm">{{ errorMap.onSubmit }}</div>
              </template>
            </form.Subscribe>
          </q-card-section>

          <q-card-actions align="right">
            <q-btn flat label="Cancel" @click="dialogOpen = false" />
            <form.Subscribe>
              <template #default="{ canSubmit, isSubmitting }">
                <q-btn type="submit" color="primary" label="Save" :loading="isSubmitting" :disable="!canSubmit" />
              </template>
            </form.Subscribe>
          </q-card-actions>
        </form>
      </q-card>
    </q-dialog>
  </q-page>
</template>