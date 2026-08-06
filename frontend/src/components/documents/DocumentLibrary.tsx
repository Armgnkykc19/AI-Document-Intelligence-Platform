import {
  useCallback,
  useEffect,
  useState,
} from 'react'

import {
  deleteDocument,
  listDocuments,
} from '../../api/documents'
import type { DocumentRecord } from '../../types/api'

interface DocumentLibraryProps {
  selectedDocumentIds: string[]
  onSelectionChange: (
    documentIds: string[],
  ) => void
  refreshToken: number
}

function DocumentLibrary({
  selectedDocumentIds,
  onSelectionChange,
  refreshToken,
}: DocumentLibraryProps) {
  const [documents, setDocuments] =
    useState<DocumentRecord[]>([])

  const [isLoading, setIsLoading] =
    useState(true)

  const [error, setError] = useState<
    string | null
  >(null)

  const [
    deletingDocumentId,
    setDeletingDocumentId,
  ] = useState<string | null>(null)

  const loadDocuments = useCallback(
    async (
      options: {
        showLoading?: boolean
        syncSelection?: boolean
      } = {},
    ) => {
      const {
        showLoading = true,
        syncSelection = true,
      } = options

      if (showLoading) {
        setIsLoading(true)
      }

      setError(null)

      try {
        const response =
          await listDocuments()

        setDocuments(response.documents)

        if (syncSelection) {
          const existingDocumentIds =
            new Set(
              response.documents.map(
                (document) =>
                  document.document_id,
              ),
            )

          const nextSelectedDocumentIds =
            selectedDocumentIds.filter(
              (documentId) =>
                existingDocumentIds.has(
                  documentId,
                ),
            )

          const selectionChanged =
            nextSelectedDocumentIds.length !==
              selectedDocumentIds.length ||
            nextSelectedDocumentIds.some(
              (documentId, index) =>
                documentId !==
                selectedDocumentIds[index],
            )

          if (selectionChanged) {
            onSelectionChange(
              nextSelectedDocumentIds,
            )
          }
        }
      } catch (requestError) {
        setError(
          requestError instanceof Error
            ? requestError.message
            : 'Unable to load documents.',
        )
      } finally {
        if (showLoading) {
          setIsLoading(false)
        }
      }
    },
    [
      onSelectionChange,
      selectedDocumentIds,
    ],
  )

  useEffect(() => {
    let isCancelled = false

    async function loadInitialDocuments() {
      try {
        const response =
          await listDocuments()

        if (isCancelled) {
          return
        }

        setDocuments(response.documents)
        setError(null)
      } catch (requestError) {
        if (isCancelled) {
          return
        }

        setError(
          requestError instanceof Error
            ? requestError.message
            : 'Unable to load documents.',
        )
      } finally {
        if (!isCancelled) {
          setIsLoading(false)
        }
      }
    }

    void loadInitialDocuments()

    return () => {
      isCancelled = true
    }
  }, [refreshToken])

  function toggleDocument(
    documentId: string,
  ) {
    if (
      selectedDocumentIds.includes(
        documentId,
      )
    ) {
      onSelectionChange(
        selectedDocumentIds.filter(
          (selectedId) =>
            selectedId !== documentId,
        ),
      )

      return
    }

    onSelectionChange([
      ...selectedDocumentIds,
      documentId,
    ])
  }

  async function handleDelete(
    document: DocumentRecord,
  ) {
    const confirmed = window.confirm(
      `Delete "${document.filename}"?`,
    )

    if (!confirmed) {
      return
    }

    setDeletingDocumentId(
      document.document_id,
    )
    setError(null)

    try {
      await deleteDocument(
        document.document_id,
      )

      onSelectionChange(
        selectedDocumentIds.filter(
          (documentId) =>
            documentId !==
            document.document_id,
        ),
      )

      await loadDocuments({
        showLoading: false,
        syncSelection: false,
      })
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : 'Unable to delete document.',
      )
    } finally {
      setDeletingDocumentId(null)
    }
  }

  return (
    <section className="panel document-library">
      <div className="panel__header">
        <div>
          <p className="panel__eyebrow">
            Document library
          </p>

          <h2>Indexed documents</h2>

          <p className="panel__description">
            Select one or more documents
            to use as question sources.
          </p>
        </div>

        <button
          type="button"
          className="button button--secondary"
          onClick={() =>
            void loadDocuments()
          }
          disabled={isLoading}
        >
          {isLoading
            ? 'Refreshing...'
            : 'Refresh'}
        </button>
      </div>

      {error && (
        <div
          className="message message--error"
          role="alert"
        >
          {error}
        </div>
      )}

      {isLoading ? (
        <div
          className="empty-state"
          role="status"
          aria-live="polite"
        >
          Loading documents...
        </div>
      ) : documents.length === 0 ? (
        <div className="empty-state">
          No indexed documents yet.
        </div>
      ) : (
        <div className="document-list">
          {documents.map((document) => {
            const isSelected =
              selectedDocumentIds.includes(
                document.document_id,
              )

            const isDeleting =
              deletingDocumentId ===
              document.document_id

            return (
              <article
                key={document.document_id}
                className={
                  isSelected
                    ? 'document-card document-card--selected'
                    : 'document-card'
                }
              >
                <label className="document-card__selection">
                  <input
                    type="checkbox"
                    checked={isSelected}
                    onChange={() =>
                      toggleDocument(
                        document.document_id,
                      )
                    }
                  />

                  <span>
                    <strong>
                      {document.filename}
                    </strong>

                    {document.page_count !==
                      undefined &&
                      document.chunk_count !==
                        undefined && (
                        <small>
                          {document.page_count}{' '}
                          pages ·{' '}
                          {document.chunk_count}{' '}
                          chunks
                        </small>
                      )}
                  </span>
                </label>

                <button
                  type="button"
                  className="button button--danger"
                  onClick={() =>
                    void handleDelete(
                      document,
                    )
                  }
                  disabled={isDeleting}
                >
                  {isDeleting
                    ? 'Deleting...'
                    : 'Delete'}
                </button>
              </article>
            )
          })}
        </div>
      )}

      <p
        className="selection-summary"
        aria-live="polite"
      >
        {selectedDocumentIds.length}{' '}
        document
        {selectedDocumentIds.length === 1
          ? ''
          : 's'}{' '}
        selected
      </p>
    </section>
  )
}

export default DocumentLibrary
