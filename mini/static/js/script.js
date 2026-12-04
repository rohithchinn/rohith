// Image preview before upload
const fileInput = document.getElementById("fileInput");
const preview = document.getElementById("preview");
if (fileInput && preview) {
  fileInput.addEventListener("change", () => {
    const file = fileInput.files[0];
    if (file) { preview.src = URL.createObjectURL(file); preview.classList.remove("hidden"); }
  });
}

// Show loading overlay while the server processes an upload
document.querySelectorAll("form.show-loader").forEach(form => {
  form.addEventListener("submit", () => document.getElementById("loader").classList.remove("hidden"));
});

// Live camera start / stop
const feed = document.getElementById("liveFeed");
const startBtn = document.getElementById("startBtn");
const stopBtn = document.getElementById("stopBtn");
if (feed && startBtn && stopBtn) {
  startBtn.addEventListener("click", () => {
    const category = document.getElementById("liveCategory");
    const categoryValue = category ? category.value : "all";
    feed.src = feed.dataset.src + "?t=" + Date.now()
      + "&category=" + encodeURIComponent(categoryValue);   // avoid cached stream
    feed.classList.remove("hidden");
  });
  stopBtn.addEventListener("click", () => { feed.src = ""; feed.classList.add("hidden"); });
}
