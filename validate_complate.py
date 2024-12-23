import json
import os
from typing import Dict, List, Tuple
from collections import defaultdict

def load_schema(file_path: str) -> dict:
    """Load the main schema JSON file."""
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def get_structure(json_obj: dict) -> dict:
    """Extract the structure of a JSON object (keys and value types)."""
    structure = {}
    
    if isinstance(json_obj, dict):
        for key, value in json_obj.items():
            if isinstance(value, (dict, list)):
                structure[key] = get_structure(value)
            else:
                structure[key] = type(value).__name__
    elif isinstance(json_obj, list):
        if json_obj:
            structure = [get_structure(json_obj[0])]
        else:
            structure = []
            
    return structure

def compare_structures(schema_structure: dict, file_structure: dict) -> List[str]:
    """Compare two JSON structures and return a list of differences."""
    differences = []
    
    def compare_dict_structures(schema: dict, file: dict, path: str = ""):
        schema_keys = set(schema.keys())
        file_keys = set(file.keys())
        
        # Check for missing keys
        missing_keys = schema_keys - file_keys
        if missing_keys:
            differences.append(f"Missing keys at {path}: {', '.join(missing_keys)}")
            
        # Check for extra keys
        extra_keys = file_keys - schema_keys
        if extra_keys:
            differences.append(f"Extra keys at {path}: {', '.join(extra_keys)}")
            
        # Compare common keys
        for key in schema_keys & file_keys:
            new_path = f"{path}.{key}" if path else key
            if isinstance(schema[key], dict) and isinstance(file[key], dict):
                compare_dict_structures(schema[key], file[key], new_path)
            elif isinstance(schema[key], list) and isinstance(file[key], list):
                if schema[key] and file[key]:
                    if isinstance(schema[key][0], dict) and isinstance(file[key][0], dict):
                        compare_dict_structures(schema[key][0], file[key][0], f"{new_path}[]")
            elif type(schema[key]) != type(file[key]):
                differences.append(f"Type mismatch at {new_path}: expected {type(schema[key])}, got {type(file[key])}")
    
    compare_dict_structures(schema_structure, file_structure)
    return differences

def validate_files(schema_path: str, root_folder: str) -> Tuple[Dict[str, List[str]], Dict[str, int]]:
    """Validate all JSON files in the root folder and its subfolders."""
    # Load and get structure of the main schema
    schema = load_schema(schema_path)
    schema_structure = get_structure(schema)
    
    # Initialize statistics
    validation_results = defaultdict(list)
    stats = {
        'total_files': 0,
        'valid_files': 0,
        'invalid_files': 0,
        'error_files': 0
    }
    
    # Walk through all subfolders
    for root, _, files in os.walk(root_folder):
        for file in files:
            if file.endswith('.json'):
                file_path = os.path.join(root, file)
                relative_path = os.path.relpath(file_path, root_folder)
                stats['total_files'] += 1
                
                try:
                    # Load and validate file
                    with open(file_path, 'r', encoding='utf-8') as f:
                        file_json = json.load(f)
                    file_structure = get_structure(file_json)
                    
                    # Compare structures
                    differences = compare_structures(schema_structure, file_structure)
                    
                    if differences:
                        validation_results[relative_path].extend(differences)
                        stats['invalid_files'] += 1
                    else:
                        stats['valid_files'] += 1
                        
                except Exception as e:
                    validation_results[relative_path].append(f"Error processing file: {str(e)}")
                    stats['error_files'] += 1
    
    return validation_results, stats

def main():
    # Update these paths according to your directory structure
    schema_path = 'complete_structure.json'  # Path to your main schema file
    root_folder = 'scholarships'  # Path to the root folder containing subfolders
    
    print("Starting validation...")
    validation_results, stats = validate_files(schema_path, root_folder)
    
    # Print statistics
    print("\nValidation Statistics:")
    print(f"Total files processed: {stats['total_files']}")
    print(f"Valid files: {stats['valid_files']}")
    print(f"Invalid files: {stats['invalid_files']}")
    print(f"Files with errors: {stats['error_files']}")
    
    # Print detailed validation results
    # if validation_results:
    #     print("\nDetailed Validation Results:")
    #     for file_path, differences in validation_results.items():
    #         print(f"\nFile: {file_path}")
    #         for diff in differences:
    #             print(f"  - {diff}")
    # else:
    #     print("\nAll files are valid!")

if __name__ == "__main__":
    main()