<template>
  <div :class="['overflow-hidden', className]" :style="glassmorphismStyle">
    <div class="overflow-x-auto">
      <table class="min-w-full">
        <thead
          class="bg-gradient-to-r from-indigo-50/50 to-purple-50/50 border-b border-gray-200/50"
        >
          <tr>
            <th
              v-for="(column, index) in columns"
              :key="index"
              class="px-6 py-4 text-left text-xs font-semibold text-gray-700 uppercase tracking-wider"
            >
              <div class="flex items-center space-x-2">
                <span>{{ column.header }}</span>
                <svg
                  v-if="column.sortable"
                  class="h-3 w-3 text-gray-400"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                >
                  <path
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    stroke-width="2"
                    d="M7 16V4m0 0L3 8m4-4l4 4m6 0v12m0 0l4-4m-4 4l-4-4"
                  />
                </svg>
              </div>
            </th>
            <th
              v-if="actions"
              class="px-6 py-4 text-left text-xs font-semibold text-gray-700 uppercase tracking-wider"
            >
              Actions
            </th>
          </tr>
        </thead>
        <tbody class="bg-white/50 divide-y divide-gray-200/50">
          <tr v-if="loading">
            <td :colspan="columns.length + (actions ? 1 : 0)" class="px-6 py-12 text-center">
              <div class="flex flex-col items-center justify-center space-y-3">
                <div class="relative">
                  <div
                    class="animate-spin rounded-full h-8 w-8 border-4 border-gray-200 border-t-indigo-600"
                  ></div>
                </div>
                <span class="text-gray-600 font-medium">Loading data...</span>
              </div>
            </td>
          </tr>
          <tr v-else-if="data.length === 0">
            <td :colspan="columns.length + (actions ? 1 : 0)" class="px-6 py-12 text-center">
              <div class="flex flex-col items-center justify-center space-y-3">
                <div class="w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center">
                  <svg
                    class="h-8 w-8 text-gray-400"
                    fill="none"
                    viewBox="0 0 24 24"
                    stroke="currentColor"
                  >
                    <path
                      stroke-linecap="round"
                      stroke-linejoin="round"
                      stroke-width="2"
                      d="M20 13V6a2 2 0 00-2-2H6a2 2 0 00-2 2v7m16 0v5a2 2 0 01-2 2H6a2 2 0 01-2-2v-5m16 0h-2.586a1 1 0 00-.707.293l-2.414 2.414a1 1 0 01-.707.293h-3.172a1 1 0 01-.707-.293l-2.414-2.414A1 1 0 006.586 13H4"
                    />
                  </svg>
                </div>
                <div>
                  <p class="text-gray-600 font-medium">No data available</p>
                  <p class="text-gray-500 text-sm">There are no records to display at this time.</p>
                </div>
              </div>
            </td>
          </tr>
          <tr
            v-else
            v-for="(row, rowIndex) in data"
            :key="rowIndex"
            :class="[
              'group hover:bg-gradient-to-r hover:from-indigo-50/50 hover:to-purple-50/30 transition-all duration-200',
              onRowClick ? 'cursor-pointer' : ''
            ]"
            @click="onRowClick && onRowClick(row)"
          >
            <td
              v-for="(column, colIndex) in columns"
              :key="colIndex"
              class="px-6 py-4 whitespace-nowrap text-sm text-gray-900 group-hover:text-gray-800 transition-colors duration-200"
            >
              <div
                v-if="column.render && typeof column.render === 'function'"
                v-html="column.render(row[column.key], row)"
              ></div>
              <span v-else>{{ row[column.key] }}</span>
            </td>
            <td v-if="actions" class="px-6 py-4 whitespace-nowrap text-sm font-medium">
              <div
                class="flex items-center space-x-2 opacity-0 group-hover:opacity-100 transition-opacity duration-200"
              >
                <div v-if="typeof actions === 'function'" v-html="actions(row)"></div>
                <component v-else :is="actions" :row="row" />
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script>
export default {
  name: 'DataTable',
  props: {
    columns: {
      type: Array,
      required: true
    },
    data: {
      type: Array,
      default: () => []
    },
    loading: {
      type: Boolean,
      default: false
    },
    onRowClick: {
      type: Function,
      default: null
    },
    actions: {
      type: [Function, Object],
      default: null
    },
    className: {
      type: String,
      default: ''
    }
  },
  computed: {
    glassmorphismStyle() {
      return {
        borderRadius: '10px',
        border: '2px solid rgba(255, 255, 255, 0.60)',
        background:
          'linear-gradient(97deg, rgba(239, 239, 239, 0.52) 0%, rgba(239, 239, 239, 0.09) 95.92%)',
        boxShadow: '0 4px 4px 0 rgba(0, 0, 0, 0.25)',
        backdropFilter: 'blur(2px)'
      }
    }
  }
}
</script>
