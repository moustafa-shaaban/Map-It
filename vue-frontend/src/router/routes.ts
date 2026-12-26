import type { RouteRecordRaw } from "vue-router";

const routes: RouteRecordRaw[] = [
  {
    path: "/",
    component: () => import("@/layouts/MainLayout.vue"),
    children: [
      {
        name: "places",
        path: "",
        component: () => import("@/pages/places/PlacesPage.vue"),
      },
      {
        name: "places-map",
        path: "places-map",
        component: () => import("@/pages/places/PlacesMapPage.vue"),
      },
      {
        name: "types",
        path: "types",
        component: () => import("@/pages/types/TypesPage.vue"),
      },
      {
        name: 'tags',
        path: 'tags',
        component: () => import("@/pages/tags/TagsPage.vue"),
      },
      {
        name: "settings",
        path: "settings",
        component: () => import("@/pages/SettingsPage.vue"),
      },
      {
        name: "about",
        path: "about",
        component: () => import("@/pages/AboutPage.vue"),
      },
    ],
  },

  // Always leave this as last one,
  // but you can also remove it
  {
    path: "/:catchAll(.*)*",
    component: () => import("@/pages/ErrorNotFound.vue"),
  },
];

export default routes;
