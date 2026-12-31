import json
import os
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from models import * # Assuming previous models are in models.py
from datetime import datetime
import logging

class ScholarshipImporter:
    def __init__(self, db_path='sqlite:///scholarships.db'):
        # Initialize logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('scholarship_import.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
        # Initialize database connection
        self.engine = create_engine(db_path)
        Session = sessionmaker(bind=self.engine)
        self.session = Session()
        
        # Initialize counters
        self.processed_files = 0
        self.successful_imports = 0
        self.failed_imports = 0
        
    def process_folder(self, folder_path, scholarship_type):
        """Process all JSON files in the specified folder."""
        try:
            scholarship_type = ScholarshipType[scholarship_type.upper()]
        except KeyError:
            self.logger.error(f"Invalid scholarship type: {scholarship_type}")
            return
            
        self.logger.info(f"Starting import process for {scholarship_type.value} scholarships from {folder_path}")
        
        for filename in os.listdir(folder_path):
            if filename.endswith('.json'):
                file_path = os.path.join(folder_path, filename)
                self.process_file(file_path, scholarship_type)
                
        self.log_summary()

    def process_file(self, file_path, scholarship_type):
        """Process a single JSON file."""
        self.processed_files += 1
        self.logger.info(f"Processing file: {file_path}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                data = json.load(file)
                
            # Extract scholarship data from JSON structure
            scholarship_data = data.get('scholarship', {})
            basic_info = scholarship_data.get('basic_info', {})
            program_details = scholarship_data.get('program_details', {})
            benefits = scholarship_data.get('benefits', {})
            eligibility = scholarship_data.get('eligibility', {})
            application = scholarship_data.get('application', {})
            metadata = scholarship_data.get('metadata', {})
            
            # Create scholarship record
            scholarship = self.create_scholarship(basic_info, program_details, scholarship_type)
            if not scholarship:
                return
                
            # Add related data
            self.add_funding(scholarship, basic_info.get('funding_type', {}))
            self.add_locations(scholarship, basic_info.get('host_countries', []), program_details.get('study_locations', []))
            self.add_degree_levels(scholarship, basic_info.get('degree_levels', []), basic_info.get('duration', {}))
            self.add_study_fields(scholarship, program_details.get('fields_of_study', {}))
            self.add_required_documents(scholarship, application.get('required_documents', {}))
            self.add_benefits(scholarship, benefits.get('financial_coverage', {}))
            self.add_eligibility_criteria(scholarship, eligibility)
            self.add_contact_info(scholarship, metadata.get('contact_information', {}))
            
            # Commit the transaction
            self.session.commit()
            self.successful_imports += 1
            self.logger.info(f"Successfully imported scholarship from {file_path}")
            
        except json.JSONDecodeError:
            self.failed_imports += 1
            self.logger.error(f"Invalid JSON format in file: {file_path}")
        except Exception as e:
            self.failed_imports += 1
            self.logger.error(f"Error processing file {file_path}: {str(e)}")
            self.session.rollback()

    def create_scholarship(self, basic_info, program_details, scholarship_type):
        """Create main scholarship record."""
        try:
            scholarship = Scholarship(
                title=basic_info.get('title', ''),
                program_name=basic_info.get('program_name', ''),
                post_date=self.parse_date(basic_info.get('post_date')),
                author=basic_info.get('author', ''),
                academic_year=basic_info.get('academic_year', ''),
                description=program_details.get('description', ''),
                scholarships_available=basic_info.get('scholarships_available', {}).get('total', 0),
                application_start=self.parse_date(basic_info.get('application_timeline', {}).get('opening_date')),
                application_end=self.parse_date(basic_info.get('application_timeline', {}).get('closing_date')),
                decision_date=self.parse_date(basic_info.get('application_timeline', {}).get('decision_date')),
                program_start=self.parse_date(basic_info.get('application_timeline', {}).get('program_start_date')),
                type=scholarship_type
            )
            self.session.add(scholarship)
            self.session.flush()
            return scholarship
        except Exception as e:
            self.logger.error(f"Error creating scholarship record: {str(e)}")
            return None

    def add_funding(self, scholarship, funding_data):
        """Add funding information."""
        if not funding_data:
            return
            
        funding = ScholarshipFunding(
            scholarship_id=scholarship.scholarship_id,
            primary_funder=funding_data.get('type', ''),
            funding_type=funding_data.get('details', ''),
            coverage_details=', '.join(funding_data.get('coverage_options', []))
        )
        self.session.add(funding)

    def add_locations(self, scholarship, host_countries, study_locations):
        """Add location information."""
        for location in study_locations:
            prog_location = ProgramLocation(
                scholarship_id=scholarship.scholarship_id,
                country=location,
                is_host=location in host_countries
            )
            self.session.add(prog_location)

    def add_degree_levels(self, scholarship, degree_levels, duration):
        """Add degree level information."""
        for level in degree_levels:
            level_duration = duration.get(level.lower(), {})
            degree_level = DegreeLevel(
                scholarship_id=scholarship.scholarship_id,
                level_name=level,
                duration_years=level_duration.get('years', ''),
                duration_semesters=level_duration.get('semesters', ''),
                duration_details=level_duration.get('details', '')
            )
            self.session.add(degree_level)

    def add_study_fields(self, scholarship, fields_data):
        """Add study field information."""
        for subject in fields_data.get('subjects', []):
            study_field = StudyField(
                scholarship_id=scholarship.scholarship_id,
                subject_area=subject
            )
            self.session.add(study_field)

    def add_required_documents(self, scholarship, documents_data):
        """Add required document information."""
        for doc_type, docs in documents_data.items():
            if isinstance(docs, list):
                for doc in docs:
                    document = RequiredDocument(
                        scholarship_id=scholarship.scholarship_id,
                        document_name=doc,
                        document_type=doc_type
                    )
                    self.session.add(document)

    def add_benefits(self, scholarship, benefits_data):
        """Add benefit information."""
        if benefits_data.get('tuition'):
            benefit = Benefit(
                scholarship_id=scholarship.scholarship_id,
                benefit_type='Tuition',
                coverage_details=benefits_data['tuition'].get('details', '')
            )
            self.session.add(benefit)

    def add_eligibility_criteria(self, scholarship, eligibility_data):
        """Add eligibility criteria."""
        for criteria_type, criteria_data in eligibility_data.items():
            if isinstance(criteria_data, dict):
                criteria = EligibilityCriteria(
                    scholarship_id=scholarship.scholarship_id,
                    criteria_type=criteria_type,
                    details=str(criteria_data)
                )
                self.session.add(criteria)

    def add_contact_info(self, scholarship, contact_data):
        """Add contact information."""
        primary_contact = contact_data.get('primary_contact', {})
        if primary_contact:
            contact = ContactInfo(
                scholarship_id=scholarship.scholarship_id,
                department=primary_contact.get('department', ''),
                email=primary_contact.get('email', ''),
                phone=primary_contact.get('phone', ''),
                website=primary_contact.get('website', ''),
                office_hours=primary_contact.get('office_hours', ''),
                contact_type='Primary'
            )
            self.session.add(contact)

    def parse_date(self, date_str):
        """Parse date string to datetime object."""
        if not date_str:
            return None
        try:
            return datetime.strptime(date_str, '%Y-%m-%d')
        except:
            return None

    def log_summary(self):
        """Log import summary."""
        self.logger.info("\n=== Import Summary ===")
        self.logger.info(f"Total files processed: {self.processed_files}")
        self.logger.info(f"Successful imports: {self.successful_imports}")
        self.logger.info(f"Failed imports: {self.failed_imports}")


if __name__ == "__main__":
    import sys

    # Usage: python importer.py <folder of JSON files> <TYPE>
    # TYPE is a ScholarshipType name, e.g. BACHELOR, MASTER, PHD, CONFERENCE
    if len(sys.argv) != 3:
        sys.exit("Usage: python importer.py <folder> <TYPE>")
    importer = ScholarshipImporter()
    importer.process_folder(sys.argv[1], sys.argv[2])