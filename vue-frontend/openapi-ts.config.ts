// openapi-ts.config.ts
import { defineConfig } from '@hey-api/openapi-ts'

export default defineConfig({
  input: '../backend/schema.yml',      // a path or a URL (e.g. http://localhost:8000/api/schema/)
  output: 'src/api/client',
  plugins: [
    '@hey-api/client-axios',
    '@hey-api/typescript',   // types
    '@hey-api/sdk',          // functions like placesList(), placesCreate()
    'zod',                   // z-schemas for requests, responses and definitions
    '@tanstack/vue-query',   // queryOptions / mutationOptions helpers
  ],
})