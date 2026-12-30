
from app.db.session import engine, Base
from app.db.models import Document, DocumentChunk

def initialize_database():

    with engine.begin() as connection:
        connection.exec_driver_sql(
            "CREATE EXTENSION IF NOT EXISTS vector"
        )

    Base.metadata.create_all(bind=engine)

    print("Database tables created successfully!")

if __name__ == "__main__":
    initialize_database()