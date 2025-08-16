import requests
import os
import base64
import re
from urllib.parse import urlparse, parse_qs

# Name of the text file containing the URLs
links_file = r'C:\Users\DELL\OneDrive\Desktop\legal_ project\bombay5k.txt'

# Name of the folder where the PDFs will be saved
output_folder = '5k_downloaded_pdfs'

# Create the folder if it doesn't already exist
if not os.path.exists(output_folder):
    os.makedirs(output_folder)

print("Starting the bulk download process...")

try:
    with open(links_file, 'r') as f:
        urls = [line.strip() for line in f.readlines() if line.strip()]

    print(f"Found {len(urls)} URLs to download.")

    for i, url in enumerate(urls):
        try:
            # Parse the URL to get the filename from the query parameters
            parsed_url = urlparse(url)
            query_params = parse_qs(parsed_url.query)

            # The 'bhcpar' parameter contains the filename, which is Base64 encoded
            encoded_bhcpar = query_params.get('bhcpar', [None])[0]
            filename = f'document_{i + 1}.pdf'  # Default filename

            if encoded_bhcpar:
                try:
                    # Decode the Base64 string to find the filename
                    decoded_string = base64.b64decode(encoded_bhcpar).decode('utf-8')

                    # Look for the filename parameter within the decoded string
                    filename_match = re.search(r'fn\wme=([^&]+)', decoded_string)
                    if filename_match:
                        filename = filename_match.group(1)
                except Exception:
                    # Fallback to default filename if decoding or regex fails
                    pass

            save_path = os.path.join(output_folder, filename)

            print(f"Downloading file {i + 1} of {len(urls)}: {filename}")

            response = requests.get(url, stream=True)
            response.raise_for_status()

            with open(save_path, 'wb') as pdf_file:
                for chunk in response.iter_content(chunk_size=8192):
                    pdf_file.write(chunk)

            print(f"✅ Successfully saved: {filename}")

        except requests.exceptions.RequestException as e:
            print(f"❌ Error downloading {url}: {e}")
            continue  # Continue to the next URL even if one fails

    print("\nDownload process completed.")

except FileNotFoundError:
    print(f"❌ Error: The file '{links_file}' was not found. Please create it and add your URLs.")
except Exception as e:
    print(f"❌ An unexpected error occurred: {e}")