import type { App } from 'vue'

// 点击外部关闭指令
const clickOutside = {
  mounted(el: any, binding: any) {
    el.clickOutsideEvent = (event: Event) => {
      if (!(el === event.target || el.contains(event.target))) {
        binding.value(event)
      }
    }
    document.body.addEventListener('click', el.clickOutsideEvent)
  },
  unmounted(el: any) {
    document.body.removeEventListener('click', el.clickOutsideEvent)
  }
}

// 复制到剪贴板指令
const copy = {
  mounted(el: any, binding: any) {
    el.copyEvent = async () => {
      try {
        await navigator.clipboard.writeText(binding.value)
        // 可以触发成功提示
      } catch (err) {
        console.error('复制失败:', err)
      }
    }
    el.addEventListener('click', el.copyEvent)
  },
  unmounted(el: any) {
    el.removeEventListener('click', el.copyEvent)
  }
}

// 防抖指令
const debounce = {
  mounted(el: any, binding: any) {
    let timer: NodeJS.Timeout
    el.debounceEvent = () => {
      clearTimeout(timer)
      timer = setTimeout(() => {
        binding.value()
      }, binding.arg || 300)
    }
    el.addEventListener('click', el.debounceEvent)
  },
  unmounted(el: any) {
    el.removeEventListener('click', el.debounceEvent)
  }
}

export function setupDirectives(app: App) {
  app.directive('click-outside', clickOutside)
  app.directive('copy', copy)
  app.directive('debounce', debounce)
}
