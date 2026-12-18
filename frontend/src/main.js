import './style.css'

function showToast(msg, type='success')
{
    const t = document.getElementById('toast')
    t.textContent = msg;
    t.className = `show ${type}`;
    setTimeout(() => t.className = '', 3000);
}

function updateThemeIcon() {
    const isLight = document.documentElement.getAttribute('data-theme') === 'light';
    document.getElementById('theme-toggle').textContent = isLight ? '🌙' : '☀️';
}

const saved = localStorage.getItem('theme');
if(saved === 'light')
{
    document.documentElement.setAttribute('data-theme','light');
}
updateThemeIcon();

let all = [];
let activeSev = "";

function render()
{
    const query = document.getElementById('search-input').value.trim().toLowerCase();
    const filtered = all.filter(t => 
        t.title.toLowerCase().includes(query) &&
        (activeSev === "" || t.severity === activeSev)
    );
    const rows = filtered.map(t =>
        `<tr><td>${t.title}</td><td>${t.count}</td><td><a href="details.html?id=${t.id}">Details</a></td></tr>`
    ).join('');
    document.getElementById('results').innerHTML = rows;
    if (window.$("table")[0].config) {        // only if already initialized
        window.$("table").trigger("update");
    }
}


let fil = [];
let page_size = 50;
let page = 0;

fetch('http://localhost:8001/tasks').then(r => r.json()).then(tasks =>
{
    all = tasks;
    
    const counts = {Critical: 0, High: 0, Medium: 0, Low: 0, Info: 0};
    tasks.forEach(t => {
        if(t.count > 0)
        {
            counts[t.severity] = (counts[t.severity] || 0) + 1;
        }
    })

    const order = ["Critical", "High", "Medium", "Low", "Info"];
    const badges = order.map(level => 
        `<span class="sev-badge sev-${level.toLowerCase()}" data-severity="${level}">${level}: ${counts[level]}</span>`
    ).join('');

    const total = Object.values(counts).reduce((a, b) => a + b, 0);
    let segments = "";
    if (total > 0) {
        for (const level of order) {              // for...of iterates array values
            if (counts[level] > 0) {
                const width = counts[level] / total * 100;
                segments += `<div class="sev-seg sev-${level.toLowerCase()}" style="width:${width}%;" title="${level}: ${counts[level]}"></div>`;
            }
        }
    }
    console.log("total:", total, "segments:", segments);
    const proportionalBar = `<div class="severity-bar">${segments}</div>`;
    
    document.getElementById('severity-bar').innerHTML = proportionalBar + badges;
    render();
    window.$("table").tablesorter({ theme: "dark", widgets: ["zebra"] });

}
).catch(err => {console.error(err); showToast('Failed to connect to API', 'error')});

document.getElementById('search-input').addEventListener('input', render);
document.getElementById('severity-bar').addEventListener('click', (e) => {
    const badge = e.target.closest('.sev-badge');
    if (!badge) return;                     // clicked somewhere that isn't a badge
    const level = badge.dataset.severity;
    activeSev = (activeSev === level) ? "" : level;   // toggle

    document.querySelectorAll('.sev-badge').forEach(b =>
        b.classList.toggle('active', b.dataset.severity === activeSev));
    render();
});

document.getElementById('theme-toggle').addEventListener('click', () => {
    const isLight = document.documentElement.getAttribute('data-theme') === 'light';
    if (isLight) {
        document.documentElement.removeAttribute('data-theme');  // back to dark
        localStorage.setItem('theme', 'dark');
    } else {
        document.documentElement.setAttribute('data-theme', 'light');
        localStorage.setItem('theme', 'light');
    }
    updateThemeIcon()
});

const btn = document.getElementById('run-btn');
btn.addEventListener('click', () => {
    btn.disabled = true;
    btn.textContent = 'Running...';
    fetch('http://localhost:8001/run', { method: 'POST' })
        .then(r => r.json())
        .then(data => {
            if (data.status === 'success') {
                location.reload();
            } else {
                console.error('Run failed:', data.detail);
            }
        })
        .finally(() => {
            btn.disabled = false;
            btn.textContent = 'Run Scan';
        });
});