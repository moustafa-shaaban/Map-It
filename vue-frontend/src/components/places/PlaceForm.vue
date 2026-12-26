<!-- src/pages/places/PlaceFormDialog.vue -->
<script setup lang="ts">
import { computed, watch } from 'vue'
import { useQuasar } from 'quasar'
import { useMutation, useQuery, useQueryClient } from '@tanstack/vue-query'
import { useForm } from '@tanstack/vue-form'
import { z } from 'zod'

import type { Place, PlaceRequest } from '@/api/client'
import { zPlaceRequest } from '@/api/client/zod.gen'
import {
  placesPlacesListQueryKey,
  placesPlacesCreateMutation,
  placesPlacesUpdateMutation,
  placesTypesListOptions,
  placesTagsListOptions,
} from '@/api/client/@tanstack/vue-query.gen'
import { errText, toFormErrors } from '@/utils/drf'

const props = defineProps<{ place: Place | null }>() // null = create, Place = edit
const open = defineModel<boolean>({ required: true })
const isEdit = computed(() => props.place !== null)

/* ------------------------------ Schema ----------------------------- */
// generated schema + form-only concerns (empty select = null until chosen)
const formSchema = zPlaceRequest.extend({
  type: z.number().nullable().refine((v) => v !== null, 'Type is required'),
  tags: z.array(z.int()),
  verified: z.boolean(),
})
type PlaceForm = Omit<z.infer<typeof formSchema>, 'type'> & { type: number | null }

const toForm = (p: Place | null): PlaceForm =>
  p
    ? {
        name: p.name, description: p.description, type: p.type, tags: p.tags ?? [],
        phone: p.phone, website: p.website, verified: p.verified ?? false,
        latitude: p.latitude, longitude: p.longitude,
      }
    : {
        name: '', description: '', type: null, tags: [], phone: '',
        website: '', verified: false, latitude: '', longitude: '',
      }

/* ------------------------------ Data ------------------------------- */
const $q = useQuasar()
const qc = useQueryClient()

// same query keys as the table, so these come from the shared cache
const typesQuery = useQuery({ ...placesTypesListOptions({ query: { limit: 1000 } }), staleTime: 5 * 60_000 })
const tagsQuery = useQuery({ ...placesTagsListOptions({ query: { limit: 1000 } }), staleTime: 5 * 60_000 })
const typeOptions = computed(() => (typesQuery.data.value?.results ?? []).map((t) => ({ label: t.name, value: t.id })))
const tagOptions = computed(() => (tagsQuery.data.value?.results ?? []).map((t) => ({ label: t.name, value: t.id })))

const invalidateList = () => qc.invalidateQueries({ queryKey: placesPlacesListQueryKey() })
const createMutation = useMutation({ ...placesPlacesCreateMutation(), onSuccess: invalidateList })
const updateMutation = useMutation({ ...placesPlacesUpdateMutation(), onSuccess: invalidateList })

/* ------------------------------ Form ------------------------------- */
const form = useForm({
  defaultValues: toForm(props.place),
  validators: {
    onChange: formSchema, // client-side
    onSubmitAsync: async ({ value }) => { // server-side
      if (value.type === null) return { fields: { type: 'Type is required' } } // narrows the type
      const body: PlaceRequest = { ...value, type: value.type }
      try {
        if (props.place) await updateMutation.mutateAsync({ path: { id: props.place.id }, body })
        else await createMutation.mutateAsync({ body })
        return null
      } catch (err) {
        return toFormErrors(err)
      }
    },
  },
  onSubmit: () => {
    $q.notify({ type: 'positive', message: isEdit.value ? 'Place updated' : 'Place created' })
    open.value = false
  },
})

// load the right values every time the dialog opens
watch(open, (v) => { if (v) form.reset(toForm(props.place)) })
</script>

<template>
  <q-dialog v-model="open" persistent>
    <q-card style="min-width: 480px; max-width: 95vw">
      <q-card-section class="text-h6 row items-center q-pb-none">
        {{ isEdit ? 'Edit place' : 'New place' }}
        <q-space />
        <q-btn icon="close" flat round dense v-close-popup />
      </q-card-section>

      <form @submit.prevent.stop="form.handleSubmit()">
        <q-card-section class="q-gutter-y-sm">
          <form.Field name="name">
            <template #default="{ field }">
              <q-input :model-value="field.state.value" label="Name *" outlined dense
                :error="field.state.meta.errors.length > 0" :error-message="errText(field.state.meta.errors)"
                @update:model-value="(v) => field.handleChange(String(v ?? ''))" @blur="field.handleBlur" />
            </template>
          </form.Field>

          <form.Field name="description">
            <template #default="{ field }">
              <q-input :model-value="field.state.value" label="Description *" type="textarea" autogrow outlined dense
                :error="field.state.meta.errors.length > 0" :error-message="errText(field.state.meta.errors)"
                @update:model-value="(v) => field.handleChange(String(v ?? ''))" @blur="field.handleBlur" />
            </template>
          </form.Field>

          <form.Field name="type">
            <template #default="{ field }">
              <q-select :model-value="field.state.value" :options="typeOptions" :loading="typesQuery.isLoading.value"
                label="Type *" emit-value map-options outlined dense
                :error="field.state.meta.errors.length > 0" :error-message="errText(field.state.meta.errors)"
                @update:model-value="(v) => field.handleChange(v as number | null)" @blur="field.handleBlur" />
            </template>
          </form.Field>

          <form.Field name="tags">
            <template #default="{ field }">
              <q-select :model-value="field.state.value" :options="tagOptions" :loading="tagsQuery.isLoading.value"
                label="Tags" multiple use-chips emit-value map-options outlined dense
                :error="field.state.meta.errors.length > 0" :error-message="errText(field.state.meta.errors)"
                @update:model-value="(v) => field.handleChange((v ?? []) as number[])" @blur="field.handleBlur" />
            </template>
          </form.Field>

          <div class="row q-col-gutter-sm">
            <div class="col-6">
              <form.Field name="phone">
                <template #default="{ field }">
                  <q-input :model-value="field.state.value" label="Phone *" outlined dense
                    :error="field.state.meta.errors.length > 0" :error-message="errText(field.state.meta.errors)"
                    @update:model-value="(v) => field.handleChange(String(v ?? ''))" @blur="field.handleBlur" />
                </template>
              </form.Field>
            </div>
            <div class="col-6">
              <form.Field name="website">
                <template #default="{ field }">
                  <q-input :model-value="field.state.value" label="Website * (https://…)" outlined dense
                    :error="field.state.meta.errors.length > 0" :error-message="errText(field.state.meta.errors)"
                    @update:model-value="(v) => field.handleChange(String(v ?? ''))" @blur="field.handleBlur" />
                </template>
              </form.Field>
            </div>
            <div class="col-6">
              <form.Field name="latitude">
                <template #default="{ field }">
                  <q-input :model-value="field.state.value" label="Latitude *" outlined dense
                    :error="field.state.meta.errors.length > 0" :error-message="errText(field.state.meta.errors)"
                    @update:model-value="(v) => field.handleChange(String(v ?? ''))" @blur="field.handleBlur" />
                </template>
              </form.Field>
            </div>
            <div class="col-6">
              <form.Field name="longitude">
                <template #default="{ field }">
                  <q-input :model-value="field.state.value" label="Longitude *" outlined dense
                    :error="field.state.meta.errors.length > 0" :error-message="errText(field.state.meta.errors)"
                    @update:model-value="(v) => field.handleChange(String(v ?? ''))" @blur="field.handleBlur" />
                </template>
              </form.Field>
            </div>
          </div>

          <form.Field name="verified">
            <template #default="{ field }">
              <q-toggle :model-value="field.state.value" label="Verified"
                @update:model-value="(v) => field.handleChange(Boolean(v))" />
            </template>
          </form.Field>

          <!-- form-level server errors (non_field_errors / detail / unexpected) -->
          <form.Subscribe>
            <template #default="{ errorMap }">
              <div v-if="typeof errorMap.onSubmit === 'string'" class="text-negative text-caption">{{ errorMap.onSubmit }}</div>
            </template>
          </form.Subscribe>
        </q-card-section>

        <q-card-actions align="right">
          <q-btn flat label="Cancel" @click="open = false" />
          <form.Subscribe>
            <template #default="{ canSubmit, isSubmitting }">
              <q-btn type="submit" color="primary" label="Save" :loading="isSubmitting" :disable="!canSubmit" />
            </template>
          </form.Subscribe>
        </q-card-actions>
      </form>
    </q-card>
  </q-dialog>
</template>