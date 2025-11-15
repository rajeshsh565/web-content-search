# HTML Parser

This is a single-page application that allows users to input a website URL and a search query. The application returns the top 10 matches of HTML DOM content (chunks) based on the search query.

## Setup Instructions

1.  **Install Python & Node.js with npm**
2.  **Setup ENV variables**
    The application requires these credentials from environment variables. Can be obtained from [Weaviate Cloud Console](https://console.weaviate.cloud/) and [Hugging Face](https://huggingface.co/settings/tokens).
    ```bash
    WCS_CLUSTER_URL="YOUR_WEAVIATE_CLUSTER_URL"
    WCS_API_KEY="YOUR_WEAVIATE_API_KEY"
    HUGGINGFACE_API_KEY="YOUR_HUGGINGFACE_API_KEY"
    ```
3.  **Install Backend Dependencies**: Install the required Python packages using pip:
    ```bash
    pip install -r requirements.txt
    ```
4.  **Install Frontend Dependencies & Build the app**: Install the required Python packages using pip:
    ```bash
    cd client
    npm install
    npm run build
    ```
5.  **Run the Application**: Navigate to the project root and start the Flask application by running the following command:
    ```bash
    python app.py
    ```
    The application will be running at `http://127.0.0.1:3000`.

## API Endpoints

### `POST /api/v1/search`

This endpoint performs a semantic search on the content of a given URL.

**Body:**

-   `url` (string, required): The URL of the website to be parsed.
-   `query` (string, required): The search query.

**Example Request:**

```
curl -X POST -H "Content-Type: application/json" -d '{"url": "https://example.com", "query": "search query"}' http://127.0.0.1:3000/search
```

**Example Response:**

The API will return a JSON object containing the top 10 most relevant chunks of text from the URL, based on the search query.
```
{
    matches: [---matched chunks---]
}
```