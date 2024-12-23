from flask import Flask, jsonify, abort
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, joinedload
from models import * # Assuming previous models are in models.py
import logging

app = Flask(__name__)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Database setup
engine = create_engine('sqlite:///scholarships.db')
Session = sessionmaker(bind=engine)

def get_db_session():
    """Create and return a new database session."""
    session = Session()
    try:
        yield session
    finally:
        session.close()

def serialize_scholarship_basic(scholarship):
    """Serialize basic scholarship information."""
    return {
        'id': scholarship.scholarship_id,
        'title': scholarship.title,
        'program_name': scholarship.program_name,
        'type': scholarship.type.value if scholarship.type else None,
        'academic_year': scholarship.academic_year,
        'application_end': scholarship.application_end.isoformat() if scholarship.application_end else None,
        'scholarships_available': scholarship.scholarships_available
    }

def serialize_scholarship_detailed(scholarship):
    """Serialize detailed scholarship information including related data."""
    funding_info = [
        {
            'primary_funder': f.primary_funder,
            'funding_type': f.funding_type,
            'amount': f.amount,
            'currency': f.currency,
            'frequency': f.frequency,
            'coverage_details': f.coverage_details
        } for f in scholarship.funding
    ]

    locations = [
        {
            'country': loc.country,
            'city': loc.city,
            'institution': loc.institution,
            'is_host': loc.is_host,
            'campus_details': loc.campus_details
        } for loc in scholarship.locations
    ]

    degree_levels = [
        {
            'level_name': level.level_name,
            'duration_years': level.duration_years,
            'duration_semesters': level.duration_semesters,
            'duration_details': level.duration_details,
            'degree_type': level.degree_type,
            'awarding_institution': level.awarding_institution
        } for level in scholarship.degree_levels
    ]

    study_fields = [
        {
            'subject_area': field.subject_area,
            'specialization': field.specialization,
            'research_area': field.research_area,
            'restrictions': field.restrictions
        } for field in scholarship.study_fields
    ]

    required_documents = [
        {
            'document_name': doc.document_name,
            'document_type': doc.document_type,
            'is_mandatory': doc.is_mandatory,
            'special_instructions': doc.special_instructions,
            'degree_level': doc.degree_level
        } for doc in scholarship.required_documents
    ]

    benefits = [
        {
            'benefit_type': benefit.benefit_type,
            'amount': benefit.amount,
            'currency': benefit.currency,
            'frequency': benefit.frequency,
            'coverage_details': benefit.coverage_details,
            'eligibility_conditions': benefit.eligibility_conditions
        } for benefit in scholarship.benefits
    ]

    eligibility_criteria = [
        {
            'criteria_type': criteria.criteria_type,
            'requirement': criteria.requirement,
            'details': criteria.details,
            'minimum_value': criteria.minimum_value,
            'maximum_value': criteria.maximum_value,
            'is_mandatory': criteria.is_mandatory
        } for criteria in scholarship.eligibility_criteria
    ]

    contact_info = [
        {
            'department': contact.department,
            'email': contact.email,
            'phone': contact.phone,
            'website': contact.website,
            'office_hours': contact.office_hours,
            'contact_type': contact.contact_type,
            'social_media_links': contact.social_media_links
        } for contact in scholarship.contact_info
    ]

    return {
        'basic_info': serialize_scholarship_basic(scholarship),
        'funding': funding_info,
        'locations': locations,
        'degree_levels': degree_levels,
        'study_fields': study_fields,
        'required_documents': required_documents,
        'benefits': benefits,
        'eligibility_criteria': eligibility_criteria,
        'contact_info': contact_info,
        'created_at': scholarship.created_at.isoformat() if scholarship.created_at else None,
        'updated_at': scholarship.updated_at.isoformat() if scholarship.updated_at else None
    }

@app.route('/api/scholarship-types', methods=['GET'])
def get_scholarship_types():
    """Get all available scholarship types."""
    try:
        types = [type_enum.value for type_enum in ScholarshipType]
        return jsonify({
            'success': True,
            'types': types
        })
    except Exception as e:
        logger.error(f"Error fetching scholarship types: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500

@app.route('/api/scholarships/<string:type_name>', methods=['GET'])
def get_scholarships_by_type(type_name):
    """Get all scholarships of a specific type."""
    try:
        # Convert type name to enum
        try:
            scholarship_type = ScholarshipType[type_name.upper()]
        except KeyError:
            return jsonify({
                'success': False,
                'error': f'Invalid scholarship type: {type_name}'
            }), 400

        session = next(get_db_session())
        scholarships = session.query(Scholarship)\
            .filter(Scholarship.type == scholarship_type)\
            .all()

        scholarships_list = [serialize_scholarship_basic(s) for s in scholarships]
        
        return jsonify({
            'success': True,
            'type': type_name,
            'count': len(scholarships_list),
            'scholarships': scholarships_list
        })
    except Exception as e:
        logger.error(f"Error fetching scholarships of type {type_name}: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500

@app.route('/api/scholarship/<int:scholarship_id>', methods=['GET'])
def get_scholarship_details(scholarship_id):
    """Get detailed information about a specific scholarship."""
    try:
        session = next(get_db_session())
        scholarship = session.query(Scholarship)\
            .options(
                joinedload(Scholarship.funding),
                joinedload(Scholarship.locations),
                joinedload(Scholarship.degree_levels),
                joinedload(Scholarship.study_fields),
                joinedload(Scholarship.required_documents),
                joinedload(Scholarship.benefits),
                joinedload(Scholarship.eligibility_criteria),
                joinedload(Scholarship.contact_info)
            )\
            .filter(Scholarship.scholarship_id == scholarship_id)\
            .first()

        if not scholarship:
            return jsonify({
                'success': False,
                'error': 'Scholarship not found'
            }), 404

        return jsonify({
            'success': True,
            'scholarship': serialize_scholarship_detailed(scholarship)
        })
    except Exception as e:
        logger.error(f"Error fetching scholarship details for ID {scholarship_id}: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500

if __name__ == '__main__':
    app.run(debug=True)