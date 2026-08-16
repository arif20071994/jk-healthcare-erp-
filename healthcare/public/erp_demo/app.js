const DATA = {
  facilities: [
    { id: "FAC-HOSP", name: "JK Wellness Hospital", type: "Hospital", area: "ধানমন্ডি, ঢাকা", phone: "02-55001234", doctors: 3 },
    { id: "FAC-CLINIC", name: "JK City Clinic", type: "Clinic", area: "গুলশান, ঢাকা", phone: "02-55005678", doctors: 2 }
  ],
  practitioners: [
    { id: "PRAC-1", name: "ডা. আয়েশা রহমান", role: "Doctor", dept: "কার্ডিওলজি", facility: "JK Wellness Hospital", charge: 1200 },
    { id: "PRAC-2", name: "ডা. করিম হোসেন", role: "Doctor", dept: "অর্থোপেডিক্স", facility: "JK City Clinic", charge: 1000 },
    { id: "PRAC-3", name: "নুসরাত জাহান", role: "Nutritionist", dept: "পুষ্টি", facility: "JK Wellness Hospital", charge: 800 },
    { id: "PRAC-4", name: "তানভীর আহমেদ", role: "Fitness Trainer", dept: "ফিটনেস", facility: "JK Wellness Hospital", charge: 600 }
  ],
  patients: [
    { id: "PAT-1", name: "রহিম উদ্দিন", age: 45, sex: "পুরুষ", phone: "01711-100001", facility: "JK Wellness Hospital", status: "Active" },
    { id: "PAT-2", name: "ফাতেমা আক্তার", age: 32, sex: "নারী", phone: "01711-100002", facility: "JK City Clinic", status: "Active" },
    { id: "PAT-3", name: "সাব্বির খান", age: 28, sex: "পুরুষ", phone: "01711-100003", facility: "JK Wellness Hospital", status: "Active" }
  ],
  appointments: [
    { id: "APP-1001", patient: "রহিম উদ্দিন", practitioner: "ডা. আয়েশা রহমান", facility: "JK Wellness Hospital", date: "2026-08-16", time: "10:00", status: "Open" },
    { id: "APP-1002", patient: "ফাতেমা আক্তার", practitioner: "ডা. করিম হোসেন", facility: "JK City Clinic", date: "2026-08-16", time: "11:30", status: "Scheduled" },
    { id: "APP-1003", patient: "সাব্বির খান", practitioner: "নুসরাত জাহান", facility: "JK Wellness Hospital", date: "2026-08-17", time: "16:00", status: "Scheduled" },
    { id: "APP-1004", patient: "রহিম উদ্দিন", practitioner: "তানভীর আহমেদ", facility: "JK Wellness Hospital", date: "2026-08-18", time: "07:30", status: "Scheduled" }
  ],
  bills: [
    { id: "BILL-2101", patient: "রহিম উদ্দিন", type: "Consultation", total: 1200, paid: 1200, status: "Paid" },
    { id: "BILL-2102", patient: "ফাতেমা আক্তার", type: "Lab Package", total: 3600, paid: 2000, status: "Partial" },
    { id: "BILL-2103", patient: "সাব্বির খান", type: "Nutrition", total: 800, paid: 0, status: "Unpaid" },
    { id: "BILL-2104", patient: "রহিম উদ্দিন", type: "Pharmacy", total: 540, paid: 540, status: "Paid" }
  ],
  nutrition: [
    { id: "NUT-1", patient: "সাব্বির খান", nutritionist: "নুসরাত জাহান", goal: "Weight Loss", calories: 1450, status: "Active", bmi: "26.8 Overweight" }
  ],
  fitness: [
    { id: "FIT-1", patient: "রহিম উদ্দিন", trainer: "তানভীর আহমেদ", goal: "Cardiac Rehab", done: 4, planned: 12, status: "In Progress" }
  ],
  pharmacy: [
    { id: "PHARM-1", patient: "রহিম উদ্দিন", items: "Amlodipine 5mg × 14, Aspirin 75mg × 14", total: 540, status: "Dispensed" }
  ],
  labPackages: [
    { id: "LPKG-1", name: "ফুল বডি চেকআপ", tests: "CBC, Lipid, FBS, TSH, Urine R/E", list: 4500, rate: 3600, savings: 900 },
    { id: "LPKG-2", name: "ডায়াবেটিস প্যানেল", tests: "FBS, HbA1c, Creatinine", list: 2200, rate: 1800, savings: 400 }
  ],
  labOrders: [
    { id: "LPO-1", patient: "ফাতেমা আক্তার", package: "ফুল বডি চেকআপ", rate: 3600, status: "Ordered" }
  ]
};

const NAV = {
  admin: [
    ["dashboard", "ড্যাশবোর্ড"],
    ["facilities", "হাসপাতাল / ক্লিনিক"],
    ["practitioners", "ডাক্তার ও টিম"],
    ["patients", "পেশেন্ট"],
    ["appointments", "অ্যাপয়েন্টমেন্ট"],
    ["billing", "বিলিং"],
    ["nutrition", "পুষ্টিবিদ"],
    ["fitness", "ফিটনেস"],
    ["pharmacy", "ফার্মেসি"],
    ["lab", "ল্যাব প্যাকেজ"],
    ["wellness", "পেশেন্ট অ্যাপ"]
  ],
  doctor: [
    ["dashboard", "ড্যাশবোর্ড"],
    ["patients", "পেশেন্ট"],
    ["appointments", "অ্যাপয়েন্টমেন্ট"],
    ["pharmacy", "প্রেসক্রিপশন"]
  ],
  nutritionist: [
    ["dashboard", "ড্যাশবোর্ড"],
    ["nutrition", "নিউট্রিশন প্ল্যান"],
    ["appointments", "অ্যাপয়েন্টমেন্ট"]
  ],
  trainer: [
    ["dashboard", "ড্যাশবোর্ড"],
    ["fitness", "ফিটনেস প্রোগ্রাম"],
    ["appointments", "অ্যাপয়েন্টমেন্ট"]
  ],
  patient: [
    ["wellness", "আমার ওয়েলনেস"],
    ["appointments", "অ্যাপয়েন্টমেন্ট"],
    ["billing", "বিল"],
    ["lab", "ল্যাব প্যাকেজ"]
  ]
};

const ROLE_LABEL = {
  admin: "অ্যাডমিন · JK Wellness Hospital",
  doctor: "ডা. আয়েশা রহমান · কার্ডিওলজি",
  nutritionist: "নুসরাত জাহান · পুষ্টিবিদ",
  trainer: "তানভীর আহমেদ · ফিটনেস ট্রেইনার",
  patient: "রহিম উদ্দিন · পেশেন্ট পোর্টাল"
};

let state = { role: "admin", page: "dashboard", selected: null };

function pill(text) {
  const key = String(text || "").toLowerCase();
  return `<span class="pill ${key}">${text}</span>`;
}

function table(headers, rows, onClickPrefix) {
  const body = rows.map((cols, idx) => {
    const click = onClickPrefix ? ` class="clickable" data-open="${onClickPrefix}:${idx}"` : "";
    return `<tr${click}>${cols.map((c) => `<td>${c}</td>`).join("")}</tr>`;
  }).join("");
  return `<table><thead><tr>${headers.map((h) => `<th>${h}</th>`).join("")}</tr></thead><tbody>${body}</tbody></table>`;
}

function renderDashboard() {
  return `
    <div class="grid kpis">
      <div class="card"><div class="muted">আজকের অ্যাপয়েন্টমেন্ট</div><div class="kpi">4</div></div>
      <div class="card"><div class="muted">অ্যাকটিভ পেশেন্ট</div><div class="kpi">3</div></div>
      <div class="card"><div class="muted">আজকের বিল</div><div class="kpi">৳ 6,140</div></div>
      <div class="card"><div class="muted">বকেয়া</div><div class="kpi">৳ 2,400</div></div>
    </div>
    <div class="grid cards" style="margin-top:14px">
      <div class="card">
        <h3>আজকের কিউ</h3>
        ${table(["সময়", "পেশেন্ট", "প্র্যাকটিশনার", "স্ট্যাটাস"], DATA.appointments.filter((a) => a.date === "2026-08-16").map((a) => [a.time, a.patient, a.practitioner, pill(a.status)]))}
      </div>
      <div class="card">
        <h3>টোটাল ওয়েলনেস</h3>
        <p>পুষ্টি প্ল্যান চলছে: <strong>1</strong></p>
        <p>ফিটনেস প্রোগ্রাম চলছে: <strong>1</strong></p>
        <p>ল্যাব প্যাকেজ অর্ডার: <strong>1</strong></p>
        <p>ফার্মেসি ডিসপেন্স: <strong>1</strong></p>
      </div>
    </div>`;
}

function renderFacilities() {
  return `<div class="card"><h2>হাসপাতাল ও ক্লিনিক</h2>${table(
    ["কোড", "নাম", "টাইপ", "এলাকা", "ফোন"],
    DATA.facilities.map((f) => [f.id, f.name, pill(f.type), f.area, f.phone]),
    "facility"
  )}<div id="detail"></div></div>`;
}

function renderPractitioners() {
  return `<div class="card"><h2>ডাক্তার, পুষ্টিবিদ ও ট্রেইনার</h2>${table(
    ["নাম", "রোল", "ডিপার্টমেন্ট", "ফ্যাসিলিটি", "চার্জ"],
    DATA.practitioners.map((p) => [p.name, p.role, p.dept, p.facility, `৳ ${p.charge}`]),
    "practitioner"
  )}<div id="detail"></div></div>`;
}

function renderPatients() {
  const rows = state.role === "patient" ? DATA.patients.filter((p) => p.id === "PAT-1") : DATA.patients;
  return `<div class="card"><h2>পেশেন্ট</h2>${table(
    ["আইডি", "নাম", "বয়স", "ফোন", "ফ্যাসিলিটি", "স্ট্যাটাস"],
    rows.map((p) => [p.id, p.name, p.age, p.phone, p.facility, pill(p.status)]),
    "patient"
  )}<div id="detail"></div></div>`;
}

function renderAppointments() {
  let rows = DATA.appointments;
  if (state.role === "doctor") rows = rows.filter((a) => a.practitioner.includes("আয়েশা"));
  if (state.role === "nutritionist") rows = rows.filter((a) => a.practitioner.includes("নুসরাত"));
  if (state.role === "trainer") rows = rows.filter((a) => a.practitioner.includes("তানভীর"));
  if (state.role === "patient") rows = rows.filter((a) => a.patient === "রহিম উদ্দিন");
  return `<div class="card"><h2>অ্যাপয়েন্টমেন্ট</h2>${table(
    ["আইডি", "পেশেন্ট", "প্র্যাকটিশনার", "ফ্যাসিলিটি", "তারিখ", "স্ট্যাটাস"],
    rows.map((a) => [a.id, a.patient, a.practitioner, a.facility, `${a.date} ${a.time}`, pill(a.status)]),
    "appointment"
  )}<div id="detail"></div></div>`;
}

function renderBilling() {
  const rows = state.role === "patient" ? DATA.bills.filter((b) => b.patient === "রহিম উদ্দিন") : DATA.bills;
  return `<div class="card"><h2>বিলিং</h2>${table(
    ["বিল", "পেশেন্ট", "টাইপ", "মোট", "পেইড", "স্ট্যাটাস"],
    rows.map((b) => [b.id, b.patient, b.type, `৳ ${b.total}`, `৳ ${b.paid}`, pill(b.status)]),
    "bill"
  )}<div id="detail"></div></div>`;
}

function renderNutrition() {
  return `<div class="card"><h2>পুষ্টিবিদ মডিউল</h2>
    ${table(["প্ল্যান", "পেশেন্ট", "পুষ্টিবিদ", "গোল", "ক্যালোরি", "বিএমআই", "স্ট্যাটাস"],
      DATA.nutrition.map((n) => [n.id, n.patient, n.nutritionist, n.goal, n.calories, n.bmi, pill(n.status)]))}
    <div class="detail">
      <strong>দৈনিক মিল প্ল্যান · সাব্বির খান</strong>
      <p>ব্রেকফাস্ট: ওটস + ডিম · ৪০০ kcal</p>
      <p>লাঞ্চ: ভাত, মাছ, শাক · ৫৫০ kcal</p>
      <p>ডিনার: রুটি, ডাল, সালাদ · ৫০০ kcal</p>
    </div>
  </div>`;
}

function renderFitness() {
  return `<div class="card"><h2>ফিটনেস ট্রেইনার মডিউল</h2>
    ${table(["প্রোগ্রাম", "পেশেন্ট", "ট্রেইনার", "গোল", "সেশন", "স্ট্যাটাস"],
      DATA.fitness.map((f) => [f.id, f.patient, f.trainer, f.goal, `${f.done}/${f.planned}`, pill(f.status)]))}
    <div class="detail">
      <strong>রহিম উদ্দিন · কার্ডিয়াক রিহ্যাব</strong>
      <p>প্রোগ্রেস: ৩৩% · হাঁটা ২০ মিনিট, চেয়ার স্কোয়াট ২×১০, ব্রিদিং ৫ মিনিট</p>
    </div>
  </div>`;
}

function renderPharmacy() {
  return `<div class="card"><h2>ফার্মেসি</h2>
    ${table(["ডিসপেন্স", "পেশেন্ট", "ওষুধ", "মোট", "স্ট্যাটাস"],
      DATA.pharmacy.map((p) => [p.id, p.patient, p.items, `৳ ${p.total}`, pill(p.status)]))}
    <p class="muted">এনকাউন্টারের প্রেসক্রিপশন থেকে Pharmacy Dispense তৈরি হয়, তারপর Healthcare Bill।</p>
  </div>`;
}

function renderLab() {
  return `<div class="grid cards">
    <div class="card"><h2>ল্যাব প্যাকেজ</h2>${table(
      ["প্যাকেজ", "টেস্ট", "আলাদা দাম", "প্যাকেজ দাম", "সেভিংস"],
      DATA.labPackages.map((p) => [p.name, p.tests, `৳ ${p.list}`, `৳ ${p.rate}`, `৳ ${p.savings}`])
    )}</div>
    <div class="card"><h2>অর্ডার</h2>${table(
      ["অর্ডার", "পেশেন্ট", "প্যাকেজ", "দাম", "স্ট্যাটাস"],
      DATA.labOrders.map((o) => [o.id, o.patient, o.package, `৳ ${o.rate}`, pill(o.status)])
    )}
    <p class="muted">পেশেন্ট পোর্টাল থেকেও প্যাকেজ রিকোয়েস্ট করা যায়।</p>
    </div>
  </div>`;
}

function renderWellness() {
  return `
    <div class="card">
      <h2>My Wellness · রহিম উদ্দিন</h2>
      <p class="muted">JK Wellness Hospital · পেশেন্ট অ্যাপ ডেমো</p>
    </div>
    <div class="grid cards" style="margin-top:14px">
      <div class="card"><h3>অ্যাপয়েন্টমেন্ট</h3><p>আজ ১০:০০ · ডা. আয়েশা রহমান</p><p>১৮ তারিখ ০৭:৩০ · তানভীর আহমেদ</p></div>
      <div class="card"><h3>বিল</h3><p>কনসালটেশন ৳১,২০০ · Paid</p><p>ফার্মেসি ৳৫৪০ · Paid</p></div>
      <div class="card"><h3>ফিটনেস</h3><p>কার্ডিয়াক রিহ্যাব · ৪/১২ সেশন</p></div>
      <div class="card"><h3>ফার্মেসি</h3><p>Amlodipine ও Aspirin ডিসপেন্স হয়েছে</p></div>
    </div>`;
}

const PAGES = {
  dashboard: renderDashboard,
  facilities: renderFacilities,
  practitioners: renderPractitioners,
  patients: renderPatients,
  appointments: renderAppointments,
  billing: renderBilling,
  nutrition: renderNutrition,
  fitness: renderFitness,
  pharmacy: renderPharmacy,
  lab: renderLab,
  wellness: renderWellness
};

const DETAILS = {
  facility: (i) => {
    const f = DATA.facilities[i];
    return `<div class="detail"><strong>${f.name}</strong><p>${f.type} · ${f.area}</p><p>এখানে ডাক্তার, পুষ্টিবিদ ও ট্রেইনার অ্যাসাইন করা যায়।</p></div>`;
  },
  practitioner: (i) => {
    const p = DATA.practitioners[i];
    return `<div class="detail"><strong>${p.name}</strong><p>${p.role} · ${p.dept}</p><p>কনসালটেশন চার্জ ৳${p.charge} · ${p.facility}</p></div>`;
  },
  patient: (i) => {
    const p = DATA.patients[i];
    return `<div class="detail"><strong>${p.name}</strong><p>${p.age} বছর · ${p.sex} · ${p.facility}</p><p>অ্যাপয়েন্টমেন্ট, বিল, নিউট্রিশন ও ফিটনেস এই পেশেন্টের সাথে লিংক।</p></div>`;
  },
  appointment: (i) => {
    const a = DATA.appointments[i];
    return `<div class="detail"><strong>${a.id}</strong><p>${a.patient} → ${a.practitioner}</p><p>${a.facility} · ${a.date} ${a.time}</p><p>এখান থেকে এনকাউন্টার, নিউট্রিশন কনসালট, ফিটনেস সেশন বা বিল খোলা যায়।</p></div>`;
  },
  bill: (i) => {
    const b = DATA.bills[i];
    return `<div class="detail"><strong>${b.id}</strong><p>${b.type} · মোট ৳${b.total} · পরিশোধ ৳${b.paid}</p><p>স্ট্যাটাস: ${b.status} · Sales Invoice তৈরি করা যায়।</p></div>`;
  }
};

function renderNav() {
  const nav = document.getElementById("nav");
  nav.innerHTML = NAV[state.role].map(([id, label]) =>
    `<button class="nav-btn ${state.page === id ? "active" : ""}" data-page="${id}" type="button">${label}</button>`
  ).join("");
}

function renderPage() {
  const titles = Object.fromEntries(NAV[state.role]);
  document.getElementById("page-title").textContent = titles[state.page] || "JK Healthcare ERP";
  document.getElementById("role-label").textContent = ROLE_LABEL[state.role];
  document.getElementById("content").innerHTML = PAGES[state.page]();
}

function showApp() {
  document.getElementById("login-screen").classList.add("hidden");
  document.getElementById("app-screen").classList.remove("hidden");
  if (!NAV[state.role].some(([id]) => id === state.page)) {
    state.page = NAV[state.role][0][0];
  }
  renderNav();
  renderPage();
}

document.getElementById("enter-demo").addEventListener("click", () => {
  state.role = document.getElementById("role").value;
  showApp();
});

document.getElementById("switch-role").addEventListener("click", () => {
  document.getElementById("app-screen").classList.add("hidden");
  document.getElementById("login-screen").classList.remove("hidden");
});

document.getElementById("nav").addEventListener("click", (event) => {
  const page = event.target.getAttribute("data-page");
  if (!page) return;
  state.page = page;
  renderNav();
  renderPage();
});

document.getElementById("content").addEventListener("click", (event) => {
  const row = event.target.closest("[data-open]");
  if (!row) return;
  const [type, index] = row.getAttribute("data-open").split(":");
  const box = document.getElementById("detail");
  if (box && DETAILS[type]) box.innerHTML = DETAILS[type](Number(index));
});
