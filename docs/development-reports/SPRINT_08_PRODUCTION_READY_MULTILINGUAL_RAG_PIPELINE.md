\# Sprint 08 Development Report



\## Sprint Goal



The primary objective of Sprint 08 was to evolve the project from a basic Retrieval-Augmented Generation (RAG) prototype into a more production-oriented document intelligence platform. This sprint focused on improving answer reliability, multilingual retrieval quality, citation validation, retrieval evaluation, API simplification, and overall system robustness.



\---



\## 1. Citation-Grounded Answer Generation



The question-answering pipeline was redesigned to generate citation-aware answers. Instead of providing retrieved chunks separately, each retrieved context is assigned a unique source identifier (e.g., S1, S2, S3), allowing the language model to reference supporting evidence directly inside its response.



Every factual statement produced by the model is now expected to contain inline citations, making answers fully traceable to the indexed document content.



This significantly improves transparency and reduces the risk of unsupported claims.



\---



\## 2. Citation Validation Layer



A complete citation validation mechanism was implemented after answer generation.



The validation process automatically:



\- extracts every citation identifier from the generated answer,

\- verifies that each citation exists in the retrieved context,

\- removes duplicate citations,

\- rejects fabricated citation identifiers,

\- rejects answers that should contain citations but do not.



Only explicit "not enough information" responses are allowed to contain no citations.



This guarantees that the system never returns references to document sections that were not actually retrieved.



\---



\## 3. Dedicated Citation Exception Handling



A custom `CitationValidationError` exception was introduced to separate citation failures from AI service failures.



The API now distinguishes different failure scenarios using appropriate HTTP status codes:



\- 400 – Invalid request

\- 422 – Question cannot be answered reliably from indexed documents

\- 502 – Invalid or hallucinated citations

\- 503 – AI service unavailable



This separation improves debugging, monitoring, and overall API reliability.



\---



\## 4. Persistent Indexed Document Sessions



Documents are now indexed only once.



After indexing, every document receives a unique document identifier which can be reused for unlimited question-answering requests without uploading the PDF again.



The new workflow is:



PDF → Index → `document\_id` → Unlimited Questions



This greatly reduces processing time and avoids repeated embedding generation.



\---



\## 5. Unified Question Answering Endpoint



Previously the API contained multiple endpoints for different question-answering scenarios:



\- ask

\- ask-session

\- ask-multiple



These endpoints were unified into a single endpoint:



`POST /documents/ask`



The new endpoint accepts one or multiple document IDs using the same request model, simplifying both the backend implementation and client integration.



\---



\## 6. Multilingual Semantic Retrieval



The embedding model was upgraded from an English-only model to a multilingual SentenceTransformer model:



`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`



This enables semantic retrieval across multiple languages, allowing users to ask questions in Turkish or English while searching documents written in either language without requiring translation.



\---



\## 7. Cosine Similarity Migration



The vector retrieval system was migrated from Euclidean (L2) distance to cosine similarity.



This migration included:



\- normalized embeddings,

\- FAISS `IndexFlatIP`,

\- cosine similarity scoring,

\- normalized query vectors,

\- automatic migration of legacy vector indexes.



Older vector indexes are automatically reconstructed using the new embedding model whenever they are loaded.



\---



\## 8. Retrieval Benchmark Framework



A complete retrieval evaluation framework was developed.



The benchmark currently contains thirty-six evaluation queries covering:



\- English answerable questions,

\- Turkish answerable questions,

\- English no-answer questions,

\- Turkish no-answer questions.



The evaluator automatically measures:



\- Hit Rate@5,

\- Document Hit Rate@5,

\- Precision@5,

\- Recall@5,

\- Mean Reciprocal Rank (MRR),

\- False Positive Document Rate,

\- Threshold optimization,

\- Balanced Accuracy,

\- False Reject Rate,

\- False Accept Rate.



This provides an objective way to evaluate retrieval quality after every future modification.



\---



\## 9. Cross-Encoder Evaluation



A Cross-Encoder reranking stage was evaluated against cosine similarity retrieval.



Experimental results showed that reranking improves English retrieval quality but significantly reduces Turkish retrieval performance.



Because multilingual support is a primary project requirement, cosine similarity retrieval was selected as the default production configuration while the reranker remains available for future experimentation.



\---



\## 10. Threshold Calibration



Similarity thresholds were calibrated using the benchmark dataset.



The selected production threshold is:



`0.445`



Questions with similarity scores below this threshold are rejected before answer generation, preventing unsupported or hallucinated responses.



\---



\## 11. Dynamic Context Compression



Instead of forwarding every retrieved chunk to the language model, only sufficiently relevant chunks are included in the prompt.



This optimization:



\- reduces token consumption,

\- decreases latency,

\- lowers hallucination risk,

\- produces cleaner prompts.



\---



\## 12. Same-Language Answer Generation



The system now detects the language of the user's question.



Responses are generated in the same language as the query.



For example:



\- English questions receive English answers.

\- Turkish questions receive Turkish answers.



This creates a more natural multilingual user experience.



\---



\## 13. Simplified API Design



The document question-answering API has been significantly simplified.



The old endpoints were removed and replaced with a single unified interface supporting both single-document and multi-document retrieval.



This reduces duplicated backend logic while providing a cleaner and more maintainable API.



\---



\## Final Evaluation Results



The final benchmark contains thirty-six evaluation queries.



Overall cosine retrieval performance achieved:



\- Hit Rate@5: 1.000

\- Document Hit Rate@5: 1.000

\- Mean Reciprocal Rank (MRR): 0.856

\- Balanced Accuracy: 0.896

\- False Accept Rate: 0.083

\- False Reject Rate: 0.125



The multilingual embedding migration substantially improved Turkish retrieval quality while maintaining excellent English performance.



\---



\## Sprint Outcome



Sprint 08 transformed the project from a prototype document retrieval system into a considerably more robust Retrieval-Augmented Generation platform.



The system now supports persistent document indexing, multilingual semantic retrieval, validated inline citations, benchmark-driven retrieval evaluation, automatic threshold calibration, dynamic context compression, unified multi-document question answering, and a simplified production-oriented API.



These improvements establish a strong technical foundation for Sprint 09, where the focus will shift toward conversational memory, document collections, hybrid retrieval strategies, and more advanced RAG capabilities.

