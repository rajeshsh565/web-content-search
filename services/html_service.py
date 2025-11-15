import requests
from bs4 import BeautifulSoup
from bs4.element import Tag
from nltk.tokenize import word_tokenize
import html

def get_html_content(url):
    """Fetches HTML content from a URL."""
    response = requests.get(url)
    response.raise_for_status()
    return response.text

def get_common_ancestor_html(tags):
    """Finds the common ancestor and returns its HTML, containing only the selected tags."""
    if not tags:
        return ""
    
    ancestor = tags[0].find_parent()
    if not ancestor:
        return "".join(str(tag) for tag in tags)

    # clone of the ancestor to avoid modifying the original soup
    clone = Tag(name=ancestor.name, attrs=ancestor.attrs)
    for tag in tags:
        # We only append the original tags that are part of this chunk
        clone.append(tag)
    return clone.prettify()

def chunk_html_content(html_content, chunk_size=20):
    """
    Parses HTML, chunks it, and returns a list of objects with content and HTML.
    """
    soup = BeautifulSoup(html_content, 'html.parser')

    # tags that are unlikely to contain main content
    for script_or_style in soup(['script', 'style', 'header', 'footer', 'nav', 'aside']):
        script_or_style.decompose()

    chunks = []
    current_chunk_parts = []
    current_chunk_tokens = 0

    content_tags = ['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li', 'div', 'article', 'section']

    # tags in the document that are potential content blocks
    tags_to_process = soup.find_all(content_tags)

    for tag in tags_to_process:
        tag_text = tag.get_text(separator=' ', strip=True)
        tag_tokens_count = len(word_tokenize(tag_text))

        if tag_tokens_count == 0:
            continue

        tag_html = str(tag)

        # If a single tag is larger than the chunk size, it becomes its own chunk.
        if tag_tokens_count > chunk_size:
            if current_chunk_parts:
                _add_chunk(chunks, current_chunk_parts)
            chunks.append({
                "content": tag_text,
                "html_content": html.escape(BeautifulSoup(tag_html, 'html.parser').prettify())
            })
            current_chunk_parts = []
            current_chunk_tokens = 0
            continue

        # If adding the new tag to the current chunk exceeds the size, finalize the current chunk.
        if current_chunk_tokens + tag_tokens_count > chunk_size:
            if current_chunk_parts:
                _add_chunk(chunks, current_chunk_parts)
            current_chunk_parts = [{'text': tag_text, 'tag': tag}]
            current_chunk_tokens = tag_tokens_count
        else:
            # Add the tag to the current chunk.
            current_chunk_parts.append({'text': tag_text, 'tag': tag})
            current_chunk_tokens += tag_tokens_count

    # Add the last remaining chunk.
    if current_chunk_parts:
        _add_chunk(chunks, current_chunk_parts)

    # Fallback: if no chunks were created, use the whole body.
    if not chunks and soup.body:
        body_html = str(soup.body)
        body_text = soup.body.get_text(separator=' ', strip=True)
        if body_text:
            chunks.append({"content": body_text, "html_content": html.escape(soup.body.prettify())})

    return chunks

def _add_chunk(chunks, parts):
    content = ' '.join(part['text'] for part in parts)
    combined_html = get_common_ancestor_html([part['tag'] for part in parts])
    chunks.append({"content": content, "html_content": html.escape(combined_html)})
