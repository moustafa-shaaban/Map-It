<!-- src/pages/places/PlacesMapPage.vue -->
<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch, nextTick } from 'vue'
import { copyToClipboard, useQuasar } from 'quasar'
import { useQuery, keepPreviousData } from '@tanstack/vue-query'

import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import 'leaflet.markercluster'
import 'leaflet.markercluster/dist/MarkerCluster.Default.css'

import type { Place } from '@/api/client'
import { client } from '@/api/client/client.gen'
import {
  placesPlacesListOptions,
  placesTypesListOptions,
  placesTagsListOptions,
} from '@/api/client/@tanstack/vue-query.gen'
import { usePlaceFilters } from './usePlaceFilters'
import { MarkerClusterGroup } from 'leaflet.markercluster'

const $q = useQuasar()
const MAP_LIMIT = 2000 // max markers loaded at once

/* ------------------------------ Data ------------------------------- */
const { filters, filterQuery, reset } = usePlaceFilters()

const placesQuery = useQuery(
  computed(() => ({
    ...placesPlacesListOptions({ query: { limit: MAP_LIMIT, offset: 0, ...filterQuery.value } }),
    placeholderData: keepPreviousData,
  })),
)
const typesQuery = useQuery({ ...placesTypesListOptions({ query: { limit: 1000 } }), staleTime: 5 * 60_000 })
const tagsQuery = useQuery({ ...placesTagsListOptions({ query: { limit: 1000 } }), staleTime: 5 * 60_000 })

const typeOptions = computed(() => (typesQuery.data.value?.results ?? []).map((t) => ({ label: t.name, value: t.id })))
const tagOptions = computed(() => (tagsQuery.data.value?.results ?? []).map((t) => ({ label: t.name, value: t.id })))
const typeName = (id: number) => typesQuery.data.value?.results.find((t) => t.id === id)?.name ?? String(id)
const tagName = (id: number) => tagsQuery.data.value?.results.find((t) => t.id === id)?.name ?? String(id)

const count = computed(() => placesQuery.data.value?.count ?? 0)
const shown = computed(() => placesQuery.data.value?.results.length ?? 0)

/* ------------------------------ Safe helpers ----------------------- */
// detail_url points at a Django-rendered page, so it must resolve against the API origin
// (not the Quasar dev server) and only http(s) links on that origin are allowed
const apiOrigin = () => new URL(client.getConfig().baseURL ?? window.location.origin).origin

function safeUrl(url: string | null | undefined): string {
  try {
    const u = new URL(url ?? '', apiOrigin())
    return ['http:', 'https:'].includes(u.protocol) && u.origin === apiOrigin() ? u.href : '#'
  } catch {
    return '#'
  }
}

const rating = (p: Place) => (p.avg_rating === null ? '—' : p.avg_rating.toFixed(1))

async function copyCoords(place: Place) {
  const lat = Number.parseFloat(place.latitude)
  const lng = Number.parseFloat(place.longitude)
  if (Number.isNaN(lat) || Number.isNaN(lng)) {
    $q.notify({ type: 'negative', message: 'Invalid coordinates' })
    return
  }
  try {
    await copyToClipboard(`${lat}, ${lng}`)
    $q.notify({ type: 'positive', message: 'Coordinates copied' })
  } catch {
    $q.notify({ type: 'negative', message: 'Copy failed, try again' })
  }
}

/* ------------------------------ Details dialog --------------------- */
const detailsOpen = ref(false)
const selected = ref<Place | null>(null)
function openDetails(place: Place) {
  selected.value = place
  detailsOpen.value = true
}

/* ------------------------------ Popup (DOM nodes + textContent only) */
const el = <K extends keyof HTMLElementTagNameMap>(tag: K, className = '', text = '') => {
  const node = document.createElement(tag)
  if (className) node.className = className
  if (text) node.textContent = text // never innerHTML
  return node
}

function buildPopupNode(place: Place): HTMLElement {
  const root = el('div', 'place-popup')

  const header = el('div', 'place-popup__header')
  header.append(
    el('p', 'place-popup__title', place.name || 'Unknown'),
    el('p', 'place-popup__type', typeName(place.type)),
  )

  const actions = el('div', 'place-popup__actions')
  const info = el('button', 'place-popup__btn place-popup__btn--primary', 'More info')
  info.type = 'button'
  info.addEventListener('click', () => openDetails(place))

  // const link = el('a', 'place-popup__btn', 'Details')
  // link.target = '_blank'
  // link.rel = 'noopener noreferrer'
  // link.href = safeUrl(place.detail_url)

  const copy = el('button', 'place-popup__btn', 'Copy coordinates')
  copy.type = 'button'
  copy.addEventListener('click', () => void copyCoords(place))

  actions.append(info, copy)
  root.append(header, actions)
  return root
}

/* ------------------------------ Map -------------------------------- */

// plain variables on purpose: never wrap Leaflet objects in Vue reactivity
const mapEl = ref<HTMLElement | null>(null)
let map: L.Map | null = null
let cluster: MarkerClusterGroup | null = null
let lightLayer: L.TileLayer | null = null
let darkLayer: L.TileLayer | null = null

function applyTileTheme(isDark: boolean) {
  if (!map || !lightLayer || !darkLayer) return
  const next = isDark ? darkLayer : lightLayer
  const prev = isDark ? lightLayer : darkLayer
  map.removeLayer(prev) // safe even if it isn't on the map
  if (!map.hasLayer(next)) next.addTo(map)
}

watch(() => $q.dark.isActive, applyTileTheme)

function initMap() {
  if (!mapEl.value) return

  lightLayer = L.tileLayer('https://{s}.tile.openstreetmap.de/{z}/{x}/{y}.png', {
    maxZoom: 19,
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
  })
  darkLayer = L.tileLayer('https://tiles.stadiamaps.com/tiles/alidade_smooth_dark/{z}/{x}/{y}{r}.png', {
    maxZoom: 20,
    attribution: '&copy; <a href="https://www.stadiamaps.com/">Stadia Maps</a> &copy; <a href="https://openmaptiles.org/">OpenMapTiles</a> &copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
  })

  map = L.map(mapEl.value, { minZoom: 2, zoomControl: true })
  applyTileTheme($q.dark.isActive)

  L.control.layers({ OpenStreetMap: lightLayer, 'Stadia Dark': darkLayer }).addTo(map)

  cluster = new MarkerClusterGroup()
  // map.addLayer(cluster)
  map.addLayer(cluster as unknown as L.Layer)
}
// const mapEl = ref<HTMLElement | null>(null)
// let map: L.Map | null = null
// let cluster: MarkerClusterGroup | null = null

// function initMap() {
//   if (!mapEl.value) return
//   let openStreetMap = L.tileLayer('https://{s}.tile.openstreetmap.de/{z}/{x}/{y}.png', {
//     maxZoom: 19,
//     attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
//   })
//   let Stadia_AlidadeSmoothDark = L.tileLayer('https://tiles.stadiamaps.com/tiles/alidade_smooth_dark/{z}/{x}/{y}{r}.{ext}', {
//     minZoom: 0,
//     maxZoom: 20,
//     attribution: '&copy; <a href="https://www.stadiamaps.com/" target="_blank">Stadia Maps</a> &copy; <a href="https://openmaptiles.org/" target="_blank">OpenMapTiles</a> &copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
//     ext: 'png'
//   });
//   map = L.map(mapEl.value, {
//     minZoom: 2,
//     zoomControl: true,
//     layers: [$q.dark.isActive ? Stadia_AlidadeSmoothDark : openStreetMap],
//   })
  
//   L.control.layers({ OpenStreetMap: openStreetMap, 'OpenFreeMap Dark': Stadia_AlidadeSmoothDark }).addTo(map);
  
//   cluster = new MarkerClusterGroup()
//   map.addLayer(cluster)
// }

function renderMarkers(places: Place[]) {
  if (!map || !cluster) return
  cluster.clearLayers()
  const bounds = L.latLngBounds([])
  const markers: L.Marker[] = []

  for (const place of places) {
    const lat = Number.parseFloat(place.latitude)
    const lng = Number.parseFloat(place.longitude)
    if (Number.isNaN(lat) || Number.isNaN(lng)) continue
    markers.push(L.marker([lat, lng]).bindPopup(() => buildPopupNode(place)).on('click', () => openDetails(place)))
    bounds.extend([lat, lng])
  }

  cluster.addLayers(markers)
  if (bounds.isValid()) map.fitBounds(bounds, { padding: [40, 40], maxZoom: 16, animate: true })
  else map.setView([30, 30], 2)
}

watch(() => placesQuery.data.value?.results, (results) => {
  if (results) renderMarkers(results)
})

onMounted(async () => {
  initMap()
  await nextTick()
  map?.invalidateSize()
  const cachedPlaces = placesQuery.data.value?.results
  if (cachedPlaces) renderMarkers(cachedPlaces)
})

onBeforeUnmount(() => {
  map?.remove()
  map = null
  cluster = null
  lightLayer = null
  darkLayer = null
})

/* ------------------------------ Filter UI -------------------------- */
const verifiedOptions = [
  { label: 'All', value: null },
  { label: 'Verified', value: true },
  { label: 'Not verified', value: false },
]
const toNum = (v: string | number | null) => (v === '' || v === null ? null : Number(v))
</script>

<template>
  <q-page padding>
    <div class="row q-col-gutter-md">
      <!-- map -->
      <div class="col-12 col-md-9">
        <div class="q-mb-sm">
          <strong>Found:</strong> {{ count }} places
          <span v-if="count > shown" class="text-warning">
            (showing the first {{ shown }}, narrow the filters to see the rest)
          </span>
        </div>

        <div class="places-map-wrapper">
          <div ref="mapEl" class="places-map" />
          <q-inner-loading :showing="placesQuery.isFetching.value">
            <q-spinner-gears size="50px" color="primary" />
          </q-inner-loading>
        </div>

        <q-banner v-if="placesQuery.isError.value" class="bg-negative text-white q-mt-md">
          Failed to load map data.
        </q-banner>
      </div>

      <!-- filters -->
      <div class="col-12 col-md-3">
        <div class="q-gutter-y-sm">
          <q-input v-model="filters.search" debounce="400" clearable dense outlined label="Search name or description">
            <template #prepend><q-icon name="search" /></template>
          </q-input>
          <q-input v-model="filters.name" debounce="400" clearable dense outlined label="Name contains" />
          <q-select v-model="filters.verified" :options="verifiedOptions" label="Verified" emit-value map-options dense outlined />
          <q-select v-model="filters.type" :options="typeOptions" label="Type" emit-value map-options clearable dense outlined />
          <q-select v-model="filters.tags" :options="tagOptions" label="Tags" multiple use-chips emit-value map-options clearable dense outlined />

          <div class="row q-col-gutter-sm">
            <div class="col-6">
              <q-input :model-value="filters.min_rating" type="number" min="0" max="5" step="0.5" label="Min rating" clearable dense outlined
                @update:model-value="(v) => (filters.min_rating = toNum(v as string | number | null))" />
            </div>
            <div class="col-6">
              <q-input :model-value="filters.max_rating" type="number" min="0" max="5" step="0.5" label="Max rating" clearable dense outlined
                @update:model-value="(v) => (filters.max_rating = toNum(v as string | number | null))" />
            </div>
            <div class="col-6">
              <q-input :model-value="filters.min_review_count" type="number" min="0" label="Min reviews" clearable dense outlined
                @update:model-value="(v) => (filters.min_review_count = toNum(v as string | number | null))" />
            </div>
            <div class="col-6">
              <q-input :model-value="filters.max_review_count" type="number" min="0" label="Max reviews" clearable dense outlined
                @update:model-value="(v) => (filters.max_review_count = toNum(v as string | number | null))" />
            </div>
          </div>

          <q-btn flat icon="filter_alt_off" label="Reset" @click="reset" />
        </div>
      </div>
    </div>

    <!-- "More info" dialog (replaces the Bootstrap modal); Vue escapes everything interpolated here -->
    <q-dialog v-model="detailsOpen" seamless position="bottom">
      <q-card v-if="selected" style="min-width: 380px; max-width: 95vw">
        <q-card-section class="row items-center q-pb-none">
          <div class="text-h6">{{ selected.name || 'Place details' }}</div>
          <q-space />
          <q-btn icon="close" flat round dense v-close-popup />
        </q-card-section>

        <q-card-section class="q-gutter-y-sm">
          <div class="text-subtitle2">Type: {{ typeName(selected.type) }}</div>
          <q-badge :color="selected.verified ? 'positive' : 'grey'" :label="selected.verified ? 'Verified' : 'Not verified'" />
          <div>Rating: {{ rating(selected) }} / Reviews: {{ selected.review_count }}</div>
          <div v-if="selected.tags?.length">
            <q-chip v-for="t in selected.tags" :key="t" dense color="primary" text-color="white">{{ tagName(t) }}</q-chip>
          </div>
        </q-card-section>

        <q-card-actions align="right">
          <q-btn color="primary" label="View full details" :href="safeUrl(selected.detail_url)" target="_blank" rel="noopener noreferrer" />
          <q-btn flat icon="content_copy" label="Copy coordinates" @click="copyCoords(selected)" />
          <q-btn flat label="Close" v-close-popup />
        </q-card-actions>
      </q-card>
    </q-dialog>
  </q-page>
</template>

<style>
/* unscoped on purpose: Leaflet renders popups outside this component's DOM */
.places-map-wrapper { position: relative; isolation: isolate; }
.places-map { height: 70vh; min-height: 400px; border-radius: 4px; }

/* .place-popup a... beats Leaflet's `.leaflet-container a` blue on the Details link */
.place-popup .place-popup__btn {
  padding: 4px 10px; font-size: 0.8rem; cursor: pointer; text-decoration: none;
  color: var(--q-primary); background: transparent;
  border: 1px solid var(--q-primary); border-radius: 4px;
}
.place-popup .place-popup__btn--primary { color: #fff; background: var(--q-primary); }

/* dark mode: popup box, arrow, close button */
.body--dark .leaflet-popup-content-wrapper,
.body--dark .leaflet-popup-tip {
  background: var(--q-dark);
  color: #fff;
}
.body--dark .leaflet-container a.leaflet-popup-close-button { color: #bbb; }

/* lighter outline buttons for contrast on dark */
.body--dark .place-popup .place-popup__btn:not(.place-popup__btn--primary) {
  color: #90caf9;
  border-color: #90caf9;
}

.body--dark .leaflet-bar a,
.body--dark .leaflet-control-layers,
.body--dark .leaflet-control-attribution {
  background: var(--q-dark);
  color: #fff;
}
</style>