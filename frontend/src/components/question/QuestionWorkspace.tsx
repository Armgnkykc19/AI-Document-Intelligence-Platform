import {
  type FormEvent,
  useMemo,
  useState,
} from 'react'

import { askDocuments } from '../../api/documents'
import { ApiError } from '../../api/client'
import type {
  AskDocumentsResponse,
  Source,
} from '../../types/api'

interface QuestionWorkspaceProps {
  selectedDocumentIds: string[]
}

function formatSimilarity(
  similarity: number,
): string {
  return `${(similarity * 100).toFixed(1)}%`
}

function formatPreview(
  preview: string,
  maxLength = 600,
): string {
  if (preview.length <= maxLength) {
    return preview
  }

  const shortenedPreview =
    preview.slice(0, maxLength)

  const lastWhitespaceIndex =
    shortenedPreview.lastIndexOf(' ')

  const cleanPreview =
    lastWhitespaceIndex > 0
      ? shortenedPreview.slice(
          0,
          lastWhitespaceIndex,
        )
      : shortenedPreview

  return `${cleanPreview.trimEnd()}...`
}

function QuestionWorkspace({
  selectedDocumentIds,
}: QuestionWorkspaceProps) {
  const [question, setQuestion] =
    useState('')

  const [response, setResponse] =
    useState<AskDocumentsResponse | null>(
      null,
    )

  const [isSubmitting, setIsSubmitting] =
    useState(false)

  const [error, setError] = useState<
    string | null
  >(null)

  const citedSourceIds = useMemo(
    () =>
      new Set(
        response?.citations.map(
          (citation) =>
            citation.source_id,
        ) ?? [],
      ),
    [response],
  )

  async function handleSubmit(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault()

    const cleanedQuestion =
      question.trim()

    if (
      selectedDocumentIds.length === 0
    ) {
      setError(
        'Select at least one document before asking a question.',
      )
      return
    }

    if (!cleanedQuestion) {
      setError(
        'Enter a question before submitting.',
      )
      return
    }

    setIsSubmitting(true)
    setError(null)
    setResponse(null)

    try {
      const result = await askDocuments({
        document_ids:
          selectedDocumentIds,
        question: cleanedQuestion,
      })

      setResponse(result)
    } catch (caughtError) {
      if (caughtError instanceof ApiError) {
        setError(caughtError.message)
      } else {
        setError(
          'Unable to answer the question.',
        )
      }
    } finally {
      setIsSubmitting(false)
    }
  }

  function renderSource(
    source: Source,
  ) {
    const isCited =
      citedSourceIds.has(
        source.source_id,
      )

    return (
      <article
        key={`${source.source_id}-${source.rank}`}
        className={
          isCited
            ? 'source-card source-card--cited'
            : 'source-card'
        }
      >
        <div className="source-card__header">
          <div>
            <p className="source-card__identifier">
              {source.source_id}
            </p>

            <h4>{source.filename}</h4>
          </div>

          {isCited && (
            <span className="source-card__badge">
              Cited
            </span>
          )}
        </div>

        <dl className="source-card__metadata">
          <div>
            <dt>Rank</dt>
            <dd>{source.rank}</dd>
          </div>

          <div>
            <dt>Page</dt>
            <dd>
              {source.page_number ??
                'Unknown'}
            </dd>
          </div>

          <div>
            <dt>Similarity</dt>
            <dd>
              {formatSimilarity(
                source.similarity,
              )}
            </dd>
          </div>
        </dl>

        <p className="source-card__preview">
          {formatPreview(
            source.preview,
          )}
        </p>
      </article>
    )
  }

  return (
    <section className="panel question-workspace">
      <div className="panel__header">
        <div>
          <p className="panel__eyebrow">
            Question answering
          </p>

          <h2>Ask your documents</h2>

          <p className="panel__description">
            Ask a grounded question using
            the documents selected in the
            library.
          </p>
        </div>

        <span className="question-workspace__selection">
          {selectedDocumentIds.length}{' '}
          document
          {selectedDocumentIds.length === 1
            ? ''
            : 's'}{' '}
          selected
        </span>
      </div>

      <form
        className="question-form"
        onSubmit={(event) =>
          void handleSubmit(event)
        }
      >
        <label
          className="question-field"
          htmlFor="document-question"
        >
          <span className="question-field__title">
            Question
          </span>

          <textarea
            id="document-question"
            value={question}
            onChange={(event) => {
              setQuestion(
                event.target.value,
              )
              setError(null)
            }}
            rows={4}
            placeholder="What do the selected documents say about...?"
            disabled={isSubmitting}
          />
        </label>

        <button
          type="submit"
          className="button button--primary"
          disabled={
            isSubmitting ||
            selectedDocumentIds.length ===
              0 ||
            !question.trim()
          }
        >
          {isSubmitting
            ? 'Generating answer...'
            : 'Ask question'}
        </button>
      </form>

      {selectedDocumentIds.length === 0 && (
        <div className="empty-state question-workspace__notice">
          Select at least one indexed
          document before asking a
          question.
        </div>
      )}

      {error && (
        <div
          className="message message--error"
          role="alert"
        >
          {error}
        </div>
      )}

      {isSubmitting && (
        <div
          className="answer-loading"
          role="status"
          aria-live="polite"
        >
          Retrieving relevant passages and
          generating a grounded answer...
        </div>
      )}

      {response && (
        <div
          className="answer-section"
          aria-live="polite"
        >
          <div className="answer-card">
            <p className="answer-card__eyebrow">
              Grounded answer
            </p>

            <h3>{response.question}</h3>

            <p className="answer-card__content">
              {response.answer}
            </p>

            <div className="answer-card__documents">
              <strong>
                Documents used:
              </strong>

              <span>
                {response.documents
                  .map(
                    (document) =>
                      document.filename,
                  )
                  .join(', ')}
              </span>
            </div>
          </div>

          <div className="sources-section">
            <div className="sources-section__header">
              <div>
                <p className="panel__eyebrow">
                  Evidence
                </p>

                <h3>
                  Retrieved sources
                </h3>
              </div>

              <span>
                {response.citations.length}{' '}
                citation
                {response.citations
                  .length === 1
                  ? ''
                  : 's'}
              </span>
            </div>

            {response.sources.length ===
            0 ? (
              <div className="empty-state">
                No source details were
                returned.
              </div>
            ) : (
              <div className="source-list">
                {response.sources.map(
                  renderSource,
                )}
              </div>
            )}
          </div>
        </div>
      )}
    </section>
  )
}

export default QuestionWorkspace
