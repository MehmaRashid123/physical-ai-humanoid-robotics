import os
import re
import asyncio
from dotenv import load_dotenv
from qdrant_client import QdrantClient, models
from openai import OpenAI

# --- CONFIGURATION ---
load_dotenv()
COLLECTION_NAME = "textbook_knowledge"
DOCS_PATH = "../src/docs"
BASE_URL = "https://panaversity.github.io/ai-native-book/docs"

# --- CLIENT INITIALIZATION ---
qdrant_client = QdrantClient(
    url=os.getenv("QDRANT_URL"),
    api_key=os.getenv("QDRANT_API_KEY")
)

# Use the dedicated embedding API key for this client
openai_client = OpenAI(api_key=os.getenv("OPENAI_EMBEDDING_API_KEY"))

def get_source_url(file_path, docs_root):
    """Constructs a URL from a file path."""
    relative_path = os.path.relpath(file_path, docs_root)
    # Clean up path for URL (remove .mdx/.md, use forward slashes)
    url_path = os.path.splitext(relative_path)[0].replace("\", "/")
    return f"{BASE_URL}/{url_path}"

def manual_markdown_splitter(content):
    """
    Manually splits markdown content by headers.
    A simple implementation that splits by '#', '##', '###'.
    """
    # Split by headers, keeping the header with the content
    chunks = re.split(r'(^#+\s.*$)', content, flags=re.MULTILINE)
    
    # The first element might be empty if the file starts with a header
    if not chunks[0].strip():
        chunks.pop(0)

    # Re-combine headers with their content
    combined_chunks = []
    for i in range(0, len(chunks), 2):
        if i + 1 < len(chunks):
            chunk = chunks[i] + chunks[i+1]
            # Filter out very small chunks (e.g., just a header)
            if len(chunk.strip()) > 50:
                combined_chunks.append(chunk.strip())
        elif chunks[i].strip():
            # Handle content that might not have a header
             if len(chunks[i].strip()) > 50:
                combined_chunks.append(chunks[i].strip())

    return combined_chunks

async def process_file(file_path, docs_root):
    """Reads a file, chunks its content, and returns payloads and texts for embedding."""
    print(f"Processing file: {file_path}")
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        chunks = manual_markdown_splitter(content)
        if not chunks:
            print(f"  - No chunks generated for {file_path}")
            return [], []

        payloads = []
        texts_to_embed = []
        source_url = get_source_url(file_path, docs_root)

        for chunk in chunks:
            payloads.append({
                "text": chunk,
                "source_url": source_url
            })
            texts_to_embed.append(chunk)
        
        print(f"  - Generated {len(chunks)} chunks.")
        return payloads, texts_to_embed
    except Exception as e:
        print(f"  - Error processing file {file_path}: {e}")
        return [], []

async def main():
    """Main function to discover, process, and upload documents."""
    all_payloads = []
    all_texts_to_embed = []

    # 1. Discover and process files
    for root, _, files in os.walk(DOCS_PATH):
        for file in files:
            if file.endswith((".md", ".mdx")):
                file_path = os.path.join(root, file)
                payloads, texts = await process_file(file_path, DOCS_PATH)
                all_payloads.extend(payloads)
                all_texts_to_embed.extend(texts)
    
    if not all_texts_to_embed:
        print("No text found to embed. Exiting.")
        return

    # 2. Generate embeddings
    print(f"\nGenerating embeddings for {len(all_texts_to_embed)} chunks...")
    try:
        response = openai_client.embeddings.create(
            model="text-embedding-3-small",
            input=all_texts_to_embed
        )
        embeddings = [item.embedding for item in response.data]
        print("Embeddings generated successfully.")
    except Exception as e:
        print(f"Error generating embeddings: {e}")
        return

    # 3. Upload to Qdrant
    print(f"\nUploading {len(embeddings)} vectors to Qdrant collection '{COLLECTION_NAME}'...")
    try:
        await qdrant_client.upsert(
            collection_name=COLLECTION_NAME,
            points=models.Batch(
                # Using index as id, a more robust solution would use a hash of the content
                ids=[i for i in range(len(all_payloads))],
                vectors=embeddings,
                payloads=all_payloads
            ),
            wait=True
        )
        print("Upload to Qdrant successful!")
    except Exception as e:
        print(f"Error uploading to Qdrant: {e}")


if __name__ == "__main__":
    # Ensure the script is run from the 'api' directory for correct pathing
    # For asyncio support in scripts
    asyncio.run(main())