import Layout from '../../components/Layout'
import { HomeIcon, UserGroupIcon, AcademicCapIcon, BuildingOfficeIcon, ChartBarIcon, BuildingLibraryIcon } from '@heroicons/react/24/outline'

const navigation = [
  { name: 'Dashboard', href: '/admin', icon: HomeIcon },
  { name: 'Users', href: '/admin/users', icon: UserGroupIcon },
  { name: 'Schools', href: '/admin/schools', icon: BuildingLibraryIcon },
  { name: 'Departments', href: '/admin/departments', icon: BuildingOfficeIcon },
  { name: 'Courses', href: '/admin/courses', icon: AcademicCapIcon },
  { name: 'Analytics', href: '/admin/analytics', icon: ChartBarIcon },
]

export default function AdminUsers() {
  return (
    <Layout navigation={navigation} title="Manage Users">
      <div className="space-y-6">
        <div className="bg-white shadow rounded-lg p-6">
          <h1 className="text-2xl font-bold text-gray-900">Users</h1>
          <p className="mt-1 text-sm text-gray-500">Manage system users</p>
        </div>
        <div className="bg-white shadow rounded-lg p-6">
          <p className="text-gray-500">User management interface coming soon...</p>
        </div>
      </div>
    </Layout>
  )
}

