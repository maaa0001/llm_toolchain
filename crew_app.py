from crewai import Agent, Task, Crew, Process, LLM
import os

os.environ["LITELLM_LOG"] = "DEBUG"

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

# --- 2. DEFINE THE AGENTS (The Dev Team) ---
developer = Agent(
    role="Lead Frontend Developer",
    goal="Write clean, functional HTML and JavaScript for web applications.",
    backstory="You are a senior web developer who specializes in building fast, bug-free JavaScript logic and structuring HTML.",
    llm=llm_computer_a, 
    verbose=True
)

designer = Agent(
    role="UI/UX Designer",
    goal="Make web applications look modern, beautiful, and user-friendly using CSS.",
    backstory="You are a talented web designer who loves creating sleek, modern interfaces with cool colors, rounded corners, and hover effects.",
    llm=llm_computer_b, 
    verbose=True
)

# --- 3. DEFINE THE TASKS (The Development Process) ---
task_1 = Task(
    description=(
        "Create the basic structure and logic for a web-based calculator. "
        "It needs HTML for the display and buttons (numbers 0-9, add, subtract, multiply, divide, equals, clear). "
        "Write the JavaScript to make the calculator actually work. "
        "Output ONLY the HTML and JavaScript."
    ),
    expected_output="Functional HTML and JavaScript code for a calculator.",
    agent=developer
)

task_2 = Task(
    description=(
        "Read the HTML and JavaScript provided by the developer. "
        "Write CSS styling to make the calculator look like a modern iOS or Android calculator. "
        "Combine the original HTML, JavaScript, and your new CSS into a SINGLE, complete, fully working HTML file (putting the CSS in a <style> tag and JS in a <script> tag). "
        "Do not leave out any code. The final output must be ready to run."
    ),
    expected_output="A single, complete, nicely styled HTML file containing HTML, CSS, and JS.",
    agent=designer,
    output_file="calculator.html" # CrewAI will automatically save the result to this file!
)

# --- 4. ASSEMBLE THE CREW ---
dev_crew = Crew(
    agents=[developer, designer],
    tasks=[task_1, task_2],
    process=Process.sequential, 
    verbose=True
)

# --- 5. START THE TOOLCHAIN ---
print("The Development Team is starting work...\n")
result = dev_crew.kickoff()

print("\n" + "="*40)
print("APP FINISHED!")
print("="*40)
print("Check your folder for a file named 'calculator.html'")