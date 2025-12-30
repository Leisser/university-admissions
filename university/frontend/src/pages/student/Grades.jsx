import Layout from '../../components/Layout'
import { HomeIcon, AcademicCapIcon, BookOpenIcon, ChartBarIcon, CalendarIcon, UserIcon } from '@heroicons/react/24/outline'

const navigation = [
  { name: 'Dashboard', href: '/student', icon: HomeIcon },
  { name: 'My Courses', href: '/student/courses', icon: BookOpenIcon },
  { name: 'Enrollment', href: '/student/enrollment', icon: AcademicCapIcon },
  { name: 'Grades', href: '/student/grades', icon: ChartBarIcon },
  { name: 'Schedule', href: '/student/schedule', icon: CalendarIcon },
  { name: 'Profile', href: '/student/profile', icon: UserIcon },
]

const mockGrades = [
  { course: 'CS 101', title: 'Introduction to Programming', grade: 'A', gpa: 4.0, credits: 3 },
  { course: 'MATH 201', title: 'Calculus II', grade: 'A-', gpa: 3.7, credits: 4 },
  { course: 'ENG 102', title: 'English Composition', grade: 'B+', gpa: 3.3, credits: 3 },
  { course: 'PHYS 101', title: 'Physics I', grade: 'B', gpa: 3.0, credits: 4 },
]

export default function StudentGrades() {
  const totalCredits = mockGrades.reduce((sum, g) => sum + g.credits, 0)
  const totalPoints = mockGrades.reduce((sum, g) => sum + (g.gpa * g.credits), 0)
  const gpa = (totalPoints / totalCredits).toFixed(2)

  return (
    <Layout navigation={navigation} title="My Grades">
      <div className="space-y-6">
        <div className="bg-white shadow rounded-lg p-6">
          <h1 className="text-2xl font-bold text-gray-900">My Grades</h1>
          <p className="mt-1 text-sm text-gray-500">View your academic performance</p>
        </div>

        <div className="grid grid-cols-1 gap-6 sm:grid-cols-3">
          <div className="bg-white shadow rounded-lg p-6">
            <dt className="text-sm font-medium text-gray-500">Current GPA</dt>
            <dd className="mt-1 text-3xl font-semibold text-primary-600">{gpa}</dd>
          </div>
          <div className="bg-white shadow rounded-lg p-6">
            <dt className="text-sm font-medium text-gray-500">Credits Earned</dt>
            <dd className="mt-1 text-3xl font-semibold text-gray-900">{totalCredits}</dd>
          </div>
          <div className="bg-white shadow rounded-lg p-6">
            <dt className="text-sm font-medium text-gray-500">Courses Completed</dt>
            <dd className="mt-1 text-3xl font-semibold text-gray-900">{mockGrades.length}</dd>
          </div>
        </div>

        <div className="bg-white shadow rounded-lg overflow-hidden">
          <div className="px-6 py-4 border-b border-gray-200">
            <h2 className="text-lg font-semibold text-gray-900">Course Grades</h2>
          </div>
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Course</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Title</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Credits</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Grade</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">GPA</th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {mockGrades.map((grade, idx) => (
                <tr key={idx}>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">{grade.course}</td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{grade.title}</td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{grade.credits}</td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                      {grade.grade}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{grade.gpa.toFixed(1)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </Layout>
  )
}

