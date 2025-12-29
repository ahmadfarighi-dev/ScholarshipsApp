/**
 * Popular Amazon Products
 * - Static curated dataset (no scraping)
 * - Search + category filters + sorting
 * - Optional affiliate tag appended as `tag` query param
 */

const STORAGE_KEY = "amazon_popular_products_affiliate_tag";
const LAST_UPDATED = "2025-12-29";

/** @type {Array<{id:string, name:string, category:string, description:string, query:string, rank:number}>} */
const PRODUCTS = [
  {
    id: "echo-dot",
    name: "Echo Dot (smart speaker)",
    category: "Electronics",
    description: "Compact smart speaker for music, timers, and voice control.",
    query: "Echo Dot latest generation",
    rank: 1,
  },
  {
    id: "fire-tv-stick",
    name: "Fire TV Stick 4K",
    category: "Electronics",
    description: "Streaming stick with 4K support and voice remote.",
    query: "Fire TV Stick 4K",
    rank: 2,
  },
  {
    id: "kindle-paperwhite",
    name: "Kindle Paperwhite",
    category: "Electronics",
    description: "Waterproof e-reader with a glare-free display.",
    query: "Kindle Paperwhite",
    rank: 3,
  },
  {
    id: "airpods-pro",
    name: "Apple AirPods Pro",
    category: "Electronics",
    description: "Noise-cancelling true wireless earbuds.",
    query: "AirPods Pro",
    rank: 4,
  },
  {
    id: "anker-power-bank",
    name: "Anker portable charger (power bank)",
    category: "Electronics",
    description: "High-capacity battery pack for phones and tablets.",
    query: "Anker power bank 20000mAh",
    rank: 5,
  },
  {
    id: "tile-airtag",
    name: "Item tracker (AirTag / Tile)",
    category: "Electronics",
    description: "Track keys, bags, and more with a small Bluetooth tracker.",
    query: "Apple AirTag 4 pack",
    rank: 6,
  },
  {
    id: "usb-c-cable",
    name: "USB‑C fast charging cable",
    category: "Electronics",
    description: "Durable cable for fast charging and data transfer.",
    query: "USB C cable fast charging nylon",
    rank: 7,
  },
  {
    id: "micro-sd",
    name: "microSD card (Samsung / SanDisk)",
    category: "Electronics",
    description: "Expandable storage for phones, cameras, and consoles.",
    query: "microSD card 256GB",
    rank: 8,
  },
  {
    id: "instant-pot",
    name: "Instant Pot pressure cooker",
    category: "Home & Kitchen",
    description: "Multi-cooker for pressure cooking, slow cooking, and more.",
    query: "Instant Pot Duo",
    rank: 9,
  },
  {
    id: "air-fryer",
    name: "Air fryer (Ninja / Instant)",
    category: "Home & Kitchen",
    description: "Crispy results with less oil; great weeknight tool.",
    query: "Ninja air fryer",
    rank: 10,
  },
  {
    id: "robot-vacuum",
    name: "Robot vacuum (Roomba / Roborock)",
    category: "Home & Kitchen",
    description: "Hands-off vacuuming with scheduling and app control.",
    query: "robot vacuum and mop",
    rank: 11,
  },
  {
    id: "keurig",
    name: "Single-serve coffee maker",
    category: "Home & Kitchen",
    description: "Quick coffee and tea; popular for busy mornings.",
    query: "Keurig coffee maker",
    rank: 12,
  },
  {
    id: "stanley-tumbler",
    name: "Insulated tumbler (Stanley-style)",
    category: "Home & Kitchen",
    description: "Large insulated cup for iced drinks and hydration.",
    query: "Stanley Quencher tumbler",
    rank: 13,
  },
  {
    id: "water-bottle",
    name: "Insulated water bottle",
    category: "Home & Kitchen",
    description: "Keeps drinks cold/hot for hours; great everyday carry.",
    query: "insulated water bottle stainless steel",
    rank: 14,
  },
  {
    id: "bedding",
    name: "Hotel-style sheet set",
    category: "Home & Kitchen",
    description: "Soft microfiber or cotton sheets in popular sizes.",
    query: "queen sheet set hotel luxury",
    rank: 15,
  },
  {
    id: "led-strip",
    name: "LED light strips",
    category: "Home & Kitchen",
    description: "Ambient lighting for desks, TVs, and bedrooms.",
    query: "LED strip lights",
    rank: 16,
  },
  {
    id: "vitamin-d",
    name: "Vitamin D3 supplement",
    category: "Health & Personal Care",
    description: "Common supplement for general wellness routines.",
    query: "vitamin D3 5000 IU",
    rank: 17,
  },
  {
    id: "protein-powder",
    name: "Whey protein powder",
    category: "Health & Personal Care",
    description: "Popular fitness staple for shakes and smoothies.",
    query: "whey protein powder",
    rank: 18,
  },
  {
    id: "electrolytes",
    name: "Electrolyte powder packets",
    category: "Health & Personal Care",
    description: "Hydration mix packets for workouts and travel.",
    query: "electrolyte powder packets",
    rank: 19,
  },
  {
    id: "retinol",
    name: "Retinol serum",
    category: "Beauty",
    description: "Skincare staple used in many nighttime routines.",
    query: "retinol serum",
    rank: 20,
  },
  {
    id: "sunscreen",
    name: "Face sunscreen SPF 50",
    category: "Beauty",
    description: "Daily sunscreen for UV protection.",
    query: "face sunscreen SPF 50",
    rank: 21,
  },
  {
    id: "makeup-remover",
    name: "Micellar water makeup remover",
    category: "Beauty",
    description: "Gentle cleansing for makeup and sunscreen.",
    query: "micellar water",
    rank: 22,
  },
  {
    id: "dry-shampoo",
    name: "Dry shampoo",
    category: "Beauty",
    description: "Quick refresh between washes.",
    query: "dry shampoo",
    rank: 23,
  },
  {
    id: "resistance-bands",
    name: "Resistance bands set",
    category: "Sports & Outdoors",
    description: "Portable strength training for home workouts.",
    query: "resistance bands set",
    rank: 24,
  },
  {
    id: "yoga-mat",
    name: "Yoga mat",
    category: "Sports & Outdoors",
    description: "Non-slip mat for yoga, stretching, and floor workouts.",
    query: "yoga mat non slip",
    rank: 25,
  },
  {
    id: "foam-roller",
    name: "Foam roller",
    category: "Sports & Outdoors",
    description: "Recovery tool for mobility and soreness.",
    query: "foam roller",
    rank: 26,
  },
  {
    id: "lego",
    name: "LEGO building set",
    category: "Toys & Games",
    description: "Evergreen best-seller category for kids and adults.",
    query: "LEGO set best sellers",
    rank: 27,
  },
  {
    id: "board-game",
    name: "Family board game",
    category: "Toys & Games",
    description: "Popular party/family games rotate often; search is best.",
    query: "best family board game",
    rank: 28,
  },
  {
    id: "wireless-mouse",
    name: "Wireless mouse (Logitech-style)",
    category: "Office",
    description: "Comfortable everyday mouse for work and school.",
    query: "wireless mouse",
    rank: 29,
  },
  {
    id: "laptop-stand",
    name: "Laptop stand",
    category: "Office",
    description: "Ergonomic stand for better posture and airflow.",
    query: "laptop stand adjustable",
    rank: 30,
  },
  {
    id: "usb-c-hub",
    name: "USB‑C hub (multiport adapter)",
    category: "Office",
    description: "HDMI/USB/SD expansion for laptops and tablets.",
    query: "USB C hub HDMI",
    rank: 31,
  },
  {
    id: "dog-treats",
    name: "Dog treats",
    category: "Pet Supplies",
    description: "Reliable replenishment item (varies by pet needs).",
    query: "dog treats",
    rank: 32,
  },
  {
    id: "cat-litter",
    name: "Cat litter",
    category: "Pet Supplies",
    description: "High-volume staple; choose based on preference/odor control.",
    query: "cat litter",
    rank: 33,
  },
  {
    id: "phone-case",
    name: "Phone case",
    category: "Accessories",
    description: "Protective case; search by your phone model.",
    query: "phone case",
    rank: 34,
  },
  {
    id: "screen-protector",
    name: "Screen protector",
    category: "Accessories",
    description: "Tempered glass protectors; search by device model.",
    query: "tempered glass screen protector",
    rank: 35,
  },
];

function $(id) {
  const el = document.getElementById(id);
  if (!el) throw new Error(`Missing element #${id}`);
  return el;
}

function normalize(s) {
  return String(s || "")
    .toLowerCase()
    .replace(/\s+/g, " ")
    .trim();
}

function buildAmazonSearchUrl(query, tag) {
  const url = new URL("https://www.amazon.com/s");
  url.searchParams.set("k", query);
  if (tag) url.searchParams.set("tag", tag);
  return url.toString();
}

function getAffiliateTag() {
  return normalize(localStorage.getItem(STORAGE_KEY) || "");
}

function setAffiliateTag(tag) {
  const cleaned = normalize(tag).replace(/\s+/g, "");
  if (!cleaned) {
    localStorage.removeItem(STORAGE_KEY);
    return "";
  }
  localStorage.setItem(STORAGE_KEY, cleaned);
  return cleaned;
}

function uniqueCategories(items) {
  const set = new Set(items.map((p) => p.category));
  return ["All", ...Array.from(set).sort((a, b) => a.localeCompare(b))];
}

function renderCategorySelect(categories, selected) {
  const select = $("category");
  select.innerHTML = "";
  for (const c of categories) {
    const opt = document.createElement("option");
    opt.value = c;
    opt.textContent = c;
    if (c === selected) opt.selected = true;
    select.appendChild(opt);
  }
}

function renderChips(categories, activeCategory) {
  const chips = $("chips");
  chips.innerHTML = "";

  for (const c of categories) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "chip";
    btn.textContent = c;
    btn.setAttribute("aria-pressed", c === activeCategory ? "true" : "false");
    btn.addEventListener("click", () => {
      $("category").value = c;
      applyStateFromControls();
    });
    chips.appendChild(btn);
  }
}

function sortItems(items, sortKey) {
  const arr = [...items];
  if (sortKey === "name") return arr.sort((a, b) => a.name.localeCompare(b.name));
  if (sortKey === "category")
    return arr.sort((a, b) =>
      a.category === b.category
        ? a.rank - b.rank
        : a.category.localeCompare(b.category),
    );
  return arr.sort((a, b) => a.rank - b.rank);
}

function matchesQuery(p, q) {
  if (!q) return true;
  const hay = normalize(`${p.name} ${p.category} ${p.description} ${p.query}`);
  return hay.includes(q);
}

function filterItems(items, q, category) {
  return items.filter((p) => {
    if (category && category !== "All" && p.category !== category) return false;
    if (!matchesQuery(p, q)) return false;
    return true;
  });
}

function renderGrid(items) {
  const grid = $("grid");
  grid.innerHTML = "";

  if (items.length === 0) {
    const empty = document.createElement("div");
    empty.className = "empty";
    empty.textContent = "No matches. Try a different search or category.";
    grid.appendChild(empty);
    return;
  }

  const tag = getAffiliateTag();

  for (const p of items) {
    const card = document.createElement("article");
    card.className = "card";

    const header = document.createElement("div");
    header.className = "card-header";
    header.innerHTML = `
      <span class="badge"><span class="rank">#${p.rank}</span> <span>${escapeHtml(
      p.category,
    )}</span></span>
    `;

    const body = document.createElement("div");
    body.className = "card-body";

    const title = document.createElement("h3");
    title.textContent = p.name;

    const desc = document.createElement("p");
    desc.textContent = p.description;

    const hint = document.createElement("p");
    hint.className = "muted small";
    hint.innerHTML = `Search terms: <span class="mono">${escapeHtml(
      p.query,
    )}</span>`;

    body.appendChild(title);
    body.appendChild(desc);
    body.appendChild(hint);

    const footer = document.createElement("div");
    footer.className = "card-footer";

    const a = document.createElement("a");
    a.className = "link";
    a.href = buildAmazonSearchUrl(p.query, tag);
    a.target = "_blank";
    a.rel = "noreferrer noopener";
    a.textContent = "View on Amazon";

    const secondary = document.createElement("span");
    secondary.className = "muted small";
    secondary.textContent = "Opens in new tab";

    footer.appendChild(a);
    footer.appendChild(secondary);

    card.appendChild(header);
    card.appendChild(body);
    card.appendChild(footer);
    grid.appendChild(card);
  }
}

function escapeHtml(str) {
  return String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function setResultsMeta(total, shown, q, category, sortKey) {
  const meta = $("resultsMeta");
  const bits = [];
  if (q) bits.push(`search “${q}”`);
  if (category && category !== "All") bits.push(`category “${category}”`);
  bits.push(
    sortKey === "rank"
      ? "sorted by popularity"
      : sortKey === "name"
        ? "sorted by name"
        : "sorted by category",
  );

  meta.textContent = `${shown} of ${total} products • ${bits.join(" • ")}`;
}

function applyStateFromControls() {
  const q = normalize($("search").value);
  const category = $("category").value || "All";
  const sortKey = $("sort").value || "rank";

  const filtered = filterItems(PRODUCTS, q, category);
  const sorted = sortItems(filtered, sortKey);

  renderChips(uniqueCategories(PRODUCTS), category);
  renderGrid(sorted);
  setResultsMeta(PRODUCTS.length, sorted.length, q, category, sortKey);
}

function wireUpTagControls() {
  const input = $("tag");
  input.value = getAffiliateTag();

  $("saveTag").addEventListener("click", () => {
    const saved = setAffiliateTag(input.value);
    input.value = saved;
    applyStateFromControls();
  });

  $("clearTag").addEventListener("click", () => {
    localStorage.removeItem(STORAGE_KEY);
    input.value = "";
    applyStateFromControls();
  });
}

function wireUpControls() {
  $("search").addEventListener("input", applyStateFromControls);
  $("category").addEventListener("change", applyStateFromControls);
  $("sort").addEventListener("change", applyStateFromControls);

  $("reset").addEventListener("click", () => {
    $("search").value = "";
    $("category").value = "All";
    $("sort").value = "rank";
    applyStateFromControls();
  });
}

function init() {
  const categories = uniqueCategories(PRODUCTS);
  renderCategorySelect(categories, "All");
  renderChips(categories, "All");
  wireUpControls();
  wireUpTagControls();
  $("updated").textContent = `Last updated: ${LAST_UPDATED}`;
  applyStateFromControls();
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", init);
} else {
  init();
}

