const tabs = document.querySelectorAll(".tool-tab");
const forms = document.querySelectorAll(".tool-form");
const outputArea = document.getElementById("output-area");
const stampChip = document.getElementById("stamp-chip");
const copyBtn = document.getElementById("copy-btn");

const STAMP_LABELS = {
  generate: "DRAFTED",
  rewrite: "RETONED",
  summarize: "DIGESTED",
  grammar: "PROOFED",
  translate: "TRANSLATED",
};

let currentTool = "generate";

tabs.forEach((tab) => {
  tab.addEventListener("click", () => {
    tabs.forEach((t) => t.classList.remove("active"));
    tab.classList.add("active");
    currentTool = tab.dataset.tool;
    forms.forEach((f) => f.classList.add("hidden"));
    document.getElementById(`form-${currentTool}`).classList.remove("hidden");
  });
});

document.querySelectorAll(".run-btn").forEach((btn) => {
  btn.addEventListener("click", () => runTool(btn.dataset.endpoint, btn));
});

async function runTool(endpoint, btn) {
  const payload = buildPayload(endpoint);
  if (payload.error) {
    showOutput(payload.error, true);
    return;
  }

  btn.disabled = true;
  const originalText = btn.textContent;
  btn.textContent = "Working…";
  showOutput("Composing your reply…", false, true);

  try {
    const res = await fetch(`/api/${endpoint}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload.data),
    });
    const json = await res.json();
    if (!res.ok) throw new Error(json.error || "Something went wrong.");
    showOutput(json.result, false);
    fireStamp(endpoint);
  } catch (err) {
    showOutput(err.message, true);
  } finally {
    btn.disabled = false;
    btn.textContent = originalText;
  }
}

function buildPayload(endpoint) {
  switch (endpoint) {
    case "generate": {
      const intent = document.getElementById("generate-intent").value.trim();
      if (!intent) return { error: "Please describe what the email should say." };
      return {
        data: {
          intent,
          recipient: document.getElementById("generate-recipient").value.trim(),
          tone: document.getElementById("generate-tone").value,
        },
      };
    }
    case "rewrite": {
      const email = document.getElementById("rewrite-email").value.trim();
      if (!email) return { error: "Please paste an email to rewrite." };
      return { data: { email, tone: document.getElementById("rewrite-tone").value } };
    }
    case "summarize": {
      const email = document.getElementById("summarize-email").value.trim();
      if (!email) return { error: "Please paste an email to summarize." };
      return { data: { email } };
    }
    case "grammar": {
      const email = document.getElementById("grammar-email").value.trim();
      if (!email) return { error: "Please paste an email to proofread." };
      return { data: { email } };
    }
    case "translate": {
      const email = document.getElementById("translate-email").value.trim();
      if (!email) return { error: "Please paste an email to translate." };
      const language = document.getElementById("translate-language").value.trim() || "Hindi";
      return { data: { email, language } };
    }
    default:
      return { error: "Unknown tool." };
  }
}

function showOutput(text, isError = false, isLoading = false) {
  outputArea.innerHTML = "";
  const p = document.createElement("p");
  if (isError) p.classList.add("error-text");
  if (isLoading || (!text && !isError)) p.classList.add("placeholder");
  p.textContent = text;
  outputArea.appendChild(p);
}

function fireStamp(endpoint) {
  stampChip.textContent = STAMP_LABELS[endpoint] || "DONE";
  stampChip.classList.remove("stamped");
  void stampChip.offsetWidth; // restart animation
  stampChip.classList.add("stamped");
}

copyBtn.addEventListener("click", () => {
  const text = outputArea.textContent;
  if (!text) return;
  navigator.clipboard.writeText(text).then(() => {
    const original = copyBtn.textContent;
    copyBtn.textContent = "Copied ✓";
    setTimeout(() => (copyBtn.textContent = original), 1500);
  });
});