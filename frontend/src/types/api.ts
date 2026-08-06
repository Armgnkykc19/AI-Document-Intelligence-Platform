export interface HealthResponse {
  status: string
}

export interface DocumentRecord {
  document_id: string
  filename: string
  page_count?: number
  text_length?: number
  chunk_count?: number
  embedding_dimension?: number
  index_size?: number
  index_path?: string
  metadata_path?: string
  status?: string
  created_at?: string
}

export interface DocumentListResponse {
  documents: DocumentRecord[]
}

export type IndexDocumentResponse =
  DocumentRecord

export interface DeleteDocumentResponse {
  document_id: string
  status: string
}

export interface AskDocumentsRequest {
  document_ids: string[]
  question: string
}

export interface Citation {
  source_id: string
  document_id: string | null
  filename: string | null
  page_number: number | null
  chunk_index: number | null
  similarity: number | null
  reranker_score: number | null
  preview: string | null
}

export interface Source {
  rank: number
  source_id: string
  document_id: string
  filename: string
  chunk_index: number
  page_number: number | null
  similarity: number
  distance: number
  reranker_score: number | null
  preview: string
}

export interface AskDocumentsResponse {
  question: string
  documents: Array<{
    document_id: string
    filename: string
  }>
  answer: string
  citations: Citation[]
  sources: Source[]
}

export interface ApiErrorResponse {
  detail?: string
  message?: string
}
