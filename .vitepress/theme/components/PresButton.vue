<script setup lang="ts">
/* Кнопка «Презентація» на сторінці лекції: відкриває /slides/NN на весь екран.
   Перехід усередині сайту не скидає повноекранний режим, тож вмикаємо його тут, за кліком. */
import { computed } from 'vue'
import { useData, useRouter, withBase } from 'vitepress'
import { goFull } from '../deck/state'

const { page, theme } = useData()
const router = useRouter()
const n = computed(() => /^lectures\/(\d\d)\.md$/.exec(page.value.relativePath)?.[1])
const has = computed(() => !!n.value && (theme.value.slides || []).includes(n.value))
const url = computed(() => withBase(`/slides/${n.value}`))

function open(e: MouseEvent) {
  if (e.metaKey || e.ctrlKey || e.shiftKey || e.button) return     // нова вкладка — звичайне посилання
  e.preventDefault()
  goFull()
  router.go(url.value)
}
</script>

<template>
  <a v-if="has" :href="url" class="uk-pres-btn" title="Презентація лекції на весь екран" @click="open">
    <span class="t">Презентація</span>
  </a>
</template>
