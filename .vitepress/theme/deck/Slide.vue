<script setup lang="ts">
/* Один екран презентації. Сторінки будує tools/build_slides.py з gamma_course/slides/NN.md.
   Екран відкривається одразу цілим: одне натискання — один екран. */
import { computed, inject } from 'vue'
import { useData } from 'vitepress'
import { icon } from '../../look'
import { deckKey } from './state'

const props = defineProps<{ n: number; total: number; kind: string; t: string; part?: string; lazy?: boolean; side?: boolean; w?: number; dense?: boolean; roomy?: boolean; many?: boolean }>()
const deck = inject(deckKey)!
const ic = icon(useData().frontmatter.value.lecture)      // значок модуля — той самий, що на сторінці лекції
const active = computed(() => deck.cur === props.n)
const live = computed(() => !props.lazy || deck.seen[props.n])
</script>

<template>
  <section :id="`s${n}`" class="dk-cell" :class="{ cur: active }" :aria-hidden="!active && !deck.all" :aria-label="t">
    <div class="dk-slide" :class="[`k-${kind}`, { side, dense, roomy, many, long: t.length > 45 }]">
      <header v-if="kind !== 'title'"><span style="display: contents" v-html="ic" /><div><p>{{ part }}</p><h2>{{ t }}</h2></div></header>
      <span v-else style="display: contents" v-html="ic" />
      <div class="dk-body vp-doc" :style="w ? { '--w': `${w}px` } : undefined">
        <slot v-if="live" />
        <p v-else class="dk-later">Інтерактивна схема</p>
      </div>
      <footer v-if="kind !== 'title'">{{ n }}<span> / {{ total }}</span></footer>
    </div>
  </section>
</template>
