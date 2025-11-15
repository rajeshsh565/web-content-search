import os
import weaviate
import weaviate.classes as wvc
import html
from weaviate.classes.query import Filter

def get_weaviate_client():
    hf_api_key = os.getenv("HUGGING_FACE_API_KEY")
    if not hf_api_key:
        raise ValueError("HUGGING_FACE_API_KEY environment variable not set")
    # Connect to Weaviate Cloud Services
    return weaviate.connect_to_weaviate_cloud(
        cluster_url=os.getenv("WCS_CLUSTER_URL", ""),
        auth_credentials=weaviate.auth.Auth.api_key(os.getenv("WCS_API_KEY", "")),
        headers={"X-HuggingFace-Api-Key": hf_api_key}
    )

def setup_weaviate_schema(client: weaviate.WeaviateClient):
    collection_name = "Chunk"
    if client.collections.exists(collection_name):
        print(f"'{collection_name}' collection already exists. Checking properties.")
        collection_config = client.collections.get(collection_name).config.get()
        prop_names = {prop.name for prop in collection_config.properties}
        if "url" not in prop_names:
            print("'url' property missing. Deleting and recreating collection.")
            client.collections.delete(collection_name)
        else:
            print("'Chunk' collection is up to date. Skipping creation.")
            return

    client.collections.create(
        name=collection_name,
        description="A chunk of text from a website",
        vector_config=wvc.config.Configure.Vectorizer.text2vec_huggingface(
            model="sentence-transformers/all-MiniLM-L6-v2",
            vectorize_collection_name=False,
            wait_for_model=True,
            use_gpu=False, # type: ignore
        ),
        properties=[
            wvc.config.Property(name="content", data_type=wvc.config.DataType.TEXT),
            wvc.config.Property(
                name="html_content",
                data_type=wvc.config.DataType.TEXT,
                skip_vectorization=True
            ),
            wvc.config.Property(
                name="url",
                data_type=wvc.config.DataType.TEXT,
                skip_vectorization=True
            )
        ],
        vector_indexing_config=wvc.config.Configure.VectorIndex.hnsw()
    )
    print(f"'{collection_name}' collection created successfully.")

def is_url_indexed(client: weaviate.WeaviateClient, url: str) -> bool:
    """Checks if a URL has already been indexed."""
    chunks_collection = client.collections.get("Chunk")
    response = chunks_collection.query.fetch_objects(
        filters=Filter.by_property("url").equal(url),
        limit=1
    )
    return len(response.objects) > 0

def index_chunks(client, url, chunks):
    # Get the collection
    chunks_collection = client.collections.get("Chunk").with_consistency_level(wvc.ConsistencyLevel.ALL)

    # Prepare a list of objects for insertion.
    data_objects = [
        {
            "content": chunk["content"],
            "html_content": chunk["html_content"],
            "url": url
        }
        for chunk in chunks
    ]

    if data_objects:
        chunks_collection.data.insert_many(data_objects)

def search_chunks(client, url, query):
    chunks_collection = client.collections.get("Chunk")

    response = chunks_collection.query.near_text(
        query=query,
        limit=10,
        filters=Filter.by_property("url").equal(url),
        return_metadata=wvc.query.MetadataQuery(certainty=True)
    )

    # Format the response to match the expected output
    formatted_results = []
    for obj in response.objects:
        properties = obj.properties
        properties["match_score"] = obj.metadata.certainty
        properties["html_content"] = html.unescape(properties.get("html_content", ""))
        formatted_results.append(properties)
    results = {
        "data": {"Get": {"Chunk": formatted_results}}
    }
    return results

def delete_all_chunks(client: weaviate.WeaviateClient):
    """Deletes all objects from the 'Chunk' collection."""
    collection_name = "Chunk"
    if not client.collections.exists(collection_name):
        return {"message": f"'{collection_name}' collection does not exist. Nothing to delete."}

    chunks_collection = client.collections.get(collection_name)
    response = chunks_collection.data.delete_many(where=Filter.by_property("url").like("http*"))
    return response