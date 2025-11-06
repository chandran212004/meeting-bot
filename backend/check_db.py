from database import SessionLocal, engine
from models import Meeting, Transcript, Summary, Base
import sqlalchemy

# Check if database and tables exist
try:
    # Create tables if they don't exist
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables created/verified")
    
    # Test database connection
    db = SessionLocal()
    
    # Check if we can query the meetings table
    meetings = db.query(Meeting).all()
    print(f"✅ Database connection working. Found {len(meetings)} meetings")
    
    # Check table structure
    inspector = sqlalchemy.inspect(engine)
    tables = inspector.get_table_names()
    print(f"📊 Tables in database: {tables}")
    
    for table in tables:
        columns = inspector.get_columns(table)
        print(f"📋 {table} columns: {[col['name'] for col in columns]}")
    
    db.close()
    
except Exception as e:
    print(f"❌ Database error: {e}")
    import traceback
    traceback.print_exc()
