// ============================================================
//  Gurunathan Business Academy — script.js
// ============================================================

document.addEventListener("DOMContentLoaded", () => {

  // ── Mobile Nav Toggle ──────────────────────────────────────
  const hamburger = document.getElementById("hamburger");
  const navLinks  = document.getElementById("nav-links");
  if (hamburger && navLinks) {
    hamburger.addEventListener("click", () => {
      navLinks.classList.toggle("open");
      const spans = hamburger.querySelectorAll("span");
      spans[0].style.transform = navLinks.classList.contains("open") ? "rotate(45deg) translate(5px,5px)" : "";
      spans[1].style.opacity   = navLinks.classList.contains("open") ? "0" : "1";
      spans[2].style.transform = navLinks.classList.contains("open") ? "rotate(-45deg) translate(5px,-5px)" : "";
    });
    // close when link clicked
    navLinks.querySelectorAll("a").forEach(a =>
      a.addEventListener("click", () => navLinks.classList.remove("open"))
    );
  }

  // ── Flash message auto-dismiss ─────────────────────────────
  document.querySelectorAll(".flash-msg").forEach(msg => {
    const close = msg.querySelector(".flash-close");
    if (close) close.addEventListener("click", () => msg.remove());
    setTimeout(() => msg.style.opacity = "0", 4500);
    setTimeout(() => msg.remove(), 5000);
    msg.style.transition = "opacity .5s";
  });

  // ── Navbar scroll shadow ───────────────────────────────────
  const navbar = document.querySelector(".navbar");
  if (navbar) {
    window.addEventListener("scroll", () => {
      navbar.style.boxShadow = window.scrollY > 20
        ? "0 4px 24px rgba(0,0,0,.25)"
        : "none";
    });
  }

  // ── Scroll-reveal animations ───────────────────────────────
  const revealEls = document.querySelectorAll(
    ".benefit-card, .topic-card, .testi-card, .contact-item, .about-img-box, .about-content"
  );
  if ("IntersectionObserver" in window) {
    const obs = new IntersectionObserver((entries) => {
      entries.forEach(e => {
        if (e.isIntersecting) {
          e.target.style.opacity   = "1";
          e.target.style.transform = "translateY(0)";
          obs.unobserve(e.target);
        }
      });
    }, { threshold: 0.1 });
    revealEls.forEach((el, i) => {
      el.style.opacity   = "0";
      el.style.transform = "translateY(28px)";
      el.style.transition = `opacity .5s ease ${i * 0.06}s, transform .5s ease ${i * 0.06}s`;
      obs.observe(el);
    });
  }

  // ── UPI ID copy ────────────────────────────────────────────
  const upiEl = document.getElementById("upi-id");
  if (upiEl) {
    upiEl.addEventListener("click", () => {
      const text = upiEl.dataset.upi || upiEl.textContent.trim();
      navigator.clipboard.writeText(text).then(() => {
        const orig = upiEl.textContent;
        upiEl.textContent = "✓ Copied!";
        upiEl.style.color = "#065F46";
        setTimeout(() => { upiEl.textContent = orig; upiEl.style.color = ""; }, 1800);
      });
    });
  }

  // ── File upload preview ────────────────────────────────────
  const fileInput   = document.getElementById("screenshot");
  const filePreview = document.getElementById("file-preview");
  const uploadArea  = document.getElementById("upload-area");
  if (fileInput && filePreview) {
    fileInput.addEventListener("change", () => {
      if (fileInput.files[0]) {
        const f = fileInput.files[0];
        const mb = (f.size / 1024 / 1024).toFixed(2);
        filePreview.innerHTML = `✓ <strong>${f.name}</strong> (${mb} MB) — ready to upload`;
        filePreview.style.color = "#065F46";
      }
    });
  }
  if (uploadArea) {
    uploadArea.addEventListener("click", () => fileInput && fileInput.click());
    uploadArea.addEventListener("dragover", e => { e.preventDefault(); uploadArea.classList.add("drag-over"); });
    uploadArea.addEventListener("dragleave", () => uploadArea.classList.remove("drag-over"));
    uploadArea.addEventListener("drop", e => {
      e.preventDefault();
      uploadArea.classList.remove("drag-over");
      if (e.dataTransfer.files[0] && fileInput) {
        fileInput.files = e.dataTransfer.files;
        fileInput.dispatchEvent(new Event("change"));
      }
    });
  }

  // ── Booking form validation ────────────────────────────────
  const bookForm = document.getElementById("book-form");
  if (bookForm) {
    bookForm.addEventListener("submit", e => {
      const phone = bookForm.querySelector('[name="phone"]').value.trim();
      const re    = /^[0-9+\- ]{10,}$/;
      if (!re.test(phone)) {
        e.preventDefault();
        showInlineError("phone-error", "Please enter a valid phone number.");
      }
      const sessionSel = bookForm.querySelector('input[name="session_type"]:checked');
      if (!sessionSel) {
        e.preventDefault();
        showInlineError("session-error", "Please select a session type.");
      }
    });
  }

  function showInlineError(id, msg) {
    const el = document.getElementById(id);
    if (el) { el.textContent = msg; el.style.display = "block"; }
  }

  // ── Payment form ───────────────────────────────────────────
  const payForm = document.getElementById("payment-form");
  if (payForm) {
    payForm.addEventListener("submit", e => {
      const file = document.getElementById("screenshot");
      if (!file || !file.files[0]) {
        e.preventDefault();
        const err = document.getElementById("file-error");
        if (err) { err.textContent = "Please upload your payment screenshot."; err.style.display = "block"; }
      }
    });
  }

  // ── Admin sidebar toggle (mobile) ─────────────────────────
  const sidebarToggle = document.getElementById("sidebar-toggle");
  const sidebar       = document.getElementById("admin-sidebar");
  if (sidebarToggle && sidebar) {
    sidebarToggle.addEventListener("click", () => sidebar.classList.toggle("open"));
  }

  // ── Confirm delete (admin) ─────────────────────────────────
  document.querySelectorAll(".confirm-delete").forEach(btn => {
    btn.addEventListener("click", e => {
      if (!confirm("Delete this booking? This cannot be undone.")) {
        e.preventDefault();
      }
    });
  });

  // ── Counter animation ──────────────────────────────────────
  document.querySelectorAll(".stat-num[data-target]").forEach(el => {
    const target = parseInt(el.dataset.target, 10);
    let current  = 0;
    const step   = Math.ceil(target / 40);
    const timer  = setInterval(() => {
      current = Math.min(current + step, target);
      el.textContent = current + (el.dataset.suffix || "");
      if (current >= target) clearInterval(timer);
    }, 30);
  });

});
