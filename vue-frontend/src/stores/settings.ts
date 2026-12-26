import { defineStore } from "pinia";

export const useSettingsStore = defineStore("settings", {
  state: () => ({
    language: "en",
    sideBar: false,
    darkMode: true,
    hasCompletedSetup: false,
  }),
  persist: true,
  actions: {
    setLanguage(selectedLanguage: string) {
      this.language = selectedLanguage;
    },
    toggleSideBar() {
      this.sideBar = !this.sideBar;
    },
    completeSetup() {
      this.hasCompletedSetup = true;
    },
    setDarkMode(value: boolean) {
      this.darkMode = value;
    },
  },
});
