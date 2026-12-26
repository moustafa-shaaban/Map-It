<script setup lang="ts">
import { useTheme } from '@/composables/useTheme';
const { isDark, toggleTheme } = useTheme();
</script>

<template>
    <q-btn flat dense :label="isDark ? $t('themes.light') : $t('themes.dark')"
        :icon="isDark ? 'light_mode' : 'dark_mode'" @click="toggleTheme()"></q-btn>
</template>