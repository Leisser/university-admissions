import { computed } from 'vue'

export function useGlassmorphism(options = {}) {
  const defaultStyle = {
    borderRadius: '10px',
    border: '2px solid rgba(255, 255, 255, 0.60)',
    background: 'linear-gradient(97deg, rgba(255, 255, 255, 0.60) 0%, rgba(255, 255, 255, 0.10) 95.92%)',
    boxShadow: '0 8px 32px 0 rgba(0, 0, 0, 0.12), 0 4px 16px 0 rgba(0, 0, 0, 0.08)',
    backdropFilter: 'blur(2px)'
  }

  const glassmorphismStyle = computed(() => {
    return {
      ...defaultStyle,
      ...options
    }
  })

  // Preset styles for different components
  const presets = {
    card: defaultStyle,
    sidebar: {
      ...defaultStyle,
      borderRadius: '0 10px 10px 0',
      borderLeft: 'none'
    },
    topnav: {
      ...defaultStyle,
      borderRadius: '0 0 10px 10px',
      borderTop: 'none'
    },
    modal: defaultStyle,
    datatable: defaultStyle
  }

  const getPresetStyle = (preset) => {
    return presets[preset] || defaultStyle
  }

  return {
    glassmorphismStyle,
    getPresetStyle,
    presets
  }
}
