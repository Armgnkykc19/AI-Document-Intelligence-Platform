import {
  useCallback,
  useState,
} from 'react'

import DocumentLibrary from './components/documents/DocumentLibrary'
import BackendStatus from './components/layout/BackendStatus'
import QuestionWorkspace from './components/question/QuestionWorkspace'
import DocumentUpload from './components/upload/DocumentUpload'

function App() {
  const [
    selectedDocumentIds,
    setSelectedDocumentIds,
  ] = useState<string[]>([])

  const [
    documentRefreshToken,
    setDocumentRefreshToken,
  ] = useState(0)

  const handleSelectionChange =
    useCallback(
      (documentIds: string[]) => {
        setSelectedDocumentIds(
          documentIds,
        )
      },
      [],
    )

  const handleDocumentIndexed =
    useCallback(() => {
      setDocumentRefreshToken(
        (currentToken) =>
          currentToken + 1,
      )
    }, [])

  return (
    <main className="app-shell">
      <header className="app-header">
        <div>
          <p className="app-header__eyebrow">
            Full-stack document
            intelligence
          </p>

          <h1>
            AI Document Intelligence
            Platform
          </h1>

          <p className="app-header__description">
            Index PDF documents, select
            one or more sources, and ask
            citation-grounded questions.
          </p>
        </div>

        <BackendStatus />
      </header>

      <div className="workspace-grid">
        <DocumentUpload
          onDocumentIndexed={
            handleDocumentIndexed
          }
        />

        <DocumentLibrary
          selectedDocumentIds={
            selectedDocumentIds
          }
          onSelectionChange={
            handleSelectionChange
          }
          refreshToken={
            documentRefreshToken
          }
        />
      </div>

      <QuestionWorkspace
        selectedDocumentIds={
          selectedDocumentIds
        }
      />
    </main>
  )
}

export default App
