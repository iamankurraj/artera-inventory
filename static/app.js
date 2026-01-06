
// const INV = "http://127.0.0.1:8000/inventory";
// const RES = "http://127.0.0.1:8000/reserve";
// const CHAT_API = "http://127.0.0.1:8000/chat";

const INV = "/inventory";
const RES = "/reserve";
const CHAT_API = "/chat";

let chatInitialized = false;
let currentVin = null;
let chatSessionId = null;

/* ================= ERROR HELPERS ================= */

function showError(msg) {
  document.getElementById("error").textContent = msg;
}

function clearError() {
  showError("");
}

/* ================= CHAT ================= */

function toggleChat() {
  const bot = document.getElementById("chatbot");
  const opening = bot.classList.contains("minimized");

  bot.classList.toggle("minimized");

  if (opening && !chatInitialized) {
    chatInitialized = true;
    autoGreet();
  }
}

async function autoGreet() {
  const box = document.getElementById("chat-messages");

  const res = await fetch(CHAT_API, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message: "", session_id: chatSessionId })
  });

  const data = await res.json();
  chatSessionId = data.session_id;

  box.innerHTML += `<div class="msg bot">${data.reply}</div>`;
  box.scrollTop = box.scrollHeight;
}

async function sendChat() {
  const input = document.getElementById("chat-text");
  const msg = input.value.trim();
  if (!msg) return;

  const box = document.getElementById("chat-messages");
  box.innerHTML += `<div class="msg user">${msg}</div>`;
  input.value = "";

  const res = await fetch(CHAT_API, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message: msg, session_id: chatSessionId })
  });

  const data = await res.json();
  chatSessionId = data.session_id;

  box.innerHTML += `<div class="msg bot">${data.reply}</div>`;
  box.scrollTop = box.scrollHeight;
}

/* ================= VIN ================= */

function openVinModal() {
  document.getElementById("vin-input").value = "";
  document.getElementById("vin-error").textContent = "";
  document.getElementById("vin-modal").style.display = "block";
}

function closeVinModal() {
  document.getElementById("vin-modal").style.display = "none";
}

/* ================= DROPDOWNS ================= */

async function loadCountries() {
  const country = document.getElementById("country");
  const res = await fetch(`${INV}/countries`);
  const data = await res.json();

  country.innerHTML = `<option value="">Country</option>`;
  data.forEach(c => country.innerHTML += `<option>${c}</option>`);
}

async function loadRegions() {
  const country = document.getElementById("country");
  const region = document.getElementById("region");

  region.innerHTML = `<option value="">Region</option>`;
  if (!country.value) return;

  const res = await fetch(`${INV}/regions?country=${country.value}`);
  const data = await res.json();

  data.forEach(r => region.innerHTML += `<option>${r}</option>`);
}

async function loadParts() {
  const part = document.getElementById("part");
  const res = await fetch(`${INV}/parts`);
  const data = await res.json();

  part.innerHTML = `<option value="">Part</option>`;
  data.forEach(p => part.innerHTML += `<option>${p}</option>`);
}

/* ================= QUICK VIEW ================= */

let qvInventory = [];
let qvPartName = "";

async function openQuickView(partName) {
  qvPartName = partName;
  document.getElementById("qv-error").textContent = "";

  const res = await fetch(
    `${INV}/part-detail?part_name=${encodeURIComponent(partName)}`
  );
  const data = await res.json();

  qvInventory = data.inventory || [];

  document.getElementById("qv-part-name").textContent = partName;
  document.getElementById("qv-image").src = getPartImage(partName);
  document.getElementById("quick-view").style.display = "block";

  populateQVCountries();
}

function closeQuickView() {
  document.getElementById("quick-view").style.display = "none";
}

function populateQVCountries() {
  const sel = document.getElementById("qv-country");
  const countries = [...new Set(qvInventory.map(i => i.country))];

  sel.innerHTML = "";
  countries.forEach(c => sel.innerHTML += `<option value="${c}">${c}</option>`);

  sel.onchange = populateQVRegions;
  populateQVRegions();
}

function populateQVRegions() {
  const country = document.getElementById("qv-country").value;
  const sel = document.getElementById("qv-region");

  const regions = [
    ...new Set(qvInventory.filter(i => i.country === country).map(i => i.region))
  ];

  sel.innerHTML = "";
  regions.forEach(r => sel.innerHTML += `<option value="${r}">${r}</option>`);

  sel.onchange = populateQVProviders;
  populateQVProviders();
}

function populateQVProviders() {
  const country = document.getElementById("qv-country").value;
  const region = document.getElementById("qv-region").value;
  const sel = document.getElementById("qv-provider");

  sel.innerHTML = "";

  qvInventory
    .filter(i => i.country === country && i.region === region)
    .forEach(i => {
      sel.innerHTML += `
        <option value="${i.provider_id}" data-qty="${i.quantity}">
          ${i.provider}
        </option>`;
    });

  sel.onchange = updateQVQty;
  updateQVQty();
}

function updateQVQty() {
  const sel = document.getElementById("qv-provider");
  const qtyEl = document.getElementById("qv-qty");

  if (!sel || sel.selectedIndex < 0) {
    qtyEl.textContent = "";
    return;
  }

  qtyEl.textContent =
    `Available quantity: ${sel.options[sel.selectedIndex].dataset.qty}`;
}

async function reserveFromQuickView() {
  if (!currentVin) {
    openVinModal();
    return;
  }

  const providerId = document.getElementById("qv-provider").value;
  const errorEl = document.getElementById("qv-error");

  const res = await fetch(
    `${RES}?vin=${currentVin}&provider_id=${providerId}&part=${encodeURIComponent(qvPartName)}`,
    { method: "POST" }
  );

  const data = await res.json();

  if (!res.ok) {
    errorEl.textContent = data.detail || "Reservation failed";
    return;
  }

  closeQuickView();
  loadAvailableParts();
  search();
}

/* ================= SEARCH ================= */

async function search() {
  clearError();

  const country = document.getElementById("country").value;
  const region = document.getElementById("region").value;
  const part = document.getElementById("part").value;

  if (!country || !region || !part) {
    showError("Select country, region, and part.");
    return;
  }

  const res = await fetch(
    `${INV}/search?country=${country}&region=${region}&part=${part}`
  );
  const data = await res.json();

  const results = document.getElementById("results");
  results.innerHTML = "";

  data.forEach(x => {
    results.innerHTML += `
      <div class="card">
        <h4>${x.part}</h4>
        <p><b>Provider:</b> ${x.provider}</p>
        <p><b>Available:</b> ${x.quantity}</p>
        <button onclick="reserve(${x.provider_id}, '${x.part}')">Reserve</button>
      </div>`;
  });
}

/* ================= RESERVE ================= */

async function reserve(providerId, part) {
  if (!currentVin) {
    openVinModal();
    return;
  }

  const res = await fetch(
    `${RES}?vin=${currentVin}&provider_id=${providerId}&part=${encodeURIComponent(part)}`,
    { method: "POST" }
  );

  const data = await res.json();

  if (!res.ok) {
    showError(data.detail || "Reservation failed");
    return;
  }

  search();
  loadAvailableParts();
}

/* ================= AVAILABLE PARTS ================= */

async function loadAvailableParts() {
  const grid = document.getElementById("partsGrid");
  if (!grid) return;

  const res = await fetch(`${INV}/available-parts`);
  const data = await res.json();

  grid.innerHTML = data.map(p => `
    <div class="product-card"
         onclick="openQuickView('${p.part_name.replace(/'/g, "\\'")}')">
      <div class="product-image">
        <img src="${getPartImage(p.part_name)}">
      </div>
      <div class="product-info">
        <h4>${p.part_name}</h4>
        <p>${p.total_quantity < 3 ? `Only ${p.total_quantity} left` : "OEM compatible, high-quality component"}</p>
        <span class="view-link">Quick view</span>
      </div>
    </div>
  `).join("");
}

/* ================= INIT ================= */

// document.addEventListener("DOMContentLoaded", () => {
//   currentVin = localStorage.getItem("vin");

//   if (currentVin) {
//     document.getElementById("vin-status").textContent = `VIN: ${currentVin}`;
//     document.getElementById("vin-btn").textContent = "Change VIN";
//   }

//   loadCountries();
//   loadParts();
//   loadAvailableParts();

//   document.getElementById("country")?.addEventListener("change", loadRegions);
// });

document.addEventListener("DOMContentLoaded", () => {
  currentVin = localStorage.getItem("vin");

  if (currentVin) {
    document.getElementById("vin-status").textContent = `VIN: ${currentVin}`;
    document.getElementById("vin-btn").textContent = "Change VIN";
  }

  loadCountries();
  loadParts();
  loadAvailableParts();

  document.getElementById("country")?.addEventListener("change", loadRegions);

  const chatInput = document.getElementById("chat-text");
  if (chatInput) {
    chatInput.addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        sendChat();
      }
    });
  }
});

/* ================= IMAGE MAP ================= */

function getPartImage(partName) {
  if (!partName) return "/static/assets/parts/no-picture-available.jpg";

  const key = partName
    .toLowerCase()
    .replace(/\s+/g, " ")
    .trim();

  const map = {
    
    "brake oil": "brake fluid.jpg",
    "pads": "brake pads.webp",
    "brake hose kit front": "brake hose kit.jpg",
    "brake hose kit rear": "brake hose kit.jpg",
    "gear oil": "gear oil.jpg",
    "chain": "chain.jpg",
    "sprocket set": "sprocket.jpg",
    "damper (7 inches)": "damper.jpg",
    "damper (5.5 inches)": "damper.jpg",
    "springs primary": "spring.jpg",
    "springs secondary": "spring.jpg",
    "rim": "rim.jpg",
    "tyres": "tyres.jpg",
    "tie rod": "tie rod.jpg",
    "clevis": "tie rod.jpg",
    "dashboard": "dashboard.jpeg",
    "auxillary lights": "auxilary light.jpeg",
    "battery charger 10a": "battery charger.jpg",
    "battery charger 40a": "battery charger.jpg"
  };

  return map[key]
    ? `/static/assets/parts/${map[key]}`
    : "/static/assets/parts/no-picture-available.jpg";
}


function openFromChat(part, region) {
  // 1️⃣ Switch to Parts tab
  showTab("parts", document.querySelector(".nav-btn:nth-child(2)"));

  // 2️⃣ Wait for dropdowns to be ready
  setTimeout(() => {
    const countrySelect = document.getElementById("country");
    const regionSelect = document.getElementById("region");
    const partSelect = document.getElementById("part");

    // Select region
    for (let opt of regionSelect.options) {
      if (opt.value === region) {
        regionSelect.value = region;
        break;
      }
    }

    // Select part
    for (let opt of partSelect.options) {
      if (opt.value.toLowerCase() === part.toLowerCase()) {
        partSelect.value = opt.value;
        break;
      }
    }

    // 3️⃣ Run search
    search();
  }, 300);
}

/* ================= SAVE VIN ================= */

async function saveVin() {
  const vin = document.getElementById("vin-input").value.trim();
  const vinError = document.getElementById("vin-error");
  vinError.textContent = "";

  if (!/^[A-Z]{3}-\d{2}-\d{2}-\d{5}$/.test(vin)) {
    vinError.textContent = "VIN must be in format ART-25-04-00001";
    return;
  }

  const res = await fetch(`${RES}/verify-vin?vin=${vin}`);
  const data = await res.json();

  if (!data.valid) {
    vinError.textContent = "VIN not recognized";
    return;
  }

  currentVin = vin;
  localStorage.setItem("vin", vin);
  document.getElementById("vin-status").textContent = `VIN: ${vin}`;
  closeVinModal();
}
