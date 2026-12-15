import { keepPreviousData, useMutation, useQuery } from '@tanstack/react-query'
import { useState } from 'react'
import { Link, useLocation, useSearchParams } from 'react-router'
import { fetchApplications, fetchCsv } from '../applications/api.js'
import ApplicationForm from '../applications/ApplicationForm.jsx'
import ApplicationsTable from '../applications/ApplicationsTable.jsx'
import { STATUSES } from '../applications/constants.js'
import DeleteDialog from '../applications/DeleteDialog.jsx'
import EditApplication from '../applications/EditApplication.jsx'
import Pagination from '../applications/Pagination.jsx'
import ErrorMessage from '../components/ErrorMessage.jsx'
import Modal from '../components/Modal.jsx'
import Options from '../components/Options.jsx'
import { useDebouncedValue } from '../hooks/useDebouncedValue.js'
import { saveFile } from '../utils/saveFile.js'

const controlClass = 'rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-base'

export default function ApplicationsPage() {
  const [searchText, setSearchText] = useState('')
  const [status, setStatus] = useState('')
  const [page, setPage] = useState(1)
  const [isAdding, setIsAdding] = useState(false)
  const [deleting, setDeleting] = useState(null)
  // The Add job page passes this along after saving a possible duplicate.
  const location = useLocation()
  const [duplicateOfId, setDuplicateOfId] = useState(location.state?.duplicateOfId ?? null)
  // The application being edited is in the address, so other pages can link to it.
  const [params, setParams] = useSearchParams()
  const editId = params.get('edit')

  const search = useDebouncedValue(searchText, 300)
  const filters = { search, status, page }
  const list = useQuery({
    queryKey: ['applications', filters],
    queryFn: () => fetchApplications(filters),
    placeholderData: keepPreviousData,
  })

  const download = useMutation({
    mutationFn: async () => saveFile(await fetchCsv({ search, status }), 'applications.csv'),
  })

  const closeEdit = () => setParams({})

  function clearFilters() {
    setSearchText('')
    setStatus('')
    setPage(1)
  }

  function handleAdded(saved) {
    setIsAdding(false)
    setPage(1)
    setDuplicateOfId(saved.existing_application_id)
  }

  function handleDeleted() {
    // Step back when the last row of the last page was deleted.
    if (list.data?.results.length === 1 && page > 1) setPage(page - 1)
    if (deleting.id === duplicateOfId) setDuplicateOfId(null)
    setDeleting(null)
  }

  function renderList() {
    // Old rows stay visible while new ones load, but an old empty list would be misleading.
    if (list.isPending || (list.isPlaceholderData && list.data.count === 0)) {
      return (
        <p role="status" className="py-12 text-center text-slate-600">
          Loading applications…
        </p>
      )
    }
    if (list.isError) {
      const pageIsGone = list.error.status === 404
      return (
        <div className="flex flex-col items-start gap-3">
          <ErrorMessage>
            {pageIsGone ? 'This page no longer exists.' : list.error.message}
          </ErrorMessage>
          <button
            type="button"
            className="btn-secondary"
            onClick={() => (pageIsGone ? setPage(1) : list.refetch())}
          >
            {pageIsGone ? 'Go to the first page' : 'Try again'}
          </button>
        </div>
      )
    }
    if (list.data.count === 0) {
      const isFiltered = search.trim() || status
      return (
        <div className="flex flex-col items-center gap-3 rounded-xl border border-dashed border-slate-300 px-4 py-12 text-center">
          <h2 className="text-lg font-medium">
            {isFiltered ? 'No results' : 'No applications yet'}
          </h2>
          <p className="text-slate-600">
            {isFiltered
              ? 'No application matches your search or filter.'
              : 'Keep every job you are interested in or have applied to in one place.'}
          </p>
          {isFiltered ? (
            <button type="button" className="btn-secondary" onClick={clearFilters}>
              Clear search and filter
            </button>
          ) : (
            <button type="button" className="btn-primary" onClick={() => setIsAdding(true)}>
              Add your first application
            </button>
          )}
        </div>
      )
    }
    return (
      <div
        aria-busy={list.isPlaceholderData}
        inert={list.isPlaceholderData} // Old rows must not be edited or deleted by mistake.
        className={`flex flex-col gap-4 ${list.isPlaceholderData ? 'opacity-60' : ''}`}
      >
        <ApplicationsTable
          applications={list.data.results}
          onEdit={(application) => setParams({ edit: application.id })}
          onDelete={setDeleting}
        />
        <Pagination
          page={page}
          count={list.data.count}
          onChange={setPage}
        />
      </div>
    )
  }

  return (
    <>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-semibold">Applications</h1>
        <div className="flex flex-wrap gap-2">
          <button type="button" className="btn-secondary" onClick={() => setIsAdding(true)}>
            Add application
          </button>
          <Link to="/add-job" className="btn-primary">
            Add from job post
          </Link>
        </div>
      </div>

      {duplicateOfId && (
        <div
          role="alert"
          className="flex flex-wrap items-center gap-x-4 gap-y-2 rounded-lg bg-amber-50 px-3 py-2 text-sm text-amber-900"
        >
          <p>
            Your application was saved, but you already had one for this company and role.{' '}
            <Link to={`/applications?edit=${duplicateOfId}`} className="font-medium underline">
              Open the existing application
            </Link>
          </p>
          <button
            type="button"
            className="ml-auto font-medium underline"
            onClick={() => setDuplicateOfId(null)}
          >
            Dismiss
          </button>
        </div>
      )}

      <div className="flex flex-col gap-3 sm:flex-row">
        <input
          type="search"
          aria-label="Search applications"
          placeholder="Search company, role, location or skills"
          maxLength={200}
          className={`${controlClass} sm:flex-1`}
          value={searchText}
          onChange={(event) => {
            setSearchText(event.target.value)
            setPage(1)
          }}
        />
        <select
          aria-label="Filter by status"
          className={controlClass}
          value={status}
          onChange={(event) => {
            setStatus(event.target.value)
            setPage(1)
          }}
        >
          <option value="">All statuses</option>
          <Options options={STATUSES} />
        </select>
        <button
          type="button"
          className="btn-secondary whitespace-nowrap"
          disabled={download.isPending || !list.data?.count}
          onClick={() => download.mutate()}
        >
          {download.isPending ? 'Downloading…' : 'Download CSV'}
        </button>
      </div>
      {download.isError && (
        <ErrorMessage>Could not download the CSV. {download.error.message}</ErrorMessage>
      )}

      {renderList()}

      {isAdding && (
        <Modal title="Add application" onClose={() => setIsAdding(false)}>
          <ApplicationForm onCancel={() => setIsAdding(false)} onSaved={handleAdded} />
        </Modal>
      )}
      {editId && (
        <Modal key={editId} title="Edit application" onClose={closeEdit}>
          <EditApplication id={editId} onCancel={closeEdit} onSaved={closeEdit} />
        </Modal>
      )}
      {deleting && (
        <DeleteDialog
          application={deleting}
          onClose={() => setDeleting(null)}
          onDeleted={handleDeleted}
        />
      )}
    </>
  )
}
