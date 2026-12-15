<script setup lang="ts">
import { ref } from 'vue'

const props = defineProps<{ label?: string }>()
const emit = defineEmits<{ click: [] }>()

const pressed = ref(false)

function onClick() {
    pressed.value = true
    emit('click')
}
</script>

<template>
    <button type="button" data-testid="smoke-probe" @click="onClick">
        {{ pressed ? 'pressed' : props.label ?? 'probe' }}
    </button>
</template>
