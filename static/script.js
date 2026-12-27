const urlInput = document.getElementById("url");
const fetchBtn = document.getElementById("fetchBtn");
const errorEl = document.getElementById("error");
const loadingEl = document.getElementById("loading");
const preview = document.getElementById("preview");
const player = document.getElementById("player");
const titleEl = document.getElementById("title");
const metaEl = document.getElementById("meta");
const mp4Btn = document.getElementById("mp4Btn");
const mp3Btn = document.getElementById("mp3Btn");
const thumb = document.getElementById("thumb");

function formatDuration(seconds) {
  if (!seconds) return "";
  const h = Math.floor(seconds / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  const s = seconds % 60;
  const pad = (n) => String(n).padStart(2, "0");
  return h > 0 ? `${h}:${pad(m)}:${pad(s)}` : `${m}:${pad(s)}`;
}

async function fetchInfo() {
  const url = urlInput.value.trim();
  errorEl.textContent = "";
  preview.hidden = true;

  if (!url) {
    errorEl.textContent = "Please paste a YouTube link.";
    return;
  }

  loadingEl.hidden = false;
  fetchBtn.disabled = true;

  try {
    const res = await fetch("/api/info", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url }),
    });
    const data = await res.json();

    if (!res.ok) {
      errorEl.textContent = data.error || "Something went wrong.";
      return;
    }

    thumb.src = data.thumbnail || `https://i.ytimg.com/vi/${data.video_id}/hqdefault.jpg`;
    titleEl.textContent = data.title;
    metaEl.textContent = `${data.uploader || ""} • ${formatDuration(data.duration)}`;

    const encoded = encodeURIComponent(url);
    mp4Btn.href = `/api/download?url=${encoded}&type=mp4`;
    mp3Btn.href = `/api/download?url=${encoded}&type=mp3`;

    preview.hidden = false;
  } catch (err) {
    errorEl.textContent = "Could not reach the server.";
  } finally {
    loadingEl.hidden = true;
    fetchBtn.disabled = false;
  }
}

fetchBtn.addEventListener("click", fetchInfo);
urlInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter") fetchInfo();
});