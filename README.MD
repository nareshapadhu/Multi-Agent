# Multi-Agent Research Assistant

Multi-Agent Research Assistant is an open-source research app that takes a topic, gathers web sources, extracts useful page content, drafts a report, and asks a critic model to review it. The Streamlit interface displays each stage and lets you download the report as Markdown.

## Features

- Searches the web for recent information using Tavily.
- Extracts readable content from selected pages.
- Produces a structured report with an introduction, key findings, conclusion, and sources.
- Generates separate critic feedback with a score, strengths, and areas to improve.
- Displays pipeline progress and provides the final report as a Markdown download.

## Requirements

- Python 3.10 or later is recommended.
- A Google Gemini API key.
- A Tavily API key.
- Internet access for model requests, web search, and page retrieval.

## Installation

Clone the repository and enter its directory:

```shell
git clone https://github.com/nareshapadhu/Multi-Agent.git
cd Multi-Agent
```

Create and activate a virtual environment:

```shell
python -m venv .venv
```

On Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

On macOS or Linux:

```shell
source .venv/bin/activate
```

Install the Python dependencies:

```shell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Configuration

Create a `.env` file in the repository root and add your API keys:

```dotenv
GOOGLE_API_KEY=your_google_gemini_api_key
TAVILY_API_KEY=your_tavily_api_key
```

Keep `.env` private; do not commit real API keys to version control.

## Run

Start the Streamlit application from the repository root:

```shell
streamlit run app.py
```

Open the local URL printed by Streamlit, enter a research topic, and select **Run Research Pipeline**.

There is also a basic command-line entry point:

```shell
python main.py
```

It runs the pipeline for the sample topic defined in `main.py` and prints the results.

## Architecture

The application runs a sequential research pipeline:

1. **Search agent** — a LangChain agent calls the Tavily search tool to find relevant pages.
2. **Reader agent** — a second LangChain agent uses the page-scraping tool to extract detailed content from relevant URLs. Extraction tries Trafilatura first, then Readability with Beautiful Soup, and finally a plain Beautiful Soup text extraction fallback.
3. **Writer chain** — a LangChain prompt/model/output-parser chain combines the search and extracted content into a structured research report.
4. **Critic chain** — a separate prompt/model/output-parser chain reviews the report and returns a score, strengths, improvement areas, and verdict.

The Streamlit app in `app.py` orchestrates these stages, shows their progress and results, and offers the writer's report as a Markdown download. `main.py` invokes the pipeline in `src/pipelines/pipeline.py` directly. Agent construction and report prompts are in `src/agents/agents.py`; the search and scraping tools are in `src/tools/tools.py`.

## Technologies

- **Python** — application and pipeline implementation.
- **Streamlit** — web UI, session state, progress indicators, and report download.
- **LangChain** — agent creation, tool integration, prompt templates, and output parsing.
- **Google Gemini** — language model through `langchain-google-genai` (`gemini-2.5-flash`).
- **Tavily** — web search through `tavily-python`.
- **Web extraction and HTTP** — `requests`, `trafilatura`, `readability-lxml`, Beautiful Soup (`beautifulsoup4`), and `lxml`.
- **Configuration and console output** — `python-dotenv` loads local environment variables; Rich provides console printing.
- **HTML and CSS** — custom styling in the Streamlit interface.

## Project layout

```text
app.py                    Streamlit user interface
main.py                   Direct pipeline entry point
requirements.txt          Python dependencies
src/
  agents/agents.py         Search/reader agents and writer/critic chains
  pipelines/pipeline.py    Sequential research pipeline
  tools/tools.py           Tavily search and page scraping tools
```
