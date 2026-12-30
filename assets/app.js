/* MensaarLecker v2 — Interactive Client App (Zero dependencies) */
(() => {
  "use strict";

  const I18N = {
    en: {
      subtitle: "Saarland's Mensa companion — live menus, allergens, prices & fries analytics",
      tabMenu: "Menu",
      tabStats: "Stats & Fries",
      tabHistory: "History",
      tierS: "Stud",
      tierM: "Staff",
      tierG: "Guest",
      searchPlaceholder: "Search meals or sides (e.g. Pasta, Pommes, Pizza)...",
      dietAll: "All",
      dietVegan: "Vegan",
      dietVeg: "Vegetarian",
      dietNoPork: "Pork-free",
      dietFries: "With Fries",
      excludeAllergens: "Hide Allergens",
      clearAllergens: "Reset all",
      allergenHint: "Click to exclude meals containing these allergens (saved automatically):",
      allCounters: "All counters",
      showingMeals: (shown, total) => `Showing ${shown} of ${total} meals`,
      closedTodayNext: (todayLabel, nextLabel) =>
        `Mensa is closed today (${todayLabel}) — showing next open menu: ${nextLabel}`,
      closedViewingToday: (todayLabel, nextLabel) =>
        `Mensa is closed today (${todayLabel}). Next open day: ${nextLabel}`,
      openToday: (todayLabel) => `Live menu for today (${todayLabel})`,
      jumpNext: "Jump to next open day →",
      viewToday: "Today",
      openNow: "Open now",
      opensIn: (h, m) => (h > 0 ? `Opens in ${h}h ${m}m` : `Opens in ${m}m`),
      closesIn: (h, m) => (h > 0 ? `Open · ${h}h ${m}m left` : `Open · ${m}m left`),
      closedNow: "Closed",
      upcoming: "Upcoming",
      past: "Past",
      servedTimes: (n, last) => `Served ${n}× · Last ${last}`,
      rareMeal: "New / Rare!",
      allergensCount: (a, n) => `${a} allergen${a === 1 ? "" : "s"} · ${n} total notices`,
      noNotices: "No allergen notices listed",
      noMealsMatch: "No meals match your current filters",
      noMealsMatchSub: "Try relaxing your dietary or allergen filters, or clear the search query.",
      resetFilters: "Reset filters",
      closedCardTitle: "No Mensa menu today",
      closedCardSub: "The cafeterias are closed today (weekend, holiday, or break). Check the upcoming menu!",
      kpiFries: "French Fries Tracker",
      kpiFriesSub: (days, total, pct, wk) => `${days}/${total} open days (${pct}%) · ~${wk}×/week`,
      kpiMeals: "Archived Meals",
      kpiMealsSub: (uniq, days, since) => `${uniq} unique dishes · ${days} days since ${since}`,
      kpiPlant: "Plant-Based Share",
      kpiPlantSub: (veganPct) => `${veganPct}% strictly vegan across history`,
      kpiPizza: "Pizza & Flammkuchen",
      kpiPizzaSub: (next, last) => (next ? `Next spotted: ${next}` : `Last seen: ${last || "—"}`),
      leaderboardTitle: "Mensa Ladies' Favourites (Top 15)",
      friesMeterTitle: "French Fries Meter by Campus",
      weekdayTitle: "Weekday Pattern Heatmap",
      counterTitle: "Counter Breakdown",
      allCampuses: "All campuses",
      exportCsv: "Export CSV",
      histSearch: "Search meal, component, or date...",
      colDate: "Date",
      colCampus: "Campus",
      colCounter: "Counter",
      colMeal: "Meal & Components",
      colTags: "Tags",
      colPrice: "Price",
      prev: "← Prev",
      next: "Next →",
      updated: "Updated",
      friesAlert: "Fries!",
      nextFries: (d) => `Next Fries: ${d}`,
      vegShort: "Veg",
      friesShort: "Fries",
      avgPrice: "avg",
      dietLabels: {
        vegan: "Vegan",
        vegetarian: "Vegetarian",
        organic: "Organic",
        lactose_free: "Lactose-free",
        pork_free: "Pork-free",
        poultry: "Poultry",
        beef: "Beef",
        fish: "Fish",
        pork: "Pork",
        alcohol: "Alcohol",
      },
    },
    de: {
      subtitle: "Dein Saarland-Mensa-Begleiter — Live-Speisepläne, Allergene, Preise & Pommes-Tracker",
      tabMenu: "Speiseplan",
      tabStats: "Statistik & Pommes",
      tabHistory: "Archiv",
      tierS: "Stud.",
      tierM: "Bed.",
      tierG: "Gäste",
      searchPlaceholder: "Gericht oder Beilage suchen (z.B. Pasta, Pommes, Pizza)...",
      dietAll: "Alle",
      dietVegan: "Vegan",
      dietVeg: "Vegetarisch",
      dietNoPork: "Ohne Schwein",
      dietFries: "Mit Pommes",
      excludeAllergens: "Allergene ausblenden",
      clearAllergens: "Zurücksetzen",
      allergenHint: "Klicken, um Gerichte mit diesen Allergenen auszublenden (wird gespeichert):",
      allCounters: "Alle Theken",
      showingMeals: (shown, total) => `${shown} von ${total} Gerichten`,
      closedTodayNext: (todayLabel, nextLabel) =>
        `Heute (${todayLabel}) geschlossen — nächster Speiseplan: ${nextLabel}`,
      closedViewingToday: (todayLabel, nextLabel) =>
        `Heute (${todayLabel}) ist die Mensa geschlossen. Nächster Öffnungstag: ${nextLabel}`,
      openToday: (todayLabel) => `Aktueller Speiseplan für heute (${todayLabel})`,
      jumpNext: "Zum nächsten Öffnungstag →",
      viewToday: "Heute",
      openNow: "Geöffnet",
      opensIn: (h, m) => (h > 0 ? `Öffnet in ${h}h ${m}m` : `Öffnet in ${m}m`),
      closesIn: (h, m) => (h > 0 ? `Offen · noch ${h}h ${m}m` : `Offen · noch ${m}m`),
      closedNow: "Geschlossen",
      upcoming: "Geplant",
      past: "Vergangen",
      servedTimes: (n, last) => `${n}× serviert · Zuletzt ${last}`,
      rareMeal: "Neu / Selten!",
      allergensCount: (a, n) => `${a} Allergen${a === 1 ? "" : "e"} · ${n} Hinweise`,
      noNotices: "Keine Allergenhinweise hinterlegt",
      noMealsMatch: "Keine Gerichte passen zu deinen Filtern",
      noMealsMatchSub: "Passe deine Ernährungs- oder Allergenfilter an oder leere das Suchfeld.",
      resetFilters: "Filter zurücksetzen",
      closedCardTitle: "Heute kein Mensa-Speiseplan",
      closedCardSub: "Die Mensen haben heute geschlossen (Wochenende, Feiertag oder Pause).",
      kpiFries: "Pommes-Tracker",
      kpiFriesSub: (days, total, pct, wk) => `${days}/${total} Öffnungstage (${pct}%) · ~${wk}×/Woche`,
      kpiMeals: "Archivierte Gerichte",
      kpiMealsSub: (uniq, days, since) => `${uniq} verschiedene Gerichte · ${days} Tage seit ${since}`,
      kpiPlant: "Pflanzlicher Anteil",
      kpiPlantSub: (veganPct) => `${veganPct}% rein vegan im gesamten Archiv`,
      kpiPizza: "Pizza & Flammkuchen",
      kpiPizzaSub: (next, last) => (next ? `Nächste Sichtung: ${next}` : `Zuletzt gesehen: ${last || "—"}`),
      leaderboardTitle: "Lieblingsgerichte der Mensa-Damen (Top 15)",
      friesMeterTitle: "Pommes-Meter nach Standort",
      weekdayTitle: "Wochentags-Heatmap",
      counterTitle: "Theken-Übersicht",
      allCampuses: "Alle Standorte",
      exportCsv: "CSV-Export",
      histSearch: "Gericht, Beilage oder Datum suchen...",
      colDate: "Datum",
      colCampus: "Standort",
      colCounter: "Theke",
      colMeal: "Gericht & Beilagen",
      colTags: "Tags",
      colPrice: "Preis",
      prev: "← Zurück",
      next: "Weiter →",
      updated: "Stand",
      friesAlert: "Pommes!",
      nextFries: (d) => `Nächste Pommes: ${d}`,
      vegShort: "Veg.",
      friesShort: "Pommes",
      avgPrice: "Ø",
      dietLabels: {
        vegan: "Vegan",
        vegetarian: "Vegetarisch",
        organic: "Bio",
        lactose_free: "Laktosefrei",
        pork_free: "Ohne Schwein",
        poultry: "Geflügel",
        beef: "Rind",
        fish: "Fisch",
        pork: "Schweinefleisch",
        alcohol: "Alkohol",
      },
    },
  };

  const DIET_EMOJI = {
    vegan: "🌱",
    vegetarian: "🥗",
    organic: "🌿",
    lactose_free: "🥛",
    pork_free: "✨",
    poultry: "🍗",
    beef: "🐄",
    fish: "🐟",
    pork: "🐷",
    alcohol: "🍷",
  };

  const FRIES_RE = /\b(pommes(\s+frites)?|french\s+fries|süßkartoffelpommes|kartoffelpommes|frites)\b/i;

  function loadEmbeddedData() {
    const el = document.getElementById("mensaar-data");
    if (!el) return null;
    try {
      return JSON.parse(el.textContent);
    } catch (err) {
      console.error("Failed parsing embedded MensaarLecker data:", err);
      return null;
    }
  }

  function escapeHtml(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function normalizeMealKey(name) {
    return String(name || "")
      .trim()
      .replace(/\s+/g, " ")
      .replace(/^(klima\s*teller\s*:|„?rein\s+pflanzlich“?\s*:?|aktion\s*:|neu\s*:)\s*/i, "")
      .trim()
      .toLowerCase();
  }

  function getBerlinNow() {
    const now = new Date();
    const parts = new Intl.DateTimeFormat("en-CA", {
      timeZone: "Europe/Berlin",
      year: "numeric",
      month: "2-digit",
      day: "2-digit",
      hour: "2-digit",
      minute: "2-digit",
      hour12: false,
    }).formatToParts(now);
    const map = {};
    for (const p of parts) map[p.type] = p.value;
    const hour = map.hour === "24" ? 0 : parseInt(map.hour, 10);
    const minute = parseInt(map.minute, 10);
    return {
      isoDate: `${map.year}-${map.month}-${map.day}`,
      hhmm: `${String(hour).padStart(2, "0")}:${String(minute).padStart(2, "0")}`,
      totalMinutes: hour * 60 + minute,
    };
  }

  function formatDatePretty(isoDate, lang) {
    if (!isoDate) return "";
    const [y, m, d] = isoDate.split("-").map(Number);
    const dt = new Date(Date.UTC(y, m - 1, d, 12, 0, 0));
    return new Intl.DateTimeFormat(lang === "de" ? "de-DE" : "en-US", {
      weekday: "short",
      month: "short",
      day: "numeric",
      timeZone: "UTC",
    }).format(dt);
  }

  function formatWeekdayShort(isoDate, lang) {
    const [y, m, d] = isoDate.split("-").map(Number);
    const dt = new Date(Date.UTC(y, m - 1, d, 12, 0, 0));
    return new Intl.DateTimeFormat(lang === "de" ? "de-DE" : "en-US", {
      weekday: "short",
      timeZone: "UTC",
    }).format(dt);
  }

  function formatDayMonth(isoDate, lang) {
    const [y, m, d] = isoDate.split("-").map(Number);
    const dt = new Date(Date.UTC(y, m - 1, d, 12, 0, 0));
    return new Intl.DateTimeFormat(lang === "de" ? "de-DE" : "en-US", {
      day: "2-digit",
      month: "short",
      timeZone: "UTC",
    }).format(dt);
  }

  function mealHasFries(meal) {
    if (FRIES_RE.test(meal.name || "")) return true;
    for (const c of meal.components || []) {
      const text = typeof c === "string" ? c : c.name || "";
      if (FRIES_RE.test(text)) return true;
    }
    return false;
  }

  function parseMinutes(hhmm) {
    if (!hhmm || !hhmm.includes(":")) return null;
    const [h, m] = hhmm.split(":").map(Number);
    return Number.isFinite(h) && Number.isFinite(m) ? h * 60 + m : null;
  }

  function getCounterStatus(dayDate, hours, berlin, t) {
    if (dayDate > berlin.isoDate) return { cls: "upcoming", label: t.upcoming };
    if (dayDate < berlin.isoDate) return { cls: "closed", label: t.past };
    const startM = parseMinutes(hours?.start);
    const endM = parseMinutes(hours?.end);
    if (startM == null || endM == null) return { cls: "upcoming", label: t.upcoming };
    if (berlin.totalMinutes < startM) {
      const diff = startM - berlin.totalMinutes;
      return { cls: "soon", label: t.opensIn(Math.floor(diff / 60), diff % 60) };
    }
    if (berlin.totalMinutes <= endM) {
      const diff = endM - berlin.totalMinutes;
      return { cls: "open", label: t.closesIn(Math.floor(diff / 60), diff % 60) };
    }
    return { cls: "closed", label: t.closedNow };
  }

  function initApp(DATA) {
    const params = new URLSearchParams(window.location.search);
    const paramTheme = params.get("theme");
    const savedTheme = localStorage.getItem("mensaar_theme");
    const prefersDark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
    const savedLang = params.get("lang") || localStorage.getItem("mensaar_lang") || "en";
    const savedTier = localStorage.getItem("mensaar_tier") || "s";
    const savedAllergens = JSON.parse(localStorage.getItem("mensaar_excluded_allergens") || "[]");

    const state = {
      theme: (paramTheme === "light" || paramTheme === "dark") ? paramTheme : (savedTheme || (prefersDark ? "dark" : "light")),
      lang: savedLang === "de" ? "de" : "en",
      tier: ["s", "m", "g"].includes(savedTier) ? savedTier : "s",
      activeTab: "menu",
      campus: "sb",
      selectedDate: null,
      counterFilter: "all",
      dietFilter: "all",
      searchQuery: "",
      excludedAllergens: new Set(Array.isArray(savedAllergens) ? savedAllergens : []),
      allergenDrawerOpen: false,
      statsCampus: "all",
      histSearch: "",
      histCampus: "all",
      histCounter: "all",
      histDiet: "all",
      histSortCol: "date",
      histSortDir: "desc",
      histPage: 1,
      histPageSize: 25,
    };

    const meta = DATA.meta || {};
    const current = DATA.current || {};
    const history = DATA.history || [];
    const stats = DATA.stats || {};
    const locations = meta.locations || {};
    const notices = meta.notices || {};
    const allergenGroups = meta.allergen_groups || [];
    const menus = current.menus || {};

    // Determine visible campuses (primary + any others with live menus or history)
    const activeCampusIds = Object.keys(locations).filter((locId) => {
      const hasLive = (menus[locId] || []).length > 0;
      const hasHist = history.some((r) => r.location === locId);
      return hasLive || hasHist;
    });
    if (!activeCampusIds.includes(state.campus) && activeCampusIds.length > 0) {
      state.campus = activeCampusIds[0];
    }

    function applyTheme() {
      document.documentElement.setAttribute("data-theme", state.theme);
      const btn = document.getElementById("theme-toggle");
      if (btn) btn.textContent = state.theme === "dark" ? "☀️ Light" : "🌙 Dark";
    }

    function pickDefaultDateForCampus(campusId) {
      const berlin = getBerlinNow();
      const days = menus[campusId] || [];
      const todayEntry = days.find((d) => d.date === berlin.isoDate);
      if (todayEntry) return todayEntry.date;
      const nextOpen = days.find((d) => d.date >= berlin.isoDate);
      if (nextOpen) return nextOpen.date;
      return days.length > 0 ? days[days.length - 1].date : berlin.isoDate;
    }

    state.selectedDate = pickDefaultDateForCampus(state.campus);

    function renderStaticText() {
      const t = I18N[state.lang];
      document.documentElement.lang = state.lang;
      document.getElementById("hero-subtitle").textContent = t.subtitle;
      document.getElementById("tab-btn-menu").innerHTML = `🍽️ <span>${t.tabMenu}</span>`;
      document.getElementById("tab-btn-stats").innerHTML = `📊 <span>${t.tabStats}</span>`;
      document.getElementById("tab-btn-history").innerHTML = `📜 <span>${t.tabHistory}</span>`;
      document.getElementById("tier-s").textContent = `€ ${t.tierS}`;
      document.getElementById("tier-m").textContent = `€ ${t.tierM}`;
      document.getElementById("tier-g").textContent = `€ ${t.tierG}`;

      for (const tier of ["s", "m", "g"]) {
        document.getElementById(`tier-${tier}`).classList.toggle("active", state.tier === tier);
      }
      document.getElementById("lang-en").classList.toggle("active", state.lang === "en");
      document.getElementById("lang-de").classList.toggle("active", state.lang === "de");

      const berlin = getBerlinNow();
      const clockEl = document.getElementById("berlin-clock");
      if (clockEl) {
        clockEl.innerHTML = `<span class="live-dot"></span> ${berlin.hhmm} CET · ${t.updated} ${(current.updated_at || "").slice(0, 10)}`;
      }
    }

    function renderCampusBar() {
      const bar = document.getElementById("campus-bar");
      bar.innerHTML = activeCampusIds
        .map((locId) => {
          const loc = locations[locId] || {};
          const days = menus[locId] || [];
          const totalMeals = days.reduce(
            (acc, d) => acc + (d.counters || []).reduce((s, c) => s + (c.meals || []).length, 0),
            0
          );
          const activeCls = locId === state.campus ? "active" : "";
          const label = loc.short_name || locId.toUpperCase();
          return `<button class="campus-pill ${activeCls}" data-campus="${escapeHtml(locId)}" type="button">
            <span>${escapeHtml(label)}</span>
            <span class="pill-count">${totalMeals}</span>
          </button>`;
        })
        .join("");

      bar.querySelectorAll(".campus-pill").forEach((btn) => {
        btn.addEventListener("click", () => {
          state.campus = btn.dataset.campus;
          state.counterFilter = "all";
          state.selectedDate = pickDefaultDateForCampus(state.campus);
          renderMenuView();
        });
      });
    }

    function renderStatusBanner() {
      const t = I18N[state.lang];
      const berlin = getBerlinNow();
      const days = menus[state.campus] || [];
      const todayDay = days.find((d) => d.date === berlin.isoDate);
      const nextOpen = days.find((d) => d.date >= berlin.isoDate);
      const banner = document.getElementById("status-banner");

      const todayLabel = formatDatePretty(berlin.isoDate, state.lang);
      if (todayDay) {
        const anyOpen = (todayDay.counters || []).some(
          (c) => getCounterStatus(todayDay.date, c.opening_hours, berlin, t).cls === "open"
        );
        banner.className = `status-banner ${anyOpen ? "is-open" : ""}`;
        const tomorrow = days.find((d) => d.date > berlin.isoDate);
        banner.innerHTML = `
          <div class="status-banner-text">
            <span>${anyOpen ? "🟢" : "📅"}</span>
            <span>${escapeHtml(t.openToday(todayLabel))}</span>
          </div>
          <div class="status-banner-actions">
            ${
              tomorrow && state.selectedDate === berlin.isoDate
                ? `<button class="btn-chip" id="banner-jump-tomorrow" type="button">${escapeHtml(formatDatePretty(tomorrow.date, state.lang))} →</button>`
                : ""
            }
            ${
              state.selectedDate !== berlin.isoDate
                ? `<button class="btn-chip primary" id="banner-jump-today" type="button">${escapeHtml(t.viewToday)}</button>`
                : ""
            }
          </div>`;
        const jTom = document.getElementById("banner-jump-tomorrow");
        if (jTom) jTom.onclick = () => { state.selectedDate = tomorrow.date; renderMenuView(); };
        const jTod = document.getElementById("banner-jump-today");
        if (jTod) jTod.onclick = () => { state.selectedDate = berlin.isoDate; renderMenuView(); };
      } else {
        banner.className = "status-banner is-closed";
        const nextLabel = nextOpen ? formatDatePretty(nextOpen.date, state.lang) : "—";
        const viewingToday = state.selectedDate === berlin.isoDate;
        const msg = viewingToday
          ? t.closedViewingToday(todayLabel, nextLabel)
          : t.closedTodayNext(todayLabel, nextLabel);
        banner.innerHTML = `
          <div class="status-banner-text">
            <span>🌙</span>
            <span>${escapeHtml(msg)}</span>
          </div>
          <div class="status-banner-actions">
            ${
              nextOpen && viewingToday
                ? `<button class="btn-chip primary" id="banner-jump-next" type="button">${escapeHtml(t.jumpNext)}</button>`
                : ""
            }
            ${
              !viewingToday
                ? `<button class="btn-chip" id="banner-view-today" type="button">${escapeHtml(t.viewToday)}</button>`
                : ""
            }
          </div>`;
        const jNext = document.getElementById("banner-jump-next");
        if (jNext) jNext.onclick = () => { state.selectedDate = nextOpen.date; renderMenuView(); };
        const vToday = document.getElementById("banner-view-today");
        if (vToday) vToday.onclick = () => { state.selectedDate = berlin.isoDate; renderMenuView(); };
      }
    }

    function renderDayStrip() {
      const strip = document.getElementById("day-strip");
      const berlin = getBerlinNow();
      const days = menus[state.campus] || [];

      if (days.length === 0) {
        strip.innerHTML = "";
        return;
      }

      strip.innerHTML = days
        .map((day) => {
          const allMeals = (day.counters || []).flatMap((c) => c.meals || []);
          const hasFries = allMeals.some(mealHasFries);
          const hasVegan = allMeals.some((m) => (m.dietary || []).includes("vegan"));
          const isToday = day.date === berlin.isoDate;
          const activeCls = day.date === state.selectedDate ? "active" : "";
          const wd = isToday
            ? state.lang === "de" ? "Heute" : "Today"
            : formatWeekdayShort(day.date, state.lang);
          const dm = formatDayMonth(day.date, state.lang);
          const icons = `${hasVegan ? "🌱" : ""}${hasFries ? "🍟" : ""}` || `${allMeals.length}`;
          return `<button class="day-pill ${activeCls}" data-date="${escapeHtml(day.date)}" type="button">
            <span class="day-wd">${escapeHtml(wd)}</span>
            <span class="day-num">${escapeHtml(dm)}</span>
            <span class="day-icons">${icons}</span>
          </button>`;
        })
        .join("");

      strip.querySelectorAll(".day-pill").forEach((btn) => {
        btn.addEventListener("click", () => {
          state.selectedDate = btn.dataset.date;
          state.counterFilter = "all";
          renderMenuView();
        });
      });
    }

    function renderFilterPanel() {
      const t = I18N[state.lang];
      const panel = document.getElementById("filter-panel");
      const excludedCount = state.excludedAllergens.size;

      panel.innerHTML = `
        <div class="filter-top">
          <div class="search-box">
            <span class="search-icon">🔍</span>
            <input id="menu-search-input" type="search" value="${escapeHtml(state.searchQuery)}" placeholder="${escapeHtml(t.searchPlaceholder)}" aria-label="Search meals"/>
          </div>
          <div class="diet-chips">
            <button type="button" class="filter-chip ${state.dietFilter === "all" ? "active" : ""}" data-diet="all">${escapeHtml(t.dietAll)}</button>
            <button type="button" class="filter-chip ${state.dietFilter === "vegan" ? "active-green" : ""}" data-diet="vegan">🌱 ${escapeHtml(t.dietVegan)}</button>
            <button type="button" class="filter-chip ${state.dietFilter === "vegetarian" ? "active-green" : ""}" data-diet="vegetarian">🥗 ${escapeHtml(t.dietVeg)}</button>
            <button type="button" class="filter-chip ${state.dietFilter === "no_pork" ? "active" : ""}" data-diet="no_pork">🚫🐷 ${escapeHtml(t.dietNoPork)}</button>
            <button type="button" class="filter-chip ${state.dietFilter === "fries" ? "active-accent" : ""}" data-diet="fries">🍟 ${escapeHtml(t.dietFries)}</button>
            <button type="button" class="filter-chip ${excludedCount > 0 ? "active-accent" : ""}" id="toggle-allergen-drawer">
              ⚠️ ${escapeHtml(t.excludeAllergens)}${excludedCount > 0 ? ` (${excludedCount})` : ""}
            </button>
          </div>
        </div>
        <div class="allergen-drawer ${state.allergenDrawerOpen ? "open" : ""}" id="allergen-drawer">
          <div class="allergen-drawer-header">
            <span>${escapeHtml(t.allergenHint)}</span>
            ${excludedCount > 0 ? `<button type="button" class="btn-chip" id="clear-allergens-btn">${escapeHtml(t.clearAllergens)}</button>` : ""}
          </div>
          <div class="allergen-grid">
            ${allergenGroups
              .map((g) => {
                const isEx = state.excludedAllergens.has(g.id);
                const lbl = state.lang === "de" ? g.label_de : g.label_en;
                return `<button type="button" class="allergen-pill ${isEx ? "excluded" : ""}" data-ag="${escapeHtml(g.id)}">
                  <span>${g.emoji}</span>
                  <span>${escapeHtml(lbl)}</span>
                </button>`;
              })
              .join("")}
          </div>
        </div>`;

      const searchEl = document.getElementById("menu-search-input");
      searchEl.addEventListener("input", (e) => {
        state.searchQuery = e.target.value;
        renderMealsGrid();
      });

      panel.querySelectorAll("[data-diet]").forEach((btn) => {
        btn.addEventListener("click", () => {
          state.dietFilter = btn.dataset.diet;
          renderFilterPanel();
          renderMealsGrid();
        });
      });

      document.getElementById("toggle-allergen-drawer").addEventListener("click", () => {
        state.allergenDrawerOpen = !state.allergenDrawerOpen;
        renderFilterPanel();
      });

      const clearBtn = document.getElementById("clear-allergens-btn");
      if (clearBtn) {
        clearBtn.addEventListener("click", () => {
          state.excludedAllergens.clear();
          localStorage.setItem("mensaar_excluded_allergens", "[]");
          renderFilterPanel();
          renderMealsGrid();
        });
      }

      panel.querySelectorAll("[data-ag]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const id = btn.dataset.ag;
          if (state.excludedAllergens.has(id)) state.excludedAllergens.delete(id);
          else state.excludedAllergens.add(id);
          localStorage.setItem(
            "mensaar_excluded_allergens",
            JSON.stringify(Array.from(state.excludedAllergens))
          );
          renderFilterPanel();
          renderMealsGrid();
        });
      });
    }

    function getExcludedNoticeCodes() {
      const codes = new Set();
      for (const g of allergenGroups) {
        if (state.excludedAllergens.has(g.id)) {
          for (const c of g.codes || []) codes.add(c);
        }
      }
      return codes;
    }

    function renderMealsGrid() {
      const t = I18N[state.lang];
      const berlin = getBerlinNow();
      const days = menus[state.campus] || [];
      const day = days.find((d) => d.date === state.selectedDate);
      const grid = document.getElementById("meals-grid");
      const resultsBar = document.getElementById("results-bar");

      if (!day || !(day.counters || []).length) {
        resultsBar.innerHTML = "";
        const nextOpen = days.find((d) => d.date >= berlin.isoDate);
        grid.className = "";
        grid.innerHTML = `
          <div class="empty-card">
            <div class="empty-emoji">🦉🌙</div>
            <h3>${escapeHtml(t.closedCardTitle)}</h3>
            <p>${escapeHtml(t.closedCardSub)}</p>
            ${
              nextOpen
                ? `<button type="button" class="btn-chip primary" id="empty-jump-next">${escapeHtml(t.jumpNext)} (${escapeHtml(formatDatePretty(nextOpen.date, state.lang))})</button>`
                : ""
            }
          </div>`;
        const jump = document.getElementById("empty-jump-next");
        if (jump && nextOpen) {
          jump.onclick = () => { state.selectedDate = nextOpen.date; renderMenuView(); };
        }
        return;
      }

      const counterNames = (day.counters || []).map((c) => c.display_name || c.id);
      const allFlat = [];
      for (const counter of day.counters || []) {
        for (const meal of counter.meals || []) {
          allFlat.push({ counter, meal });
        }
      }

      const q = state.searchQuery.trim().toLowerCase();
      const excludedCodes = getExcludedNoticeCodes();

      const filtered = allFlat.filter(({ counter, meal }) => {
        if (state.counterFilter !== "all" && (counter.display_name || counter.id) !== state.counterFilter) {
          return false;
        }
        const dietary = meal.dietary || [];
        if (state.dietFilter === "vegan" && !dietary.includes("vegan")) return false;
        if (state.dietFilter === "vegetarian" && !dietary.includes("vegetarian") && !dietary.includes("vegan")) return false;
        if (state.dietFilter === "no_pork" && dietary.includes("pork")) return false;
        if (state.dietFilter === "fries" && !mealHasFries(meal)) return false;

        if (excludedCodes.size > 0) {
          const allMealNotices = meal.all_notices || meal.notices || [];
          if (allMealNotices.some((code) => excludedCodes.has(code))) return false;
          if (state.excludedAllergens.has("pork") && dietary.includes("pork")) return false;
        }

        if (q) {
          const hay = [
            meal.name,
            counter.display_name,
            ...(meal.components || []).map((c) => (typeof c === "string" ? c : c.name)),
          ]
            .join(" ")
            .toLowerCase();
          if (!hay.includes(q)) return false;
        }
        return true;
      });

      resultsBar.innerHTML = `
        <span>${escapeHtml(t.showingMeals(filtered.length, allFlat.length))} · <strong>${escapeHtml(formatDatePretty(day.date, state.lang))}</strong></span>
        <div class="counter-filter-row">
          <button type="button" class="filter-chip ${state.counterFilter === "all" ? "active" : ""}" data-cf="all">${escapeHtml(t.allCounters)}</button>
          ${counterNames
            .map(
              (cn) => `<button type="button" class="filter-chip ${state.counterFilter === cn ? "active" : ""}" data-cf="${escapeHtml(cn)}">${escapeHtml(cn)}</button>`
            )
            .join("")}
        </div>`;

      resultsBar.querySelectorAll("[data-cf]").forEach((btn) => {
        btn.addEventListener("click", () => {
          state.counterFilter = btn.dataset.cf;
          renderMealsGrid();
        });
      });

      if (filtered.length === 0) {
        grid.className = "";
        grid.innerHTML = `
          <div class="empty-card">
            <div class="empty-emoji">🔍</div>
            <h3>${escapeHtml(t.noMealsMatch)}</h3>
            <p>${escapeHtml(t.noMealsMatchSub)}</p>
            <button type="button" class="btn-chip primary" id="empty-reset-filters">${escapeHtml(t.resetFilters)}</button>
          </div>`;
        document.getElementById("empty-reset-filters").onclick = () => {
          state.dietFilter = "all";
          state.counterFilter = "all";
          state.searchQuery = "";
          state.excludedAllergens.clear();
          localStorage.setItem("mensaar_excluded_allergens", "[]");
          renderFilterPanel();
          renderMealsGrid();
        };
        return;
      }

      const freqIndex = stats.meal_frequency || {};
      grid.className = "meals-grid";
      grid.innerHTML = filtered
        .map(({ counter, meal }, idx) => {
          const accentColor = counter.color || "#003c71";
          const oh = counter.opening_hours || {};
          const hoursStr = oh.start && oh.end ? `${oh.start}–${oh.end}` : "";
          const status = getCounterStatus(day.date, oh, berlin, t);
          const prices = meal.prices || {};
          const activePrice = prices[state.tier] || prices.s || prices.m || prices.g;
          const allPricesTip = ["s", "m", "g"]
            .filter((k) => prices[k])
            .map((k) => `${I18N[state.lang][`tier${k.toUpperCase()}`]}: €${prices[k]}`)
            .join(" · ");

          const mKey = normalizeMealKey(meal.name);
          const freq = freqIndex[mKey];
          const freqCount = freq ? freq.count : 1;
          const isFries = mealHasFries(meal);

          const dietBadges = [];
          const dietary = meal.dietary || [];
          if (dietary.includes("vegan")) {
            dietBadges.push(`<span class="badge badge-vegan">🌱 ${escapeHtml(t.dietLabels.vegan)}</span>`);
          } else if (dietary.includes("vegetarian")) {
            dietBadges.push(`<span class="badge badge-veg">🥗 ${escapeHtml(t.dietLabels.vegetarian)}</span>`);
          }
          for (const tag of ["organic", "poultry", "beef", "fish", "pork", "lactose_free"]) {
            if (dietary.includes(tag)) {
              const cls = tag === "pork" ? "badge-pork" : "badge-meat";
              dietBadges.push(`<span class="badge ${cls}">${DIET_EMOJI[tag] || ""} ${escapeHtml(t.dietLabels[tag] || tag)}</span>`);
            }
          }
          if (isFries) {
            dietBadges.push(`<span class="badge badge-fries">🍟 ${escapeHtml(t.friesAlert)}</span>`);
          }

          const freqBadge =
            freqCount >= 2
              ? `<button type="button" class="badge badge-freq" data-jump-meal="${escapeHtml(meal.name)}">🔥 ${escapeHtml(t.servedTimes(freqCount, freq.last_seen))}</button>`
              : `<span class="badge badge-rare">✨ ${escapeHtml(t.rareMeal)}</span>`;

          const compsHtml = (meal.components || [])
            .map((c) => {
              const cName = typeof c === "string" ? c : c.name;
              const cf = FRIES_RE.test(cName);
              return `<span class="comp-pill ${cf ? "is-fries" : ""}">${cf ? "🍟 " : ""}${escapeHtml(cName)}</span>`;
            })
            .join("");

          const allCodes = meal.all_notices || meal.notices || [];
          const allergenCount = (meal.allergens || []).length;
          const noticePills = allCodes
            .map((code) => {
              const info = notices[code];
              const label = info ? (state.lang === "de" ? info.de : info.en) : code;
              const isAlg = info ? info.isAllergen : (meal.allergens || []).includes(code);
              return `<span class="notice-pill ${isAlg ? "is-allergen" : ""}" title="${escapeHtml(code)}">${escapeHtml(label)}</span>`;
            })
            .join("");

          return `<article class="meal-card">
            <div class="meal-accent-bar" style="background:${escapeHtml(accentColor)}"></div>
            <div class="meal-body">
              <div class="meal-top-meta">
                <div class="counter-info">
                  <div class="counter-row">
                    <span class="counter-badge">
                      <span class="counter-dot" style="background:${escapeHtml(accentColor)}"></span>
                      ${escapeHtml(counter.display_name || counter.id)}
                    </span>
                    ${counter.description ? `<span class="counter-desc">${escapeHtml(counter.description)}</span>` : ""}
                  </div>
                  <div class="hours-row">
                    <span>${escapeHtml(hoursStr)}</span>
                    <span class="open-badge ${status.cls}">${escapeHtml(status.label)}</span>
                  </div>
                </div>
                ${
                  activePrice
                    ? `<span class="price-pill" title="${escapeHtml(allPricesTip)}">€${escapeHtml(activePrice)}</span>`
                    : ""
                }
              </div>

              <h3 class="meal-title">${escapeHtml(meal.name)}</h3>

              <div class="badge-row">
                ${dietBadges.join("")}
                ${freqBadge}
              </div>

              ${compsHtml ? `<div class="components-list">${compsHtml}</div>` : ""}

              <div class="meal-footer">
                ${
                  allCodes.length > 0
                    ? `<button type="button" class="notice-toggle" data-notice-idx="${idx}" aria-expanded="false">
                        <span>⚠️ ${escapeHtml(t.allergensCount(allergenCount, allCodes.length))}</span>
                        <span>▾</span>
                      </button>
                      <div class="notice-list" id="notices-${idx}">${noticePills}</div>`
                    : `<span class="notice-toggle" style="cursor:default;opacity:0.65">✓ ${escapeHtml(t.noNotices)}</span>`
                }
              </div>
            </div>
          </article>`;
        })
        .join("");

      grid.querySelectorAll(".notice-toggle[data-notice-idx]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const list = document.getElementById(`notices-${btn.dataset.noticeIdx}`);
          const open = list.classList.toggle("open");
          btn.setAttribute("aria-expanded", String(open));
        });
      });

      grid.querySelectorAll("[data-jump-meal]").forEach((btn) => {
        btn.addEventListener("click", () => {
          state.histSearch = btn.dataset.jumpMeal;
          state.histPage = 1;
          switchTab("history");
        });
      });
    }

    function renderMenuView() {
      renderCampusBar();
      renderStatusBanner();
      renderDayStrip();
      renderFilterPanel();
      renderMealsGrid();
    }

    function renderStatsView() {
      const t = I18N[state.lang];
      const summary = stats.summary || {};
      const fries = stats.fries || {};
      const pizza = stats.pizza || {};
      const weekdays = stats.weekdays || [];
      const counters = stats.counters || [];

      document.getElementById("kpi-grid").innerHTML = `
        <div class="kpi-card kpi-fries">
          <div class="kpi-label">🍟 ${escapeHtml(t.kpiFries)}</div>
          <div class="kpi-value">${fries.total_appearances || 0}×</div>
          <div class="kpi-sub">${escapeHtml(t.kpiFriesSub(fries.days_with_fries || 0, fries.open_days || 0, fries.day_rate_pct || 0, fries.avg_per_week || 0))}</div>
          ${fries.next_upcoming ? `<div style="margin-top:8px"><span class="badge badge-fries">🚨 ${escapeHtml(t.nextFries(fries.next_upcoming))}</span></div>` : ""}
        </div>
        <div class="kpi-card">
          <div class="kpi-label">🍽️ ${escapeHtml(t.kpiMeals)}</div>
          <div class="kpi-value">${summary.total_meals || 0}</div>
          <div class="kpi-sub">${escapeHtml(t.kpiMealsSub(summary.unique_meals || 0, summary.days_tracked || 0, summary.first_date || "—"))}</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">🌱 ${escapeHtml(t.kpiPlant)}</div>
          <div class="kpi-value">${summary.veg_pct || 0}%</div>
          <div class="kpi-sub">${escapeHtml(t.kpiPlantSub(summary.vegan_pct || 0))}</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">🍕 ${escapeHtml(t.kpiPizza)}</div>
          <div class="kpi-value">${pizza.total_appearances || 0}×</div>
          <div class="kpi-sub">${escapeHtml(t.kpiPizzaSub(pizza.next_upcoming, pizza.last_seen))}</div>
        </div>`;

      // Leaderboard — order campus pills by LOCATIONS_META priority (UdS, HTW CRB, Homburg first!)
      const boardByLoc = (stats.leaderboard || {}).by_location || {};
      const orderedLocs = Object.keys(locations).filter((id) => boardByLoc[id]);
      const extraLocs = Object.keys(boardByLoc).filter((id) => !orderedLocs.includes(id));
      const boardCampuses = ["all", ...orderedLocs, ...extraLocs];
      const boardItems =
        state.statsCampus === "all"
          ? (stats.leaderboard || {}).all || []
          : boardByLoc[state.statsCampus] || [];
      const maxCount = Math.max(1, ...boardItems.map((x) => x.count));

      const lbEl = document.getElementById("leaderboard-panel");
      lbEl.innerHTML = `
        <div class="panel-header">
          <h2 class="panel-title">👑 ${escapeHtml(t.leaderboardTitle)}</h2>
          <div class="counter-filter-row">
            ${boardCampuses
              .slice(0, 5)
              .map((cId) => {
                const lbl = cId === "all" ? t.allCampuses : (locations[cId]?.short_name || cId.toUpperCase());
                return `<button type="button" class="filter-chip ${state.statsCampus === cId ? "active" : ""}" data-sc="${escapeHtml(cId)}">${escapeHtml(lbl)}</button>`;
              })
              .join("")}
          </div>
        </div>
        <div class="bar-list">
          ${boardItems
            .map((item, i) => {
              const pct = Math.round((item.count / maxCount) * 100);
              const icon = (item.dietary || []).includes("vegan")
                ? "🌱 "
                : (item.dietary || []).includes("vegetarian")
                  ? "🥗 "
                  : "";
              return `<div class="bar-item" data-jump-meal="${escapeHtml(item.name)}">
                <div class="bar-item-top">
                  <div><span class="bar-rank">#${i + 1}</span><span class="bar-name">${icon}${escapeHtml(item.name)}</span></div>
                  <span class="bar-count">${item.count}×</span>
                </div>
                <div class="bar-track"><div class="bar-fill" style="width:${pct}%"></div></div>
              </div>`;
            })
            .join("")}
        </div>`;

      lbEl.querySelectorAll("[data-sc]").forEach((btn) => {
        btn.addEventListener("click", () => {
          state.statsCampus = btn.dataset.sc;
          renderStatsView();
        });
      });
      lbEl.querySelectorAll("[data-jump-meal]").forEach((row) => {
        row.addEventListener("click", () => {
          state.histSearch = row.dataset.jumpMeal;
          state.histPage = 1;
          switchTab("history");
        });
      });

      // Fries Meter by Campus
      const friesByLoc = fries.by_location || {};
      const friesEntries = Object.entries(friesByLoc).sort((a, b) => b[1].day_rate_pct - a[1].day_rate_pct);
      document.getElementById("fries-meter-panel").innerHTML = `
        <div class="panel-header">
          <h2 class="panel-title">🍟 ${escapeHtml(t.friesMeterTitle)}</h2>
        </div>
        <div class="bar-list">
          ${friesEntries
            .map(([locId, f]) => {
              const lbl = locations[locId]?.short_name || locId.toUpperCase();
              return `<div class="bar-item" style="cursor:default">
                <div class="bar-item-top">
                  <span class="bar-name">${escapeHtml(lbl)}</span>
                  <span class="bar-count">${f.appearances}× · ${f.day_rate_pct}% (${f.avg_per_week}/wk)</span>
                </div>
                <div class="bar-track"><div class="bar-fill fries-fill" style="width:${Math.min(100, f.day_rate_pct)}%"></div></div>
              </div>`;
            })
            .join("")}
        </div>`;

      // Weekday Heatmap
      document.getElementById("weekday-panel").innerHTML = `
        <div class="panel-header">
          <h2 class="panel-title">📅 ${escapeHtml(t.weekdayTitle)}</h2>
        </div>
        <div class="heatmap-grid">
          ${weekdays
            .map((w) => {
              const wdLbl = state.lang === "de" ? w.label_de : w.label_en;
              const alpha = Math.max(0.1, Math.min(0.65, (w.fries_day_pct || 0) / 100));
              return `<div class="heat-cell">
                <div class="heat-day">${escapeHtml(wdLbl)}</div>
                <div class="heat-metric">${w.avg_meals_per_day}/d</div>
                <div class="heat-metric">🌱 ${w.veg_pct}%</div>
                <span class="heat-fries-badge" style="background:rgba(232,93,4,${alpha.toFixed(2)});color:${alpha > 0.38 ? "#fff" : "var(--accent)"}">🍟 ${w.fries_day_pct}%</span>
              </div>`;
            })
            .join("")}
        </div>`;

      // Counter Breakdown
      document.getElementById("counter-panel").innerHTML = `
        <div class="panel-header">
          <h2 class="panel-title">🏪 ${escapeHtml(t.counterTitle)}</h2>
        </div>
        <div class="counter-list">
          ${counters
            .slice(0, 8)
            .map(
              (c) => `<div class="counter-stat-card">
                <div class="counter-stat-name">${escapeHtml(c.name)}</div>
                <div class="counter-stat-meta">${c.count} (${c.share_pct}%)${c.avg_student_price ? ` · ${t.avgPrice} €${c.avg_student_price.toFixed(2)}` : ""}</div>
              </div>`
            )
            .join("")}
        </div>`;
    }

    function getFilteredHistory() {
      const q = state.histSearch.trim().toLowerCase();
      return history.filter((rec) => {
        if (state.histCampus !== "all" && rec.location !== state.histCampus) return false;
        if (state.histCounter !== "all" && rec.counter !== state.histCounter) return false;
        const diet = rec.dietary || [];
        if (state.histDiet === "vegan" && !diet.includes("vegan")) return false;
        if (state.histDiet === "vegetarian" && !diet.includes("vegetarian") && !diet.includes("vegan")) return false;
        if (state.histDiet === "fries" && !mealHasFries({ name: rec.meal, components: rec.components })) return false;
        if (q) {
          const hay = `${rec.date} ${rec.counter} ${rec.meal} ${(rec.components || []).join(" ")}`.toLowerCase();
          if (!hay.includes(q)) return false;
        }
        return true;
      });
    }

    function renderHistoryView() {
      const t = I18N[state.lang];
      const allCampuses = Array.from(new Set(history.map((r) => r.location))).sort();
      const allCounters = Array.from(new Set(history.map((r) => r.counter))).sort();

      const controls = document.getElementById("history-controls");
      controls.innerHTML = `
        <div class="search-box">
          <span class="search-icon">🔍</span>
          <input id="hist-search-input" type="search" value="${escapeHtml(state.histSearch)}" placeholder="${escapeHtml(t.histSearch)}"/>
        </div>
        <select id="hist-campus-select" aria-label="Campus">
          <option value="all">${escapeHtml(t.allCampuses)}</option>
          ${allCampuses
            .map(
              (c) => `<option value="${escapeHtml(c)}" ${state.histCampus === c ? "selected" : ""}>${escapeHtml(locations[c]?.short_name || c.toUpperCase())}</option>`
            )
            .join("")}
        </select>
        <select id="hist-counter-select" aria-label="Counter">
          <option value="all">${escapeHtml(t.allCounters)}</option>
          ${allCounters
            .map((c) => `<option value="${escapeHtml(c)}" ${state.histCounter === c ? "selected" : ""}>${escapeHtml(c)}</option>`)
            .join("")}
        </select>
        <select id="hist-diet-select" aria-label="Diet">
          <option value="all" ${state.histDiet === "all" ? "selected" : ""}>${escapeHtml(t.dietAll)}</option>
          <option value="vegan" ${state.histDiet === "vegan" ? "selected" : ""}>🌱 ${escapeHtml(t.dietVegan)}</option>
          <option value="vegetarian" ${state.histDiet === "vegetarian" ? "selected" : ""}>🥗 ${escapeHtml(t.dietVeg)}</option>
          <option value="fries" ${state.histDiet === "fries" ? "selected" : ""}>🍟 ${escapeHtml(t.dietFries)}</option>
        </select>
        <button type="button" class="btn-chip" id="export-csv-btn">⬇️ ${escapeHtml(t.exportCsv)}</button>`;

      document.getElementById("hist-search-input").addEventListener("input", (e) => {
        state.histSearch = e.target.value;
        state.histPage = 1;
        renderHistoryTable();
      });
      document.getElementById("hist-campus-select").addEventListener("change", (e) => {
        state.histCampus = e.target.value;
        state.histPage = 1;
        renderHistoryTable();
      });
      document.getElementById("hist-counter-select").addEventListener("change", (e) => {
        state.histCounter = e.target.value;
        state.histPage = 1;
        renderHistoryTable();
      });
      document.getElementById("hist-diet-select").addEventListener("change", (e) => {
        state.histDiet = e.target.value;
        state.histPage = 1;
        renderHistoryTable();
      });
      document.getElementById("export-csv-btn").addEventListener("click", () => {
        const rows = getFilteredHistory();
        const header = ["Date", "Campus", "Counter", "Meal", "Components", "StudentPrice"];
        const csvLines = [header.join(",")].concat(
          rows.map((r) =>
            [
              r.date,
              r.location,
              r.counter,
              r.meal,
              (r.components || []).join(" | "),
              r.prices?.s || "",
            ]
              .map((v) => `"${String(v).replace(/"/g, '""')}"`)
              .join(",")
          )
        );
        const blob = new Blob([csvLines.join("\n")], { type: "text/csv;charset=utf-8" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = "mensaarlecker_history.csv";
        a.click();
        URL.revokeObjectURL(url);
      });

      renderHistoryTable();
    }

    function renderHistoryTable() {
      const t = I18N[state.lang];
      const filtered = getFilteredHistory();
      const dir = state.histSortDir === "asc" ? 1 : -1;
      const col = state.histSortCol;

      filtered.sort((a, b) => {
        const va = col === "price" ? parseFloat((a.prices?.[state.tier] || "999").replace(",", ".")) : String(a[col] || "");
        const vb = col === "price" ? parseFloat((b.prices?.[state.tier] || "999").replace(",", ".")) : String(b[col] || "");
        if (va < vb) return -1 * dir;
        if (va > vb) return 1 * dir;
        return 0;
      });

      const total = filtered.length;
      const totalPages = Math.max(1, Math.ceil(total / state.histPageSize));
      state.histPage = Math.min(state.histPage, totalPages);
      const start = (state.histPage - 1) * state.histPageSize;
      const slice = filtered.slice(start, start + state.histPageSize);

      const arrow = (c) => (state.histSortCol === c ? (state.histSortDir === "asc" ? " ▲" : " ▼") : "");
      const wrap = document.getElementById("history-table-wrap");
      wrap.innerHTML = `
        <table class="history-table">
          <thead>
            <tr>
              <th data-sort="date">${escapeHtml(t.colDate)}${arrow("date")}</th>
              <th data-sort="location">${escapeHtml(t.colCampus)}${arrow("location")}</th>
              <th data-sort="counter">${escapeHtml(t.colCounter)}${arrow("counter")}</th>
              <th data-sort="meal">${escapeHtml(t.colMeal)}${arrow("meal")}</th>
              <th>${escapeHtml(t.colTags)}</th>
              <th data-sort="price">${escapeHtml(t.colPrice)}${arrow("price")}</th>
            </tr>
          </thead>
          <tbody>
            ${
              slice.length === 0
                ? `<tr><td colspan="6" style="text-align:center;padding:28px;color:var(--text-muted)">${escapeHtml(t.noMealsMatch)}</td></tr>`
                : slice
                    .map((r) => {
                      const locName = locations[r.location]?.short_name || r.location.toUpperCase();
                      const comps = (r.components || []).join(" · ");
                      const diet = r.dietary || [];
                      const tags = [];
                      if (diet.includes("vegan")) tags.push(`<span class="badge badge-vegan">🌱</span>`);
                      else if (diet.includes("vegetarian")) tags.push(`<span class="badge badge-veg">🥗</span>`);
                      if (diet.includes("pork")) tags.push(`<span class="badge badge-pork">🐷</span>`);
                      if (mealHasFries({ name: r.meal, components: r.components })) {
                        tags.push(`<span class="badge badge-fries">🍟</span>`);
                      }
                      const p = r.prices?.[state.tier] || r.prices?.s;
                      return `<tr>
                        <td class="hist-date">${escapeHtml(r.date)}</td>
                        <td>${escapeHtml(locName)}</td>
                        <td>${escapeHtml(r.counter)}</td>
                        <td>
                          <div class="hist-meal">${escapeHtml(r.meal)}</div>
                          ${comps ? `<div class="hist-comps">${escapeHtml(comps)}</div>` : ""}
                        </td>
                        <td><div class="badge-row">${tags.join("")}</div></td>
                        <td class="hist-date">${p ? `€${escapeHtml(p)}` : "—"}</td>
                      </tr>`;
                    })
                    .join("")
            }
          </tbody>
        </table>
        <div class="pagination">
          <span>${total === 0 ? "0" : `${start + 1}–${Math.min(total, start + state.histPageSize)} / ${total}`}</span>
          <div class="page-buttons">
            <button type="button" class="btn-chip" id="hist-prev" ${state.histPage <= 1 ? "disabled" : ""}>${escapeHtml(t.prev)}</button>
            <span>${state.histPage} / ${totalPages}</span>
            <button type="button" class="btn-chip" id="hist-next" ${state.histPage >= totalPages ? "disabled" : ""}>${escapeHtml(t.next)}</button>
          </div>
        </div>`;

      wrap.querySelectorAll("th[data-sort]").forEach((th) => {
        th.addEventListener("click", () => {
          const c = th.dataset.sort;
          if (state.histSortCol === c) state.histSortDir = state.histSortDir === "asc" ? "desc" : "asc";
          else {
            state.histSortCol = c;
            state.histSortDir = c === "date" ? "desc" : "asc";
          }
          renderHistoryTable();
        });
      });

      document.getElementById("hist-prev").onclick = () => {
        if (state.histPage > 1) { state.histPage -= 1; renderHistoryTable(); }
      };
      document.getElementById("hist-next").onclick = () => {
        if (state.histPage < totalPages) { state.histPage += 1; renderHistoryTable(); }
      };
    }

    function switchTab(tabName) {
      state.activeTab = tabName;
      document.querySelectorAll(".nav-tab").forEach((btn) => {
        btn.classList.toggle("active", btn.dataset.tab === tabName);
      });
      document.querySelectorAll(".tab-panel").forEach((panel) => {
        panel.classList.toggle("active", panel.id === `panel-${tabName}`);
      });
      if (tabName === "menu") renderMenuView();
      if (tabName === "stats") renderStatsView();
      if (tabName === "history") renderHistoryView();
    }

    // Wire global controls
    document.querySelectorAll(".nav-tab").forEach((btn) => {
      btn.addEventListener("click", () => switchTab(btn.dataset.tab));
    });

    for (const tier of ["s", "m", "g"]) {
      document.getElementById(`tier-${tier}`).addEventListener("click", () => {
        state.tier = tier;
        localStorage.setItem("mensaar_tier", tier);
        renderStaticText();
        if (state.activeTab === "menu") renderMealsGrid();
        if (state.activeTab === "history") renderHistoryTable();
      });
    }

    for (const lang of ["en", "de"]) {
      document.getElementById(`lang-${lang}`).addEventListener("click", () => {
        state.lang = lang;
        localStorage.setItem("mensaar_lang", lang);
        renderStaticText();
        switchTab(state.activeTab);
      });
    }

    document.getElementById("theme-toggle").addEventListener("click", () => {
      state.theme = state.theme === "dark" ? "light" : "dark";
      localStorage.setItem("mensaar_theme", state.theme);
      applyTheme();
    });

    applyTheme();
    renderStaticText();
    const initialHash = (window.location.hash || "").replace("#", "").toLowerCase();
    const initialTab = ["menu", "stats", "history"].includes(initialHash) ? initialHash : "menu";
    switchTab(initialTab);
  }

  document.addEventListener("DOMContentLoaded", () => {
    const data = loadEmbeddedData();
    if (data) initApp(data);
  });
})();
