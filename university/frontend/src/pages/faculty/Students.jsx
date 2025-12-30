import { useQuery } from '@apollo/client'
import Layout from '../../components/Layout'
import { GET_ALL_STUDENTS } from '../../graphql/queries'
import { HomeIcon, BookOpenIcon, ChartBarIcon, ClipboardDocumentCheckIcon, UserGroupIcon } from '@heroicons/react/24/outline'

const navigation = [
  { name: 'Dashboard', href: '/faculty', icon: HomeIcon },
  { name: 'My Courses', href: '/faculty/courses', icon: BookOpenIcon },
  { name: 'Grade Submission', href: '/faculty/grades', icon: ChartBarIcon },
  { name: 'Attendance', href: '/faculty/attendance', icon: ClipboardDocumentCheckIcon },
  { name: 'Students', href: '/faculty/students', icon: UserGroupIcon },
]

export default function FacultyStudents() {
  const { loading, error, data } = useQuery(GET_ALL_STUDENTS)

  return (
    <Layout navigation={navigation} title="Student Roster">
      <div className="space-y-6">
        <div className="bg-white shadow rounded-lg p-6">
          <h1 className="text-2xl font-bold text-gray-900">Student Roster</h1>
          <p className="mt-1 text-sm text-gray-500">View and manage your students</p>
        </div>

        {loading ? (
          <div className="bg-white shadow rounded-lg p-6">
            <p className="text-gray-500">Loading students...</p>
          </div>
        ) : error ? (
          <div className="bg-red-50 border border-red-200 rounded-lg p-6">
            <p className="text-red-800">Error loading students: {error.message}</p>
          </div>
        ) : (
          <div className="bg-white shadow rounded-lg overflow-hidden">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Student ID</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Name</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Email</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Enrollment Date</th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {data?.allStudents?.map((student) => (
                  <tr key={student.id}>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                      {student.studentId}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      {student.user?.firstName} {student.user?.lastName}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      {student.user?.email}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      {new Date(student.enrollmentDate).toLocaleDateString()}
                    </td>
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

