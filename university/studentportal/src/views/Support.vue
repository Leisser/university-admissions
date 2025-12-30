<template>
  <StudentLayout>
    <div class="space-y-6">
      <!-- Header -->
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-2xl font-bold text-gray-900">Support Center</h1>
          <p class="text-gray-600">Get help and support for your academic journey</p>
        </div>
        <div class="flex items-center space-x-3">
          <Button variant="primary" @click="createNewTicket">
            <PlusIcon class="h-4 w-4 mr-2" />
            New Support Ticket
          </Button>
        </div>
      </div>

      <!-- Support Stats -->
      <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
        <Card class="hover:shadow-lg transition-shadow duration-200">
          <div class="p-6">
            <div class="flex items-center">
              <div class="p-3 bg-primary-100 rounded-lg">
                <TicketIcon class="h-6 w-6 text-primary-600" />
              </div>
              <div class="ml-4">
                <p class="text-sm font-medium text-gray-600">Total Tickets</p>
                <p class="text-2xl font-bold text-gray-900">{{ totalTickets }}</p>
              </div>
            </div>
          </div>
        </Card>

        <Card class="hover:shadow-lg transition-shadow duration-200">
          <div class="p-6">
            <div class="flex items-center">
              <div class="p-3 bg-warning-100 rounded-lg">
                <ClockIcon class="h-6 w-6 text-warning-600" />
              </div>
              <div class="ml-4">
                <p class="text-sm font-medium text-gray-600">Open Tickets</p>
                <p class="text-2xl font-bold text-gray-900">{{ openTickets }}</p>
              </div>
            </div>
          </div>
        </Card>

        <Card class="hover:shadow-lg transition-shadow duration-200">
          <div class="p-6">
            <div class="flex items-center">
              <div class="p-3 bg-success-100 rounded-lg">
                <CheckCircleIcon class="h-6 w-6 text-success-600" />
              </div>
              <div class="ml-4">
                <p class="text-sm font-medium text-gray-600">Resolved</p>
                <p class="text-2xl font-bold text-gray-900">{{ resolvedTickets }}</p>
              </div>
            </div>
          </div>
        </Card>

        <Card class="hover:shadow-lg transition-shadow duration-200">
          <div class="p-6">
            <div class="flex items-center">
              <div class="p-3 bg-info-100 rounded-lg">
                <ChatBubbleLeftRightIcon class="h-6 w-6 text-info-600" />
              </div>
              <div class="ml-4">
                <p class="text-sm font-medium text-gray-600">Avg Response</p>
                <p class="text-2xl font-bold text-gray-900">{{ averageResponseTime }}</p>
              </div>
            </div>
          </div>
        </Card>
      </div>

      <!-- Quick Help -->
      <Card>
        <div class="p-6">
          <h2 class="text-lg font-semibold text-gray-900 mb-4">Quick Help</h2>
          <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            <button
              v-for="helpItem in quickHelpItems"
              :key="helpItem.id"
              @click="openHelpItem(helpItem)"
              class="p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors duration-200 text-left"
            >
              <div class="flex items-center space-x-3">
                <div :class="[
                  'h-8 w-8 rounded-lg flex items-center justify-center',
                  helpItem.iconClass
                ]">
                  <component :is="helpItem.icon" class="h-4 w-4 text-white" />
                </div>
                <div>
                  <h3 class="text-sm font-medium text-gray-900">{{ helpItem.title }}</h3>
                  <p class="text-xs text-gray-500">{{ helpItem.description }}</p>
                </div>
              </div>
            </button>
          </div>
        </div>
      </Card>

      <!-- Support Tickets -->
      <Card>
        <div class="p-6">
          <div class="flex items-center justify-between mb-6">
            <h2 class="text-lg font-semibold text-gray-900">My Support Tickets</h2>
            <div class="flex items-center space-x-4">
              <Select
                v-model="selectedStatus"
                :options="statusOptions"
                placeholder="All Statuses"
                size="sm"
              />
              <Select
                v-model="selectedPriority"
                :options="priorityOptions"
                placeholder="All Priorities"
                size="sm"
              />
            </div>
          </div>

          <div v-if="filteredTickets.length === 0" class="text-center py-12">
            <TicketIcon class="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <h3 class="text-lg font-medium text-gray-900 mb-2">No support tickets found</h3>
            <p class="text-gray-500">You haven't created any support tickets yet.</p>
            <Button variant="primary" class="mt-4" @click="createNewTicket">
              Create Your First Ticket
            </Button>
          </div>

          <div v-else class="space-y-4">
            <div
              v-for="ticket in filteredTickets"
              :key="ticket.id"
              class="p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors duration-200 cursor-pointer"
              @click="viewTicket(ticket)"
            >
              <div class="flex items-start justify-between">
                <div class="flex-1">
                  <div class="flex items-center space-x-3 mb-2">
                    <h3 class="text-lg font-medium text-gray-900">{{ ticket.title }}</h3>
                    <Badge :variant="getStatusVariant(ticket.status)">
                      {{ ticket.status }}
                    </Badge>
                    <Badge :variant="getPriorityVariant(ticket.priority)">
                      {{ ticket.priority }}
                    </Badge>
                  </div>
                  <p class="text-gray-600 mb-2">{{ ticket.description }}</p>
                  <div class="flex items-center space-x-4 text-sm text-gray-500">
                    <span>Ticket #{{ ticket.id }}</span>
                    <span>Created {{ formatDate(ticket.createdAt) }}</span>
                    <span v-if="ticket.lastResponse">Last response {{ formatDate(ticket.lastResponse) }}</span>
                  </div>
                </div>
                <div class="flex items-center space-x-2">
                  <Button size="sm" variant="outline" @click.stop="viewTicket(ticket)">
                    <EyeIcon class="h-4 w-4" />
                  </Button>
                  <Button
                    v-if="ticket.status === 'open'"
                    size="sm"
                    variant="outline"
                    @click.stop="closeTicket(ticket)"
                  >
                    <XMarkIcon class="h-4 w-4" />
                  </Button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </Card>

      <!-- FAQ Section -->
      <Card>
        <div class="p-6">
          <h2 class="text-lg font-semibold text-gray-900 mb-4">Frequently Asked Questions</h2>
          <div class="space-y-4">
            <div
              v-for="faq in faqs"
              :key="faq.id"
              class="border border-gray-200 rounded-lg"
            >
              <button
                @click="toggleFaq(faq.id)"
                class="w-full p-4 text-left flex items-center justify-between hover:bg-gray-50 transition-colors duration-200"
              >
                <h3 class="text-sm font-medium text-gray-900">{{ faq.question }}</h3>
                <ChevronDownIcon
                  :class="[
                    'h-5 w-5 text-gray-500 transition-transform duration-200',
                    expandedFaqs.includes(faq.id) ? 'rotate-180' : ''
                  ]"
                />
              </button>
              <div
                v-if="expandedFaqs.includes(faq.id)"
                class="px-4 pb-4"
              >
                <p class="text-sm text-gray-600">{{ faq.answer }}</p>
              </div>
            </div>
          </div>
        </div>
      </Card>

      <!-- Create Ticket Modal -->
      <Modal
        :is-open="showCreateModal"
        title="Create Support Ticket"
        size="lg"
        @close="showCreateModal = false"
      >
        <form @submit.prevent="submitTicket" class="space-y-4">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">Subject</label>
            <Input
              v-model="newTicket.subject"
              placeholder="Brief description of your issue"
              required
            />
          </div>

          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">Category</label>
            <Select
              v-model="newTicket.category"
              :options="categoryOptions"
              placeholder="Select a category"
              required
            />
          </div>

          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">Priority</label>
            <Select
              v-model="newTicket.priority"
              :options="priorityOptions"
              placeholder="Select priority level"
              required
            />
          </div>

          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">Description</label>
            <Textarea
              v-model="newTicket.description"
              placeholder="Please provide detailed information about your issue"
              rows="4"
              required
            />
          </div>

          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">Attachments (Optional)</label>
            <FileUpload
              v-model="newTicket.attachments"
              accept=".pdf,.doc,.docx,.jpg,.jpeg,.png"
              multiple
            />
          </div>

          <div class="flex justify-end space-x-3">
            <Button variant="secondary" @click="showCreateModal = false">
              Cancel
            </Button>
            <Button type="submit" variant="primary">
              Create Ticket
            </Button>
          </div>
        </form>
      </Modal>

      <!-- Ticket Details Modal -->
      <Modal
        :is-open="showTicketModal"
        title="Support Ticket Details"
        size="lg"
        @close="showTicketModal = false"
      >
        <div v-if="selectedTicket" class="space-y-6">
          <!-- Ticket Header -->
          <div class="flex items-start justify-between">
            <div>
              <h3 class="text-lg font-semibold text-gray-900">{{ selectedTicket.title }}</h3>
              <div class="flex items-center space-x-3 mt-2">
                <Badge :variant="getStatusVariant(selectedTicket.status)">
                  {{ selectedTicket.status }}
                </Badge>
                <Badge :variant="getPriorityVariant(selectedTicket.priority)">
                  {{ selectedTicket.priority }}
                </Badge>
                <span class="text-sm text-gray-500">Ticket #{{ selectedTicket.id }}</span>
              </div>
            </div>
            <div class="text-right text-sm text-gray-500">
              <p>Created {{ formatDateTime(selectedTicket.createdAt) }}</p>
              <p v-if="selectedTicket.lastResponse">Last response {{ formatDateTime(selectedTicket.lastResponse) }}</p>
            </div>
          </div>

          <!-- Ticket Description -->
          <div>
            <h4 class="text-sm font-medium text-gray-600 mb-2">Description</h4>
            <p class="text-gray-900">{{ selectedTicket.description }}</p>
          </div>

          <!-- Ticket Messages -->
          <div>
            <h4 class="text-sm font-medium text-gray-600 mb-2">Conversation</h4>
            <div class="space-y-4">
              <div
                v-for="message in selectedTicket.messages"
                :key="message.id"
                :class="[
                  'p-4 rounded-lg',
                  message.sender === 'student' ? 'bg-blue-50' : 'bg-gray-50'
                ]"
              >
                <div class="flex items-center justify-between mb-2">
                  <span class="text-sm font-medium text-gray-900">
                    {{ message.sender === 'student' ? 'You' : 'Support Team' }}
                  </span>
                  <span class="text-xs text-gray-500">{{ formatDateTime(message.createdAt) }}</span>
                </div>
                <p class="text-sm text-gray-700">{{ message.content }}</p>
              </div>
            </div>
          </div>

          <!-- Reply Form -->
          <div v-if="selectedTicket.status === 'open'">
            <h4 class="text-sm font-medium text-gray-600 mb-2">Add Reply</h4>
            <form @submit.prevent="addReply" class="space-y-3">
              <Textarea
                v-model="replyMessage"
                placeholder="Type your reply here..."
                rows="3"
                required
              />
              <div class="flex justify-end">
                <Button type="submit" variant="primary">
                  Send Reply
                </Button>
              </div>
            </form>
          </div>

          <div class="flex justify-end space-x-3">
            <Button variant="secondary" @click="showTicketModal = false">
              Close
            </Button>
            <Button
              v-if="selectedTicket.status === 'open'"
              variant="outline"
              @click="closeTicket(selectedTicket)"
            >
              Close Ticket
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  </StudentLayout>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useToast } from 'vue-toastification'
import {
  TicketIcon,
  PlusIcon,
  ClockIcon,
  CheckCircleIcon,
  ChatBubbleLeftRightIcon,
  EyeIcon,
  XMarkIcon,
  ChevronDownIcon,
  AcademicCapIcon,
  CurrencyDollarIcon,
  CogIcon,
  UserGroupIcon,
  ComputerDesktopIcon,
  QuestionMarkCircleIcon
} from '@heroicons/vue/24/outline'

import StudentLayout from '@/layouts/StudentLayout.vue'
import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import Select from '@/components/ui/Select.vue'
import Textarea from '@/components/ui/Textarea.vue'
import FileUpload from '@/components/ui/FileUpload.vue'
import api from '@/services/api'
import Badge from '@/components/ui/Badge.vue'
import Modal from '@/components/ui/Modal.vue'

export default {
  name: 'Support',
  components: {
    TicketIcon,
    PlusIcon,
    ClockIcon,
    CheckCircleIcon,
    ChatBubbleLeftRightIcon,
    EyeIcon,
    XMarkIcon,
    ChevronDownIcon,
    AcademicCapIcon,
    CurrencyDollarIcon,
    CogIcon,
    UserGroupIcon,
    ComputerDesktopIcon,
    QuestionMarkCircleIcon,
    StudentLayout,
    Card,
    Button,
    Input,
    Select,
    Textarea,
    FileUpload,
    Badge,
    Modal
  },
  setup() {
    const toast = useToast()

    // State
    const tickets = ref([])
    const selectedTicket = ref(null)
    const showCreateModal = ref(false)
    const showTicketModal = ref(false)
    const selectedStatus = ref('')
    const selectedPriority = ref('')
    const expandedFaqs = ref([])
    const replyMessage = ref('')

    const newTicket = ref({
      subject: '',
      category: '',
      priority: '',
      description: '',
      attachments: []
    })

    // Options
    const statusOptions = [
      { value: '', label: 'All Statuses' },
      { value: 'open', label: 'Open' },
      { value: 'in-progress', label: 'In Progress' },
      { value: 'resolved', label: 'Resolved' },
      { value: 'closed', label: 'Closed' }
    ]

    const priorityOptions = [
      { value: '', label: 'All Priorities' },
      { value: 'low', label: 'Low' },
      { value: 'medium', label: 'Medium' },
      { value: 'high', label: 'High' },
      { value: 'urgent', label: 'Urgent' }
    ]

    const categoryOptions = [
      { value: 'academic', label: 'Academic' },
      { value: 'financial', label: 'Financial' },
      { value: 'technical', label: 'Technical' },
      { value: 'administrative', label: 'Administrative' },
      { value: 'general', label: 'General' }
    ]

    // Quick Help Items
    const quickHelpItems = [
      {
        id: 1,
        title: 'Academic Support',
        description: 'Course registration, grades, transcripts',
        icon: AcademicCapIcon,
        iconClass: 'bg-primary-500'
      },
      {
        id: 2,
        title: 'Financial Aid',
        description: 'Tuition, scholarships, payment plans',
        icon: CurrencyDollarIcon,
        iconClass: 'bg-success-500'
      },
      {
        id: 3,
        title: 'Technical Issues',
        description: 'Portal access, password reset, system errors',
        icon: ComputerDesktopIcon,
        iconClass: 'bg-warning-500'
      },
      {
        id: 4,
        title: 'General Questions',
        description: 'Campus services, policies, procedures',
        icon: QuestionMarkCircleIcon,
        iconClass: 'bg-info-500'
      }
    ]

    // FAQ Data
    const faqs = [
      {
        id: 1,
        question: 'How do I reset my password?',
        answer: 'You can reset your password by clicking the "Forgot Password" link on the login page. You will receive an email with instructions to reset your password.'
      },
      {
        id: 2,
        question: 'How do I register for courses?',
        answer: 'Course registration is done through the student portal. Go to the "Course Registration" section and follow the instructions to select your courses for the upcoming semester.'
      },
      {
        id: 3,
        question: 'How do I view my grades?',
        answer: 'Your grades are available in the "Grades" section of the student portal. You can view your current semester grades as well as your academic history.'
      },
      {
        id: 4,
        question: 'How do I apply for financial aid?',
        answer: 'Financial aid applications are available in the "Financial Aid" section. Complete the application form and submit all required documents before the deadline.'
      },
      {
        id: 5,
        question: 'How do I contact my advisor?',
        answer: 'You can find your advisor\'s contact information in the "Academic" section of the portal. You can also schedule appointments through the portal.'
      }
    ]

    // Computed
    const totalTickets = computed(() => tickets.value.length)
    const openTickets = computed(() => tickets.value.filter(t => t.status === 'open').length)
    const resolvedTickets = computed(() => tickets.value.filter(t => t.status === 'resolved').length)
    const averageResponseTime = computed(() => '2.5h')

    const filteredTickets = computed(() => {
      let filtered = [...tickets.value]

      if (selectedStatus.value) {
        filtered = filtered.filter(t => t.status === selectedStatus.value)
      }

      if (selectedPriority.value) {
        filtered = filtered.filter(t => t.priority === selectedPriority.value)
      }

      return filtered
    })

    // Methods
    const getStatusVariant = (status) => {
      const variants = {
        open: 'warning',
        'in-progress': 'info',
        resolved: 'success',
        closed: 'secondary'
      }
      return variants[status] || 'secondary'
    }

    const getPriorityVariant = (priority) => {
      const variants = {
        low: 'secondary',
        medium: 'info',
        high: 'warning',
        urgent: 'error'
      }
      return variants[priority] || 'secondary'
    }

    const createNewTicket = () => {
      newTicket.value = {
        subject: '',
        category: '',
        priority: '',
        description: '',
        attachments: []
      }
      showCreateModal.value = true
    }

    const submitTicket = () => {
      const ticket = {
        id: tickets.value.length + 1,
        title: newTicket.value.subject,
        description: newTicket.value.description,
        category: newTicket.value.category,
        priority: newTicket.value.priority,
        status: 'open',
        createdAt: new Date(),
        lastResponse: null,
        messages: [
          {
            id: 1,
            sender: 'student',
            content: newTicket.value.description,
            createdAt: new Date()
          }
        ]
      }

      tickets.value.unshift(ticket)
      showCreateModal.value = false
      toast.success('Support ticket created successfully')
    }

    const viewTicket = (ticket) => {
      selectedTicket.value = ticket
      showTicketModal.value = true
    }

    const closeTicket = (ticket) => {
      if (confirm('Are you sure you want to close this ticket?')) {
        ticket.status = 'closed'
        toast.success('Ticket closed successfully')
      }
    }

    const addReply = () => {
      if (replyMessage.value.trim()) {
        const message = {
          id: selectedTicket.value.messages.length + 1,
          sender: 'student',
          content: replyMessage.value,
          createdAt: new Date()
        }

        selectedTicket.value.messages.push(message)
        selectedTicket.value.lastResponse = new Date()
        replyMessage.value = ''
        toast.success('Reply sent successfully')
      }
    }

    const openHelpItem = (helpItem) => {
      toast.info(`Opening ${helpItem.title} help`)
    }

    const toggleFaq = (faqId) => {
      const index = expandedFaqs.value.indexOf(faqId)
      if (index > -1) {
        expandedFaqs.value.splice(index, 1)
      } else {
        expandedFaqs.value.push(faqId)
      }
    }

    const formatDate = (date) => {
      return new Date(date).toLocaleDateString('en-US', {
        month: 'short',
        day: 'numeric',
        year: 'numeric'
      })
    }

    const formatDateTime = (date) => {
      return new Date(date).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      })
    }

    const fetchTickets = async () => {
      try {
        loading.value = true
        const response = await api.get('/support/tickets/')
        tickets.value = response.data.results || response.data || []
      } catch (error) {
        console.error('Failed to fetch tickets:', error)
        toast.error('Failed to load support tickets')
      } finally {
        loading.value = false
      }
    }

    onMounted(() => {
      fetchTickets()
    })

    return {
      tickets,
      selectedTicket,
      showCreateModal,
      showTicketModal,
      selectedStatus,
      selectedPriority,
      expandedFaqs,
      replyMessage,
      newTicket,
      statusOptions,
      priorityOptions,
      categoryOptions,
      quickHelpItems,
      faqs,
      totalTickets,
      openTickets,
      resolvedTickets,
      averageResponseTime,
      filteredTickets,
      getStatusVariant,
      getPriorityVariant,
      createNewTicket,
      submitTicket,
      viewTicket,
      closeTicket,
      addReply,
      openHelpItem,
      toggleFaq,
      formatDate,
      formatDateTime
    }
  }
}
</script>