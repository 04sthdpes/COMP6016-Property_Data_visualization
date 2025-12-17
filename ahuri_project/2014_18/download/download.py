import requests
from bs4 import BeautifulSoup
import os

# Base URL for AHURI research reports
base_url = 'https://www.ahuri.edu.au/research/final-reports'

# Additional URLs to scrape
additional_urls = [
    # Add your list of additional URLs here (already provided)
   
]

# Directory where the PDFs will be saved
pdf_dir = 'static/pdfs/2014_18'

# Create the directory if it doesn't exist
os.makedirs(pdf_dir, exist_ok=True)

# Function to concatenate strings (avoiding '+')
def concatenate(a, b):
    return '{}{}'.format(a, b)

# Function to download the PDF file
def download_pdf(pdf_url, file_name):
    file_path = os.path.join(pdf_dir, file_name)
    print(f"Downloading {file_name} from {pdf_url}...")
    
    response = requests.get(pdf_url)
    if response.status_code == 200:
        with open(file_path, 'wb') as file:
            file.write(response.content)
        print(f"Downloaded: {file_name}")
    else:
        print(f"Failed to download {file_name} - Status code: {response.status_code}")

# Function to scrape the PDF link, report title, and publication year from the report page
def get_pdf_link_and_title(report_url):
    response = requests.get(report_url)
    if response.status_code != 200:
        print(f"Report page {report_url} not found (Status: {response.status_code}).")
        return None, None, None  # Return None if failed

    soup = BeautifulSoup(response.text, 'html.parser')

    # Find the report title
    title_tag = soup.find('h1', class_='page-title')
    report_title = title_tag.text.strip() if title_tag else os.path.basename(report_url)

    # Find the publication date and extract year
    date_tag = soup.find('span', class_='page-date')  # Adjust selector if needed
    year = None
    if date_tag:
        date_text = date_tag.text.strip()
        print(f"Found date: {date_text}")  # Debug print
        # Extract year assuming it's a 4-digit number
        for part in date_text.split():
            if part.isdigit() and len(part) == 4:
                year = int(part)
                break

    if year is None:
        print(f"No valid year found for URL: {report_url}")
        return None, None, None

    # Year range check
    if 2014 <= year <= 2018:
        # Find all <a> tags with href attributes and look for PDF
        for a_tag in soup.find_all('a', href=True):
            if a_tag['href'].endswith('.pdf'):
                pdf_url = a_tag['href']
                # Handle relative URLs
                if not pdf_url.startswith('http'):
                    pdf_url = concatenate('https://www.ahuri.edu.au', pdf_url)
                return pdf_url, report_title, year
        print(f"No PDF link found on page: {report_url}")
    else:
        print(f"Year {year} outside 2019-2025 range for URL: {report_url}")

    return None, None, None

# Function to download PDFs from a list of URLs
def download_pdfs_from_urls(urls):
    for url in urls:
        print(f"\nProcessing URL: {url}...")
        
        pdf_link, report_title, year = get_pdf_link_and_title(url)
        
        if pdf_link:
            # Clean file name to avoid invalid characters
            safe_title = report_title.replace(' ', '_').replace('/', '_').replace('\\', '_')
            file_name = f"{safe_title}.pdf"
            download_pdf(pdf_link, file_name)
        else:
            print(f"Skipping: No valid PDF or year out of range for {url}")

# Main function to download PDFs for a range of report numbers and additional URLs
def scrape_and_download_pdfs(start_report, end_report):
    # Download PDFs from numbered reports
    for report_number in range(start_report, end_report + 1):
        report_url = f'{base_url}/{report_number}'
        print(f"\nProcessing Report Number: {report_number} at {report_url}...")
        
        pdf_link, report_title, year = get_pdf_link_and_title(report_url)
        
        if pdf_link:
            # Clean file name
            safe_title = report_title.replace(' ', '_').replace('/', '_').replace('\\', '_')
            file_name = f"{safe_title}.pdf"
            download_pdf(pdf_link, file_name)
        else:
            print(f"Skipping: No valid PDF or year out of range for Report {report_number}")

    # Download PDFs from additional URLs
    print("\nProcessing additional URLs...")
    download_pdfs_from_urls(additional_urls)

# Entry point
if __name__ == '__main__':
    # Define range of reports to scrape (adjust as needed)
    start_report = 1
    end_report = 400  # Adjust upper limit as required

    # Start scraping and downloading PDFs
    scrape_and_download_pdfs(start_report, end_report)

    print("\n✅ Scraping and download process completed.")