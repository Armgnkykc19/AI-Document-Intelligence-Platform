\# Sprint 03 — Persistent Document Sessions



\## Goal



In previous sprints, every uploaded document was indexed in memory only.

This meant that restarting the API immediately destroyed every document index,

forcing users to upload and process the same PDF again.



The goal of this sprint was to introduce persistent document sessions by

storing FAISS indexes on disk and automatically restoring them whenever needed.



\---



\# Features Implemented



\## 1. Document Session Manager



A new `DocumentSessionService` was introduced.



Responsibilities:



\- Generate unique document IDs

\- Store active document sessions in memory

\- Retrieve existing sessions

\- Restore previously saved sessions



This service acts as the session manager for indexed documents.



\---



\## 2. Persistent FAISS Storage



Instead of keeping the vector index only in RAM,

every indexed document is now saved to disk.



For every uploaded document the system creates:



storage/vector\_indexes/



&#x20;   document\_id.faiss



&#x20;   document\_id.json



The FAISS file stores the vector index.



The JSON file stores:



\- document metadata

\- text chunks



\---



\## 3. Automatic Session Restoration



When a question arrives:



1\. Check whether the document exists in memory.



2\. If yes:



&#x20;  Use the existing session.



3\. Otherwise:



&#x20;  Load the FAISS index from disk.



&#x20;  Load metadata and chunks.



&#x20;  Restore the document session.



&#x20;  Continue answering normally.



The user does not need to upload the document again after restarting the API.



\---



\## 4. Improved Index Endpoint



The `/documents/index` endpoint now returns:



\- document\_id

\- FAISS storage path

\- metadata storage path



Example:



{

&#x20;   "document\_id": "...",

&#x20;   "index\_path": "...faiss",

&#x20;   "metadata\_path": "...json"

}



\---



\# Architecture Evolution



Before Sprint 03



PDF



↓



Chunking



↓



Embeddings



↓



FAISS (RAM)



↓



Question Answering



\---



After Sprint 03



PDF



↓



Chunking



↓



Embeddings



↓



FAISS Index



↓



RAM Session



↓



Disk Persistence (.faiss + .json)



↓



Automatic Recovery



↓



Question Answering



\---



\# Technologies Used



\- FAISS

\- Sentence Transformers

\- FastAPI

\- UUID

\- JSON

\- Local File Storage



\---



\# Why This Matters



This sprint transforms the project from a temporary demonstration into a reusable document intelligence platform.



Previously:



\- Restart = all indexed documents lost.



Now:



\- Documents survive server restarts.

\- Existing document IDs remain usable.

\- Users avoid repeated embedding generation.

\- Retrieval becomes significantly more practical.



This persistence layer also prepares the project for future database integration.



\---



\# Lessons Learned



During this sprint we learned:



\- How FAISS indexes can be serialized.

\- How vector stores can be restored after application restart.

\- How session management works in backend systems.

\- The difference between transient memory and persistent storage.

\- How retrieval systems are structured before introducing databases such as SQLite or PostgreSQL.



\---



\# Next Sprint



Sprint 04 will replace temporary local storage with a real document database.



Planned improvements include:



\- SQLite integration

\- Document history

\- Multiple uploaded documents

\- Metadata search

\- Better document lifecycle management

