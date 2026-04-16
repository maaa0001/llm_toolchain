document.addEventListener("DOMContentLoaded", () => {
  const promptInput = document.getElementById("promptInput");
  const runBtn = document.getElementById("runBtn");
  const livePreview = document.getElementById("livePreview");
  const sourceCode = document.getElementById("sourceCode");
  const agentList = document.getElementById("agentList");

  const API_URL = "http://127.0.0.1:8000/api/run-crew";

  // --- 1. INITIAL SETUP ---
  const agents = [
    { id: "pm", name: "Project Manager", status: "Waiting" },
    { id: "dev", name: "Frontend Developer", status: "Waiting" },
    { id: "design", name: "UI/UX Designer", status: "Waiting" },
  ];

  // Load cached result on startup if it exists
  const cachedResult = localStorage.getItem("last_llm_result");
  if (cachedResult) {
    injectContent(cachedResult);
  }

  if (localStorage.getItem("last_prompt")) {
    promptInput.value = localStorage.getItem("last_prompt");
  }

  function renderAgentBoard() {
    agentList.innerHTML = agents
      .map(
        (agent) => `
      <li class="agent-item" id="agent-${agent.id}">
        <span class="agent-name">${agent.name}</span>
        <span class="status-badge">${agent.status}</span>
      </li>
    `,
      )
      .join("");
  }

  renderAgentBoard();

  // --- 2. VIEW TOGGLING ---
  const toggleBtns = document.querySelectorAll(".toggle-btn");
  toggleBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      // Remove active class from all
      toggleBtns.forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");

      const view = btn.dataset.view;
      if (view === "preview") {
        document.getElementById("livePreview").classList.remove("hidden");
        document.getElementById("codeContainer").classList.add("hidden");
      } else {
        document.getElementById("livePreview").classList.add("hidden");
        document.getElementById("codeContainer").classList.remove("hidden");
      }
    });
  });

  // --- 3. HELPER FUNCTIONS ---
  function updateAgentStatus(id, status, type = "") {
    const el = document.getElementById(`agent-${id}`);
    if (el) {
      const badge = el.querySelector(".status-badge");
      badge.textContent = status;
      el.className = `agent-item ${type}`;
    }
  }

  function injectContent(htmlContent) {
    // 1. Inject into Code Block
    sourceCode.textContent = htmlContent;

    // 2. Inject into Iframe
    livePreview.srcdoc = htmlContent;
  }

  // --- 4. MAIN RUN LOGIC ---
  runBtn.addEventListener("click", async (e) => {
    // Prevent page reload if button is inside a form
    e.preventDefault();
    const promptText = promptInput.value.trim();
    localStorage.setItem("last_prompt", promptText);

    if (!promptText) {
      alert("Please enter a prompt first.");
      return;
    }

    // Reset UI
    runBtn.disabled = true;
    runBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Processing...';
    injectContent(""); // Clear previous output

    // Mock "Start" status
    updateAgentStatus("pm", "Analyzing Request...", "thinking");
    updateAgentStatus("dev", "Waiting", "");
    updateAgentStatus("design", "Waiting", "");

    try {
      // Simulate a sequence for visual effect while waiting for the single API response
      // (Since the API is synchronous, we fake the progress steps until it returns)
      setTimeout(() => updateAgentStatus("pm", "Delegating Tasks", "working"), 2000);
      setTimeout(() => {
        updateAgentStatus("pm", "Done", "done");
        updateAgentStatus("dev", "Writing Code...", "working");
      }, 5000);

      const response = await fetch(API_URL, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ prompt: promptText }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      const finalResult = data.result || "<!-- No result returned -->";

      // Finalize Statuses
      localStorage.setItem("last_llm_result", finalResult);
      updateAgentStatus("dev", "Done", "done");
      updateAgentStatus("design", "Done", "done");

      injectContent(finalResult);
    } catch (error) {
      alert(`Error: ${error.message}`);
      updateAgentStatus("pm", "Error", "thinking");
    } finally {
      runBtn.disabled = false;
      runBtn.textContent = "Run Toolchain";
    }
  });
});
