import { useQuery, useMutation } from '@vue/apollo-composable'
import { ref, computed } from 'vue'

/**
 * Composable for GraphQL queries with enhanced error handling and loading states
 */
export function useGraphQLQuery(query, variables = {}, options = {}) {
  const { result, loading, error, refetch, fetchMore, onResult, onError } = useQuery(
    query,
    variables,
    {
      fetchPolicy: 'cache-and-network',
      errorPolicy: 'all',
      ...options
    }
  )

  const data = computed(() => result.value || null)
  const hasError = computed(() => !!error.value)
  const errorMessage = computed(() => {
    if (!error.value) return null
    if (error.value.graphQLErrors?.length > 0) {
      return error.value.graphQLErrors[0].message
    }
    if (error.value.networkError) {
      return 'Network error. Please check your connection.'
    }
    return 'An unexpected error occurred.'
  })

  return {
    data,
    loading,
    error,
    hasError,
    errorMessage,
    refetch,
    fetchMore,
    onResult,
    onError
  }
}

/**
 * Composable for GraphQL mutations with enhanced error handling
 */
export function useGraphQLMutation(mutation, options = {}) {
  const { mutate, loading, error, onDone, onError } = useMutation(mutation, {
    errorPolicy: 'all',
    ...options
  })

  const hasError = computed(() => !!error.value)
  const errorMessage = computed(() => {
    if (!error.value) return null
    if (error.value.graphQLErrors?.length > 0) {
      return error.value.graphQLErrors[0].message
    }
    if (error.value.networkError) {
      return 'Network error. Please check your connection.'
    }
    return 'An unexpected error occurred.'
  })

  const executeMutation = async (variables) => {
    try {
      const result = await mutate(variables)
      return { success: true, data: result?.data, error: null }
    } catch (err) {
      console.error('Mutation error:', err)
      return { success: false, data: null, error: err }
    }
  }

  return {
    mutate: executeMutation,
    loading,
    error,
    hasError,
    errorMessage,
    onDone,
    onError
  }
}

/**
 * Composable for managing GraphQL data with CRUD operations
 */
export function useGraphQLCRUD(queries, mutations) {
  const items = ref([])
  const selectedItem = ref(null)
  const loading = ref(false)
  const error = ref(null)

  // Fetch all items
  const fetchAll = async () => {
    if (!queries.getAll) return
    
    loading.value = true
    error.value = null
    
    try {
      const { data, error: queryError } = useGraphQLQuery(queries.getAll)
      if (queryError.value) {
        error.value = queryError.value
      } else {
        items.value = data.value
      }
    } catch (err) {
      error.value = err
    } finally {
      loading.value = false
    }
  }

  // Create item
  const create = async (input) => {
    if (!mutations.create) return { success: false, error: 'Create mutation not defined' }
    
    loading.value = true
    error.value = null
    
    try {
      const { mutate } = useGraphQLMutation(mutations.create)
      const result = await mutate(input)
      
      if (result.success) {
        await fetchAll() // Refresh list
      }
      
      return result
    } catch (err) {
      error.value = err
      return { success: false, error: err }
    } finally {
      loading.value = false
    }
  }

  // Update item
  const update = async (id, input) => {
    if (!mutations.update) return { success: false, error: 'Update mutation not defined' }
    
    loading.value = true
    error.value = null
    
    try {
      const { mutate } = useGraphQLMutation(mutations.update)
      const result = await mutate({ id, ...input })
      
      if (result.success) {
        await fetchAll() // Refresh list
      }
      
      return result
    } catch (err) {
      error.value = err
      return { success: false, error: err }
    } finally {
      loading.value = false
    }
  }

  // Delete item
  const remove = async (id) => {
    if (!mutations.delete) return { success: false, error: 'Delete mutation not defined' }
    
    loading.value = true
    error.value = null
    
    try {
      const { mutate } = useGraphQLMutation(mutations.delete)
      const result = await mutate({ id })
      
      if (result.success) {
        await fetchAll() // Refresh list
      }
      
      return result
    } catch (err) {
      error.value = err
      return { success: false, error: err }
    } finally {
      loading.value = false
    }
  }

  return {
    items,
    selectedItem,
    loading,
    error,
    fetchAll,
    create,
    update,
    remove
  }
}

