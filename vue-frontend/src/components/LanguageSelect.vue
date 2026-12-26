<script setup lang="ts">
import { computed, ref } from 'vue'

import { useSettingsStore } from '@/stores/settings'

interface LanguageOption {
    code: string
    native: string
    english: string
    rtl?: boolean
}

const LANGUAGES: LanguageOption[] = [
    { code: 'en', native: 'English', english: 'English' },
    { code: 'fr', native: 'Français', english: 'French' },
    { code: 'es', native: 'Español', english: 'Spanish' },
    { code: 'de', native: 'Deutsch', english: 'German' },
    { code: 'ar', native: 'العربية', english: 'Arabic', rtl: true },
]

const settingsStore = useSettingsStore()

const options = ref<LanguageOption[]>(LANGUAGES)

// strip accents + lowercase so "espanol" matches "Español"
const normalize = (value: string) =>
    value.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase()

const selected = computed<LanguageOption>({
    get: () => LANGUAGES.find((l) => l.code === settingsStore.language) ?? LANGUAGES[0]!,
    set: (lang) => applyLanguage(lang),
})

function applyLanguage(lang: LanguageOption) {
    settingsStore.setLanguage(lang.code)
}

function filterFn(val: string, update: (cb: () => void) => void) {
    update(() => {
        const needle = normalize(val.trim())
        options.value = needle
            ? LANGUAGES.filter(
                (l) =>
                    normalize(l.native).includes(needle) ||
                    normalize(l.english).includes(needle) ||
                    l.code.includes(needle),
            )
            : LANGUAGES
    })
}
</script>

<template>
    <q-select v-model="selected" :options="options" :label="$t('settings.change_language')" option-value="code"
        :option-label="(l: LanguageOption) => l.native" use-input hide-selected fill-input input-debounce="0" outlined
        rounded dense options-dense behavior="menu" transition-show="jump-down" transition-hide="jump-up"
        popup-content-class="language-menu" style="min-width: 260px" @filter="filterFn">
        <template #prepend>
            <q-icon name="translate" color="primary" />
        </template>

        <template #option="{ itemProps, opt, selected: isSelected }">
            <q-item v-bind="itemProps" class="language-item">
                <q-item-section avatar>
                    <q-avatar size="34px" :color="isSelected ? 'primary' : undefined"
                        :text-color="isSelected ? 'white' : undefined" :class="{ 'bg-grey-3 text-grey-9': !isSelected }"
                        font-size="13px">
                        {{ opt.code.toUpperCase() }}
                    </q-avatar>
                </q-item-section>

                <q-item-section>
                    <q-item-label :lang="opt.code" :dir="opt.rtl ? 'rtl' : 'ltr'">
                        {{ opt.native }}
                    </q-item-label>
                    <q-item-label caption>{{ opt.english }}</q-item-label>
                </q-item-section>

                <q-item-section v-if="isSelected" side>
                    <q-icon name="check" color="primary" />
                </q-item-section>
            </q-item>
        </template>

        <template #no-option>
            <q-item>
                <q-item-section class="text-grey">
                    {{ $t('settings.noLanguageFound') }}
                </q-item-section>
            </q-item>
        </template>
    </q-select>
</template>

<style scoped>
.language-item {
    border-radius: 10px;
    margin: 2px 6px;
}
</style>

<style>
.language-menu {
    border-radius: 14px;
    padding: 4px 0;
}
</style>