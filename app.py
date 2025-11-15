from dotenv import load_dotenv
load_dotenv()
from flask import Flask, request, jsonify, send_from_directory
import nltk
import atexit
import os
import time

from services.weaviate_service import get_weaviate_client, setup_weaviate_schema, index_chunks, search_chunks, is_url_indexed, delete_all_chunks
from services.html_service import get_html_content, chunk_html_content

nltk.download('punkt')
nltk.download('punkt_tab')

# setup weaviate client
client = get_weaviate_client()
setup_weaviate_schema(client)

# close client when app exits
atexit.register(lambda: client.close())

app = Flask(__name__, static_folder='client/dist', static_url_path='')

@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    if path != "" and os.path.exists(os.path.join(app.static_folder, path)):
        return send_from_directory(app.static_folder, path)
    else:
        return send_from_directory(app.static_folder, 'index.html')

@app.route('/api/v1/search', methods=['POST'])
def search():
    """
    Endpoint to search for a query within a URL.
    If the URL has not been indexed, it will be fetched, chunked, and indexed before searching.
    """
    data = request.get_json()
    url = data.get('url')
    query = data.get('query')

    if not url or not query:
        return jsonify({"error": "both 'url' and 'query' are required"}), 400

    try:
        # check if url is already indexed.
        if not is_url_indexed(client, url):
            print(f"URL not found in DB. Indexing content from: {url}")
            html_content = get_html_content(url)
            chunks = chunk_html_content(html_content)
            index_chunks(client, url, chunks)
            print(f"Successfully indexed {len(chunks)} chunks for {url}.")
            print("Waiting for indexing to complete...")
            time.sleep(4)
        else:
            print(f"URL found in DB. Searching for query: '{query}'")

        # search db
        result = search_chunks(client, url, query)
        result = result.get('data', {}).get('Get', {}).get('Chunk', [])
        return jsonify({ "matches": result })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# endpoint to delete all items from the Chunk collection during development.
@app.route('/api/v1/delete-all', methods=['DELETE'])
def delete_all_items():
    print("Received request to delete all items from the 'Chunk' collection.")
    result = delete_all_chunks(client)
    return jsonify({"message": "Deletion process completed.", "details": str(result)}), 200

if __name__ == '__main__':
    app.run(port=3000)