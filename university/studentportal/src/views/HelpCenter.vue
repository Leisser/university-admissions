<template>

    <div class="space-y-6">
      <!-- Header -->
      <div class="text-center">
        <h1 class="text-3xl font-bold text-gray-900 mb-4">Help Center</h1>
        <p class="text-lg text-gray-600 max-w-2xl mx-auto">
          Find answers to common questions, get support, and learn how to use the student portal effectively.
        </p>
      </div>

      <!-- Search Bar -->
      <Card>
        <div class="card-body">
          <div class="max-w-2xl mx-auto">
            <div class="relative">
              <Input
                v-model="searchQuery"
                placeholder="Search for help articles, FAQs, or topics..."
                :icon="MagnifyingGlassIcon"
                size="lg"
                @input="searchHelp"
              />
              <Button
                variant="primary"
                class="absolute right-2 top-2"
                @click="searchHelp"
              >
                Search
              </Button>
            </div>
          </div>
        </div>
      </Card>

      <!-- Quick Help Categories -->
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <Card
          v-for="category in quickHelpCategories"
          :key="category.id"
          class="cursor-pointer hover:shadow-lg transition-shadow duration-200"
          @click="selectCategory(category)"
        >
          <div class="card-body text-center">
            <div :class="[
              'h-12 w-12 mx-auto mb-4 rounded-lg flex items-center justify-center',
              category.bgColor
            ]">
              <component :is="category.icon" :class="['h-6 w-6', category.iconColor]" />
            </div>
            <h3 class="text-lg font-semibold text-gray-900 mb-2">{{ category.name }}</h3>
            <p class="text-sm text-gray-600">{{ category.description }}</p>
            <div class="mt-3 text-xs text-gray-500">
              {{ category.articleCount }} articles
            </div>
          </div>
        </Card>
      </div>

      <!-- Main Content -->
      <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <!-- Help Articles -->
        <div class="lg:col-span-2 space-y-6">
          <!-- Category Header -->
          <div v-if="selectedCategory" class="flex items-center justify-between">
            <div>
              <h2 class="text-2xl font-bold text-gray-900">{{ selectedCategory.name }}</h2>
              <p class="text-gray-600">{{ selectedCategory.description }}</p>
            </div>
            <Button variant="outline" @click="selectedCategory = null">
              View All Categories
            </Button>
          </div>

          <!-- Search Results -->
          <div v-if="searchResults.length > 0">
            <h2 class="text-xl font-semibold text-gray-900 mb-4">
              Search Results ({{ searchResults.length }})
            </h2>
            <div class="space-y-4">
              <Card
                v-for="article in searchResults"
                :key="article.id"
                class="cursor-pointer hover:shadow-md transition-shadow duration-200"
                @click="viewArticle(article)"
              >
                <div class="card-body">
                  <div class="flex items-start justify-between">
                    <div class="flex-1">
                      <h3 class="text-lg font-semibold text-gray-900 mb-2">{{ article.title }}</h3>
                      <p class="text-gray-600 mb-3">{{ article.excerpt }}</p>
                      <div class="flex items-center space-x-4 text-sm text-gray-500">
                        <span>{{ article.category }}</span>
                        <span>{{ formatDate(article.updated_at) }}</span>
                        <span>{{ article.views }} views</span>
                      </div>
                    </div>
                    <ChevronRightIcon class="h-5 w-5 text-gray-400 ml-4" />
                  </div>
                </div>
              </Card>
            </div>
          </div>

          <!-- Category Articles -->
          <div v-else-if="selectedCategory">
            <div class="space-y-4">
              <Card
                v-for="article in getCategoryArticles(selectedCategory.id)"
                :key="article.id"
                class="cursor-pointer hover:shadow-md transition-shadow duration-200"
                @click="viewArticle(article)"
              >
                <div class="card-body">
                  <div class="flex items-start justify-between">
                    <div class="flex-1">
                      <h3 class="text-lg font-semibold text-gray-900 mb-2">{{ article.title }}</h3>
                      <p class="text-gray-600 mb-3">{{ article.excerpt }}</p>
                      <div class="flex items-center space-x-4 text-sm text-gray-500">
                        <span>{{ formatDate(article.updated_at) }}</span>
                        <span>{{ article.views }} views</span>
                        <Badge v-if="article.featured" variant="primary" size="sm">
                          Featured
                        </Badge>
                      </div>
                    </div>
                    <ChevronRightIcon class="h-5 w-5 text-gray-400 ml-4" />
                  </div>
                </div>
              </Card>
            </div>
          </div>

          <!-- Popular Articles -->
          <div v-else>
            <h2 class="text-xl font-semibold text-gray-900 mb-4">Popular Help Articles</h2>
            <div class="space-y-4">
              <Card
                v-for="article in popularArticles"
                :key="article.id"
                class="cursor-pointer hover:shadow-md transition-shadow duration-200"
                @click="viewArticle(article)"
              >
                <div class="card-body">
                  <div class="flex items-start justify-between">
                    <div class="flex-1">
                      <h3 class="text-lg font-semibold text-gray-900 mb-2">{{ article.title }}</h3>
                      <p class="text-gray-600 mb-3">{{ article.excerpt }}</p>
                      <div class="flex items-center space-x-4 text-sm text-gray-500">
                        <span>{{ article.category }}</span>
                        <span>{{ formatDate(article.updated_at) }}</span>
                        <span>{{ article.views }} views</span>
                      </div>
                    </div>
                    <ChevronRightIcon class="h-5 w-5 text-gray-400 ml-4" />
                  </div>
                </div>
              </Card>
            </div>
          </div>
        </div>

        <!-- Sidebar -->
        <div class="space-y-6">
          <!-- Contact Support -->
          <Card>
            <div class="card-header">
              <h3 class="text-lg font-semibold text-gray-900">Need More Help?</h3>
            </div>
            <div class="card-body">
              <div class="space-y-4">
                <div class="flex items-center space-x-3">
                  <div class="h-10 w-10 bg-primary-100 rounded-lg flex items-center justify-center">
                    <PhoneIcon class="h-5 w-5 text-primary-600" />
                  </div>
                  <div>
                    <p class="text-sm font-medium text-gray-900">Call Support</p>
                    <p class="text-sm text-gray-600">+1 (555) 123-4567</p>
                  </div>
                </div>
                <div class="flex items-center space-x-3">
                  <div class="h-10 w-10 bg-primary-100 rounded-lg flex items-center justify-center">
                    <EnvelopeIcon class="h-5 w-5 text-primary-600" />
                  </div>
                  <div>
                    <p class="text-sm font-medium text-gray-900">Email Support</p>
                    <p class="text-sm text-gray-600">support@university.edu</p>
                  </div>
                </div>
                <div class="flex items-center space-x-3">
                  <div class="h-10 w-10 bg-primary-100 rounded-lg flex items-center justify-center">
                    <ChatBubbleLeftRightIcon class="h-5 w-5 text-primary-600" />
                  </div>
                  <div>
                    <p class="text-sm font-medium text-gray-900">Live Chat</p>
                    <p class="text-sm text-gray-600">Available 9 AM - 5 PM</p>
                  </div>
                </div>
              </div>
              <div class="mt-4 pt-4 border-t border-gray-200">
                <Button variant="primary" class="w-full" @click="openSupportTicket">
                  Create Support Ticket
                </Button>
              </div>
            </div>
          </Card>

          <!-- Quick Links -->
          <Card>
            <div class="card-header">
              <h3 class="text-lg font-semibold text-gray-900">Quick Links</h3>
            </div>
            <div class="card-body">
              <div class="space-y-3">
                <router-link
                  to="/applications"
                  class="flex items-center text-sm text-primary-600 hover:text-primary-500"
                >
                  <DocumentTextIcon class="h-4 w-4 mr-2" />
                  Application Status
                </router-link>
                <router-link
                  to="/documents"
                  class="flex items-center text-sm text-primary-600 hover:text-primary-500"
                >
                  <FolderIcon class="h-4 w-4 mr-2" />
                  Document Upload
                </router-link>
                <router-link
                  to="/payments"
                  class="flex items-center text-sm text-primary-600 hover:text-primary-500"
                >
                  <CreditCardIcon class="h-4 w-4 mr-2" />
                  Payment Center
                </router-link>
                <router-link
                  to="/profile"
                  class="flex items-center text-sm text-primary-600 hover:text-primary-500"
                >
                  <UserIcon class="h-4 w-4 mr-2" />
                  Profile Settings
                </router-link>
              </div>
            </div>
          </Card>

          <!-- System Status -->
          <Card>
            <div class="card-header">
              <h3 class="text-lg font-semibold text-gray-900">System Status</h3>
            </div>
            <div class="card-body">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="text-sm text-gray-600">Student Portal</span>
                  <Badge variant="success" size="sm">Operational</Badge>
                </div>
                <div class="flex items-center justify-between">
                  <span class="text-sm text-gray-600">Application System</span>
                  <Badge variant="success" size="sm">Operational</Badge>
                </div>
                <div class="flex items-center justify-between">
                  <span class="text-sm text-gray-600">Payment Gateway</span>
                  <Badge variant="warning" size="sm">Maintenance</Badge>
                </div>
                <div class="flex items-center justify-between">
                  <span class="text-sm text-gray-600">Document Upload</span>
                  <Badge variant="success" size="sm">Operational</Badge>
                </div>
              </div>
            </div>
          </Card>
        </div>
      </div>

      <!-- Article Modal -->
      <Modal
        v-if="selectedArticle"
        :is-open="showArticleModal"
        @close="closeArticleModal"
        size="lg"
      >
        <div class="p-6">
          <div class="flex items-start justify-between mb-6">
            <div>
              <h2 class="text-2xl font-bold text-gray-900">{{ selectedArticle.title }}</h2>
              <div class="flex items-center space-x-4 mt-2 text-sm text-gray-600">
                <span>{{ selectedArticle.category }}</span>
                <span>{{ formatDate(selectedArticle.updated_at) }}</span>
                <span>{{ selectedArticle.views }} views</span>
              </div>
            </div>
            <Button variant="outline" @click="closeArticleModal">
              Close
            </Button>
          </div>

          <div class="prose max-w-none">
            <div v-html="selectedArticle.content"></div>
          </div>

          <div class="mt-8 pt-6 border-t border-gray-200">
            <div class="flex items-center justify-between">
              <div class="text-sm text-gray-600">
                Was this article helpful?
              </div>
              <div class="flex items-center space-x-2">
                <Button variant="outline" size="sm" @click="rateArticle('helpful')">
                  👍 Helpful
                </Button>
                <Button variant="outline" size="sm" @click="rateArticle('not-helpful')">
                  👎 Not Helpful
                </Button>
              </div>
            </div>
          </div>
        </div>
      </Modal>
    </div>

</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useToast } from 'vue-toastification'
import {
  MagnifyingGlassIcon,
  ChevronRightIcon,
  PhoneIcon,
  EnvelopeIcon,
  ChatBubbleLeftRightIcon,
  DocumentTextIcon,
  FolderIcon,
  CreditCardIcon,
  UserIcon,
  AcademicCapIcon,
  CogIcon,
  QuestionMarkCircleIcon,
  ExclamationTriangleIcon
} from '@heroicons/vue/24/outline'

import Card from '@/components/ui/Card.vue'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import Badge from '@/components/ui/Badge.vue'
import Modal from '@/components/ui/Modal.vue'

export default {
  name: 'HelpCenter',
  components: {
    MagnifyingGlassIcon,
    ChevronRightIcon,
    PhoneIcon,
    EnvelopeIcon,
    ChatBubbleLeftRightIcon,
    DocumentTextIcon,
    FolderIcon,
    CreditCardIcon,
    UserIcon,
    AcademicCapIcon,
    CogIcon,
    QuestionMarkCircleIcon,
    ExclamationTriangleIcon,
    Card,
    Button,
    Input,
    Badge,
    Modal
  },
  setup() {
    const toast = useToast()

    // State
    const searchQuery = ref('')
    const selectedCategory = ref(null)
    const selectedArticle = ref(null)
    const showArticleModal = ref(false)
    const searchResults = ref([])

    const quickHelpCategories = ref([
      {
        id: 1,
        name: 'Applications',
        description: 'Application process, status, and requirements',
        icon: DocumentTextIcon,
        bgColor: 'bg-blue-100',
        iconColor: 'text-blue-600',
        articleCount: 12
      },
      {
        id: 2,
        name: 'Academic',
        description: 'Courses, grades, and academic records',
        icon: AcademicCapIcon,
        bgColor: 'bg-green-100',
        iconColor: 'text-green-600',
        articleCount: 8
      },
      {
        id: 3,
        name: 'Technical',
        description: 'Portal access, troubleshooting, and technical issues',
        icon: CogIcon,
        bgColor: 'bg-purple-100',
        iconColor: 'text-purple-600',
        articleCount: 15
      },
      {
        id: 4,
        name: 'General',
        description: 'General questions and university policies',
        icon: QuestionMarkCircleIcon,
        bgColor: 'bg-yellow-100',
        iconColor: 'text-yellow-600',
        articleCount: 20
      }
    ])

    const helpArticles = ref([
      {
        id: 1,
        title: 'How to Submit an Application',
        excerpt: 'Step-by-step guide to submitting your university application through the student portal.',
        content: `
          <h3>Step 1: Login to Your Account</h3>
          <p>First, log in to your student portal account using your credentials.</p>
          
          <h3>Step 2: Select Your Program</h3>
          <p>Choose the program you want to apply for from the available options.</p>
          
          <h3>Step 3: Fill Out the Application Form</h3>
          <p>Complete all required fields in the application form with accurate information.</p>
          
          <h3>Step 4: Upload Required Documents</h3>
          <p>Upload all necessary documents as specified in the requirements.</p>
          
          <h3>Step 5: Review and Submit</h3>
          <p>Review your application thoroughly before submitting it.</p>
        `,
        category: 'Applications',
        views: 1250,
        featured: true,
        updated_at: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000)
      },
      {
        id: 2,
        title: 'Document Upload Requirements',
        excerpt: 'Learn about the required documents and how to upload them properly.',
        content: `
          <h3>Required Documents</h3>
          <ul>
            <li>Official transcripts</li>
            <li>Passport-sized photograph</li>
            <li>Identity document</li>
            <li>Application fee receipt</li>
          </ul>
          
          <h3>File Format Requirements</h3>
          <p>All documents must be in PDF format and under 5MB in size.</p>
        `,
        category: 'Applications',
        views: 890,
        featured: false,
        updated_at: new Date(Date.now() - 5 * 24 * 60 * 60 * 1000)
      },
      {
        id: 3,
        title: 'Checking Application Status',
        excerpt: 'How to track your application status and understand different statuses.',
        content: `
          <h3>Application Statuses</h3>
          <ul>
            <li><strong>Submitted:</strong> Your application has been received</li>
            <li><strong>Under Review:</strong> Your application is being reviewed</li>
            <li><strong>Accepted:</strong> Congratulations! You've been accepted</li>
            <li><strong>Rejected:</strong> Your application was not successful</li>
          </ul>
        `,
        category: 'Applications',
        views: 1100,
        featured: true,
        updated_at: new Date(Date.now() - 1 * 24 * 60 * 60 * 1000)
      },
      {
        id: 4,
        title: 'Portal Login Issues',
        excerpt: 'Troubleshooting common login problems and password reset procedures.',
        content: `
          <h3>Common Login Issues</h3>
          <ul>
            <li>Incorrect username or password</li>
            <li>Account locked due to multiple failed attempts</li>
            <li>Browser compatibility issues</li>
          </ul>
          
          <h3>Solutions</h3>
          <p>Try resetting your password or contact support for assistance.</p>
        `,
        category: 'Technical',
        views: 750,
        featured: false,
        updated_at: new Date(Date.now() - 3 * 24 * 60 * 60 * 1000)
      },
      {
        id: 5,
        title: 'Payment Methods and Process',
        excerpt: 'Learn about available payment methods and how to make payments.',
        content: `
          <h3>Accepted Payment Methods</h3>
          <ul>
            <li>Credit/Debit Cards</li>
            <li>Bank Transfer</li>
            <li>Mobile Money</li>
          </ul>
          
          <h3>Payment Process</h3>
          <p>Follow the step-by-step payment process in the portal.</p>
        `,
        category: 'General',
        views: 650,
        featured: false,
        updated_at: new Date(Date.now() - 7 * 24 * 60 * 60 * 1000)
      }
    ])

    // Computed
    const popularArticles = computed(() => {
      return helpArticles.value
        .sort((a, b) => b.views - a.views)
        .slice(0, 5)
    })

    // Methods
    const selectCategory = (category) => {
      selectedCategory.value = category
      searchResults.value = []
    }

    const getCategoryArticles = (categoryId) => {
      const categoryName = quickHelpCategories.value.find(c => c.id === categoryId)?.name
      return helpArticles.value.filter(article => article.category === categoryName)
    }

    const searchHelp = () => {
      if (!searchQuery.value.trim()) {
        searchResults.value = []
        return
      }

      const query = searchQuery.value.toLowerCase()
      searchResults.value = helpArticles.value.filter(article =>
        article.title.toLowerCase().includes(query) ||
        article.excerpt.toLowerCase().includes(query) ||
        article.content.toLowerCase().includes(query)
      )
    }

    const viewArticle = (article) => {
      selectedArticle.value = article
      showArticleModal.value = true
      // Increment view count
      article.views++
    }

    const closeArticleModal = () => {
      showArticleModal.value = false
      selectedArticle.value = null
    }

    const rateArticle = (rating) => {
      toast.success(`Thank you for your feedback! Article rated as ${rating}.`)
    }

    const openSupportTicket = () => {
      toast.info('Opening support ticket form...')
    }

    const formatDate = (date) => {
      return new Date(date).toLocaleDateString('en-US', {
        month: 'short',
        day: 'numeric',
        year: 'numeric'
      })
    }

    onMounted(() => {
      console.log('Loading help center...')
    })

    return {
      searchQuery,
      selectedCategory,
      selectedArticle,
      showArticleModal,
      searchResults,
      quickHelpCategories,
      helpArticles,
      popularArticles,
      selectCategory,
      getCategoryArticles,
      searchHelp,
      viewArticle,
      closeArticleModal,
      rateArticle,
      openSupportTicket,
      formatDate
    }
  }
}
</script>
