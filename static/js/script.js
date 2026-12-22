"use strict";

const form = document.getElementById("feedback-form");
const feedback = document.getElementById("feedback");
const analyzeButton = document.getElementById("analyze");
const analyzeLabel = document.getElementById("analyze-label");
const clearButton = document.getElementById("clear");
const errorMessage = document.getElementById("error");
const result = document.getElementById("result");
const resultIcon = document.getElementById("result-icon");
const resultLabel = document.getElementById("result-label");

// Each sentiment gets its own mouth shape, so colour is not the only cue.
const face = (mouth) => `
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
    <path d="M8.5 9v.5M15.5 9v.5${mouth}"/>
  </svg>`;

const SENTIMENTS = {
  positive: { label: "Positive", icon: face("M7.5 14.5q4.5 4 9 0") },
  negative: { label: "Negative", icon: face("M7.5 17q4.5-4 9 0") },
  neutral: { label: "Neutral", icon: face("M8 15.5h8") },
};

let isLoading = false;

function setLoading(loading) {
  isLoading = loading;
  analyzeButton.disabled = loading;
  clearButton.disabled = loading;
  feedback.readOnly = loading;
  analyzeButton.classList.toggle("is-loading", loading);
  analyzeLabel.textContent = loading ? "Analyzing..." : "Analyze Sentiment";
}

function clearMessages() {
  errorMessage.hidden = true;
  errorMessage.textContent = "";
  feedback.removeAttribute("aria-invalid");
  result.hidden = true;
}

function showError(message) {
  errorMessage.textContent = message;
  errorMessage.hidden = false;
}

function showResult(sentiment) {
  const { label, icon } = SENTIMENTS[sentiment];
  result.className = `result ${sentiment}`;
  resultIcon.innerHTML = icon;
  resultLabel.textContent = label;
  result.hidden = false;
}

async function requestSentiment(text) {
  let response;
  try {
    response = await fetch(form.dataset.url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text }),
    });
  } catch {
    throw new Error("Could not reach the application. Please check that it is running.");
  }

  const data = await response.json().catch(() => ({}));
  if (!response.ok || !Object.hasOwn(SENTIMENTS, data.sentiment)) {
    throw new Error(data.error || "Something went wrong. Please try again.");
  }
  return data.sentiment;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (isLoading) return;

  clearMessages();
  const text = feedback.value.trim();
  if (!text) {
    showError("Please enter some customer feedback first.");
    feedback.setAttribute("aria-invalid", "true");
    feedback.focus();
    return;
  }

  setLoading(true);
  try {
    showResult(await requestSentiment(text));
  } catch (error) {
    showError(error.message);
  } finally {
    setLoading(false);
  }
});

// A result or error only applies to the text that was submitted.
feedback.addEventListener("input", clearMessages);

clearButton.addEventListener("click", () => {
  form.reset();
  clearMessages();
  feedback.focus();
});
