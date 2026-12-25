<script setup lang="ts">
/* Рядок під вступом лекції: з чого почати і де тема продовжується. Назви беремо з бічного меню. */
import { computed } from 'vue'
import { useData, withBase } from 'vitepress'
import { relations } from '../../relations'

const { page, theme } = useData()
const n = computed(() => /^lectures\/(\d\d)\.md$/.exec(page.value.relativePath)?.[1] ?? '')
const title = (k: string) => Object.values(theme.value.sidebar).flat().flatMap((g: any) => g.items).find((i: any) => i.link === `/lectures/${k}`)?.text.replace(/^0?(\d+) · /, '$1. ')
const rows = computed(() => [['Спочатку прочитайте', 0], ['Продовження теми', 1]].map(([t, i]) => ({ t, ks: relations[n.value]?.[i as 0 | 1] ?? [] })).filter(r => r.ks.length))
</script>

<template>
  <nav v-if="rows.length" class="uk-rel" aria-label="Пов'язані лекції">
    <p v-for="r in rows" :key="r.t"><span>{{ r.t }}</span><a v-for="k in r.ks" :key="k" :href="withBase(`/lectures/${k}`)">{{ title(k) }}</a></p>
  </nav>
</template>
