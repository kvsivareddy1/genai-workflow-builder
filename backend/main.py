from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from datetime import datetime
import os
from dotenv import load_dotenv

from database import get_db, engine
from models import Base, Document, Workflow, ChatLog
from services.knowledge_base import KnowledgeBaseService
from services.llm_service import LLMService
from services.workflow_executor import WorkflowExecutor

load_dotenv()

Base.metadata.create_all(bind=engine)

app = FastAPI(title="GenAI Workflow Builder API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

kb_service = KnowledgeBaseService()
llm_service = LLMService()
workflow_executor = WorkflowExecutor(kb_service, llm_service)

class ChatRequest(BaseModel):
    query: str
    workflow: Dict[str, Any]
    workflow_id: Optional[int] = None

class WorkflowCreate(BaseModel):
    name: str
    description: Optional[str] = None
    nodes: List[Dict]
    edges: List[Dict]

class WorkflowUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    nodes: Optional[List[Dict]] = None
    edges: Optional[List[Dict]] = None

@app.get("/")
async def root():
    return {
        "message": "GenAI Workflow Builder API",
        "status": "running",
        "version": "1.0.0",
        "database": "Connected"
    }

@app.post("/api/upload-document")
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    try:
        file_path = f"./uploads/{file.filename}"
        os.makedirs("./uploads", exist_ok=True)
        
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        file_size = len(content)
        
        doc_id, chunks = kb_service.process_document(file_path, file.filename)
        
        db_document = Document(
            doc_id=doc_id,
            filename=file.filename,
            file_path=file_path,
            chunk_count=chunks,
            file_size=file_size
        )
        db.add(db_document)
        db.commit()
        db.refresh(db_document)
        
        return {
            "message": "Document uploaded and processed successfully",
            "document_id": doc_id,
            "chunks": chunks,
            "database_id": db_document.id
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chat")
async def chat(request: ChatRequest, db: Session = Depends(get_db)):
    try:
        workflow_id = request.workflow_id
        
        if request.workflow and request.workflow.get('nodes'):
            if workflow_id:
                workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
                if workflow:
                    workflow.nodes = request.workflow.get('nodes', [])
                    workflow.edges = request.workflow.get('edges', [])
                    workflow.updated_at = datetime.utcnow()
                    db.commit()
            else:
                workflow = Workflow(
                    name=f"Workflow {datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
                    description="Auto-saved workflow",
                    nodes=request.workflow.get('nodes', []),
                    edges=request.workflow.get('edges', [])
                )
                db.add(workflow)
                db.commit()
                db.refresh(workflow)
                workflow_id = workflow.id
        
        response = await workflow_executor.execute(
            query=request.query,
            workflow=request.workflow
        )
        
        chat_log = ChatLog(
            workflow_id=workflow_id,
            query=request.query,
            response=response
        )
        db.add(chat_log)
        db.commit()
        
        return {
            "response": response,
            "workflow_id": workflow_id
        }
    except Exception as e:
        print(f"Error in chat endpoint: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/documents")
async def list_documents(db: Session = Depends(get_db)):
    try:
        documents = db.query(Document).all()
        return {
            "documents": [
                {
                    "id": doc.id,
                    "doc_id": doc.doc_id,
                    "filename": doc.filename,
                    "upload_date": doc.upload_date.isoformat(),
                    "chunk_count": doc.chunk_count,
                    "file_size": doc.file_size
                }
                for doc in documents
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/documents/{doc_id}")
async def delete_document(doc_id: str, db: Session = Depends(get_db)):
    try:
        document = db.query(Document).filter(Document.doc_id == doc_id).first()
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")
        
        kb_service.delete_document(doc_id)
        
        db.delete(document)
        db.commit()
        
        return {"message": "Document deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/workflows")
async def create_workflow(workflow: WorkflowCreate, db: Session = Depends(get_db)):
    try:
        db_workflow = Workflow(
            name=workflow.name,
            description=workflow.description,
            nodes=workflow.nodes,
            edges=workflow.edges
        )
        db.add(db_workflow)
        db.commit()
        db.refresh(db_workflow)
        
        return {
            "message": "Workflow created successfully",
            "workflow_id": db_workflow.id
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/workflows")
async def list_workflows(db: Session = Depends(get_db)):
    try:
        workflows = db.query(Workflow).order_by(Workflow.created_at.desc()).all()
        return {
            "workflows": [
                {
                    "id": wf.id,
                    "name": wf.name,
                    "description": wf.description,
                    "created_at": wf.created_at.isoformat(),
                    "updated_at": wf.updated_at.isoformat()
                }
                for wf in workflows
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/workflows/{workflow_id}")
async def get_workflow(workflow_id: int, db: Session = Depends(get_db)):
    try:
        workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
        if not workflow:
            raise HTTPException(status_code=404, detail="Workflow not found")
        
        return {
            "id": workflow.id,
            "name": workflow.name,
            "description": workflow.description,
            "nodes": workflow.nodes,
            "edges": workflow.edges,
            "created_at": workflow.created_at.isoformat(),
            "updated_at": workflow.updated_at.isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/chat-logs")
async def get_chat_logs(limit: int = 50, db: Session = Depends(get_db)):
    try:
        logs = db.query(ChatLog).order_by(ChatLog.timestamp.desc()).limit(limit).all()
        return {
            "logs": [
                {
                    "id": log.id,
                    "query": log.query,
                    "response": log.response,
                    "timestamp": log.timestamp.isoformat(),
                    "workflow_id": log.workflow_id
                }
                for log in logs
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)







# from fastapi import FastAPI, UploadFile, File, HTTPException
# from fastapi.middleware.cors import CORSMiddleware
# from pydantic import BaseModel
# from typing import List, Dict, Any, Optional
# import os
# from dotenv import load_dotenv

# from services.knowledge_base import KnowledgeBaseService
# from services.llm_service import LLMService
# from services.workflow_executor import WorkflowExecutor

# load_dotenv()

# app = FastAPI(title="GenAI Workflow Builder API")

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:3000"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# kb_service = KnowledgeBaseService()
# llm_service = LLMService()
# workflow_executor = WorkflowExecutor(kb_service, llm_service)

# class ChatRequest(BaseModel):
#     query: str
#     workflow: Dict[str, Any]

# class DocumentUploadResponse(BaseModel):
#     message: str
#     document_id: str
#     chunks: int

# @app.get("/")
# async def root():
#     return {
#         "message": "GenAI Workflow Builder API",
#         "status": "running",
#         "version": "1.0.0"
#     }

# @app.post("/api/upload-document")
# async def upload_document(file: UploadFile = File(...)):
#     try:
#         file_path = f"./uploads/{file.filename}"
#         os.makedirs("./uploads", exist_ok=True)
        
#         with open(file_path, "wb") as f:
#             content = await file.read()
#             f.write(content)
        
#         doc_id, chunks = kb_service.process_document(file_path, file.filename)
        
#         return DocumentUploadResponse(
#             message="Document uploaded and processed successfully",
#             document_id=doc_id,
#             chunks=chunks
#         )
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

# @app.post("/api/chat")
# async def chat(request: ChatRequest):
#     try:
#         response = await workflow_executor.execute(
#             query=request.query,
#             workflow=request.workflow
#         )
#         return {"response": response}
#     except Exception as e:
#         print(f"Error in chat endpoint: {str(e)}")
#         raise HTTPException(status_code=500, detail=str(e))

# @app.get("/api/documents")
# async def list_documents():
#     try:
#         documents = kb_service.list_documents()
#         return {"documents": documents}
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run(app, host="0.0.0.0", port=8000)


# from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
# from fastapi.middleware.cors import CORSMiddleware
# from pydantic import BaseModel
# from typing import List, Dict, Any, Optional
# from sqlalchemy.orm import Session
# from datetime import datetime
# import os
# from dotenv import load_dotenv

# from database import get_db, engine
# from models import Base, Document, Workflow, ChatLog
# from services.knowledge_base import KnowledgeBaseService
# from services.llm_service import LLMService
# from services.workflow_executor import WorkflowExecutor

# load_dotenv()

# # Create tables on startup
# Base.metadata.create_all(bind=engine)

# app = FastAPI(title="GenAI Workflow Builder API")

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:3000"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# kb_service = KnowledgeBaseService()
# llm_service = LLMService()
# workflow_executor = WorkflowExecutor(kb_service, llm_service)

# # Pydantic models
# class ChatRequest(BaseModel):
#     query: str
#     workflow: Dict[str, Any]
#     workflow_id: Optional[int] = None

# class WorkflowCreate(BaseModel):
#     name: str
#     description: Optional[str] = None
#     nodes: List[Dict]
#     edges: List[Dict]

# class WorkflowUpdate(BaseModel):
#     name: Optional[str] = None
#     description: Optional[str] = None
#     nodes: Optional[List[Dict]] = None
#     edges: Optional[List[Dict]] = None

# @app.get("/")
# async def root():
#     return {
#         "message": "GenAI Workflow Builder API",
#         "status": "running",
#         "version": "1.0.0",
#         "database": "Connected"
#     }

# @app.post("/api/upload-document")
# async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
#     try:
#         file_path = f"./uploads/{file.filename}"
#         os.makedirs("./uploads", exist_ok=True)
        
#         # Save file
#         with open(file_path, "wb") as f:
#             content = await file.read()
#             f.write(content)
        
#         file_size = len(content)
        
#         # Process document
#         doc_id, chunks = kb_service.process_document(file_path, file.filename)
        
#         # Save to database
#         db_document = Document(
#             doc_id=doc_id,
#             filename=file.filename,
#             file_path=file_path,
#             chunk_count=chunks,
#             file_size=file_size
#         )
#         db.add(db_document)
#         db.commit()
#         db.refresh(db_document)
        
#         return {
#             "message": "Document uploaded and processed successfully",
#             "document_id": doc_id,
#             "chunks": chunks,
#             "database_id": db_document.id
#         }
#     except Exception as e:
#         db.rollback()
#         raise HTTPException(status_code=500, detail=str(e))

# @app.post("/api/chat")
# async def chat(request: ChatRequest, db: Session = Depends(get_db)):
#     try:
#         # Execute workflow
#         response = await workflow_executor.execute(
#             query=request.query,
#             workflow=request.workflow
#         )
        
#         # Save chat log to database
#         chat_log = ChatLog(
#             workflow_id=request.workflow_id,
#             query=request.query,
#             response=response
#         )
#         db.add(chat_log)
#         db.commit()
        
#         return {"response": response}
#     except Exception as e:
#         print(f"Error in chat endpoint: {str(e)}")
#         raise HTTPException(status_code=500, detail=str(e))

# @app.get("/api/documents")
# async def list_documents(db: Session = Depends(get_db)):
#     try:
#         documents = db.query(Document).all()
#         return {
#             "documents": [
#                 {
#                     "id": doc.id,
#                     "doc_id": doc.doc_id,
#                     "filename": doc.filename,
#                     "upload_date": doc.upload_date.isoformat(),
#                     "chunk_count": doc.chunk_count,
#                     "file_size": doc.file_size
#                 }
#                 for doc in documents
#             ]
#         }
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

# @app.delete("/api/documents/{doc_id}")
# async def delete_document(doc_id: str, db: Session = Depends(get_db)):
#     try:
#         document = db.query(Document).filter(Document.doc_id == doc_id).first()
#         if not document:
#             raise HTTPException(status_code=404, detail="Document not found")
        
#         # Delete from knowledge base
#         kb_service.delete_document(doc_id)
        
#         # Delete from database
#         db.delete(document)
#         db.commit()
        
#         return {"message": "Document deleted successfully"}
#     except HTTPException:
#         raise
#     except Exception as e:
#         db.rollback()
#         raise HTTPException(status_code=500, detail=str(e))

# # Workflow endpoints
# @app.post("/api/workflows")
# async def create_workflow(workflow: WorkflowCreate, db: Session = Depends(get_db)):
#     try:
#         db_workflow = Workflow(
#             name=workflow.name,
#             description=workflow.description,
#             nodes=workflow.nodes,
#             edges=workflow.edges
#         )
#         db.add(db_workflow)
#         db.commit()
#         db.refresh(db_workflow)
        
#         return {
#             "message": "Workflow created successfully",
#             "workflow_id": db_workflow.id
#         }
#     except Exception as e:
#         db.rollback()
#         raise HTTPException(status_code=500, detail=str(e))

# @app.get("/api/workflows")
# async def list_workflows(db: Session = Depends(get_db)):
#     try:
#         workflows = db.query(Workflow).all()
#         return {
#             "workflows": [
#                 {
#                     "id": wf.id,
#                     "name": wf.name,
#                     "description": wf.description,
#                     "created_at": wf.created_at.isoformat(),
#                     "updated_at": wf.updated_at.isoformat()
#                 }
#                 for wf in workflows
#             ]
#         }
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

# @app.get("/api/workflows/{workflow_id}")
# async def get_workflow(workflow_id: int, db: Session = Depends(get_db)):
#     try:
#         workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
#         if not workflow:
#             raise HTTPException(status_code=404, detail="Workflow not found")
        
#         return {
#             "id": workflow.id,
#             "name": workflow.name,
#             "description": workflow.description,
#             "nodes": workflow.nodes,
#             "edges": workflow.edges,
#             "created_at": workflow.created_at.isoformat(),
#             "updated_at": workflow.updated_at.isoformat()
#         }
#     except HTTPException:
#         raise
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

# @app.get("/api/chat-logs")
# async def get_chat_logs(limit: int = 50, db: Session = Depends(get_db)):
#     try:
#         logs = db.query(ChatLog).order_by(ChatLog.timestamp.desc()).limit(limit).all()
#         return {
#             "logs": [
#                 {
#                     "id": log.id,
#                     "query": log.query,
#                     "response": log.response,
#                     "timestamp": log.timestamp.isoformat(),
#                     "workflow_id": log.workflow_id
#                 }
#                 for log in logs
#             ]
#         }
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run(app, host="0.0.0.0", port=8000)




# from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
# from fastapi.middleware.cors import CORSMiddleware
# from pydantic import BaseModel
# from typing import List, Dict, Any, Optional
# from sqlalchemy.orm import Session
# from datetime import datetime
# import os
# from dotenv import load_dotenv

# from database import get_db, engine
# from models import Base, Document, Workflow, ChatLog
# from services.knowledge_base import KnowledgeBaseService
# from services.llm_service import LLMService
# from services.workflow_executor import WorkflowExecutor

# load_dotenv()

# # Create tables on startup
# Base.metadata.create_all(bind=engine)

# app = FastAPI(title="GenAI Workflow Builder API")

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:3000"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# kb_service = KnowledgeBaseService()
# llm_service = LLMService()
# workflow_executor = WorkflowExecutor(kb_service, llm_service)

# # Pydantic models
# class ChatRequest(BaseModel):
#     query: str
#     workflow: Dict[str, Any]
#     workflow_id: Optional[int] = None

# class WorkflowCreate(BaseModel):
#     name: str
#     description: Optional[str] = None
#     nodes: List[Dict]
#     edges: List[Dict]

# class WorkflowUpdate(BaseModel):
#     name: Optional[str] = None
#     description: Optional[str] = None
#     nodes: Optional[List[Dict]] = None
#     edges: Optional[List[Dict]] = None

# @app.get("/")
# async def root():
#     return {
#         "message": "GenAI Workflow Builder API",
#         "status": "running",
#         "version": "1.0.0",
#         "database": "Connected"
#     }

# @app.post("/api/upload-document")
# async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
#     try:
#         file_path = f"./uploads/{file.filename}"
#         os.makedirs("./uploads", exist_ok=True)
        
#         # Save file
#         with open(file_path, "wb") as f:
#             content = await file.read()
#             f.write(content)
        
#         file_size = len(content)
        
#         # Process document
#         doc_id, chunks = kb_service.process_document(file_path, file.filename)
        
#         # Save to database
#         db_document = Document(
#             doc_id=doc_id,
#             filename=file.filename,
#             file_path=file_path,
#             chunk_count=chunks,
#             file_size=file_size
#         )
#         db.add(db_document)
#         db.commit()
#         db.refresh(db_document)
        
#         return {
#             "message": "Document uploaded and processed successfully",
#             "document_id": doc_id,
#             "chunks": chunks,
#             "database_id": db_document.id
#         }
#     except Exception as e:
#         db.rollback()
#         raise HTTPException(status_code=500, detail=str(e))

# @app.post("/api/chat")
# async def chat(request: ChatRequest, db: Session = Depends(get_db)):
#     try:
#         # Auto-save or update workflow if it has nodes
#         workflow_id = request.workflow_id
        
#         if request.workflow and request.workflow.get('nodes'):
#             # Check if workflow already exists
#             if workflow_id:
#                 workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
#                 if workflow:
#                     # Update existing workflow
#                     workflow.nodes = request.workflow.get('nodes', [])
#                     workflow.edges = request.workflow.get('edges', [])
#                     workflow.updated_at = datetime.utcnow()
#                     db.commit()
#             else:
#                 # Create new workflow
#                 workflow = Workflow(
#                     name=f"Workflow {datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
#                     description="Auto-saved workflow",
#                     nodes=request.workflow.get('nodes', []),
#                     edges=request.workflow.get('edges', [])
#                 )
#                 db.add(workflow)
#                 db.commit()
#                 db.refresh(workflow)
#                 workflow_id = workflow.id
        
#         # Execute workflow
#         response = await workflow_executor.execute(
#             query=request.query,
#             workflow=request.workflow
#         )
        
#         # Save chat log with workflow_id
#         chat_log = ChatLog(
#             workflow_id=workflow_id,
#             query=request.query,
#             response=response
#         )
#         db.add(chat_log)
#         db.commit()
        
#         return {
#             "response": response,
#             "workflow_id": workflow_id
#         }
#     except Exception as e:
#         print(f"Error in chat endpoint: {str(e)}")
#         db.rollback()
#         raise HTTPException(status_code=500, detail=str(e))

# @app.get("/api/documents")
# async def list_documents(db: Session = Depends(get_db)):
#     try:
#         documents = db.query(Document).all()
#         return {
#             "documents": [
#                 {
#                     "id": doc.id,
#                     "doc_id": doc.doc_id,
#                     "filename": doc.filename,
#                     "upload_date": doc.upload_date.isoformat(),
#                     "chunk_count": doc.chunk_count,
#                     "file_size": doc.file_size
#                 }
#                 for doc in documents
#             ]
#         }
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

# @app.delete("/api/documents/{doc_id}")
# async def delete_document(doc_id: str, db: Session = Depends(get_db)):
#     try:
#         document = db.query(Document).filter(Document.doc_id == doc_id).first()
#         if not document:
#             raise HTTPException(status_code=404, detail="Document not found")
        
#         # Delete from knowledge base
#         kb_service.delete_document(doc_id)
        
#         # Delete from database
#         db.delete(document)
#         db.commit()
        
#         return {"message": "Document deleted successfully"}
#     except HTTPException:
#         raise
#     except Exception as e:
#         db.rollback()
#         raise HTTPException(status_code=500, detail=str(e))

# # Workflow endpoints
# @app.post("/api/workflows")
# async def create_workflow(workflow: WorkflowCreate, db: Session = Depends(get_db)):
#     try:
#         db_workflow = Workflow(
#             name=workflow.name,
#             description=workflow.description,
#             nodes=workflow.nodes,
#             edges=workflow.edges
#         )
#         db.add(db_workflow)
#         db.commit()
#         db.refresh(db_workflow)
        
#         return {
#             "message": "Workflow created successfully",
#             "workflow_id": db_workflow.id
#         }
#     except Exception as e:
#         db.rollback()
#         raise HTTPException(status_code=500, detail=str(e))

# @app.get("/api/workflows")
# async def list_workflows(db: Session = Depends(get_db)):
#     try:
#         workflows = db.query(Workflow).all()
#         return {
#             "workflows": [
#                 {
#                     "id": wf.id,
#                     "name": wf.name,
#                     "description": wf.description,
#                     "created_at": wf.created_at.isoformat(),
#                     "updated_at": wf.updated_at.isoformat()
#                 }
#                 for wf in workflows
#             ]
#         }
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

# @app.get("/api/workflows/{workflow_id}")
# async def get_workflow(workflow_id: int, db: Session = Depends(get_db)):
#     try:
#         workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
#         if not workflow:
#             raise HTTPException(status_code=404, detail="Workflow not found")
        
#         return {
#             "id": workflow.id,
#             "name": workflow.name,
#             "description": workflow.description,
#             "nodes": workflow.nodes,
#             "edges": workflow.edges,
#             "created_at": workflow.created_at.isoformat(),
#             "updated_at": workflow.updated_at.isoformat()
#         }
#     except HTTPException:
#         raise
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

# @app.get("/api/chat-logs")
# async def get_chat_logs(limit: int = 50, db: Session = Depends(get_db)):
#     try:
#         logs = db.query(ChatLog).order_by(ChatLog.timestamp.desc()).limit(limit).all()
#         return {
#             "logs": [
#                 {
#                     "id": log.id,
#                     "query": log.query,
#                     "response": log.response,
#                     "timestamp": log.timestamp.isoformat(),
#                     "workflow_id": log.workflow_id
#                 }
#                 for log in logs
#             ]
#         }
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run(app, host="0.0.0.0", port=8000)