import {
  type ChangeEvent,
  type FormEvent,
  useRef,
  useState,
} from 'react'

import { indexDocument } from '../../api/documents'
import { ApiError } from '../../api/client'

interface DocumentUploadProps {
  onDocumentIndexed: () => void
}

function DocumentUpload({
  onDocumentIndexed,
}: DocumentUploadProps) {
  const fileInputRef =
    useRef<HTMLInputElement>(null)

  const [selectedFile, setSelectedFile] =
    useState<File | null>(null)

  const [isUploading, setIsUploading] =
    useState(false)

  const [error, setError] = useState<
    string | null
  >(null)

  const [
    successMessage,
    setSuccessMessage,
  ] = useState<string | null>(null)

  function handleFileChange(
    event: ChangeEvent<HTMLInputElement>,
  ) {
    const file =
      event.target.files?.[0] ?? null

    setError(null)
    setSuccessMessage(null)

    if (!file) {
      setSelectedFile(null)
      return
    }

    const hasPdfMimeType =
      file.type === 'application/pdf'

    const hasPdfExtension =
      file.name.toLowerCase().endsWith('.pdf')

    if (
      !hasPdfMimeType &&
      !hasPdfExtension
    ) {
      setSelectedFile(null)
      setError(
        'Only PDF files are supported.',
      )

      event.target.value = ''
      return
    }

    setSelectedFile(file)
  }

  async function handleSubmit(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault()

    if (!selectedFile) {
      setError('Please select a PDF file.')
      return
    }

    setIsUploading(true)
    setError(null)
    setSuccessMessage(null)

    try {
      const indexedDocument =
        await indexDocument(selectedFile)

      setSuccessMessage(
        `"${indexedDocument.filename}" was indexed successfully.`,
      )

      setSelectedFile(null)

      if (fileInputRef.current) {
        fileInputRef.current.value = ''
      }

      onDocumentIndexed()
    } catch (caughtError) {
      if (caughtError instanceof ApiError) {
        setError(caughtError.message)
      } else {
        setError(
          'Unable to index the document.',
        )
      }
    } finally {
      setIsUploading(false)
    }
  }

  return (
    <section className="panel upload-panel">
      <div className="panel__header">
        <div>
          <p className="panel__eyebrow">
            Document indexing
          </p>

          <h2>Upload a PDF</h2>

          <p className="panel__description">
            Select a PDF document to extract,
            chunk, embed, and store for future
            questions.
          </p>
        </div>
      </div>

      <form
        className="upload-form"
        onSubmit={(event) =>
          void handleSubmit(event)
        }
      >
        <label
          className="upload-field"
          htmlFor="document-upload-input"
        >
          <span className="upload-field__title">
            PDF document
          </span>

          <input
            ref={fileInputRef}
            id="document-upload-input"
            type="file"
            accept="application/pdf,.pdf"
            onChange={handleFileChange}
            disabled={isUploading}
          />

          <span className="upload-field__hint">
            {selectedFile
              ? selectedFile.name
              : 'Choose a PDF file from your device.'}
          </span>
        </label>

        <button
          type="submit"
          className="button button--primary"
          disabled={
            isUploading || !selectedFile
          }
        >
          {isUploading
            ? 'Indexing document...'
            : 'Upload and index'}
        </button>
      </form>

      {error && (
        <div
          className="message message--error"
          role="alert"
        >
          {error}
        </div>
      )}

      {successMessage && (
        <div
          className="message message--success"
          role="status"
          aria-live="polite"
        >
          {successMessage}
        </div>
      )}
    </section>
  )
}

export default DocumentUpload
