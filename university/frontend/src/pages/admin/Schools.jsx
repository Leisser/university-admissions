import { useState } from 'react'
import { useQuery, useMutation } from '@apollo/client'
import Layout from '../../components/Layout'
import { GET_ALL_SCHOOLS } from '../../graphql/queries'
import { CREATE_SCHOOL, UPDATE_SCHOOL, DELETE_SCHOOL } from '../../graphql/mutations'
import {
  HomeIcon,
  UserGroupIcon,
  AcademicCapIcon,
  BuildingOfficeIcon,
  ChartBarIcon,
  BuildingLibraryIcon,
  PlusIcon,
  PencilIcon,
  TrashIcon,
} from '@heroicons/react/24/outline'

const navigation = [
  { name: 'Dashboard', href: '/admin', icon: HomeIcon },
  { name: 'Users', href: '/admin/users', icon: UserGroupIcon },
  { name: 'Schools', href: '/admin/schools', icon: BuildingLibraryIcon },
  { name: 'Departments', href: '/admin/departments', icon: BuildingOfficeIcon },
  { name: 'Courses', href: '/admin/courses', icon: AcademicCapIcon },
  { name: 'Analytics', href: '/admin/analytics', icon: ChartBarIcon },
]

export default function AdminSchools() {
  const [isModalOpen, setIsModalOpen] = useState(false)
  const [editingSchool, setEditingSchool] = useState(null)
  const [formData, setFormData] = useState({ name: '', code: '', description: '' })

  const { loading, error, data, refetch } = useQuery(GET_ALL_SCHOOLS)
  const [createSchool] = useMutation(CREATE_SCHOOL, {
    onCompleted: () => {
      refetch()
      setIsModalOpen(false)
      setFormData({ name: '', code: '', description: '' })
    }
  })
  const [updateSchool] = useMutation(UPDATE_SCHOOL, {
    onCompleted: () => {
      refetch()
      setIsModalOpen(false)
      setEditingSchool(null)
      setFormData({ name: '', code: '', description: '' })
    }
  })
  const [deleteSchool] = useMutation(DELETE_SCHOOL, {
    onCompleted: () => refetch()
  })

  const handleSubmit = (e) => {
    e.preventDefault()
    if (editingSchool) {
      updateSchool({
        variables: {
          id: editingSchool.id,
          ...formData
        }
      })
    } else {
      createSchool({
        variables: formData
      })
    }
  }

  const handleEdit = (school) => {
    setEditingSchool(school)
    setFormData({
      name: school.name,
      code: school.code,
      description: school.description || ''
    })
    setIsModalOpen(true)
  }

  const handleDelete = (id) => {
    if (confirm('Are you sure you want to delete this school?')) {
      deleteSchool({ variables: { id } })
    }
  }

  return (
    <Layout navigation={navigation} title="Manage Schools">
      <div className="space-y-6">
        <div className="bg-white shadow rounded-lg p-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">Schools</h1>
              <p className="mt-1 text-sm text-gray-500">Manage academic schools</p>
            </div>
            <button
              onClick={() => {
                setEditingSchool(null)
                setFormData({ name: '', code: '', description: '' })
                setIsModalOpen(true)
              }}
              className="btn-primary flex items-center gap-2"
            >
              <PlusIcon className="h-5 w-5" />
              Add School
            </button>
          </div>
        </div>

        {loading ? (
          <div className="bg-white shadow rounded-lg p-6">
            <p className="text-gray-500">Loading schools...</p>
          </div>
        ) : error ? (
          <div className="bg-red-50 border border-red-200 rounded-lg p-6">
            <p className="text-red-800">Error loading schools: {error.message}</p>
          </div>
        ) : (
          <div className="bg-white shadow rounded-lg overflow-hidden">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Code</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Name</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Description</th>
                  <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Actions</th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {data?.allSchools?.map((school) => (
                  <tr key={school.id}>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                      {school.code}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      {school.name}
                    </td>
                    <td className="px-6 py-4 text-sm text-gray-500">
                      {school.description || 'N/A'}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                      <button
                        onClick={() => handleEdit(school)}
                        className="text-primary-600 hover:text-primary-900 mr-4"
                      >
                        <PencilIcon className="h-5 w-5 inline" />
                      </button>
                      <button
                        onClick={() => handleDelete(school.id)}
                        className="text-red-600 hover:text-red-900"
                      >
                        <TrashIcon className="h-5 w-5 inline" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Modal */}
      {isModalOpen && (
        <div className="fixed inset-0 bg-gray-500 bg-opacity-75 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 max-w-md w-full">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">
              {editingSchool ? 'Edit School' : 'Add School'}
            </h2>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700">Name</label>
                <input
                  type="text"
                  required
                  className="input-field mt-1"
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700">Code</label>
                <input
                  type="text"
                  required
                  className="input-field mt-1"
                  value={formData.code}
                  onChange={(e) => setFormData({ ...formData, code: e.target.value })}
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700">Description</label>
                <textarea
                  className="input-field mt-1"
                  rows="3"
                  value={formData.description}
                  onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                />
              </div>
              <div className="flex justify-end gap-3">
                <button
                  type="button"
                  onClick={() => setIsModalOpen(false)}
                  className="btn-secondary"
                >
                  Cancel
                </button>
                <button type="submit" className="btn-primary">
                  {editingSchool ? 'Update' : 'Create'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </Layout>
  )
}

