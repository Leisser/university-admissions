import { useQuery } from '@apollo/client'
import Layout from '../../components/Layout'
import { GET_ALL_SCHOOLS, GET_ALL_DEPARTMENTS, GET_ALL_COURSES, GET_ALL_STUDENTS } from '../../graphql/queries'
import {
  HomeIcon,
  UserGroupIcon,
  AcademicCapIcon,
  BuildingOfficeIcon,
  ChartBarIcon,
  BuildingLibraryIcon,
} from '@heroicons/react/24/outline'

const navigation = [
  { name: 'Dashboard', href: '/admin', icon: HomeIcon },
  { name: 'Users', href: '/admin/users', icon: UserGroupIcon },
  { name: 'Schools', href: '/admin/schools', icon: BuildingLibraryIcon },
  { name: 'Departments', href: '/admin/departments', icon: BuildingOfficeIcon },
  { name: 'Courses', href: '/admin/courses', icon: AcademicCapIcon },
  { name: 'Analytics', href: '/admin/analytics', icon: ChartBarIcon },
]

export default function AdminDashboard() {
  const { data: schoolsData } = useQuery(GET_ALL_SCHOOLS)
  const { data: deptsData } = useQuery(GET_ALL_DEPARTMENTS)
  const { data: coursesData } = useQuery(GET_ALL_COURSES)
  const { data: studentsData } = useQuery(GET_ALL_STUDENTS)

  const stats = [
    { name: 'Total Schools', value: schoolsData?.allSchools?.length || 0, icon: BuildingLibraryIcon },
    { name: 'Total Departments', value: deptsData?.allDepartments?.length || 0, icon: BuildingOfficeIcon },
    { name: 'Total Courses', value: coursesData?.allCourses?.length || 0, icon: AcademicCapIcon },
    { name: 'Total Students', value: studentsData?.allStudents?.length || 0, icon: UserGroupIcon },
  ]

  return (
    <Layout navigation={navigation} title="Admin Dashboard">
      <div className="space-y-6">
        <div className="bg-white shadow rounded-lg p-6">
          <h1 className="text-2xl font-bold text-gray-900">Admin Dashboard</h1>
          <p className="mt-1 text-sm text-gray-500">
            Manage your university's academic structure and operations
          </p>
        </div>

        <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {stats.map((stat) => (
            <div key={stat.name} className="bg-white shadow rounded-lg p-6">
              <div className="flex items-center">
                <div className="flex-shrink-0">
                  <stat.icon className="h-8 w-8 text-primary-600" />
                </div>
                <div className="ml-4">
                  <dt className="text-sm font-medium text-gray-500">{stat.name}</dt>
                  <dd className="mt-1 text-2xl font-semibold text-gray-900">{stat.value}</dd>
                </div>
              </div>
            </div>
          ))}
        </div>

        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <div className="bg-white shadow rounded-lg p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Recent Schools</h2>
            <div className="space-y-3">
              {schoolsData?.allSchools?.slice(0, 5).map((school) => (
                <div key={school.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                  <div>
                    <p className="font-medium text-gray-900">{school.name}</p>
                    <p className="text-sm text-gray-500">Code: {school.code}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="bg-white shadow rounded-lg p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Recent Departments</h2>
            <div className="space-y-3">
              {deptsData?.allDepartments?.slice(0, 5).map((dept) => (
                <div key={dept.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                  <div>
                    <p className="font-medium text-gray-900">{dept.name}</p>
                    <p className="text-sm text-gray-500">
                      {dept.code} • {dept.school?.name}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        <div className="bg-white shadow rounded-lg p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h2>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
            <a
              href="/admin/schools"
              className="flex items-center p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
            >
              <BuildingLibraryIcon className="h-8 w-8 text-primary-600 mr-3" />
              <div>
                <p className="font-medium text-gray-900">Manage Schools</p>
                <p className="text-sm text-gray-500">Add or edit schools</p>
              </div>
            </a>
            <a
              href="/admin/departments"
              className="flex items-center p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
            >
              <BuildingOfficeIcon className="h-8 w-8 text-primary-600 mr-3" />
              <div>
                <p className="font-medium text-gray-900">Manage Departments</p>
                <p className="text-sm text-gray-500">Add or edit departments</p>
              </div>
            </a>
            <a
              href="/admin/courses"
              className="flex items-center p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
            >
              <AcademicCapIcon className="h-8 w-8 text-primary-600 mr-3" />
              <div>
                <p className="font-medium text-gray-900">Manage Courses</p>
                <p className="text-sm text-gray-500">Add or edit courses</p>
              </div>
            </a>
          </div>
        </div>
      </div>
    </Layout>
  )
}

