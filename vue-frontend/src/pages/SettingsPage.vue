<script setup lang="ts">
import LanguageSelect from '@/components/LanguageSelect.vue';
import ThemeToggle from '@/components/ThemeToggle.vue';


</script>
<template>
  <q-page class="flex column flex-center">
    <h3>{{ $t('pages.settingsPage') }}</h3>

    <p>{{ $t('settings.change_language') }}</p>
    <LanguageSelect />

    <q-separator />
    <p>{{ $t('settings.toggle_theme') }}</p>
    <ThemeToggle />
  </q-page>
</template>
