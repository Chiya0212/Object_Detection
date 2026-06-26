/* =========================================================================
   VisionTrack front-end behaviour
   - File dropzone (drag & drop + filename preview)
   - Live stream status / pause / reconnect controls
   ========================================================================= */
(function () {
  "use strict";

  /* --------------------------------------------------- File upload dropzone */
  function initDropzone() {
    const dropzone = document.querySelector("[data-dropzone]");
    if (!dropzone) return;

    const field = dropzone.closest(".field");
    const input = field ? field.querySelector('input[type="file"]') : null;
    const nameEl = dropzone.querySelector("[data-file-name]");
    if (!input) return;

    function showName() {
      if (input.files && input.files.length) {
        nameEl.textContent = input.files[0].name;
      } else {
        nameEl.textContent = "";
      }
    }

    dropzone.addEventListener("click", () => input.click());
    input.addEventListener("change", showName);

    ["dragenter", "dragover"].forEach((evt) =>
      dropzone.addEventListener(evt, (e) => {
        e.preventDefault();
        dropzone.classList.add("is-dragover");
      })
    );
    ["dragleave", "drop"].forEach((evt) =>
      dropzone.addEventListener(evt, (e) => {
        e.preventDefault();
        dropzone.classList.remove("is-dragover");
      })
    );
    dropzone.addEventListener("drop", (e) => {
      if (e.dataTransfer && e.dataTransfer.files.length) {
        input.files = e.dataTransfer.files;
        showName();
      }
    });
  }

  /* ------------------------------------------------------ Stream controls */
  function initStream() {
    const img = document.querySelector("[data-stream]");
    if (!img) return;

    const statusBox = document.querySelector("[data-stream-status]");
    const statusText = statusBox ? statusBox.querySelector(".status-text") : null;
    const toggleBtn = document.querySelector("[data-stream-toggle]");
    const reloadBtn = document.querySelector("[data-stream-reload]");
    const baseSrc = img.getAttribute("src");
    let playing = true;

    function setStatus(state, text) {
      if (!statusBox) return;
      statusBox.classList.remove("is-live", "is-error");
      if (state) statusBox.classList.add(state);
      if (statusText && text) statusText.textContent = text;
    }

    img.addEventListener("load", () => setStatus("is-live", "Live"));
    img.addEventListener("error", () =>
      setStatus("is-error", "Stream unavailable")
    );

    function bust() {
      const sep = baseSrc.indexOf("?") === -1 ? "?" : "&";
      return baseSrc + sep + "t=" + Date.now();
    }

    if (toggleBtn) {
      toggleBtn.addEventListener("click", () => {
        playing = !playing;
        if (playing) {
          img.src = bust();
          toggleBtn.textContent = "Pause stream";
          setStatus("is-live", "Live");
        } else {
          img.removeAttribute("src");
          toggleBtn.textContent = "Resume stream";
          setStatus(null, "Paused");
        }
      });
    }

    if (reloadBtn) {
      reloadBtn.addEventListener("click", () => {
        playing = true;
        if (toggleBtn) toggleBtn.textContent = "Pause stream";
        setStatus(null, "Reconnecting…");
        img.src = bust();
      });
    }
  }

  document.addEventListener("DOMContentLoaded", () => {
    initDropzone();
    initStream();
  });
})();
