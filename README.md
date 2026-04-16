# CrewAI Local LLM Toolchain Dashboard

A full-stack, local AI toolchain that utilizes a multi-agent system to autonomously build web applications. This project features a Python FastAPI backend powered by CrewAI and LiteLLM, alongside a custom dark-mode web dashboard for managing the agents and previewing generated code in real-time.

## Features

- **Hierarchical AI Management**: A simulated Project Manager agent delegates tasks to specialized Developer and Designer agents.
- **100% Local Execution**: Powered entirely by local models via Ollama. No data leaves your network.
- **Real-time Live Preview**: Safe `iframe` injection automatically renders the generated HTML/CSS/JS without page reloads.
- **Code Inspection**: A dedicated Source Code tab to review the exact raw output produced by the LLMs.
- **CORS Enabled API**: A robust FastAPI bridge ensuring seamless communication between the static frontend and the CrewAI engine.

---

## Prerequisites

- **Python 3.12+** (Crucial: Older macOS Python 3.9 will cause dependency errors).
- **Ollama** installed on the host machine(s).
- Two IP addresses for your LLMs (Can be the same machine for testing).

---

## Setup Instructions

### 1. Configure Ollama (Local Network Access)

By default, Ollama refuses external connections. You must bind it to `0.0.0.0` so the API can reach it.

**For macOS:**

1. Quit the Ollama application completely.
2. Open your terminal and run:
   ```bash
   launchctl setenv OLLAMA_HOST "0.0.0.0"
   ```
3. Restart the Ollama application.
4. Pull the required model:
   ```bash
   ollama pull qwen3:8b
   ```
   _(Note: Ensure this is done on both machines if you are using two separate computers)._

### 2. Configure the Python Backend

It is highly recommended to use a Virtual Environment to avoid system package conflicts.

1. Create a fresh Python 3.12 environment:
   ```bash
   python3.12 -m venv venv
   ```
2. Activate the environment:
   ```bash
   source venv/bin/activate
   ```
3. Install the required dependencies:
   ```bash
   python3 -m pip install crewai litellm fastapi uvicorn pydantic
   ```

---

## Running the Application

To run the toolchain, you need to start the backend API and serve the frontend files.

### Step 1: Start the Backend (FastAPI)

You must pass your environment variables directly into the startup command. Open a terminal, ensure your `(venv)` is active, and run:

```bash
ip_1="1<ip_address>" model_1="ollama/<model_name>" ip_2="1<ip_address>" model_2="ollama/<model_name>" uvicorn crew_app:app
```

OR create a .env file with the following contents:

```bash
ip_1 = "<ip_address>"
model_1 = "ollama/<model_name>"
ip_2 = "<ip_address>"
model_2 = "ollama/<model_name>"
```

and run the following command:

```bash
uvicorn crew_app:app
```

_The API will start running on `http://127.0.0.1:8000`._

### Step 2: Start the Frontend (Web UI)

Because of modern browser security policies (CORS), it is best to serve the HTML files via a simple local server rather than just double-clicking the file.

1. Open a **new, separate terminal** tab.
2. Navigate to your project folder.
3. Start a simple Python web server:
   ```bash
   python3 -m http.server 8080
   ```
4. Open your web browser and go to: `http://localhost:8080`

You can now type your prompt into the dashboard, click "Run Toolchain", and watch the magic happen!

---

## Project Structure

- `crew_app.py`: The FastAPI backend. Defines the CrewAI Agents (Project Manager, Developer, Designer), sanitizes the final LLM output, and serves the `/api/run-crew` endpoint.
- `index.html`: The structure of the dark-mode dashboard UI.
- `style.css`: Styling for the two-column flex layout, status badges, and code container.
- `app.js`: Handles frontend logic, API `fetch` requests, UI status updates, and injecting the generated code into the `iframe` and source code block.

---

## Troubleshooting

- **`Connection refused`**: Ollama is either not running, or the `OLLAMA_HOST` variable was not set properly before the app started. Restart Ollama.
- **`Timeout`**: The task was too complex for your hardware. Increase the `timeout=1200` parameter in `crew_app.py` or use a smaller, faster model.
- **Frontend says "Error"**: Check the terminal where `uvicorn` is running to see the detailed Python traceback.
