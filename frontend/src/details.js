import './styles-details.css'
 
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


const params = new URLSearchParams(window.location.search);
const id = params.get('id')

fetch(`http://localhost:8001/tasks/${id}`).then(r => r.json()).then(data => {
    document.getElementById('detail-title').textContent = data.title;
    
    const header = data.columns.map(c => `<th>${c}</th>`).join('');
    const body = data.rows.map(row =>
    `<tr>${row.map(cell => `<td>${cell ?? ''}</td>`).join('')}</tr>`
    ).join('');
    document.getElementById('detail-head').innerHTML = `<tr>${header}</tr>`;
    document.getElementById('detail-body').innerHTML = body;
    document.getElementById('cypher').textContent = data.cypher;
    
    document.getElementById('detail-title').textContent = data.title;
    const sevEl = document.getElementById('detail-severity');
    sevEl.textContent = data.severity;
    sevEl.classList.add('sev-' + data.severity.toLowerCase());
    document.getElementById('detail-meta').textContent = `${data.count} findings ` + new Date().toLocaleDateString();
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
    updateThemeIcon();
});