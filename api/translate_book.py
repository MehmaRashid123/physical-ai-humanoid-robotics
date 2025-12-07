import asyncio
import os
import re
from dotenv import load_dotenv
from openai import AsyncOpenAI

# Load environment variables
load_dotenv()

# USE OPENROUTER KEY
API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1") # Default to OpenAI if not set
DOCS_PATH = "../src/docs"
TRANSLATED_DOCS_PATH_BASE = "../src/i18n/ur/docusaurus-plugin-content-docs/current"

if not API_KEY:
    print("CRITICAL ERROR: OPENROUTER_API_KEY not found in .env")
    exit(1)

client = AsyncOpenAI(api_key=API_KEY, base_url=OPENAI_BASE_URL)

async def translate_text(text: str) -> str:
    """Translates a given text using OpenAI's GPT model."""
    if not text.strip(): return ""
    try:
        response = await client.chat.completions.create(
            model="google/gemini-2.0-flash-001", # Ensure this model is available on your OpenRouter account
            messages=[
                {"role": "system", "content": "You are a helpful assistant that translates technical English text about AI and Robotics into Urdu. Preserve all English technical terms (like ROS 2, Nodes, VLA, Python, API, etc.), Markdown formatting (e.g., # headers, `code`), and code blocks (```...```) exactly as they are. Translate ONLY the natural language prose."},
                {"role": "user", "content": f"Translate this text to Urdu:\n\n{text}"}
            ],
            temperature=0.3,
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"Error translating text: {e}")
        return text # Return original text on error

async def process_file(file_path):
    print(f"Processing: {file_path}")
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # 1. Extract Frontmatter
        frontmatter = ""
        content_after_frontmatter = content
        frontmatter_match = re.match(r'(^---\s*[\s\S]*?\n---\s*\n)', content)
        if frontmatter_match:
            frontmatter = frontmatter_match.group(0)
            content_after_frontmatter = content[frontmatter_match.end():]

        # 2. Extract and Isolate Code Blocks & Placeholder replacement
        code_blocks = []
        code_block_placeholders = {}

        def replace_code_block(match):
            code_block_id = f"CODE_BLOCK_PLACEHOLDER_{len(code_blocks)}"
            code_blocks.append(match.group(0))
            code_block_placeholders[code_block_id] = match.group(0)
            return code_block_id

        # Replace all code blocks with placeholders in the content to be translated
        content_for_translation = re.sub(r'(```[\s\S]*?```)', replace_code_block, content_after_frontmatter)

        # 3. Translate the remaining text (prose)
        translated_prose = await translate_text(content_for_translation)

        # 4. Reinsert Code Blocks
        translated_content = translated_prose
        for placeholder_id, original_code_block in code_block_placeholders.items():
            translated_content = translated_content.replace(placeholder_id, original_code_block)
        
        # 5. Combine translated prose with original frontmatter
        final_translated_content = frontmatter + translated_content

        rel_path = os.path.relpath(file_path, DOCS_PATH)
        out_path = os.path.join(TRANSLATED_DOCS_PATH_BASE, rel_path)
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, 'w', encoding='utf-8') as f: f.write(final_translated_content)
        print(f"Saved: {out_path}")
    except Exception as e:
        print(f"Failed file {file_path}: {e}")

async def main():
    tasks = []
    for root, _, files in os.walk(DOCS_PATH):
        for file in files:
            if file.endswith((".md", ".mdx")):
                tasks.append(process_file(os.path.join(root, file)))
    await asyncio.gather(*tasks)

if __name__ == "__main__":
    asyncio.run(main())