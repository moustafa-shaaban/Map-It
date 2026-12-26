<script setup>
import { watch } from 'vue';
import { useQuasar } from 'quasar';
import { useI18n } from 'vue-i18n';
import { useTheme } from './composables/useTheme'
import { useSettingsStore } from './stores/settings'
import L from "leaflet";
// Fix Vite Leaflet Marker Icons
import markerIconUrl from "leaflet/dist/images/marker-icon.png";
import markerIconRetinaUrl from "leaflet/dist/images/marker-icon-2x.png";
import markerShadowUrl from "leaflet/dist/images/marker-shadow.png";

L.Icon.Default.prototype.options.iconUrl = markerIconUrl;
L.Icon.Default.prototype.options.iconRetinaUrl = markerIconRetinaUrl;
L.Icon.Default.prototype.options.shadowUrl = markerShadowUrl;
L.Icon.Default.imagePath = "";

const $q = useQuasar()
const { isDark } = useTheme()
const { locale } = useI18n();

const settingsStore = useSettingsStore();

watch(
  () => isDark.value,
  async (val) => {
    $q.dark.set(val);
  },
  { immediate: true }
);


// watch(() => settingsStore.language, value => {
//   locale.value = value
// }, { immediate: true })
const RTL_LANGUAGES = ['ar']

watch(
  () => settingsStore.language,
  (lang) => {
    locale.value = lang
    document.documentElement.lang = lang
    document.documentElement.dir = RTL_LANGUAGES.includes(lang) ? 'rtl' : 'ltr'
  },
  { immediate: true }
)
</script>

<template>
  <router-view />
</template>