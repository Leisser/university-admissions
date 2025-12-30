import { useQuery } from '@apollo/client'
import Layout from '../../components/Layout'
import { GET_ALL_DEPARTMENTS } from '../../graphql/queries'
import { HomeIcon, UserGroupIcon, AcademicCapIcon, BuildingOfficeIcon, ChartBarIcon, BuildingLibraryIcon } from '@heroicons/react/24/outline'

const navigation = [
  { name: 'Dashboard', href: '/admin', icon: HomeIcon },
  { name: 'Users', href: '/admin/users', icon: UserGroupIcon },
  { name: 'Schools', href: '/admin/schools', icon: BuildingLibraryIcon },
  { name: 'Departments', href: '/admin/departments', icon: BuildingOfficeIcon },
  { name: 'Courses', href: '/admin/courses', icon: AcademicCapIcon },
  { name: 'Analytics', href: '/admin/analytics', icon: ChartBarIcon },
]

export default function AdminDepartments() {
  const { loading, error, data } = useQuery(GET_ALL_DEPARTMENTS)

  return (
    <Layout navigation={navigation} title="Manage Departments">
      <div className="space-y-6">
        <div className="bg-white shadow rounded-lg p-6">
          <h1 className="text-2xl font-bold text-gray-900">Departments</h1>
          <p className="mt-1 text-sm text-gray-500">Manage academic departments</p>
        </div>

        {loading ? (
          <div className="bg-white shadow rounded-lg p-6">
            <p className="text-gray-500">Loading departments...</p>
          </div>
        ) : error ? (
          <div className="bg-red-50 border border-red-200 rounded-lg p-6">
            <p className="text-red-800">Error: {error.message}</p>
          </div>
        ) : (
          <div className="bg-white shadow rounded-lg overflow-hidden">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Code</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Name</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">School</th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {data?.allDepartments?.map((dept) => (
                  <tr key={dept.id}>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">{dept.code}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{dept.name}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{dept.school?.name}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </Layout>
  )
}

