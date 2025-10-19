from database import engine, Base
from models import Document, DocumentChunk, Workflow, ChatLog

def create_tables():
    """Create all tables in the database"""
    try:
        Base.metadata.create_all(bind=engine)
        print("Database tables created successfully!")
        print("Tables created:")
        print("  - documents")
        print("  - document_chunks")
        print("  - workflows")
        print("  - chat_logs")
    except Exception as e:
        print(f"Error creating tables: {str(e)}")

if __name__ == "__main__":
    create_tables()