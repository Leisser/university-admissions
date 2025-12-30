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

const schedule = [
  { day: 'Monday', classes: [
    { time: '9:00 AM - 10:30 AM', course: 'CS 101', title: 'Intro to Programming', room: 'A-201' },
    { time: '2:00 PM - 3:30 PM', course: 'MATH 201', title: 'Calculus II', room: 'B-105' },
  ]},
  { day: 'Tuesday', classes: [
    { time: '11:00 AM - 12:30 PM', course: 'ENG 102', title: 'English Composition', room: 'C-301' },
  ]},
  { day: 'Wednesday', classes: [
    { time: '9:00 AM - 10:30 AM', course: 'CS 101', title: 'Intro to Programming', room: 'A-201' },
    { time: '2:00 PM - 3:30 PM', course: 'MATH 201', title: 'Calculus II', room: 'B-105' },
  ]},
  { day: 'Thursday', classes: [
    { time: '11:00 AM - 12:30 PM', course: 'ENG 102', title: 'English Composition', room: 'C-301' },
    { time: '3:00 PM - 5:00 PM', course: 'PHYS 101', title: 'Physics I Lab', room: 'D-Lab1' },
  ]},
  { day: 'Friday', classes: [
    { time: '9:00 AM - 10:30 AM', course: 'CS 101', title: 'Intro to Programming', room: 'A-201' },
  ]},
]

export default function StudentSchedule() {
  return (
    <Layout navigation={navigation} title="Class Schedule">
      <div className="space-y-6">
        <div className="bg-white shadow rounded-lg p-6">
          <h1 className="text-2xl font-bold text-gray-900">Class Schedule</h1>
          <p className="mt-1 text-sm text-gray-500">Your weekly class timetable</p>
        </div>

        <div className="bg-white shadow rounded-lg overflow-hidden">
          {schedule.map((day) => (
            <div key={day.day} className="border-b border-gray-200 last:border-b-0">
              <div className="bg-gray-50 px-6 py-3">
                <h3 className="text-sm font-semibold text-gray-900">{day.day}</h3>
              </div>
              <div className="px-6 py-4">
                {day.classes.length === 0 ? (
                  <p className="text-sm text-gray-500">No classes scheduled</p>
                ) : (
                  <div className="space-y-3">
                    {day.classes.map((cls, idx) => (
                      <div key={idx} className="flex items-center justify-between p-3 bg-primary-50 rounded-lg">
                        <div>
                          <p className="font-medium text-gray-900">{cls.course} - {cls.title}</p>
                          <p className="text-sm text-gray-500">Room: {cls.room}</p>
                        </div>
                        <span className="text-sm font-medium text-primary-600">{cls.time}</span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>
    </Layout>
  )
}

