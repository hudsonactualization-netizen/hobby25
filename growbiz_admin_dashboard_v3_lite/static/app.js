const kpisEl = document.getElementById('kpis');
const tableWrap = document.getElementById('tableWrap');
const registryPathEl = document.getElementById('registryPath');
const uploadStatus = document.getElementById('uploadStatus');

async function api(path, opts={}){
  const res = await fetch(path, opts);
  const txt = await res.text();
  let data = {};
  try { data = JSON.parse(txt); } catch { data = {ok:false, error: txt}; }
  if(!res.ok) throw data;
  return data;
}

function renderKpis(counts){
  const items = [
    ["clients_total","Clients"],
    ["clients_active","Active"],
    ["clients_leads","Leads"],
    ["sites_total","Sites"],
    ["sites_deployed","Deployed"],
    ["payments_total","Payments"],
    ["payments_pending","Pay Pending"],
    ["change_requests_total","Change Req"],
  ];
  kpisEl.innerHTML = "";
  items.forEach(([k,label])=>{
    const d = document.createElement('div');
    d.className = 'kpi';
    d.innerHTML = `<div class="n">${counts?.[k] ?? "—"}</div><div class="l">${label}</div>`;
    kpisEl.appendChild(d);
  });
}

function escapeHtml(s){
  return String(s ?? "").replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;");
}

function renderTable(rows){
  if(!rows || rows.length === 0){
    tableWrap.innerHTML = `<div class="muted" style="padding:12px">No rows found.</div>`;
    return;
  }
  const cols = Object.keys(rows[0]);
  const thead = `<thead><tr>${cols.map(c=>`<th>${escapeHtml(c)}</th>`).join("")}</tr></thead>`;
  const tbody = `<tbody>${rows.map(r=>`<tr>${cols.map(c=>`<td>${escapeHtml(r[c])}</td>`).join("")}</tr>`).join("")}</tbody>`;
  tableWrap.innerHTML = `<table>${thead}${tbody}</table>`;
}

async function loadSummary(){
  try{
    const s = await api('/api/summary');
    registryPathEl.textContent = `Registry: ${s.registry_path}`;
    renderKpis(s.counts);
  }catch(e){
    registryPathEl.textContent = `Registry: —`;
    renderKpis(null);
    tableWrap.innerHTML = `<div class="muted" style="padding:12px"><b>Registry not loaded.</b> Upload your XLSX above.</div>`;
  }
}

async function loadTable(name){
  const data = await api(`/api/table/${name}`);
  renderTable(data.rows);
}

document.querySelectorAll('.tab').forEach(btn=>{
  btn.addEventListener('click', async ()=>{
    document.querySelectorAll('.tab').forEach(b=>b.classList.remove('active'));
    btn.classList.add('active');
    const name = btn.dataset.tab;
    try{
      await loadTable(name);
    }catch(e){
      tableWrap.innerHTML = `<div class="muted" style="padding:12px">Error: ${escapeHtml(e.error || 'Failed')}</div>`;
    }
  });
});

document.getElementById('btnRefresh').addEventListener('click', async ()=>{
  await loadSummary();
  const activeTab = document.querySelector('.tab.active')?.dataset.tab || 'Clients';
  try{ await loadTable(activeTab); }catch{}
});

document.getElementById('btnUpload').addEventListener('click', async ()=>{
  const file = document.getElementById('file').files[0];
  if(!file){
    uploadStatus.textContent = "Choose an .xlsx file first.";
    return;
  }
  uploadStatus.textContent = "Uploading...";
  const fd = new FormData();
  fd.append('file', file);
  try{
    await api('/api/upload_registry', { method:'POST', body: fd });
    uploadStatus.textContent = "Uploaded. Refreshing…";
    await loadSummary();
    await loadTable('Clients');
    uploadStatus.textContent = "Done ✅";
  }catch(e){
    uploadStatus.textContent = `Upload failed: ${e.error || 'unknown error'}`;
  }
});

document.getElementById('btnExport').addEventListener('click', ()=>{
  const clientId = document.getElementById('clientId').value.trim();
  if(!clientId) return alert("Enter a client_id like CL-0001");
  window.location.href = `/api/export_client?client_id=${encodeURIComponent(clientId)}`;
});

(async function init(){
  await loadSummary();
  try{ await loadTable('Clients'); }catch{}
})();
