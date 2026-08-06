# Citation System

## Overview

The platform generates grounded answers by combining semantic retrieval with validated inline citations.

Every factual statement returned by the AI must be traceable to retrieved document evidence.

The citation system ensures that:

- only retrieved sources may be cited,
- fabricated citations are rejected,
- unsupported answers are prevented,
- every citation remains traceable to its originating document and page.

---

## Grounded Answer Generation

Before answer generation, the retrieval pipeline prepares a structured context.

Each retrieved chunk receives a temporary source identifier:

```text
S1
S2
S3
...
```

Only these identifiers may be referenced by the language model.

The AI is instructed to answer using only the supplied evidence.

---

## Source Metadata

Every retrieved source includes metadata such as:

- source identifier,
- document identifier,
- filename,
- page number,
- chunk index,
- retrieval rank,
- similarity score.

This metadata supports:

- inline citations,
- retrieved evidence display,
- citation validation,
- answer traceability.

---

## Citation Rules

The language model is instructed to follow several mandatory rules.

Every factual claim must:

- reference at least one retrieved source,
- use only valid source identifiers,
- place citations immediately after the supported statement.

Supported citation formats include:

```text
[S1]
[S2]
[S1][S3]
```

The model is explicitly instructed not to:

- invent citation identifiers,
- cite unsupported information,
- generate a references section,
- expose retrieval implementation details.

---

## Citation Validation

After answer generation, the backend validates every citation before returning the response.

Validation includes:

- verifying that every citation exists,
- rejecting fabricated identifiers,
- removing duplicate citations,
- ensuring cited sources were actually retrieved,
- allowing citation-free responses only when no supported answer exists.

Invalid citation output raises a dedicated validation error.

This prevents unsupported or hallucinated references from reaching the client.

---

## API Response Structure

Question-answering responses separate retrieved sources from validated citations.

The response includes:

- generated answer,
- validated citations,
- retrieved source metadata.

Example:

```json
{
  "answer": "TCP provides reliable delivery. [S1]",
  "citations": [
    {
      "source_id": "S1",
      "filename": "Presentation_Study_Guide.pdf",
      "page_number": 7
    }
  ],
  "sources": [
    {
      "rank": 1,
      "source_id": "S1",
      "filename": "Presentation_Study_Guide.pdf",
      "page_number": 7,
      "similarity": 0.60
    }
  ]
}
```

The `sources` collection represents everything retrieved.

The `citations` collection represents only the sources actually referenced by the generated answer.

---

## Benefits

Separating retrieval from citation validation provides several advantages:

- grounded answer generation,
- citation traceability,
- hallucination reduction,
- explainable responses,
- improved user trust,
- consistent API behavior.

The citation validation layer acts as the final verification step before a response is returned to the client.
