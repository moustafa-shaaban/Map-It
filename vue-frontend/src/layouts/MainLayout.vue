<script setup>
import { ref, computed } from 'vue';
import { useQuasar } from 'quasar';
import ThemeToggle from '@/components/ThemeToggle.vue'
import { useTheme } from '@/composables/useTheme';
import { useSettingsStore } from '@/stores/settings'
import SetupComponent from '@/components/SetupComponent.vue';
import LanguageSelect from '@/components/LanguageSelect.vue';
import LanguageSelector from '@/components/LanguageSelector.vue';


const $q = useQuasar();
const settingsStore = useSettingsStore();

const currentTab = ref('home');

const { isDark, toggleTheme } = useTheme();

const isRtl = computed(() => settingsStore.language === 'ar')

</script>

<template>
  <q-layout :dir="isRtl ? 'rtl' : 'ltr'" view="lHh Lpr lFf">
    <q-header bordered class="main-header">
      <q-toolbar>
        <q-btn flat dense round icon="menu" aria-label="Menu" @click="settingsStore.toggleSideBar()" />

        <q-toolbar-title>{{ $t('layout.appTitle') }}</q-toolbar-title>

        <q-tabs v-if="$q.screen.gt.md" v-model="currentTab" no-caps inline-label narrow-indicator>
          <q-route-tab name="home" icon="home" to="/">{{ $t('pages.homePage') }}</q-route-tab>
          <q-route-tab name="settings" icon="settings" to="/settings">{{ $t('pages.settingsPage') }}</q-route-tab>
          <q-route-tab name="about" icon="info" to="/about">{{ $t('pages.aboutPage') }}</q-route-tab>
        </q-tabs>
        <q-btn-dropdown stretch flat label="Places">
          <q-list>
            <q-item exact clickable v-ripple to="/">
              <q-item-section avatar>
                <q-avatar icon="map" color="secondary" />
              </q-item-section>
              <q-item-section>
                <q-item-label>Places</q-item-label>
              </q-item-section>
            </q-item>
            <q-item exact clickable v-ripple :to="{ name: 'places-map' }">
              <q-item-section avatar>
                <q-avatar icon="map" color="secondary" />
              </q-item-section>
              <q-item-section>
                <q-item-label>Map</q-item-label>
              </q-item-section>
            </q-item>
            <q-item exact clickable v-ripple :to="{ name: 'types' }">
              <q-item-section avatar>
                <q-avatar icon="category" color="secondary" />
              </q-item-section>
              <q-item-section>
                <q-item-label>Types</q-item-label>
              </q-item-section>
            </q-item>
            <q-item exact clickable v-ripple :to="{ name: 'tags' }">
              <q-item-section avatar>
                <q-avatar icon="tag" color="secondary" />
              </q-item-section>
              <q-item-section>
                <q-item-label>Tags</q-item-label>
              </q-item-section>
            </q-item>
          </q-list>
        </q-btn-dropdown>

        <div class="flex row">
          <!-- <q-btn flat round dense icon="translate" @click="switchLanguage" /> -->
          <LanguageSelector />
          <ThemeToggle />
        </div>
      </q-toolbar>
    </q-header>

    <q-drawer v-model="settingsStore.sideBar" :side="isRtl ? 'right' : 'left'" bordered>
      <q-toolbar>
        <q-toolbar-title>{{ $t('layout.drawerTitle') }}</q-toolbar-title>
        <q-btn flat dense round icon="close" aria-label="Menu" @click="settingsStore.toggleSideBar()" />
      </q-toolbar>
      <q-list padding class="menu-list">
        <q-item exact clickable v-ripple to="/">
          <q-item-section avatar>
            <q-icon name="home" />
          </q-item-section>

          <q-item-section>
            {{ $t('pages.homePage') }}
          </q-item-section>
        </q-item>

        <q-item exact clickable v-ripple to="/settings">
          <q-item-section avatar>
            <q-icon name="settings" />
          </q-item-section>

          <q-item-section>
            {{ $t('pages.settingsPage') }}
          </q-item-section>
        </q-item>

        <q-item exact clickable v-ripple to="/about">
          <q-item-section avatar>
            <q-icon name="info" />
          </q-item-section>

          <q-item-section>
            {{ $t('pages.aboutPage') }}
          </q-item-section>
        </q-item>

        <q-item clickable v-ripple @click="toggleTheme()">
          <q-item-section avatar>
            <q-icon :name="isDark ? 'light_mode' : 'dark_mode'" />
          </q-item-section>

          <q-item-section v-if="isDark">
            {{ $t('themes.light') }}
          </q-item-section>

          <q-item-section v-else>
            {{ $t('themes.dark') }}
          </q-item-section>
        </q-item>

        <q-item clickable href="/">
          <q-item-section avatar>
            <q-icon name="home" />
          </q-item-section>
          <q-item-section>
            Back to Main Site
          </q-item-section>
        </q-item>

      </q-list>
    </q-drawer>
    <q-footer v-if="$q.screen.lt.md" :class="isDark ? 'bg-dark text-white' : 'bg-white text-black'" bordered>
      <q-tabs v-model="currentTab" align="justify" no-caps dense outside-arrows>
        <q-route-tab name="home" icon="home" to="/">{{ $t('pages.homePage') }}</q-route-tab>
        <q-route-tab name="settings" icon="settings" to="/settings">{{ $t('pages.settingsPage') }}</q-route-tab>
        <q-route-tab name="about" icon="info" to="/about">{{ $t('pages.aboutPage') }}</q-route-tab>
      </q-tabs>
    </q-footer>

    <q-page-container>
      <router-view v-slot="{ Component, route }">
        <transition name="fade" mode="out-in">
          <component :is="Component" :key="route.path" />
        </transition>
      </router-view>
    </q-page-container>
  </q-layout>
</template>

<style scoped>
:root.theme--light .main-header {
  background-color: #ffffff;
  color: #09090b;
}

:root.theme--dark .main-header {
  background-color: #09090b;
  color: #ffffff;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.5s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>