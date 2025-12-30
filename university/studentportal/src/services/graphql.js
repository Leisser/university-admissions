import { ApolloClient, InMemoryCache, createHttpLink, from } from '@apollo/client/core'
import { setContext } from '@apollo/client/link/context'
import { onError } from '@apollo/client/link/error'

// HTTP connection to the API
const httpLink = createHttpLink({
  uri: import.meta.env.VITE_GRAPHQL_URL || 'http://localhost:8000/graphql/',
  credentials: 'include', // Include cookies for Django sessions
})

// Auth middleware to add CSRF token
const authLink = setContext(async (_, { headers }) => {
  // Get CSRF token from cookie
  const getCookie = (name) => {
    let cookieValue = null
    if (document.cookie && document.cookie !== '') {
      const cookies = document.cookie.split(';')
      for (let i = 0; i < cookies.length; i++) {
        const cookie = cookies[i].trim()
        if (cookie.substring(0, name.length + 1) === (name + '=')) {
          cookieValue = decodeURIComponent(cookie.substring(name.length + 1))
          break
        }
      }
    }
    return cookieValue
  }

  const csrfToken = getCookie('csrftoken')

  return {
    headers: {
      ...headers,
      ...(csrfToken && { 'X-CSRFToken': csrfToken }),
    }
  }
})

// Error handling
const errorLink = onError(({ graphQLErrors, networkError }) => {
  if (graphQLErrors) {
    graphQLErrors.forEach(({ message, locations, path }) => {
      console.error(`[GraphQL error]: Message: ${message}, Location: ${locations}, Path: ${path}`)
      
      // Handle authentication errors
      if (message.includes('Authentication') || message.includes('permission')) {
        // Clear auth data
        const authKeys = [
          'student_portal_token',
          'student_portal_user', 
          'student_portal_active_account',
          'student_portal_session_start',
          'student_portal_last_activity'
        ]
        authKeys.forEach(key => localStorage.removeItem(key))
        
        // Redirect to login
        if (window.location.pathname !== '/login') {
          window.location.href = '/login'
        }
      }
    })
  }

  if (networkError) {
    console.error(`[Network error]: ${networkError}`)
  }
})

// Create Apollo Client
const apolloClient = new ApolloClient({
  link: from([errorLink, authLink, httpLink]),
  cache: new InMemoryCache({
    typePolicies: {
      Query: {
        fields: {
          allCourses: {
            merge(existing, incoming) {
              return incoming
            }
          },
          myEnrollments: {
            merge(existing, incoming) {
              return incoming
            }
          },
          myGrades: {
            merge(existing, incoming) {
              return incoming
            }
          },
        }
      }
    }
  }),
  defaultOptions: {
    watchQuery: {
      fetchPolicy: 'cache-and-network',
      errorPolicy: 'all',
    },
    query: {
      fetchPolicy: 'network-only',
      errorPolicy: 'all',
    },
    mutate: {
      errorPolicy: 'all',
    },
  },
})

export default apolloClient

