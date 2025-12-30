<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">Course Enrollment</h1>
        <p class="text-gray-600">Browse and enroll in courses</p>
      </div>
      <div class="flex items-center space-x-3">
        <Button
          variant="primary"
          @click="showCart = true"
          class="relative"
        >
          <ShoppingCartIcon class="h-5 w-5 mr-2" />
          Shopping Cart
          <span
            v-if="cartItemCount > 0"
            class="absolute -top-2 -right-2 bg-red-500 text-white text-xs rounded-full h-5 w-5 flex items-center justify-center"
          >
            {{ cartItemCount }}
          </span>
        </Button>
      </div>
    </div>

    <!-- Term Selection -->
    <Card>
      <div class="p-6">
        <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
          <Select
            v-model="selectedTermId"
            :options="termOptions"
            label="Select Term"
            placeholder="Choose a term"
          />
          <Select
            v-model="selectedDepartmentId"
            :options="departmentOptions"
            label="Department"
            placeholder="All Departments"
          />
          <Input
            v-model="searchQuery"
            placeholder="Search courses..."
            label="Search"
          >
            <template #prefix>
              <MagnifyingGlassIcon class="h-5 w-5 text-gray-400" />
            </template>
          </Input>
        </div>
      </div>
    </Card>

    <!-- Loading State -->
    <div v-if="loading" class="flex justify-center items-center py-12">
      <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
    </div>

    <!-- Error State -->
    <div v-else-if="error" class="bg-red-50 border border-red-200 rounded-lg p-4">
      <div class="flex items-center">
        <ExclamationTriangleIcon class="h-5 w-5 text-red-600 mr-2" />
        <div>
          <h4 class="text-sm font-medium text-red-800">Error Loading Courses</h4>
          <p class="text-sm text-red-700">{{ error.message }}</p>
        </div>
      </div>
    </div>

    <!-- Course Sections List -->
    <div v-else-if="filteredSections.length > 0" class="space-y-4">
      <Card
        v-for="section in filteredSections"
        :key="section.id"
        class="hover:shadow-lg transition-shadow duration-200"
      >
        <div class="p-6">
          <div class="flex items-start justify-between">
            <!-- Course Info -->
            <div class="flex-1">
              <div class="flex items-center space-x-3">
                <div class="w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center">
                  <AcademicCapIcon class="h-6 w-6 text-primary-600" />
                </div>
                <div>
                  <h3 class="text-lg font-semibold text-gray-900">
                    {{ section.course.code }} - {{ section.course.title }}
                  </h3>
                  <p class="text-sm text-gray-600">
                    Section {{ section.sectionNumber }} • 
                    {{ section.course.credits }} Credits • 
                    {{ section.course.department.name }}
                  </p>
                  <p class="text-sm text-gray-500">
                    Instructor: {{ getInstructorName(section.instructor) }}
                  </p>
                </div>
              </div>

              <!-- Course Description -->
              <p v-if="section.course.description" class="mt-3 text-sm text-gray-600">
                {{ section.course.description }}
              </p>

              <!-- Meeting Times -->
              <div class="mt-3 space-y-1">
                <div
                  v-for="meeting in section.meetingPatterns"
                  :key="meeting.id"
                  class="flex items-center text-sm text-gray-600"
                >
                  <CalendarIcon class="h-4 w-4 mr-2" />
                  <span>{{ getDayName(meeting.dayOfWeek) }}</span>
                  <span class="mx-2">•</span>
                  <ClockIcon class="h-4 w-4 mr-2" />
                  <span>{{ formatTime(meeting.startTime) }} - {{ formatTime(meeting.endTime) }}</span>
                  <span class="mx-2">•</span>
                  <MapPinIcon class="h-4 w-4 mr-2" />
                  <span>{{ getRoomLocation(meeting.roomAssignment) }}</span>
                </div>
              </div>

              <!-- Enrollment Info -->
              <div class="mt-3 flex items-center space-x-4">
                <div class="flex items-center text-sm">
                  <UsersIcon class="h-4 w-4 mr-1 text-gray-400" />
                  <span class="text-gray-600">
                    {{ section.enrollmentCapacity?.currentEnrollment || 0 }} / 
                    {{ section.enrollmentCapacity?.maxEnrollment || 0 }} enrolled
                  </span>
                </div>
                <div class="flex items-center text-sm">
                  <span
                    :class="[
                      'px-2 py-1 rounded-full text-xs font-medium',
                      getAvailabilityClass(section.enrollmentCapacity)
                    ]"
                  >
                    {{ getAvailabilityText(section.enrollmentCapacity) }}
                  </span>
                </div>
                <div v-if="section.enrollmentCapacity?.waitlistCount > 0" class="flex items-center text-sm text-gray-600">
                  <span>{{ section.enrollmentCapacity.waitlistCount }} on waitlist</span>
                </div>
              </div>
            </div>

            <!-- Actions -->
            <div class="ml-4 flex flex-col space-y-2">
              <Button
                v-if="!isInCart(section.id)"
                variant="primary"
                size="sm"
                @click="addToCart(section)"
                :disabled="addingToCart || !hasAvailableSeats(section)"
              >
                <PlusIcon class="h-4 w-4 mr-1" />
                Add to Cart
              </Button>
              <Button
                v-else
                variant="outline"
                size="sm"
                @click="removeFromCart(section.id)"
                :disabled="removingFromCart"
              >
                <XMarkIcon class="h-4 w-4 mr-1" />
                Remove
              </Button>
              <Button
                variant="outline"
                size="sm"
                @click="viewCourseDetails(section.course.id)"
              >
                <InformationCircleIcon class="h-4 w-4 mr-1" />
                Details
              </Button>
            </div>
          </div>
        </div>
      </Card>
    </div>

    <!-- Empty State -->
    <div v-else class="text-center py-12">
      <AcademicCapIcon class="h-16 w-16 text-gray-400 mx-auto mb-4" />
      <h3 class="text-lg font-medium text-gray-900 mb-2">No Courses Found</h3>
      <p class="text-gray-600">Try adjusting your filters or search query.</p>
    </div>

    <!-- Shopping Cart Modal -->
    <Modal
      :show="showCart"
      @close="showCart = false"
      title="Shopping Cart"
      size="lg"
    >
      <div v-if="cartLoading" class="flex justify-center items-center py-8">
        <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
      </div>

      <div v-else-if="cart && cart.items.length > 0" class="space-y-4">
        <!-- Cart Items -->
        <div class="space-y-3">
          <div
            v-for="item in cart.items"
            :key="item.id"
            class="p-4 border border-gray-200 rounded-lg"
          >
            <div class="flex items-start justify-between">
              <div class="flex-1">
                <h4 class="font-medium text-gray-900">
                  {{ item.section.course.code }} - {{ item.section.course.title }}
                </h4>
                <p class="text-sm text-gray-600">
                  Section {{ item.section.sectionNumber }} • {{ item.section.course.credits }} Credits
                </p>
                <p class="text-sm text-gray-500">
                  Instructor: {{ getInstructorName(item.section.instructor) }}
                </p>
              </div>
              <Button
                variant="danger"
                size="sm"
                @click="removeCartItem(item.id)"
                :disabled="removingFromCart"
              >
                <XMarkIcon class="h-4 w-4" />
              </Button>
            </div>
          </div>
        </div>

        <!-- Cart Summary -->
        <div class="border-t pt-4">
          <div class="flex items-center justify-between mb-2">
            <span class="text-sm text-gray-600">Total Courses:</span>
            <span class="font-medium">{{ cart.items.length }}</span>
          </div>
          <div class="flex items-center justify-between">
            <span class="text-sm text-gray-600">Total Credits:</span>
            <span class="font-medium">{{ totalCartCredits }}</span>
          </div>
        </div>

        <!-- Checkout Button -->
        <div class="flex justify-end space-x-3 pt-4 border-t">
          <Button variant="outline" @click="showCart = false">
            Continue Shopping
          </Button>
          <Button
            variant="primary"
            @click="checkoutCart"
            :disabled="checkingOut"
          >
            <CheckIcon class="h-4 w-4 mr-2" />
            {{ checkingOut ? 'Processing...' : 'Enroll in Courses' }}
          </Button>
        </div>
      </div>

      <div v-else class="text-center py-8">
        <ShoppingCartIcon class="h-12 w-12 text-gray-400 mx-auto mb-4" />
        <p class="text-gray-600">Your cart is empty</p>
      </div>
    </Modal>
  </div>
</template>

<script>
import { ref, computed, watch } from 'vue'
import { useQuery, useMutation } from '@vue/apollo-composable'
import { useRouter } from 'vue-router'
import { useToast } from 'vue-toastification'
import {
  GET_SECTIONS_BY_TERM,
  GET_ALL_TERMS,
  GET_ALL_DEPARTMENTS,
  GET_MY_CART
} from '@/graphql/queries'
import {
  ADD_TO_CART,
  REMOVE_FROM_CART,
  CHECKOUT_CART
} from '@/graphql/mutations'
import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Select from '@/components/ui/Select.vue'
import Input from '@/components/ui/Input.vue'
import Modal from '@/components/ui/Modal.vue'
import {
  AcademicCapIcon,
  ShoppingCartIcon,
  CalendarIcon,
  ClockIcon,
  MapPinIcon,
  UsersIcon,
  PlusIcon,
  XMarkIcon,
  InformationCircleIcon,
  ExclamationTriangleIcon,
  MagnifyingGlassIcon,
  CheckIcon
} from '@heroicons/vue/24/outline'

export default {
  name: 'CourseEnrollment',
  components: {
    Card,
    Button,
    Select,
    Input,
    Modal,
    AcademicCapIcon,
    ShoppingCartIcon,
    CalendarIcon,
    ClockIcon,
    MapPinIcon,
    UsersIcon,
    PlusIcon,
    XMarkIcon,
    InformationCircleIcon,
    ExclamationTriangleIcon,
    MagnifyingGlassIcon,
    CheckIcon
  },
  setup() {
    const router = useRouter()
    const toast = useToast()

    const selectedTermId = ref(null)
    const selectedDepartmentId = ref(null)
    const searchQuery = ref('')
    const showCart = ref(false)
    const addingToCart = ref(false)
    const removingFromCart = ref(false)
    const checkingOut = ref(false)

    // Fetch terms
    const { result: termsResult } = useQuery(GET_ALL_TERMS)

    const termOptions = computed(() => {
      if (!termsResult.value?.allAcademicTerms) return []
      return termsResult.value.allAcademicTerms.map(term => ({
        value: term.id,
        label: `${term.name} (${term.termType})`
      }))
    })

    // Fetch departments
    const { result: deptsResult } = useQuery(GET_ALL_DEPARTMENTS)

    const departmentOptions = computed(() => {
      if (!deptsResult.value?.allDepartments) {
        return [{ value: null, label: 'All Departments' }]
      }
      return [
        { value: null, label: 'All Departments' },
        ...deptsResult.value.allDepartments.map(dept => ({
          value: dept.id,
          label: dept.name
        }))
      ]
    })

    // Fetch course sections
    const { result, loading, error, refetch } = useQuery(
      GET_SECTIONS_BY_TERM,
      () => ({
        termId: selectedTermId.value,
        departmentId: selectedDepartmentId.value
      }),
      {
        enabled: () => !!selectedTermId.value,
        fetchPolicy: 'cache-and-network'
      }
    )

    const sections = computed(() => {
      return result.value?.sectionsByTerm || []
    })

    const filteredSections = computed(() => {
      if (!searchQuery.value) return sections.value

      const query = searchQuery.value.toLowerCase()
      return sections.value.filter(section => {
        return (
          section.course.code.toLowerCase().includes(query) ||
          section.course.title.toLowerCase().includes(query) ||
          section.course.description?.toLowerCase().includes(query)
        )
      })
    })

    // Fetch cart
    const {
      result: cartResult,
      loading: cartLoading,
      refetch: refetchCart
    } = useQuery(
      GET_MY_CART,
      () => ({
        termId: selectedTermId.value || undefined
      }),
      {
        enabled: () => !!selectedTermId.value,
        fetchPolicy: 'cache-and-network'
      }
    )

    const cart = computed(() => {
      return cartResult.value?.myRegistrationCart
    })

    const cartItemCount = computed(() => {
      return cart.value?.items?.length || 0
    })

    const totalCartCredits = computed(() => {
      if (!cart.value?.items) return 0
      return cart.value.items.reduce((sum, item) => {
        return sum + (item.section?.course?.credits || 0)
      }, 0)
    })

    // Mutations
    const { mutate: addToCartMutation } = useMutation(ADD_TO_CART)
    const { mutate: removeFromCartMutation } = useMutation(REMOVE_FROM_CART)
    const { mutate: checkoutCartMutation } = useMutation(CHECKOUT_CART)

    // Helper functions
    const isInCart = (sectionId) => {
      if (!cart.value?.items) return false
      return cart.value.items.some(item => item.section.id === sectionId)
    }

    const hasAvailableSeats = (section) => {
      if (!section.enrollmentCapacity) return true
      return section.enrollmentCapacity.availableSeats > 0
    }

    const addToCart = async (section) => {
      addingToCart.value = true
      try {
        const result = await addToCartMutation({
          sectionId: section.id,
          termId: selectedTermId.value
        })

        if (result.data?.addToCart?.success) {
          toast.success(result.data.addToCart.message || 'Added to cart')
          await refetchCart()
        } else {
          toast.error(result.data?.addToCart?.message || 'Failed to add to cart')
        }
      } catch (err) {
        console.error('Error adding to cart:', err)
        toast.error('An error occurred while adding to cart')
      } finally {
        addingToCart.value = false
      }
    }

    const removeFromCart = async (sectionId) => {
      const item = cart.value?.items?.find(i => i.section.id === sectionId)
      if (!item) return

      await removeCartItem(item.id)
    }

    const removeCartItem = async (cartItemId) => {
      removingFromCart.value = true
      try {
        const result = await removeFromCartMutation({ cartItemId })

        if (result.data?.removeFromCart?.success) {
          toast.success(result.data.removeFromCart.message || 'Removed from cart')
          await refetchCart()
        } else {
          toast.error(result.data?.removeFromCart?.message || 'Failed to remove from cart')
        }
      } catch (err) {
        console.error('Error removing from cart:', err)
        toast.error('An error occurred while removing from cart')
      } finally {
        removingFromCart.value = false
      }
    }

    const checkoutCart = async () => {
      if (!cart.value?.id) return

      checkingOut.value = true
      try {
        const result = await checkoutCartMutation({ cartId: cart.value.id })

        if (result.data?.checkoutCart?.success) {
          toast.success(result.data.checkoutCart.message || 'Successfully enrolled in courses!')
          showCart.value = false
          await refetchCart()
          router.push('/my-enrollments')
        } else {
          toast.error(result.data?.checkoutCart?.message || 'Failed to enroll in courses')
        }
      } catch (err) {
        console.error('Error checking out:', err)
        toast.error('An error occurred during enrollment')
      } finally {
        checkingOut.value = false
      }
    }

    const getInstructorName = (instructor) => {
      if (!instructor?.user) return 'TBA'
      return `${instructor.user.firstName} ${instructor.user.lastName}`
    }

    const formatTime = (timeString) => {
      if (!timeString) return 'TBA'
      const [hours, minutes] = timeString.split(':')
      const hour = parseInt(hours)
      const ampm = hour >= 12 ? 'PM' : 'AM'
      const displayHour = hour > 12 ? hour - 12 : hour === 0 ? 12 : hour
      return `${displayHour}:${minutes} ${ampm}`
    }

    const getDayName = (day) => {
      const dayMap = {
        'monday': 'Mon',
        'tuesday': 'Tue',
        'wednesday': 'Wed',
        'thursday': 'Thu',
        'friday': 'Fri',
        'saturday': 'Sat',
        'sunday': 'Sun'
      }
      return dayMap[day?.toLowerCase()] || day
    }

    const getRoomLocation = (roomAssignment) => {
      if (!roomAssignment?.room) return 'TBA'
      const room = roomAssignment.room
      return `${room.building?.name || 'Building'} ${room.roomNumber}`
    }

    const getAvailabilityClass = (capacity) => {
      if (!capacity) return 'bg-gray-100 text-gray-800'
      const available = capacity.availableSeats
      if (available === 0) return 'bg-red-100 text-red-800'
      if (available < 5) return 'bg-yellow-100 text-yellow-800'
      return 'bg-green-100 text-green-800'
    }

    const getAvailabilityText = (capacity) => {
      if (!capacity) return 'Unknown'
      const available = capacity.availableSeats
      if (available === 0) return 'Full'
      if (available < 5) return `${available} seats left`
      return 'Available'
    }

    const viewCourseDetails = (courseId) => {
      router.push(`/courses/${courseId}`)
    }

    // Refetch when filters change
    watch([selectedTermId, selectedDepartmentId], () => {
      if (selectedTermId.value) {
        refetch()
        refetchCart()
      }
    })

    return {
      selectedTermId,
      selectedDepartmentId,
      searchQuery,
      showCart,
      termOptions,
      departmentOptions,
      loading,
      error,
      filteredSections,
      cart,
      cartLoading,
      cartItemCount,
      totalCartCredits,
      addingToCart,
      removingFromCart,
      checkingOut,
      isInCart,
      hasAvailableSeats,
      addToCart,
      removeFromCart,
      removeCartItem,
      checkoutCart,
      getInstructorName,
      formatTime,
      getDayName,
      getRoomLocation,
      getAvailabilityClass,
      getAvailabilityText,
      viewCourseDetails
    }
  }
}
</script>

