from database import engine, SessionLocal, Base
import models

# Build the tables inside app.db
Base.metadata.create_all(bind=engine)

db = SessionLocal()

# Add one document
doc = models.Document(filename="test_srs.txt", file_type="txt")
db.add(doc)
db.commit()
db.refresh(doc)

# Add one requirement that belongs to that document
req = models.Requirement(
    document_id=doc.id,
    text="The system shall log in users.",
    position=1,
)
db.add(req)
db.commit()

# Read it back
saved = db.query(models.Requirement).first()
print("Requirement:", saved.text)
print("Belongs to document:", saved.document.filename)

db.close()