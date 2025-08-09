Pterygium Q&A Assistant with Retrieval-Augmented Generation (RAG)

This application answers patient-style questions about pterygium - also known as “surfer’s eye” - using a self-contained, clinically reviewed knowledge base.
All information comes from the Cleveland Clinic health library. 
1. Open the Project

Start by opening the folder in PyCharm. You can create a new Pure Python project or open the existing SU25_Week_11_DEMO folder directly. PyCharm will set up a virtual environment automatically.
Check that the interpreter is correct by navigating to File -> Settings -> Project: SU25_Week_11-> Python Interpreter and confirming it points to .venv or your intended environment.

2. Install the Requirements

With the environment active, open a terminal in PyCharm and install the required packages:

pip install requests beautifulsoup4 markitdown chromadb python-dotenv openai tiktoken

These will be installed into the project’s virtual environment.
3. Add the API Key

In the root of the src folder, create a file named .env containing:

OPENAI_API_KEY=your_api_key_here

The key will be loaded automatically by python-dotenv. Do not commit and push this file.
4. Scrape and Prepare the Knowledge Base

Run scrape_site.py to fetch and clean the Cleveland Clinic pterygium page.
Right-click scrape_site.py - Run 'scrape_site'.

The script removes navigation bars, ads, and policy notices, fixes special character issues, converts the content to Markdown, and saves each major section as a separate .md file in src/data/:

```
    overview.md

    symptoms-causes.md

    diagnosis-tests.md

    management-treatment.md

    outlook-prognosis.md

    prevention.md
   ```

5. Generate and Store Embeddings

Run src/chroma_db_store.py to create the vector database.
When this script runs, it automatically creates the chroma and chroma_store folders, splits the selected Markdown file into chunks, generates embeddings, and saves them along with metadata into the local Chroma database.

When finished, embedding output can be seen in the console, and the chroma_store folder will contain .bin files and chroma.sqlite3.
6. Ask Questions

To query the system, run user_query.py after the relevant system prompts were added.
The script searches the Chroma database for relevant chunks, wraps them in <EXCERPT> tags, and sends them to the model to generate a reply based only on the retrieved content.

```
Example:

QUESTION: Does UV exposure cause pterygium?
Answer: Long-term exposure to ultraviolet (UV) light can cause pterygium. Wearing UV-blocking sunglasses and hats can help reduce the risk.
```

7. Keep Private and Generated Files Out of Git

Use a .gitignore file in the src folder to make sure sensitive files and large generated data are never pushed to GitHub. This includes your API key and the entire Chroma database folder.

8. Commit and Push

Enable Git in PyCharm via VCS -> Enable Version Control Integration.
Commit only the code, Markdown data files, and documentation.
The .env file and Chroma database should remain local.