# YouTube Tracker MCP Server

A Model Context Protocol (MCP) server that tracks recent long-form videos from a curated list of tech YouTubers. It provides Claude Desktop with real-time insights into the latest content from your favorite creators.

## Features

- **Automated Scraping**: Uses Playwright to fetch videos from predefined YouTube channels.
- **Smart Filtering**: Returns only long-form videos uploaded in the last 15 days (shorts are excluded).
- **Anti-Detection**: Configures the browser with realistic user agents and options to avoid bot blocking.
- **Structured Data**: Provides Claude with clean, structured data including titles, links, views, and upload times.

## Predefined Channels

The server is pre-configured to track these tech YouTubers:
- codebasics
- krishnaik06
- GregIsenberg
- ConfluentDeveloper
- AK_devving
- ArshGoyal
- WebDevSimplified
- mrdbourke
- TinaHuang1
- mohammadfraz

*You can edit the `FAV_CHANNELS` list in `main.py` to add or remove channels.*

## Prerequisites

- Python 3.9+
- `uv` (The ultra-fast Python package and project manager)
- Claude Desktop App

## Installation & Setup

1.  **Navigate to the project directory:**
    ```bash
    cd /path/to/this/folder
    ```

2.  **Initialize the project and create a virtual environment:**
    ```bash
    uv init youtube-tracker
    uv venv
    ```

3.  **Install the dependencies from the provided `requirements.txt`:**
    ```bash
    uv add -r requirements.txt
    ```

4.  **Install the Playwright browser:**
    ```bash
    playwright install chromium
    ```

## Running the Server

To test and run the MCP server locally, use:

```bash
uv run --with "mcp[cli]" mcp run main.py
```

If it runs without errors, you are ready to connect it to Claude.

## Connecting to Claude Desktop

1.  **Open Claude Desktop.**
2.  **Go to Settings -> Developer -> Edit MCP Server Configuration.**
    *This will open the `claude_desktop_config.json` file.*
3.  **Add a new configuration for this server.** Replace the paths with the absolute paths on your system.

    ```json
    {
      "mcpServers": {
        "youtube-tracker": {
          "command": "/Users/kinjal/Library/Python/3.9/bin/uv",
          "args": [
            "run",
            "--directory",
            "/Users/kinjal/youtube-tracker",
            "python",
            "main.py"
          ]
        }
      }
    }
    ```
    * **`command`**: The absolute path to your `uv` installation. Find it by running `which uv` in your terminal.
    * **`args[3]` (`--directory`)**: The absolute path to this project folder.

4.  **Save the file and restart Claude Desktop.**

## Usage

Once configured, you can ask Claude questions like:
- *"Go on YouTube and tell me what my favorite tech YouTubers are talking about."*
- *"What are the latest videos from my subscribed tech channels?"*
- *"Show me recent content about AI agents."*

Claude will use the tool, ask for your permission to connect to the server, and then return a formatted summary of the latest videos.
The response could be something like:
-Here's what your favorite tech YouTubers are talking about recently:

## 🔥 Latest Hot Topics:

**Brand New Content (Just Posted):**
- **Krish Naik** just released "What Is LLM Hallucination And How to Reduce It?" (6 hours ago) - fresh ML content!
- **Greg Isenberg** got "a private lesson on Google's NEW Nano Banana AI Model" (1 day ago) with 137K views already
- **Arsh Goyal** posted "Google Apprenticeships 2025 | COMPLETE GUIDE" (1 day ago)

**This Week's Trending:**
- **WebDevSimplified** says "Now Is The Best Time To Learn To Code" (3 days ago) - motivational content getting 49K views
- **Arsh Goyal** showed how to "Build AI Agent to automate Github Issues" (3 days ago)

## 📈 Major Themes:

**1. AI Agents Continue to Dominate**
- Multiple creators still covering AI agent development and monetization
- Practical tutorials on building automation tools

**2. Career Guidance & Learning Paths**
- Fresh roadmaps for AI learning in 2025
- Google apprenticeship opportunities
- Career transition stories (TCS to Google earning 80 LPA)

**3. Cutting-Edge AI Models**
- LLM hallucination solutions
- Google's new Nano Banana AI model
- RAG (Retrieval Augmented Generation) bootcamps

**4. Practical Development**
- Building AI SaaS projects
- GitHub automation
- Social media automation tools

The space is moving incredibly fast - Greg Isenberg's video on Google's new AI model already has 137K views in just one day, and Krish Naik is staying current with hallucination solutions posted just hours ago. AI agents and practical automation remain the hottest topics across all your favorite creators!

## Troubleshooting

- **"No videos found" errors:** YouTube frequently changes its HTML structure. The selectors in the code may need to be updated.
- **Connection errors:** Double-check the paths in your Claude MCP configuration. They must be absolute paths.
- **Playwright errors:** Ensure you ran `playwright install chromium`.