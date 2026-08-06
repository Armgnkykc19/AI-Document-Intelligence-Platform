# AI Document Intelligence Platform — Frontend

This directory contains the React and TypeScript frontend for the AI Document Intelligence Platform.

The interface communicates with the FastAPI backend and provides document indexing, document management, multi-document selection, grounded question answering, citation display, and retrieved-source inspection.

## Technology Stack

- React
- TypeScript
- Vite
- ESLint
- Native Fetch API
- Plain CSS

## Main Features

- Backend health status
- PDF upload and indexing
- Indexed document listing
- Multi-document selection
- Document deletion
- Citation-grounded question answering
- Retrieved source cards
- Page and similarity metadata
- Loading, empty, success, and error states
- Responsive layout

## Project Structure

```text
frontend/
├── public/
├── src/
│   ├── api/
│   │   ├── client.ts
│   │   ├── documents.ts
│   │   └── health.ts
│   ├── components/
│   │   ├── documents/
│   │   ├── layout/
│   │   ├── question/
│   │   └── upload/
│   ├── types/
│   ├── App.tsx
│   ├── index.css
│   └── main.tsx
├── .env.example
├── package.json
└── vite.config.ts
