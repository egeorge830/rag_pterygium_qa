Academic project developed during the M.S. in Health Informatics program at Indiana University.

## Retreival-Augmented Generation for Accurate Patient Information on Pterygium - Setup instructions

This application answers patient-style questions about pterygium - also known as “surfer’s eye” - using a self-contained, clinically reviewed knowledge base.
All information comes from the Cleveland Clinic health library. 
1. Open the Project

Start by opening the folder in PyCharm. Create a new Pure Python project named SU25_Week_11 . PyCharm will set up a virtual environment automatically.
Check that the interpreter is correct by navigating to File -> Settings -> Project: SU25_Week_11-> Python Interpreter and confirming it points to .venv or the intended environment.

2. Install the Requirements

With the virtual environment active, open a terminal in PyCharm and install all required packages from the requirements.txt file by running:
````
pip install -r requirements.txt
````
This will install every required libraries listed in the file directly into the project’s virtual environment.

3. Add the API Key

In the root of the src folder, create a file named .env containing:

OPENAI_API_KEY=your_api_key_here

The key will be loaded automatically by python-dotenv. Do not commit and push this file.

4. Scrape and Prepare the Knowledge Base

Initially, a Python file named scrape_site.py was created, which uses the required libraries to scrape the Cleveland Clinic pterygium page and clean the content.
To run it, right-click scrape_site.py and select Run 'scrape_site'.

The script downloads the article, removes non-article elements such as menus, advertisements, and policy text, fixes any special character or encoding issues, and then converts the cleaned content into Markdown format. Each major section is saved as a separate .md file in the data folder.


```
    overview.md

    symptoms-causes.md

    diagnosis-tests.md

    management-treatment.md

    outlook-prognosis.md

    prevention.md
   ```

5. Generate and Store Embeddings

Run chroma_db_store.py to create the vector database.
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

Used a .gitignore file in the src folder to make sure sensitive files and large generated data are never pushed to GitHub. This includes the API key and the entire Chroma database folder.

8. Commit and Push

Enable Git in PyCharm via VCS -> Enable Version Control Integration.
Commit only the code, Markdown data files, and documentation.
The .env file and Chroma database should remain local.
