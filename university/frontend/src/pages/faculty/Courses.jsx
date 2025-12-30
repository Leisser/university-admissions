import Layout from '../../components/Layout'
import { HomeIcon, BookOpenIcon, ChartBarIcon, ClipboardDocumentCheckIcon, UserGroupIcon } from '@heroicons/react/24/outline'

const navigation = [
  { name: 'Dashboard', href: '/faculty', icon: HomeIcon },
  { name: 'My Courses', href: '/faculty/courses', icon: BookOpenIcon },
  { name: 'Grade Submission', href: '/faculty/grades', icon: ChartBarIcon },
  { name: 'Attendance', href: '/faculty/attendance', icon: ClipboardDocumentCheckIcon },
  { name: 'Students', href: '/faculty/students', icon: UserGroupIcon },
]

const courses = [
  { id: 1, code: 'CS 101', title: 'Introduction to Programming', section: 'A', students: 30, credits: 3 },
  { id: 2, code: 'CS 201', title: 'Data Structures', section: 'B', students: 28, credits: 4 },
  { id: 3, code: 'CS 301', title: 'Advanced Programming', section: 'A', students: 25, credits: 3 },
  { id: 4, code: 'CS 401', title: 'Software Engineering', section: 'A', students: 22, credits: 4 },
]

export default function FacultyCourses() {
  return (
    <Layout navigation={navigation} title="My Courses">
      <div className="space-y-6">
        <div className="bg-white shadow rounded-lg p-6">
          <h1 className="text-2xl font-bold text-gray-900">My Courses</h1>
          <p className="mt-1 text-sm text-gray-500">Manage your teaching assignments</p>
        </div>

        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          {courses.map((course) => (
            <div key={course.id} className="bg-white shadow rounded-lg overflow-hidden">
              <div className="p-6">
                <div className="flex items-center justify-between">
                  <h3 className="text-lg font-semibold text-gray-900">{course.code}</h3>
                  <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-primary-100 text-primary-800">
                    Section {course.section}
                  </span>
                </div>
                <p className="mt-2 text-sm font-medium text-gray-700">{course.title}</p>
                <div className="mt-4 flex items-center gap-4 text-sm text-gray-500">
                  <span><strong>{course.students}</strong> Students</span>
                  <span><strong>{course.credits}</strong> Credits</span>
                </div>
              </div>
              <div className="bg-gray-50 px-6 py-3 flex justify-between items-center">
                <button className="text-sm font-medium text-primary-600 hover:text-primary-500">
                  View Roster
                </button>
                <button className="text-sm font-medium text-gray-600 hover:text-gray-500">
                  Course Materials
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </Layout>
  )
}

