import requests
from bs4 import BeautifulSoup
import json
import time
from typing import Dict, List, Optional
import os

import google.generativeai as genai

class For9aAnalyzer:
    def __init__(self, api_key: str):
        self.base_url = "https://www.for9a.com"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept-Language': 'en-US,en;q=0.9'
        }
        # Initialize Gemini
        genai.configure(api_key=api_key)
        # gemini-pro has been retired; pick any current model with GEMINI_MODEL
        self.model = genai.GenerativeModel(os.getenv('GEMINI_MODEL', 'gemini-3.5-flash-lite'))

    def fetch_page(self, url: str) -> Optional[str]:
        """Fetch page content with error handling and rate limiting"""
        try:
            time.sleep(2)  # Rate limiting
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            return response.text
        except Exception as e:
            print(f"Error fetching {url}: {e}")
            return None

    def analyze_page_structure(self, html_content: str) -> Dict:
        """Analyze the structure of an opportunity page"""
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Store all found elements and their properties
        structure = {
            "opportunity_cards": [],
            "pagination": None,
            "filters": [],
            "categories": []
        }

        # Find opportunity cards
        cards = soup.find_all("div", class_=lambda x: x and "opportunity" in x.lower())
        for card in cards:
            card_data = {
                "title": self._get_text(card.find(class_=lambda x: x and "title" in x.lower())),
                "deadline": self._get_text(card.find(text=lambda x: x and "deadline" in x.lower())),
                "link": self._get_link(card.find("a")),
                "category": self._get_text(card.find(class_=lambda x: x and "category" in x.lower()))
            }
            structure["opportunity_cards"].append(card_data)

        # Find pagination elements
        pagination = soup.find("div", class_=lambda x: x and "pagination" in x.lower())
        if pagination:
            structure["pagination"] = {
                "present": True,
                "elements": [self._get_text(el) for el in pagination.find_all("a")]
            }

        # Find filter elements
        filters = soup.find_all("div", class_=lambda x: x and "filter" in x.lower())
        for filter_el in filters:
            filter_data = {
                "name": self._get_text(filter_el),
                "options": [self._get_text(opt) for opt in filter_el.find_all("option")]
            }
            structure["filters"].append(filter_data)

        return structure

    def analyze_with_gemini(self, html_content: str) -> Dict:
        """Use Gemini to analyze the page structure"""
        prompt = f"""Analyze this HTML content from For9a.com and identify the following elements:
        1. Main opportunity card structure
        2. Important CSS classes for scraping
        3. Common patterns in the HTML
        4. Navigation elements
        5. Filter elements
        
        HTML content first 2000 characters:
        {html_content[:2000]}
        
        Format your response as JSON with these keys:
        {
            "card_structure": {},
            "important_classes": [],
            "patterns": [],
            "navigation": {},
            "filters": []
        }
        """
        
        try:
            response = self.model.generate_content(prompt)
            if hasattr(response, 'text'):
                content = response.text
            else:
                content = ''.join([part.text for part in response.parts])
            
            return json.loads(content)
        except Exception as e:
            print(f"Error analyzing with Gemini: {e}")
            return None

    @staticmethod
    def _get_text(element) -> str:
        """Safely extract text from an element"""
        return element.get_text(strip=True) if element else ""

    @staticmethod
    def _get_link(element) -> str:
        """Safely extract href from an element"""
        return element.get('href', '') if element else ""

def main():
    # Initialize analyzer
    api_key = "your_gemini_api_key"
    analyzer = For9aAnalyzer(api_key)
    
    # Analyze main opportunity page
    opportunity_url = "https://www.for9a.com/en/opportunity"
    html_content = analyzer.fetch_page(opportunity_url)
    
    if html_content:
        # Analyze with BeautifulSoup
        structure = analyzer.analyze_page_structure(html_content)
        print("\nPage Structure Analysis:")
        print(json.dumps(structure, indent=2))
        
        # Analyze with Gemini
        gemini_analysis = analyzer.analyze_with_gemini(html_content)
        print("\nGemini Analysis:")
        print(json.dumps(gemini_analysis, indent=2))
    
if __name__ == "__main__":
    main()
