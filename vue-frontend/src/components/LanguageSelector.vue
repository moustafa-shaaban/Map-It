<script setup lang="ts">
import { computed } from 'vue'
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

const currentLanguage = computed(
    () => LANGUAGES.find((l) => l.code === settingsStore.language) ?? LANGUAGES[0]!
)

function applyLanguage(lang: LanguageOption) {
    settingsStore.setLanguage(lang.code)
}
</script>

<template>
    <q-btn-dropdown flat dense no-caps :ripple="false" class="language-btn" dropdown-icon="none"
        content-class="language-menu" transition-show="jump-down" transition-hide="jump-up">
        <!-- Trigger looks like Vue's icon button -->
        <template #label>
            <div class="row items-center no-wrap q-gutter-x-xs">
                <q-icon name="translate" size="20px" />
                <span class="text-caption text-weight-medium q-ml-xs">
                    {{ currentLanguage.native }}
                </span>
            </div>
        </template>

        <q-list dense padding class="language-list">
            <q-item v-for="lang in LANGUAGES" :key="lang.code" v-close-popup clickable
                :active="lang.code === currentLanguage.code" active-class="bg-primary text-white" class="language-item"
                @click="applyLanguage(lang)">
                <q-item-section avatar>
                    <q-avatar size="28px" font-size="12px"
                        :color="lang.code === currentLanguage.code ? 'white' : 'grey-3'"
                        :text-color="lang.code === currentLanguage.code ? 'primary' : 'grey-9'">
                        {{ lang.code.toUpperCase() }}
                    </q-avatar>
                </q-item-section>

                <q-item-section>
                    <q-item-label :lang="lang.code" :dir="lang.rtl ? 'rtl' : 'ltr'">
                        {{ lang.native }}
                    </q-item-label>
                    <q-item-label caption>
                        {{ lang.english }}
                    </q-item-label>
                </q-item-section>

                <q-item-section v-if="lang.code === currentLanguage.code" side>
                    <q-icon name="check" size="18px" />
                </q-item-section>
            </q-item>
        </q-list>
    </q-btn-dropdown>
</template>

<style scoped>
.language-btn {
    border-radius: 8px;
    padding: 4px 8px;
}

.language-item {
    border-radius: 8px;
    margin: 2px 4px;
    min-height: 44px;
}

.language-list {
    min-width: 220px;
}
</style>

<style>
/* Global style for the menu (same as before) */
.language-menu {
    border-radius: 12px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}
</style>