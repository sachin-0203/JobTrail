import { useMutation, useQueryClient } from '@tanstack/react-query'
import ErrorMessage from '../components/ErrorMessage.jsx'
import Modal from '../components/Modal.jsx'
import { deleteApplication } from './api.js'

export default function DeleteDialog({ application, onClose, onDeleted }) {
  const queryClient = useQueryClient()
  const mutation = useMutation({
    mutationFn: () => deleteApplication(application.id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['applications'] })
      onDeleted()
    },
  })

  return (
    <Modal title="Delete this application?" size="max-w-md" onClose={onClose}>
      <p className="mb-4 break-words">
        {application.role} at {application.company.name} will be deleted. This cannot be undone.
      </p>
      {mutation.isError && <ErrorMessage>{mutation.error.message}</ErrorMessage>}
      <div className="mt-4 flex justify-end gap-2">
        <button type="button" className="btn-secondary" onClick={onClose}>
          Cancel
        </button>
        <button
          type="button"
          className="btn-danger"
          disabled={mutation.isPending}
          onClick={() => mutation.mutate()}
        >
          {mutation.isPending ? 'Deleting…' : 'Delete'}
        </button>
      </div>
    </Modal>
  )
}
