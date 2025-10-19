# GenAI Workflow Builder

A No-Code/Low-Code web application for building and executing intelligent AI workflows with drag-and-drop interface.

## Features

- **Visual Workflow Builder** - Drag and drop components to build AI workflows
- **Document Processing** - Upload PDFs and extract knowledge using RAG
- **LLM Integration** - Powered by OpenAI GPT and Google Gemini
- **Web Search** - Optional SerpAPI integration for real-time information
- **Chat Interface** - Test your workflows with an interactive chat

## Tech Stack

### Frontend

- React.js
- React Flow (Drag & Drop)
- Tailwind CSS
- Axios

### Backend

- FastAPI
- Python 3.10+
- OpenAI API
- ChromaDB (Vector Store)
- PyMuPDF (PDF Processing)

## Prerequisites

- Node.js (v16 or higher)
- Python 3.10 or higher
- OpenAI API Key
- SerpAPI Key (Optional)

### 2. Frontend Setup

cd frontend
npm install

### 3. Backend Setup

cd backend
python -m venv venv

# Activate virtual environment

# Windows:

venv\Scripts\activate

# Install dependencies

pip install -r requirements.txt

### 4. Environment Configuration

Create `.env` file in `backend/` folder:

.env
OPENAI_API_KEY=your_openai_api_key_here
SERPAPI_KEY=your_serpapi_key_here # Optional
CHROMA_PERSIST_DIR=./chroma_db

## Running the Application

### Start Backend (Terminal 1)

cd backend
python main.py

Backend will run on `http://localhost:8000`

### Start Frontend (Terminal 2)

cd frontend
npm start

Frontend will open on `http://localhost:3000`

## Usage

### 1. Build a Workflow

1. Drag components from the left panel to the canvas
2. Connect components by dragging from one node's handle to another
3. Click on nodes to configure them in the right panel

### 2. Configure Components

- **User Query**: Set placeholder text
- **Knowledge Base**: Upload documents, set embedding model, chunk size
- **LLM Engine**: Choose model (GPT-3.5/GPT-4/Gemini), set temperature, custom prompt
- **Output**: Choose output format

### 3. Test Your Workflow

1. Click "Build Stack" to validate the workflow
2. Click "Chat with Stack" to open the chat interface
3. Ask questions and see your workflow in action!

## Component Types

### 1. User Query Component

- Entry point for user input
- Accepts questions from users

### 2. Knowledge Base Component

- Upload and process PDF documents
- Performs RAG (Retrieval Augmented Generation)
- Stores embeddings in ChromaDB
- Returns relevant context for queries

### 3. LLM Engine Component

- Processes queries using GPT or Gemini
- Can use context from Knowledge Base
- Optional web search integration
- Custom prompts supported

### 4. Output Component

- Displays final results
- Chat interface for interactions

## API Endpoints

- `GET /` - API health check
- `POST /api/upload-document` - Upload and process documents
- `POST /api/chat` - Execute workflow and get response
- `GET /api/documents` - List all documents
- `DELETE /api/documents/{doc_id}` - Delete a document

## Project Structure

genai-workflow-builder/
├── frontend/
│ ├── public/
│ ├── src/
│ │ ├── components/
│ │ │ ├── nodes/
│ │ │ │ ├── UserQueryNode.js
│ │ │ │ ├── KnowledgeBaseNode.js
│ │ │ │ ├── LLMEngineNode.js
│ │ │ │ └── OutputNode.js
│ │ │ ├── WorkflowBuilder.js
│ │ │ ├── ComponentPanel.js
│ │ │ ├── ConfigPanel.js
│ │ │ └── ChatModal.js
│ │ ├── App.js
│ │ ├── App.css
│ │ └── index.css
│ ├── package.json
│ └── tailwind.config.js
├── backend/
│ ├── services/
│ │ ├── **init**.py
│ │ ├── knowledge_base.py
│ │ ├── llm_service.py
│ │ └── workflow_executor.py
│ ├── main.py
│ ├── requirements.txt
│ └── .env
└── README.md

## Features Implemented

### Core Features

- Drag-and-drop workflow builder using React Flow
- Four component types (User Query, Knowledge Base, LLM Engine, Output)
- Visual node connections with validation
- Component configuration panel
- Real-time workflow execution
- Chat interface for testing workflows

### Backend Features

- RESTful API with FastAPI
- Document processing with PyMuPDF
- In-memory knowledge base with keyword matching
- OpenAI GPT integration with mock mode fallback
- CORS enabled for frontend communication
- Error handling and validation

### UI/UX Features

- Modern, responsive design with Tailwind CSS
- Zoom and pan controls
- Mini-map for workflow navigation
- Component icons with Lucide React
- Real-time configuration updates
- Loading states and error messages

## Mock Mode

The application includes a mock mode for testing without OpenAI API credits:

- Automatically activates when API key is invalid or "mock"
- Provides simulated responses for different query types
- Useful for development and demonstration
- Can be disabled by adding valid OpenAI API key

## Troubleshooting

### Frontend Issues

**Port already in use:**

# Kill the process and restart

npx kill-port 3000
npm start

### Backend Issues

**Module not found:**

# Ensure virtual environment is activated

venv\Scripts\activate
pip install -r requirements.txt

**OpenAI API Error:**

- Set `OPENAI_API_KEY=mock` in .env for testing mode
- Or add valid API key from https://platform.openai.com/api-keys

## Future Enhancements

- PostgreSQL database integration for workflow persistence
- User authentication and authorization
- Advanced ChromaDB vector search
- Multiple LLM provider support (Gemini, Claude, etc.)
- Workflow templates and presets
- Export/import workflow configurations
- Execution logs and analytics
- Docker containerization
- Kubernetes deployment manifests

## Contributors

- Kunduru Venkata Siva Reddy
- Assignment: Full-Stack Engineering - GenAI Workflow Builder

## License

This project is created as part of a full-stack engineering assignment.

---

**Note:** This application uses mock mode by default for demonstration purposes. For production use, configure valid API keys for OpenAI and SerpAPI.
