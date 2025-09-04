import os
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import time

current_datetime = datetime.now()
folder_name = current_datetime.strftime('%H_%M_%d_%m_%Y')  # Format the current date and time for directory name

# Define the main directory to save articles
main_directory = "Saved_Articles"

# Create the main directory if it doesn't exist
if not os.path.exists(main_directory):
    os.makedirs(main_directory, exist_ok=True)

# Create a subdirectory with the current date and time format inside the main directory
subdirectory_path = os.path.join(main_directory, folder_name)
if not os.path.exists(subdirectory_path):
    os.makedirs(subdirectory_path, exist_ok=True)

# Define the URL to fetch data
url = "https://content.guardianapis.com/technology/artificialintelligenceai?&api-key=01dd6b39-66d5-4ed8-8335-9dd17fe41a3f&type=article&page=1"

print("Fetching articles from The Guardian API...")
try:
    response = requests.get(url, timeout=10)  # Add timeout
    response.raise_for_status()  # Raise an exception for bad status codes
    x = response.json()  # Convert the response to JSON format
    print(f"[SUCCESS] Successfully fetched {len(x['response']['results'])} articles from The Guardian.")
except requests.exceptions.RequestException as e:
    print(f"[ERROR] Error fetching articles: {e}")
    exit(1)

web_urls = [item['webUrl'] for item in x['response']['results']]

def save_content_to_file(url, folder, filename):
    try:
        print(f"\nProcessing article: {url}")
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        title = soup.find('h1')
        title_text = title.text.strip() if title else "No title found"
        print(f"Saving: {title_text[:50]}...")
        
        with open(os.path.join(folder, filename), 'w', encoding='utf-8') as file:
            if title:
                file.write("Title: " + title_text + '\n\n')
            
            paragraphs = soup.find_all('p')
            if not paragraphs:
                file.write("No content found in the article.\n")
            else:
                for paragraph in paragraphs:
                    text = paragraph.text.strip()
                    if text:  # Only write non-empty paragraphs
                        file.write(text + '\n\n')
    except requests.exceptions.RequestException as e:
        print(f"Failed to retrieve the page {url}: {str(e)}")
    except Exception as e:
        print("An error occurred:", e)

print(f"\nSaving articles to: {subdirectory_path}")
start_time = time.time()
success_count = 0

for index, url in enumerate(web_urls, 1):
    try:
        filename = f'article_{index}.txt'
        save_content_to_file(url, subdirectory_path, filename)
        success_count += 1
        time.sleep(1)  # Be nice to the server
    except Exception as e:
        print(f"[ERROR] Error processing article {index}: {str(e)}")

# Print summary
end_time = time.time()
total_time = end_time - start_time
print(f"\n=== SUMMARY ===")
print(f"Total articles processed: {len(web_urls)}")
print(f"Successfully saved: {success_count}")
print(f"Failed: {len(web_urls) - success_count}")
print(f"Time taken: {total_time:.2f} seconds")
print(f"Articles saved to: {os.path.abspath(subdirectory_path)}")