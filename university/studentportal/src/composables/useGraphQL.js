import { useQuery, useMutation } from '@vue/apollo-composable'
import { computed } from 'vue'
import { useToast } from 'vue-toastification'

const toast = useToast()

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

  // Show toast on error
  onError((err) => {
    const message = errorMessage.value
    if (message) {
      toast.error(message)
    }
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
      const message = errorMessage.value
      if (message) {
        toast.error(message)
      }
      return { success: false, data: null, error: err }
    }
  }

  // Show toast on success
  onDone((result) => {
    if (options.successMessage) {
      toast.success(options.successMessage)
    }
  })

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
 * Helper to extract data from GraphQL result
 */
export function extractGraphQLData(result, key) {
  if (!result || !result.value) return null
  return result.value[key] || null
}

/**
 * Helper to check if GraphQL query is loading
 */
export function isGraphQLLoading(...loadingRefs) {
  return loadingRefs.some(ref => ref.value === true)
}

/**
 * Helper to get first GraphQL error
 */
export function getGraphQLError(...errorRefs) {
  for (const errorRef of errorRefs) {
    if (errorRef.value) {
      if (errorRef.value.graphQLErrors?.length > 0) {
        return errorRef.value.graphQLErrors[0].message
      }
      if (errorRef.value.networkError) {
        return 'Network error. Please check your connection.'
      }
      return 'An unexpected error occurred.'
    }
  }
  return null
}

