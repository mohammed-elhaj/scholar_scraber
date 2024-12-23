import requests

# Base URL for local testing
BASE_URL = 'http://localhost:5000/api'

# Test getting scholarship types
def test_get_types():
    response = requests.get(f'{BASE_URL}/scholarship-types')
    print("Scholarship Types:", response.json())

# Test getting scholarships of a specific type
def test_get_scholarships_by_type():
    type_name = 'conference'  # or any other type
    response = requests.get(f'{BASE_URL}/scholarships/{type_name}')
    print(f"Scholarships of type {type_name}:", response.json())

# Test getting detailed scholarship information
def test_get_scholarship_details():
    scholarship_id = 1  # replace with an actual ID
    response = requests.get(f'{BASE_URL}/scholarship/{scholarship_id}')
    print(f"Scholarship details for ID {scholarship_id}:", response.json())

if __name__ == '__main__':
    print("Testing API endpoints...")
    test_get_types()
    test_get_scholarships_by_type()
    test_get_scholarship_details()