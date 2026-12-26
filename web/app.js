"use strict";

const language = document.querySelector("#language");
const status = document.querySelector("#status");
const browser = document.querySelector("#browser");
const cities = document.querySelector("#cities");
const panel = document.querySelector("#city-panel");
const search = document.querySelector("#search");
const count = document.querySelector("#count");
const results = document.querySelector("#results");
const queries = new Map();
let events = [];
let selectedCity = "";

function displayName(city) {
  return city.charAt(0).toUpperCase() + city.slice(1);
}

function addTranslatedCell(row, field) {
  const cell = row.insertCell();
  cell.textContent = field[language.value];
  cell.lang = language.value === "en" && field.en_fallback ? "nl" : language.value;
  if (language.value === "en" && field.en_fallback) {
    const note = document.createElement("span");
    note.className = "fallback";
    note.lang = "en";
    note.textContent = "Dutch original (translation unavailable)";
    cell.append(note);
  }
}

function addLinkCell(row, value) {
  const cell = row.insertCell();
  try {
    const url = new URL(value);
    if (url.protocol === "http:" || url.protocol === "https:") {
      const link = document.createElement("a");
      link.href = url.href;
      link.textContent = value;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      cell.append(link);
      return;
    }
  } catch {
    // Non-URL placeholders are displayed as text.
  }
  cell.textContent = value;
}

function renderResults() {
  const query = (queries.get(selectedCity) || "").trim().toLowerCase();
  const matches = events.filter((event) => {
    if (event.city !== selectedCity) return false;
    return [
      event.title[language.value],
      event.description[language.value],
      event.address,
      event.website,
    ].some((value) => value.toLowerCase().includes(query));
  });

  results.replaceChildren();
  for (const event of matches) {
    const row = results.insertRow();
    addTranslatedCell(row, event.title);
    addTranslatedCell(row, event.description);
    row.insertCell().textContent = event.address;
    addLinkCell(row, event.website);
  }
  count.textContent = `${matches.length} ${matches.length === 1 ? "event" : "events"}`;
  if (!matches.length) count.textContent = "No events match your search.";
}

function selectCity(city) {
  selectedCity = city;
  for (const tab of cities.querySelectorAll("button")) {
    const selected = tab.dataset.city === city;
    tab.setAttribute("aria-selected", String(selected));
    tab.tabIndex = selected ? 0 : -1;
    if (selected) panel.setAttribute("aria-labelledby", tab.id);
  }
  search.value = queries.get(city) || "";
  renderResults();
}

search.addEventListener("input", () => {
  queries.set(selectedCity, search.value);
  renderResults();
});
language.addEventListener("change", () => {
  if (selectedCity) renderResults();
});
cities.addEventListener("keydown", (event) => {
  const tabs = [...cities.querySelectorAll("button")];
  const current = tabs.findIndex((tab) => tab.dataset.city === selectedCity);
  let next;
  if (event.key === "ArrowRight") next = (current + 1) % tabs.length;
  else if (event.key === "ArrowLeft") next = (current - 1 + tabs.length) % tabs.length;
  else if (event.key === "Home") next = 0;
  else if (event.key === "End") next = tabs.length - 1;
  else return;
  event.preventDefault();
  selectCity(tabs[next].dataset.city);
  tabs[next].focus();
});

async function loadEvents() {
  try {
    const response = await fetch("./events.json", { cache: "no-cache" });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const data = await response.json();
    if (!Array.isArray(data.events)) throw new Error("Invalid event data");
    events = data.events;
    const updated = new Date(data.updated_at);
    if (!Number.isNaN(updated.getTime())) {
      document.querySelector("#updated").textContent = `Updated ${updated.toLocaleString()}`;
    }
    if (!events.length) {
      status.textContent = "No events to display.";
      return;
    }

    const cityNames = [...new Set(events.map((event) => event.city))];
    cityNames.forEach((city, index) => {
      const tab = document.createElement("button");
      tab.type = "button";
      tab.id = `city-tab-${index}`;
      tab.dataset.city = city;
      tab.setAttribute("role", "tab");
      tab.setAttribute("aria-controls", panel.id);
      tab.textContent = displayName(city);
      tab.addEventListener("click", () => selectCity(city));
      cities.append(tab);
    });
    selectCity(cityNames[0]);
    status.hidden = true;
    browser.hidden = false;
  } catch (error) {
    console.error("Could not load events:", error);
    status.textContent = "Unable to load events. Please try again later.";
  }
}

loadEvents();
