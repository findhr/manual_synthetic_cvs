import requests
from bs4 import BeautifulSoup
import pandas as pd
import json
from deep_translator import GoogleTranslator
import os

class Scraper:
    def __init__(self, sector, translate=False):
        self.sector = sector
        sector_mapping ={
                "education": "educacion-formacion",
                "tourism": "hosteleria-turismo-ocio"
                }
        sector_educaweb = sector_mapping.get(sector, sector) 
        self.translate = translate
        self.base_url = f"https://www.educaweb.com/estudios/{sector_educaweb}/"
        self.professions_url = f"https://www.educaweb.com/profesiones/{sector_educaweb}/"
    
    def scrape_educaweb(self, url):
        """Scrape degree/profession names from Educaweb."""
        results_list = []
        page = 1  

        while True:
            full_url = f"{url}?p={page}" if page > 1 else url
            response = requests.get(full_url)
            soup = BeautifulSoup(response.text, 'html.parser')
            results = soup.find_all('div', class_='sz-result')

            if not results:
                break  

            for item in results:
                name_tag = item.find('a', class_='sz-result__t')
                if name_tag:
                    results_list.append(name_tag.get_text(strip=True))

            page += 1  

        if self.translate:
            results_list = self.translate_list(results_list)

        return results_list  

    def scrape_degrees_and_professions(self):
        """Scrape degrees and associated professions."""
        degrees_list = []
        degree_professions = {}
        page = 1  

        while True:
            url = f"{self.base_url}?p={page}" if page > 1 else self.base_url
            response = requests.get(url)
            soup = BeautifulSoup(response.text, 'html.parser')
            results = soup.find_all('div', class_='sz-result')

            if not results:
                break  

            for item in results:
                name_tag = item.find('a', class_='sz-result__t')
                if name_tag:
                    name = name_tag.get_text(strip=True)
                    link = name_tag['href']
                    full_link = requests.compat.urljoin(self.base_url, link)
                    degrees_list.append((name, full_link))

            page += 1  

        for degree_name, degree_url in degrees_list:
            try:
                response = requests.get(degree_url)
                soup = BeautifulSoup(response.text, 'html.parser')
                header = soup.find('h3', string="Consulta algunas de las profesiones que podrás ejercer una vez superados los estudios:")
                if header:
                    professions_list = header.find_next('ul').find_all('li')
                    professions = [p.get_text(strip=True) for p in professions_list]
                    degree_professions[degree_name] = professions
                else:
                    degree_professions[degree_name] = []
            except:
                degree_professions[degree_name] = []

        if self.translate:
            degree_professions = self.translate_dict(degree_professions)

        return degree_professions  

    def scrape_degrees_and_institutions(self):
        """Scrape degrees and their associated institutions."""
        degrees_data = []
        page_number = 1  

        while True:
            url = f"{self.base_url}?p={page_number}" if page_number > 1 else self.base_url
            response = requests.get(url)
            soup = BeautifulSoup(response.text, 'html.parser')
            results = soup.find_all('div', class_='sz-result')

            if not results:
                break  

            for result in results:
                degree_tag = result.find('a', class_='sz-result__t')
                institution_tag = result.find('a', class_='d--b fs--i c0 fs--15 m-t-15')

                degree_title = degree_tag.get_text(strip=True) if degree_tag else "Unknown Degree"
                institution = institution_tag['title'] if institution_tag and institution_tag.has_attr('title') else "Unknown Institution"

                degrees_data.append({"Degree Title": degree_title, "Institution": institution})

            page_number += 1  

        return degrees_data  

    def translate_list(self, texts):
        """Translate a list of texts."""
        translator = GoogleTranslator(source='es', target='en')
        return [translator.translate(text).capitalize() if text else text for text in texts]

    def translate_dict(self, data):
        """Translate a dictionary of degree-profession mappings."""
        translator = GoogleTranslator(source='es', target='en')
        translated_data = {}
        for key, values in data.items():
            translated_key = translator.translate(key).capitalize()
            translated_data[translated_key] = [translator.translate(v).capitalize() for v in values]
        return translated_data

# Usage example
if __name__ == "__main__":
    sector = "education"  # or "tourism"
    scraper = Scraper(sector, translate=True)

    output_dir = f'../tables/{sector}'
    os.makedirs(output_dir, exist_ok=True)

    degrees_professions = scraper.scrape_degrees_and_professions()
    with open(os.path.join(output_dir, 'degrees_professions.json'), 'w') as f:
        json.dump(degrees_professions, f, indent=4)
