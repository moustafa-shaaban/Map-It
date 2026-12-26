import { defineConfig } from 'vitepress'

// https://vitepress.dev/reference/site-config
export default defineConfig({
  base: '/Map-It/',
  title: "Map-It Documentation",
  description: "Map-It Documentation",
  themeConfig: {
    // https://vitepress.dev/reference/default-theme-config
    nav: [
      { text: 'Home', link: '/' },
      {
        text: 'Applications',
        items: [
          { text: 'Overview', link: '/applications' },
          { text: 'Seattle', link: '/applications/seattle' },
          { text: 'Places', link: '/applications/places' },
          { text: 'My Places', link: '/applications/my_places' },
          { text: 'Core', link: '/applications/core/index.md' },
        ]
      },
      // { text: 'Examples', link: '/markdown-examples' },
      // { text: 'Team', link: '/team' },
    ],

    sidebar: [
      {
        text: 'Applications List',
        items: [
          { text: 'Overview', link: '/applications' },
          { text: 'Seattle', link: '/applications/seattle/index.md' },
          { text: 'Places', link: '/applications/places/index.md' },
          { text: 'My Places', link: '/applications/my_places/index.md' },
          { text: 'Core', link: '/applications/core/index.md' },
        ]
      },
      // {
      //   text: 'Examples',
      //   items: [
      //     { text: 'Markdown Examples', link: '/markdown-examples' },
      //     { text: 'Runtime API Examples', link: '/api-examples' }
      //   ]
      // },
      { text: 'Team', link: '/team' },
    ],
    outline: {
      level: [2, 4]
    },

    socialLinks: [
      { icon: 'github', link: 'https://github.com/moustafa-shaaban/Map-It' }
    ],
    search: {
      provider: 'local'
    },
    lastUpdated: true,
  }
})
