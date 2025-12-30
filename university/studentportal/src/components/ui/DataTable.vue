<template>
  <div class="w-full">
    <!-- Table Header -->
    <div v-if="showHeader" class="flex items-center justify-between mb-4">
      <div>
        <h3 v-if="title" class="text-lg font-semibold text-gray-900">{{ title }}</h3>
        <p v-if="subtitle" class="text-sm text-gray-600">{{ subtitle }}</p>
      </div>
      <div class="flex items-center space-x-3">
        <div v-if="searchable" class="relative">
          <input
            v-model="searchQuery"
            type="text"
            placeholder="Search..."
            class="pl-10 pr-4 py-2 border border-white/60 bg-white/50 backdrop-blur-sm rounded-xl focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition-all duration-200 hover:bg-white/70"
          />
          <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
            <svg class="h-5 w-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
            </svg>
          </div>
        </div>
        <slot name="actions" />
      </div>
    </div>

    <!-- Table -->
    <div class="bg-white/80 backdrop-blur-sm shadow-lg rounded-xl overflow-hidden border border-white/60">
      <div class="overflow-x-auto">
        <table class="min-w-full divide-y divide-gray-200/50">
          <thead class="bg-gradient-to-r from-indigo-50/50 to-purple-50/50">
            <tr>
              <th
                v-for="column in columns"
                :key="column.key"
                :class="[
                  'px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider',
                  column.sortable ? 'cursor-pointer hover:bg-gray-100' : '',
                  column.align === 'center' ? 'text-center' : '',
                  column.align === 'right' ? 'text-right' : ''
                ]"
                @click="column.sortable ? sort(column.key) : null"
              >
                <div class="flex items-center space-x-1">
                  <span>{{ column.label }}</span>
                  <div v-if="column.sortable" class="flex flex-col">
                    <svg
                      :class="[
                        'h-3 w-3',
                        sortKey === column.key && sortDirection === 'asc' ? 'text-primary-500' : 'text-gray-400'
                      ]"
                      fill="currentColor"
                      viewBox="0 0 20 20"
                    >
                      <path d="M5.293 7.293a1 1 0 011.414 0L10 10.586l3.293-3.293a1 1 0 111.414 1.414l-4 4a1 1 0 01-1.414 0l-4-4a1 1 0 010-1.414z" />
                    </svg>
                    <svg
                      :class="[
                        'h-3 w-3 -mt-1',
                        sortKey === column.key && sortDirection === 'desc' ? 'text-primary-500' : 'text-gray-400'
                      ]"
                      fill="currentColor"
                      viewBox="0 0 20 20"
                    >
                      <path d="M14.707 12.707a1 1 0 01-1.414 0L10 9.414l-3.293 3.293a1 1 0 01-1.414-1.414l4-4a1 1 0 011.414 0l4 4a1 1 0 010 1.414z" />
                    </svg>
                  </div>
                </div>
              </th>
            </tr>
          </thead>
          <tbody class="bg-white/50 divide-y divide-gray-200/50">
            <tr
              v-for="(row, index) in paginatedData"
              :key="getRowKey(row, index)"
              :class="[
                'hover:bg-white/70 transition-all duration-200',
                rowClickable ? 'cursor-pointer hover:shadow-sm' : ''
              ]"
              @click="rowClickable ? handleRowClick(row, index) : null"
            >
              <td
                v-for="column in columns"
                :key="column.key"
                :class="[
                  'px-6 py-4 whitespace-nowrap text-sm',
                  column.align === 'center' ? 'text-center' : '',
                  column.align === 'right' ? 'text-right' : ''
                ]"
              >
                <slot
                  :name="`cell-${column.key}`"
                  :row="row"
                  :value="getNestedValue(row, column.key)"
                  :index="index"
                >
                  <span v-if="column.type === 'badge'">
                    <Badge :variant="getBadgeVariant(getNestedValue(row, column.key))">
                      {{ getNestedValue(row, column.key) }}
                    </Badge>
                  </span>
                  <span v-else-if="column.type === 'date'">
                    {{ formatDate(getNestedValue(row, column.key)) }}
                  </span>
                  <span v-else-if="column.type === 'currency'">
                    {{ formatCurrency(getNestedValue(row, column.key)) }}
                  </span>
                  <span v-else>
                    {{ getNestedValue(row, column.key) }}
                  </span>
                </slot>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Empty State -->
      <div v-if="filteredData.length === 0" class="text-center py-12">
        <svg class="mx-auto h-12 w-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
        </svg>
        <h3 class="mt-2 text-sm font-medium text-gray-900">No data found</h3>
        <p class="mt-1 text-sm text-gray-500">
          {{ searchQuery ? 'No results match your search criteria.' : 'No data available.' }}
        </p>
      </div>
    </div>

    <!-- Pagination -->
    <div v-if="paginated && totalPages > 1" class="mt-4 flex items-center justify-between">
      <div class="flex items-center text-sm text-gray-700">
        <span>
          Showing {{ (currentPage - 1) * pageSize + 1 }} to {{ Math.min(currentPage * pageSize, filteredData.length) }} of {{ filteredData.length }} results
        </span>
      </div>
      <div class="flex items-center space-x-2">
        <button
          @click="previousPage"
          :disabled="currentPage === 1"
          :class="[
            'px-3 py-2 text-sm font-medium rounded-md',
            currentPage === 1
              ? 'text-gray-400 cursor-not-allowed'
              : 'text-gray-700 hover:bg-gray-100'
          ]"
        >
          Previous
        </button>
        <div class="flex items-center space-x-1">
          <button
            v-for="page in visiblePages"
            :key="page"
            @click="goToPage(page)"
            :class="[
              'px-3 py-2 text-sm font-medium rounded-lg transition-all duration-200',
              page === currentPage
                ? 'bg-gradient-to-r from-indigo-500 to-purple-600 text-white shadow-lg'
                : 'text-gray-700 hover:bg-white/50 backdrop-blur-sm border border-white/30'
            ]"
          >
            {{ page }}
          </button>
        </div>
        <button
          @click="nextPage"
          :disabled="currentPage === totalPages"
          :class="[
            'px-3 py-2 text-sm font-medium rounded-md',
            currentPage === totalPages
              ? 'text-gray-400 cursor-not-allowed'
              : 'text-gray-700 hover:bg-gray-100'
          ]"
        >
          Next
        </button>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed } from 'vue'
import Badge from './Badge.vue'

export default {
  name: 'DataTable',
  components: {
    Badge
  },
  props: {
    data: {
      type: Array,
      required: true
    },
    columns: {
      type: Array,
      required: true
    },
    title: {
      type: String,
      default: ''
    },
    subtitle: {
      type: String,
      default: ''
    },
    showHeader: {
      type: Boolean,
      default: true
    },
    searchable: {
      type: Boolean,
      default: false
    },
    paginated: {
      type: Boolean,
      default: false
    },
    pageSize: {
      type: Number,
      default: 10
    },
    rowClickable: {
      type: Boolean,
      default: false
    },
    rowKey: {
      type: String,
      default: 'id'
    }
  },
  emits: ['row-click', 'sort-change', 'page-change'],
  setup(props, { emit }) {
    const searchQuery = ref('')
    const sortKey = ref('')
    const sortDirection = ref('asc')
    const currentPage = ref(1)

    const filteredData = computed(() => {
      let filtered = [...props.data]

      // Apply search filter
      if (searchQuery.value) {
        const query = searchQuery.value.toLowerCase()
        filtered = filtered.filter(row => {
          return props.columns.some(column => {
            const value = getNestedValue(row, column.key)
            return String(value).toLowerCase().includes(query)
          })
        })
      }

      // Apply sorting
      if (sortKey.value) {
        filtered.sort((a, b) => {
          const aValue = getNestedValue(a, sortKey.value)
          const bValue = getNestedValue(b, sortKey.value)
          
          if (aValue < bValue) return sortDirection.value === 'asc' ? -1 : 1
          if (aValue > bValue) return sortDirection.value === 'asc' ? 1 : -1
          return 0
        })
      }

      return filtered
    })

    const totalPages = computed(() => {
      return Math.ceil(filteredData.value.length / props.pageSize)
    })

    const paginatedData = computed(() => {
      if (!props.paginated) return filteredData.value
      
      const start = (currentPage.value - 1) * props.pageSize
      const end = start + props.pageSize
      return filteredData.value.slice(start, end)
    })

    const visiblePages = computed(() => {
      const pages = []
      const total = totalPages.value
      const current = currentPage.value
      
      if (total <= 7) {
        for (let i = 1; i <= total; i++) {
          pages.push(i)
        }
      } else {
        if (current <= 4) {
          for (let i = 1; i <= 5; i++) {
            pages.push(i)
          }
          pages.push('...')
          pages.push(total)
        } else if (current >= total - 3) {
          pages.push(1)
          pages.push('...')
          for (let i = total - 4; i <= total; i++) {
            pages.push(i)
          }
        } else {
          pages.push(1)
          pages.push('...')
          for (let i = current - 1; i <= current + 1; i++) {
            pages.push(i)
          }
          pages.push('...')
          pages.push(total)
        }
      }
      
      return pages
    })

    const getNestedValue = (obj, path) => {
      return path.split('.').reduce((current, key) => current?.[key], obj)
    }

    const getRowKey = (row, index) => {
      return getNestedValue(row, props.rowKey) || index
    }

    const getBadgeVariant = (value) => {
      const variants = {
        active: 'success',
        inactive: 'secondary',
        pending: 'warning',
        completed: 'success',
        failed: 'error',
        draft: 'secondary',
        published: 'success'
      }
      return variants[value?.toLowerCase()] || 'secondary'
    }

    const formatDate = (date) => {
      if (!date) return ''
      return new Date(date).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
      })
    }

    const formatCurrency = (amount) => {
      if (!amount) return '$0.00'
      return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
      }).format(amount)
    }

    const sort = (key) => {
      if (sortKey.value === key) {
        sortDirection.value = sortDirection.value === 'asc' ? 'desc' : 'asc'
      } else {
        sortKey.value = key
        sortDirection.value = 'asc'
      }
      emit('sort-change', { key: sortKey.value, direction: sortDirection.value })
    }

    const handleRowClick = (row, index) => {
      emit('row-click', { row, index })
    }

    const previousPage = () => {
      if (currentPage.value > 1) {
        currentPage.value--
        emit('page-change', currentPage.value)
      }
    }

    const nextPage = () => {
      if (currentPage.value < totalPages.value) {
        currentPage.value++
        emit('page-change', currentPage.value)
      }
    }

    const goToPage = (page) => {
      if (page !== '...' && page !== currentPage.value) {
        currentPage.value = page
        emit('page-change', currentPage.value)
      }
    }

    return {
      searchQuery,
      sortKey,
      sortDirection,
      currentPage,
      filteredData,
      totalPages,
      paginatedData,
      visiblePages,
      getNestedValue,
      getRowKey,
      getBadgeVariant,
      formatDate,
      formatCurrency,
      sort,
      handleRowClick,
      previousPage,
      nextPage,
      goToPage
    }
  }
}
</script>