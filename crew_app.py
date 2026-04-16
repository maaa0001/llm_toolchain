from crewai import Agent, Task, Crew, Process, LLM
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class CrewRequest(BaseModel):
    prompt: str

# --- 1. CONNECT TO YOUR LOCAL LLMS ---
llm_computer_a = LLM(
    model=os.getenv('model_1'),
    base_url=f"http://{os.getenv('ip_1')}:11434",
    timeout=1200
)

llm_computer_b = LLM(
    model=os.getenv('model_2'),
    base_url=f"http://{os.getenv('ip_2')}:11434",
    timeout=1200
)

@app.post("/api/run-crew")
def run_crew(request: CrewRequest):
    # --- 2. DEFINE THE AGENTS ---

    # The New Boss
    project_manager = Agent(
        role="Technical Project Manager",
        goal="Understand the user's request, break it down into tasks, and delegate them to your team to build the final product.",
        backstory="You are a strict but fair Agile Project Manager. You take user prompts, figure out what code needs to be written, and boss your team around until it is perfect.",
        llm=llm_computer_a,
        allow_delegation=True, # The manager MUST be allowed to delegate!
        verbose=True
    )

    # The Workers
    developer = Agent(
        role="Lead Frontend Developer",
        goal="Write clean, functional HTML and JavaScript for web applications.",
        backstory="You build fast, bug-free JavaScript logic and structure HTML.",
        llm=llm_computer_b,
        allow_delegation=False, # Workers shouldn't boss other workers around
        verbose=True
    )

    designer = Agent(
        role="UI/UX Designer",
        goal="Make web applications look modern, beautiful, and user-friendly using CSS.",
        backstory="You love creating sleek, modern interfaces with cool colors.",
        llm=llm_computer_b,
        allow_delegation=False, # Workers shouldn't boss other workers around
        verbose=True
    )

    # --- 3. DEFINE THE USER PROMPT ---
    # Notice we don't assign an agent here! The Manager automatically picks this up.
    user_request = Task(
        description=request.prompt + "\n\nCRITICAL INSTRUCTION: You must output ONLY raw, valid HTML code. Do NOT output JSON dictionaries. Do NOT include introductory text. Start your response immediately with <!DOCTYPE html>.",
        expected_output="Raw HTML code starting with <!DOCTYPE html> and ending with </html>.",
    )

    # --- 4. ASSEMBLE THE HIERARCHICAL CREW ---
    dev_crew = Crew(
        agents=[developer, designer],
        tasks=[user_request],
        process=Process.hierarchical, # <--- THIS IS THE MAGIC WORD
        manager_agent=project_manager, # <--- ASSIGN THE BOSS HERE
        verbose=True
    )

    # --- 5. START THE TOOLCHAIN ---
    result = dev_crew.kickoff()

    # Extract the actual text string from the CrewOutput object
    final_output = str(result)
    if hasattr(result, "raw"):
        final_output = result.raw

    print(f"Sending response to frontend (Length: {len(final_output)})")

    return {"result": final_output}