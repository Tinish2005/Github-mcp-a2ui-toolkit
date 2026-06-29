document.addEventListener("DOMContentLoaded", () => {
  const searchBtn = document.getElementById("searchBtn");
  const repoInput = document.getElementById("repoInput");
  const resultBox = document.getElementById("result");

  window.currentRepo = null;

  // Search button click
  searchBtn.addEventListener("click", () => {
    loadRepo(repoInput.value.trim(), resultBox);
  });

  // Enter key support
  repoInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      loadRepo(repoInput.value.trim(), resultBox);
    }
  });

  // ✅ Quick Try chips
  const chips = document.querySelectorAll(".chip");
  chips.forEach(chip => {
    chip.addEventListener("click", () => {
      const repo = chip.dataset.repo;
      repoInput.value = repo;            // fill input box
      loadRepo(repo, resultBox);         // trigger load
    });
  });
});


// =============================
// Load Repo
// =============================
async function loadRepo(repo, container) {
  container.innerHTML = `<p class="loading">⏳ Loading repo info...</p>`;

  if (!repo.includes("/")) {
    container.innerHTML = `<p class="error">Please use format: owner/repo</p>`;
    return;
  }

  const [owner, name] = repo.split("/");
  window.currentRepo = { owner, name };

  try {
    const response = await fetch(`/repo/${owner}/${name}`);
    const data = await response.json();
    renderComponent(data, container);
  } catch (err) {
    container.innerHTML = `<p class="error">Error fetching data</p>`;
  }
}


// =============================
// Load Issues
// =============================
async function loadIssues(container) {
  if (!window.currentRepo) return;
  const { owner, name } = window.currentRepo;

  container.innerHTML = `<p class="loading">🐞 Loading issues...</p>`;

  try {
    const response = await fetch(`/issues/${owner}/${name}`);
    const data = await response.json();
    renderComponent(data, container);
  } catch (err) {
    container.innerHTML = `<p class="error">Error loading issues</p>`;
  }
}


// =============================
// Load PRs
// =============================
async function loadPRs(container) {
  if (!window.currentRepo) return;
  const { owner, name } = window.currentRepo;

  container.innerHTML = `<p class="loading">🔃 Loading pull requests...</p>`;

  try {
    const response = await fetch(`/prs/${owner}/${name}`);
    const data = await response.json();
    renderComponent(data, container);
  } catch (err) {
    container.innerHTML = `<p class="error">Error loading pull requests</p>`;
  }
}


// =============================
// Component Renderer
// =============================
function renderComponent(data, container) {
  container.innerHTML = "";

  if (data.type === "card") {
    renderCard(data, container);
  } else if (data.type === "list") {
    renderList(data, container);
  } else if (data.type === "error") {
    container.innerHTML = `<p class="error">${data.title}: ${data.message}</p>`;
  } else {
    container.innerHTML = `<p class="error">Unknown component: ${data.type}</p>`;
  }
}


// =============================
// Render Card
// =============================
function renderCard(data, container) {
  const card = document.createElement("div");
  card.className = "card";

  const title = document.createElement("h2");
  title.textContent = data.title;
  card.appendChild(title);

  const fields = document.createElement("div");
  fields.className = "fields";

  data.fields.forEach(f => {
    const row = document.createElement("div");
    row.className = "field";
    row.innerHTML = `<span class="label">${f.label}:</span> <span class="value">${f.value}</span>`;
    fields.appendChild(row);
  });

  card.appendChild(fields);

  if (data.actions && data.actions.length > 0) {
    const actions = document.createElement("div");
    actions.className = "actions";

    data.actions.forEach(a => {
      const btn = document.createElement("button");
      btn.textContent = a.label;

      if (a.tool === "get_issues") {
        btn.addEventListener("click", () => loadIssues(container));
      } else if (a.tool === "get_pull_requests") {
        btn.addEventListener("click", () => loadPRs(container));
      }

      actions.appendChild(btn);
    });

    card.appendChild(actions);
  }

  container.appendChild(card);
}


// =============================
// Render List
// =============================
function renderList(data, container) {
  const wrapper = document.createElement("div");
  wrapper.className = "list-wrapper";

  const heading = document.createElement("h2");
  heading.textContent = data.title;
  wrapper.appendChild(heading);

  const list = document.createElement("ul");
  list.className = "a2ui-list";

  data.items.forEach(item => {
    const li = document.createElement("li");
    li.className = "list-item";

    const title = document.createElement("div");
    title.className = "item-title";
    title.textContent = item.title;

    const subtitle = document.createElement("div");
    subtitle.className = "item-subtitle";
    subtitle.textContent = item.subtitle;

    li.appendChild(title);
    li.appendChild(subtitle);

    if (item.actions && item.actions.length > 0) {
      const actions = document.createElement("div");
      actions.className = "item-actions";

      item.actions.forEach(a => {
        const link = document.createElement("a");
        link.href = a.url;
        link.target = "_blank";
        link.textContent = a.label;
        actions.appendChild(link);
      });

      li.appendChild(actions);
    }

    list.appendChild(li);
  });

  wrapper.appendChild(list);

  const back = document.createElement("button");
  back.className = "back-btn";
  back.textContent = "← Back to Repo";
  back.addEventListener("click", () => {
    if (window.currentRepo) {
      const { owner, name } = window.currentRepo;
      loadRepo(`${owner}/${name}`, container);
    }
  });

  wrapper.appendChild(back);
  container.appendChild(wrapper);
}