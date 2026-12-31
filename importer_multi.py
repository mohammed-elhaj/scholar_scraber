import json
import os
from copy import deepcopy
from pathlib import Path

def create_program_specific_json(scholarship_data, program_type):
    """
    Creates a program-specific version of the scholarship data.
    Removes other program types' information and keeps only the specified program type.
    """
    # Create a deep copy to avoid modifying the original data
    program_data = deepcopy(scholarship_data)
    
    # Clean duration information
    if 'duration' in program_data['scholarship']['basic_info']:
        duration = program_data['scholarship']['basic_info']['duration']
        program_specific_duration = duration[program_type]
        # Keep only the relevant program duration and general info
        program_data['scholarship']['basic_info']['duration'] = {
            program_type: program_specific_duration,
            'general_info': duration.get('general_info', '')
        }
    
    # Clean scholarships available information
    if 'scholarships_available' in program_data['scholarship']['basic_info']:
        scholarships = program_data['scholarship']['basic_info']['scholarships_available']
        if 'per_program' in scholarships:
            program_data['scholarship']['basic_info']['scholarships_available']['per_program'] = {
                program_type: scholarships['per_program'].get(program_type, '')
            }
    
    # Clean monthly allowance information
    if 'monthly_allowance' in program_data['scholarship']['benefits']['financial_coverage']:
        allowance = program_data['scholarship']['benefits']['financial_coverage']['monthly_allowance']
        program_data['scholarship']['benefits']['financial_coverage']['monthly_allowance'] = {
            program_type: allowance.get(program_type, ''),
            'payment_schedule': allowance.get('payment_schedule', ''),
            'conditions': allowance.get('conditions', [])
        }
    
    # Clean minimum GPA requirements
    if 'academic' in program_data['scholarship']['eligibility']:
        gpa_info = program_data['scholarship']['eligibility']['academic'].get('minimum_gpa', {})
        if gpa_info:
            program_data['scholarship']['eligibility']['academic']['minimum_gpa'] = {
                program_type: gpa_info.get(program_type, ''),
                'scale': gpa_info.get('scale', '')
            }
    
    # Clean age requirements
    if 'age' in program_data['scholarship']['eligibility']:
        age_info = program_data['scholarship']['eligibility']['age']
        if 'minimum' in age_info:
            program_data['scholarship']['eligibility']['age']['minimum'] = {
                program_type: age_info['minimum'].get(program_type, '')
            }
        if 'maximum' in age_info:
            program_data['scholarship']['eligibility']['age']['maximum'] = {
                program_type: age_info['maximum'].get(program_type, '')
            }
    
    # Clean required documents
    if 'required_documents' in program_data['scholarship']['application']:
        program_specific_docs = program_data['scholarship']['application']['required_documents'].get('program_specific', {})
        program_data['scholarship']['application']['required_documents']['program_specific'] = {
            program_type: program_specific_docs.get(program_type, [])
        }
    
    return program_data

def process_scholarship_files(input_folder):
    """
    Process all JSON files in the input folder and create program-specific files.
    """
    input_path = Path(input_folder)
    output_base = input_path.parent / 'processed_scholarships'
    
    # Create program-specific output folders
    program_folders = ['undergraduate', 'masters', 'phd']
    for folder in program_folders:
        (output_base / folder).mkdir(parents=True, exist_ok=True)
    
    # Process each JSON file
    for json_file in input_path.glob('*.json'):
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Check which programs are offered
            programs_offered = []
            
            # Check duration field for offered programs
            duration = data['scholarship']['basic_info'].get('duration', {})
            for program_type in program_folders:
                if program_type in duration and any(
                    duration[program_type].get(field) 
                    for field in ['years', 'semesters', 'details']
                ):
                    programs_offered.append(program_type)
            
            # If more than one program is offered, create separate files
            if len(programs_offered) > 1:
                base_filename = json_file.stem
                
                for program_type in programs_offered:
                    program_data = create_program_specific_json(data, program_type)
                    
                    # Create output filename
                    output_filename = f"{base_filename}_{program_type}.json"
                    output_path = output_base / program_type / output_filename
                    
                    # Save the program-specific JSON file
                    with open(output_path, 'w', encoding='utf-8') as f:
                        json.dump(program_data, f, indent=2, ensure_ascii=False)
                        
                print(f"Processed {json_file.name} into {len(programs_offered)} program-specific files")
            
        except Exception as e:
            print(f"Error processing {json_file.name}: {str(e)}")

# Example usage
if __name__ == "__main__":
    import sys

    # Usage: python importer_multi.py [folder of scholarship JSON files]
    input_folder = sys.argv[1] if len(sys.argv) > 1 else "scholarships/Bachelor-Master-Phd-Scholarships"
    process_scholarship_files(input_folder)