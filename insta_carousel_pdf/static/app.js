const form = document.querySelector("#prepare-form");
const nextButton = document.querySelector("#next-button");
const message = document.querySelector("#message");
const previewTitle = document.querySelector("#preview-title");
const previewSummary = document.querySelector("#preview-summary");
const previewStage = document.querySelector("#preview-stage");
const downloadSection = document.querySelector("#download-section");
const downloadList = document.querySelector("#download-list");

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const link = document.querySelector("#media-link").value.trim();
  const mediaType = document.querySelector("input[name='media_type']:checked").value;

  if (!link) {
    showMessage("Paste an Instagram link or shortcode first.", "error");
    return;
  }

  setLoading(true);
  clearResult();
  showMessage("Preparing preview. This may take a moment while media downloads locally.", "info");

  try {
    const response = await fetch("/api/prepare", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        link,
        media_type: mediaType,
      }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Something went wrong while preparing the preview.");
    }

    renderResult(data);
    showMessage("Preview ready. Check it, then choose a download option.", "success");
  } catch (error) {
    showMessage(error.message, "error");
  } finally {
    setLoading(false);
  }
});

function renderResult(data) {
  previewTitle.textContent = data.title;
  previewSummary.textContent = data.summary;
  previewStage.classList.remove("is-empty");
  previewStage.innerHTML = "";

  if (data.preview.type === "video") {
    const video = document.createElement("video");
    video.src = data.preview.url;
    video.controls = true;
    video.playsInline = true;
    video.preload = "metadata";
    previewStage.append(video);
  } else {
    const image = document.createElement("img");
    image.src = `${data.preview.url}?v=${Date.now()}`;
    image.alt = "Prepared numbered preview";
    previewStage.append(image);
  }

  downloadList.innerHTML = "";
  data.downloads.forEach((item) => {
    const link = document.createElement("a");
    link.className = "download-card";
    link.href = item.url;
    link.innerHTML = `<strong>${escapeHtml(item.label)}</strong><span>${escapeHtml(item.hint)}</span>`;
    downloadList.append(link);
  });
  downloadSection.hidden = false;
}

function clearResult() {
  previewTitle.textContent = "Preview appears here";
  previewSummary.textContent = "Preparing a fresh preview...";
  previewStage.classList.add("is-empty");
  previewStage.innerHTML = `
    <div class="empty-preview">
      <span>Working</span>
      <p>Downloading and preparing your preview.</p>
    </div>
  `;
  downloadList.innerHTML = "";
  downloadSection.hidden = true;
}

function showMessage(text, type) {
  message.textContent = text;
  message.className = `message message-${type}`;
  message.hidden = false;
}

function setLoading(isLoading) {
  nextButton.disabled = isLoading;
  nextButton.classList.toggle("is-loading", isLoading);
}

function escapeHtml(value) {
  const div = document.createElement("div");
  div.textContent = value;
  return div.innerHTML;
}
