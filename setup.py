from sqlalchemy.orm import sessionmaker
from datetime import datetime
from models import init_db, Scholarship, ScholarshipType, ScholarshipFunding, ProgramLocation, RequiredDocument

# Initialize database and create session
engine = init_db()
Session = sessionmaker(bind=engine)
session = Session()

# Create a new scholarship
new_scholarship = Scholarship(
    title="Full Stack Development Bootcamp",
    program_name="Tech Scholars 2024",
    type=ScholarshipType.ONLINE,
    post_date=datetime.utcnow(),
    academic_year="2024-2025",
    scholarships_available=50
)

# Add funding details
funding = ScholarshipFunding(
    primary_funder="Tech Foundation",
    funding_type="Full Coverage",
    amount=5000.00,
    currency="USD",
    frequency="One-time"
)
new_scholarship.funding.append(funding)

# Add location
location = ProgramLocation(
    country="United States",
    city="San Francisco",
    institution="Tech Academy",
    is_host=True
)
new_scholarship.locations.append(location)

# Add required documents
document = RequiredDocument(
    document_name="CV",
    document_type="PDF",
    is_mandatory=True,
    special_instructions="Maximum 2 pages"
)
new_scholarship.required_documents.append(document)

# Save to database
session.add(new_scholarship)
session.commit()

# Query example
scholarships = session.query(Scholarship)\
    .filter(Scholarship.type == ScholarshipType.ONLINE)\
    .all()

for scholarship in scholarships:
    print(f"Title: {scholarship.title}")
    for doc in scholarship.required_documents:
        print(f"Required document: {doc.document_name}")