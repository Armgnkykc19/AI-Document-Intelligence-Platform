import { apiRequest } from './client'
import type {
  AskDocumentsRequest,
  AskDocumentsResponse,
  DeleteDocumentResponse,
  DocumentListResponse,
  IndexDocumentResponse,
} from '../types/api'

export function listDocuments(): Promise<DocumentListResponse> {
  return apiRequest<DocumentListResponse>('/documents')
}

export function indexDocument(
  file: File,
): Promise<IndexDocumentResponse> {
  const formData = new FormData()
  formData.append('file', file)

  return apiRequest<IndexDocumentResponse>('/documents/index', {
    method: 'POST',
    body: formData,
  })
}

export function deleteDocument(
  documentId: string,
): Promise<DeleteDocumentResponse> {
  return apiRequest<DeleteDocumentResponse>(
    `/documents/${encodeURIComponent(documentId)}`,
    {
      method: 'DELETE',
    },
  )
}

export function askDocuments(
  request: AskDocumentsRequest,
): Promise<AskDocumentsResponse> {
  return apiRequest<AskDocumentsResponse>('/documents/ask', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(request),
  })
}
