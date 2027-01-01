(function () {
  const langs = window.XGUNNER_LANGS || [];
  const dicts = window.XGUNNER_I18N || {};
  const select = document.getElementById("lang");
  const menuBtn = document.querySelector(".menu-btn");
  const navLinks = document.getElementById("nav-links");
  const toast = document.getElementById("toast");

  function detectLang() {
    const params = new URLSearchParams(location.search);
    const fromQuery = params.get("lang");
    const fromStore = localStorage.getItem("xgunner-lang");
    const fromNav = (navigator.language || "en").toLowerCase();
    const candidate = fromQuery || fromStore || fromNav;
    if (candidate.startsWith("zh")) return "zh";
    if (candidate.startsWith("ja")) return "ja";
    if (candidate.startsWith("ko")) return "ko";
    if (candidate.startsWith("de")) return "de";
    if (candidate.startsWith("fr")) return "fr";
    if (candidate.startsWith("es")) return "es";
    if (candidate.startsWith("pt")) return "pt";
    if (dicts[candidate]) return candidate;
    return dicts.en ? "en" : "zh";
  }

  function apply(lang) {
    const dict = dicts[lang] || dicts.zh;
    const meta = langs.find((item) => item.id === lang) || langs[0];
    document.documentElement.lang = meta.html;
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const key = el.getAttribute("data-i18n");
      if (dict[key]) el.textContent = dict[key];
    });
    document.querySelectorAll("[data-copy]").forEach((el) => {
      const key = el.getAttribute("data-copy");
      if (dict[key]) el.textContent = dict[key];
    });
    const titleMap = {
      home: dict.heroTitle,
      setup: dict.setupTitle,
      faq: dict.faqTitle,
      press: dict.pressTitle,
      kit: dict.kitTitle
    };
    const page = document.body.getAttribute("data-page");
    if (titleMap[page]) document.title = titleMap[page] + " | XGUNNER";
    localStorage.setItem("xgunner-lang", lang);
    if (select) select.value = lang;
    const url = new URL(location.href);
    url.searchParams.set("lang", lang);
    history.replaceState({}, "", url);
    document.querySelectorAll(".nav-links a").forEach((link) => {
      const next = new URL(link.href, location.origin);
      next.searchParams.set("lang", lang);
      link.href = next.pathname + next.search;
    });
  }

  if (select) {
    langs.forEach((item) => {
      const option = document.createElement("option");
      option.value = item.id;
      option.textContent = item.label;
      select.appendChild(option);
    });
    select.addEventListener("change", () => apply(select.value));
  }

  if (menuBtn && navLinks) {
    menuBtn.addEventListener("click", () => {
      const open = navLinks.classList.toggle("open");
      menuBtn.setAttribute("aria-expanded", String(open));
    });
  }

  let toastTimer = 0;
  document.querySelectorAll(".copy-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const target = document.getElementById(btn.getAttribute("data-target"));
      if (!target) return;
      try {
        await navigator.clipboard.writeText(target.textContent);
        if (toast) {
          toast.style.display = "block";
          window.clearTimeout(toastTimer);
          toastTimer = window.setTimeout(() => { toast.style.display = "none"; }, 1600);
        }
      } catch (err) {
        target.focus();
      }
    });
  });

  apply(detectLang());
})();
