// SecureLeak - Frontend Logic (Premium UI Version)
const API_URL = 'http://localhost:5001/api';

const state = {
    user: JSON.parse(localStorage.getItem('user')) || null,
    view: localStorage.getItem('user') ? 'dashboard' : 'login',
    files: [],
    logs: [],
    loading: false,
};

// Mouse tracking for glass glow effect
document.addEventListener('mousemove', e => {
    document.querySelectorAll('.glass').forEach(card => {
        const rect = card.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;
        card.style.setProperty('--mouse-x', `${x}px`);
        card.style.setProperty('--mouse-y', `${y}px`);
    });
});

const render = () => {
    const root = document.getElementById('root');
    root.innerHTML = '';

    if (state.view === 'login') root.appendChild(LoginView());
    else if (state.view === 'register') root.appendChild(RegisterView());
    else if (state.view === 'dashboard') root.appendChild(DashboardView());
};

const navigate = (view) => {
    state.view = view;
    render();
};

const showToast = (message, type = 'info') => {
    let container = document.getElementById('toast-container');
    if (!container) {
        container = document.createElement('div');
        container.id = 'toast-container';
        document.body.appendChild(container);
    }
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    const icon = type === 'success' ? 'fa-check-circle' : (type === 'error' ? 'fa-exclamation-triangle' : 'fa-info-circle');
    toast.innerHTML = `<i class="fas ${icon}"></i> <span>${message}</span>`;
    container.appendChild(toast);
    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(50px)';
        setTimeout(() => toast.remove(), 300);
    }, 4000);
};

const initPasswordToggle = (inputSelector, container) => {
    const input = container.querySelector(inputSelector);
    const wrapper = document.createElement('div');
    wrapper.className = 'pw-field';
    input.parentNode.replaceChild(wrapper, input);
    wrapper.appendChild(input);

    const toggle = document.createElement('i');
    toggle.className = 'fas fa-eye pw-toggle';
    wrapper.appendChild(toggle);

    toggle.onclick = () => {
        const type = input.getAttribute('type') === 'password' ? 'text' : 'password';
        input.setAttribute('type', type);
        toggle.className = `fas fa-eye${type === 'password' ? '' : '-slash'} pw-toggle`;
    };
};

const LoginView = () => {
    const container = document.createElement('div');
    container.className = 'glass auth-container';
    container.innerHTML = `
        <div class="hero-logo">SecureLeak</div>
        <h2 style="text-align:center; font-size:1.1rem; color:#94a3b8; margin-top:-1.5rem">Intelligent Data Protection</h2>
        <div style="margin-top:2rem">
            <input type="email" id="login-email" placeholder="Email Address" required>
            <input type="password" id="login-pw" placeholder="Security Password" required>
            <button id="login-btn"><i class="fas fa-sign-in-alt"></i> Access Vault</button>
            <div id="auth-status"></div>
            <p style="margin-top:1.5rem; text-align:center; font-size:0.9rem; color:#94a3b8">
                Unregistered user? <a href="#" id="goto-register" style="color:#6366f1; font-weight:700">Initialize Identity</a>
            </p>
        </div>
    `;

    container.querySelector('#login-btn').onclick = async () => {
        const btn = container.querySelector('#login-btn');
        const status = container.querySelector('#auth-status');
        btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Authenticating...';
        btn.disabled = true;
        status.style.display = 'none';

        const email = document.getElementById('login-email').value;
        const password = document.getElementById('login-pw').value;
        try {
            const res = await fetch(`${API_URL}/auth/login`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ email, password })
            });
            const data = await res.json();
            if (res.ok) {
                status.innerText = "Access Granted: Identity Verified";
                status.className = 'success';
                status.style.display = 'block';
                showToast("Access Granted: Identity Verified", 'success');
                state.user = data.user;
                localStorage.setItem('user', JSON.stringify(data.user));
                setTimeout(() => navigate('dashboard'), 1500);
            } else {
                status.innerText = data.message;
                status.className = 'error';
                status.style.display = 'block';
                showToast(data.message, 'error');
                btn.innerHTML = '<i class="fas fa-sign-in-alt"></i> Access Vault';
                btn.disabled = false;
            }
        } catch (e) {
            status.innerText = "Security Server Offline";
            status.className = 'error';
            status.style.display = 'block';
            showToast('Security Server Offline', 'error');
            btn.innerHTML = '<i class="fas fa-sign-in-alt"></i> Access Vault';
            btn.disabled = false;
        }
    };

    container.querySelector('#goto-register').onclick = (e) => { e.preventDefault(); navigate('register'); };
    initPasswordToggle('#login-pw', container);
    return container;
};

const RegisterView = () => {
    const container = document.createElement('div');
    container.className = 'glass auth-container';
    container.innerHTML = `
        <div class="hero-logo">SecureLeak</div>
        <h2 style="text-align:center; font-size:1.1rem; color:#94a3b8; margin-top:-1.5rem">Create Secure Account</h2>
        <div style="margin-top:2rem">
            <input type="text" id="reg-user" placeholder="Full Name" required>
            <input type="email" id="reg-email" placeholder="Email Address" required>
            <input type="password" id="reg-pw" placeholder="Create Password" required>
            <button id="reg-btn"><i class="fas fa-user-plus"></i> Initialize Account</button>
            <div id="auth-status"></div>
            <p style="margin-top:1.5rem; text-align:center; font-size:0.9rem; color:#94a3b8">
                Identity exists? <a href="#" id="goto-login" style="color:#6366f1; font-weight:700">Verify Access</a>
            </p>
        </div>
    `;

    container.querySelector('#reg-btn').onclick = async () => {
        const btn = container.querySelector('#reg-btn');
        const status = container.querySelector('#auth-status');
        btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Initializing...';
        btn.disabled = true;
        status.style.display = 'none';

        const username = document.getElementById('reg-user').value;
        const email = document.getElementById('reg-email').value;
        const password = document.getElementById('reg-pw').value;
        try {
            const res = await fetch(`${API_URL}/auth/register`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username, email, password })
            });
            const data = await res.json();
            if (res.ok) {
                status.innerText = "Identity Successfully Initialized!";
                status.className = 'success';
                status.style.display = 'block';
                showToast("Identity Successfully Initialized", 'success');
                setTimeout(() => navigate('login'), 2000);
            } else {
                status.innerText = data.message;
                status.className = 'error';
                status.style.display = 'block';
                showToast(data.message, 'error');
                btn.innerHTML = '<i class="fas fa-user-plus"></i> Initialize Account';
                btn.disabled = false;
            }
        } catch (e) {
            status.innerText = "Security Server Offline";
            status.className = 'error';
            status.style.display = 'block';
            showToast('Security Server Offline', 'error');
            btn.innerHTML = '<i class="fas fa-user-plus"></i> Initialize Account';
            btn.disabled = false;
        }
    };

    container.querySelector('#goto-login').onclick = (e) => { e.preventDefault(); navigate('login'); };
    initPasswordToggle('#reg-pw', container);
    return container;
};

const DashboardView = () => {
    const container = document.createElement('div');
    container.className = 'dashboard-container';

    container.innerHTML = `
        <div class="glass sidebar fade-in">
            <div class="hero-logo" style="font-size:1.5rem; text-align:left; margin-bottom:2.5rem">SecureLeak</div>
            <div class="nav-item active" id="nav-files"><i class="fas fa-folder-open"></i> Vault Files</div>
            <div class="nav-item" id="nav-upload"><i class="fas fa-paper-plane"></i> Secure Share</div>
            <div class="nav-item" id="nav-logs"><i class="fas fa-shield-alt"></i> Security Audit</div>
            
            <div style="margin-top:2.5rem; padding:1.2rem; border-top:1px solid rgba(255,255,255,0.05)">
                <small style="color:#94a3b8; text-transform:uppercase; letter-spacing:1px; font-size:0.7rem">System Nodes</small>
                <div style="display:flex; justify-content:space-between; margin-top:1rem; font-size:0.85rem">
                    <span style="color:#94a3b8">AI Auditor</span><span style="color:#10b981; font-weight:700">ONLINE</span>
                </div>
                <div style="display:flex; justify-content:space-between; margin-top:0.5rem; font-size:0.85rem">
                    <span style="color:#94a3b8">AES Stream</span><span style="color:#10b981; font-weight:700">ACTIVE</span>
                </div>
                <div style="display:flex; justify-content:space-between; margin-top:0.5rem; font-size:0.85rem">
                    <span style="color:#94a3b8">Rate Limit</span><span style="color:#f59e0b; font-weight:700">ENFORCED</span>
                </div>
            </div>

            <div class="nav-item" id="nav-logout" style="margin-top:auto; color:#f87171"><i class="fas fa-sign-out-alt"></i> Terminate Session</div>
        </div>
        <div id="dashboard-content" style="display:contents">
            <!-- Content loaded dynamically -->
        </div>
    `;

    const showFiles = async () => {
        const content = document.createElement('div');
        content.className = 'glass main-content fade-in';
        content.innerHTML = `
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:2rem">
                <h2 style="margin:0">Identity Vault</h2>
                <div style="color:#94a3b8; font-size:0.9rem"><i class="fas fa-user-shield"></i> ${state.user.username}</div>
            </div>
            <table class="file-list">
                <thead>
                    <tr><th>Filename</th><th>Type</th><th>Counterparty</th><th>AI Status</th><th>Transfer Date</th><th>Action</th></tr>
                </thead>
                <tbody id="file-body"></tbody>
            </table>
        `;
        document.getElementById('dashboard-content').replaceChildren(content);

        const res = await fetch(`${API_URL}/transfer/list/${state.user.id}`);
        const files = await res.json();
        const tbody = content.querySelector('#file-body');
        if (files.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" style="text-align:center; padding:3rem; color:#94a3b8">No secure files found in vault.</td></tr>';
        }
        files.forEach(f => {
            const tr = document.createElement('tr');
            const isBlocked = f.status === 'leakage';
            tr.className = isBlocked ? 'leakage-row' : '';
            tr.innerHTML = `
                <td><i class="fas ${isBlocked ? 'fa-user-slash' : 'fa-file-shield'}" style="margin-right:10px; color:${isBlocked ? 'var(--danger)' : '#6366f1'}"></i> ${f.filename}</td>
                <td><span style="color:${f.direction === 'sent' ? '#94a3b8' : '#10b981'}; font-weight:700; text-transform:uppercase; font-size:0.75rem">${f.direction}</span></td>
                <td style="font-size:0.85rem; color:#94a3b8">${f.other_party}</td>
                <td><span class="status-badge status-${f.status}">${f.status}</span></td>
                <td>${new Date(f.time).toLocaleDateString()}</td>
                <td>
                    ${isBlocked
                    ? `<span style="color:var(--danger); font-size:0.8rem; font-weight:700"><i class="fas fa-ban"></i> ACCESS BLOCKED</span>`
                    : `
                        <div class="action-group">
                            <button class="dl-btn" data-id="${f.id}" ${f.direction === 'sent' ? 'disabled' : ''}>
                                <i class="fas ${f.direction === 'sent' ? 'fa-check' : 'fa-unlock'}"></i> ${f.direction === 'sent' ? 'Sent' : 'Decrypt'}
                            </button>
                            <button class="dl-btn dl-btn-enc" data-id="${f.id}" title="Download Encrypted (.enc)">
                                <i class="fas fa-file-export"></i> ${f.direction === 'sent' ? 'Export' : 'Encrypted'}
                            </button>
                        </div>
                    `
                }
                </td>
            `;
            tbody.appendChild(tr);
        });
        tbody.querySelectorAll('.dl-btn:not(.dl-btn-enc)').forEach(btn => {
            btn.onclick = () => {
                showToast("Decrypting secure stream...", 'info');
                window.open(`${API_URL}/transfer/download/${btn.dataset.id}`);
            };
        });
        tbody.querySelectorAll('.dl-btn-enc').forEach(btn => {
            btn.onclick = () => {
                showToast("Downloading encrypted vault data...", 'info');
                window.open(`${API_URL}/transfer/download_encrypted/${btn.dataset.id}`);
            };
        });
    };

    const showUpload = () => {
        const content = document.createElement('div');
        content.className = 'glass main-content fade-in';
        content.innerHTML = `
            <h2>Secure Transfer Initiation</h2>
            <div class="card glass">
                <div style="display:grid; grid-template-columns: 1fr 1fr; gap:2rem; margin-bottom:1.5rem">
                    <div>
                        <label style="display:block; margin-bottom:0.5rem; color:#94a3b8; font-size:0.85rem">Recipient Identity</label>
                        <input type="email" id="target-email" placeholder="Search verified email...">
                    </div>
                    <div>
                        <label style="display:block; margin-bottom:0.5rem; color:#94a3b8; font-size:0.85rem">Security Level</label>
                        <select disabled><option>AES-256 (Default)</option></select>
                    </div>
                </div>
                <div style="border: 2px dashed var(--border-glass); border-radius:12px; padding:3rem; text-align:center; margin-bottom:2rem; transition:0.3s" id="drop-zone">
                    <i class="fas fa-cloud-upload-alt" style="font-size:3rem; color:#6366f1; margin-bottom:1rem"></i>
                    <p style="color:#94a3b8">Drag and drop sensitive data or click to browse</p>
                    <input type="file" id="file-input" style="display:none">
                </div>
                <button id="do-upload" style="max-width:300px; margin:0 auto"><i class="fas fa-lock"></i> Encrypt & Transmit</button>
                <div id="upload-status" style="margin-top:1.5rem; text-align:center; font-weight:600"></div>
            </div>
        `;
        document.getElementById('dashboard-content').replaceChildren(content);

        const dropZone = content.querySelector('#drop-zone');
        const fileInput = content.querySelector('#file-input');
        const dropText = dropZone.querySelector('p');

        dropZone.onclick = () => fileInput.click();

        fileInput.onchange = () => {
            if (fileInput.files.length > 0) {
                const file = fileInput.files[0];
                dropText.innerHTML = `<span style="color:#fff; font-weight:700">Selected: ${file.name}</span><br><small>Ready for secure encryption</small>`;
                dropZone.style.borderColor = "var(--primary)";
                dropZone.style.background = "rgba(99, 102, 241, 0.05)";
            }
        };

        content.querySelector('#do-upload').onclick = async () => {
            const email = document.getElementById('target-email').value;
            const file = fileInput.files[0];
            const status = document.getElementById('upload-status');
            if (!email || !file) return alert('Verification Failed: Required parameters missing');

            const formData = new FormData();
            formData.append('file', file);
            formData.append('sender_id', state.user.id);
            formData.append('receiver_email', email);

            status.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Analyzing Behavioral Risk Patterns...';
            status.style.color = "#94a3b8";

            try {
                const res = await fetch(`${API_URL}/transfer/upload`, { method: 'POST', body: formData });
                const data = await res.json();

                if (res.ok) {
                    status.innerHTML = `
                        <div style="color:#10b981; margin-bottom:1.5rem">
                            <i class="fas fa-shield-check"></i> Analysis Complete: Secure Link Established<br>
                            <span style="font-size:0.8rem; opacity:0.8">${data.message}</span>
                        </div>
                        <div class="action-group" style="justify-content:center">
                            <button id="dl-result" class="dl-btn dl-btn-enc" style="width:auto">
                                <i class="fas fa-download"></i> Download Local Encrypted Backup
                            </button>
                            <button id="close-upload" style="width:auto; background:transparent; border:1px solid var(--border-glass)">
                                <i class="fas fa-times"></i> Dismiss
                            </button>
                        </div>
                    `;
                    status.querySelector('#dl-result').onclick = () => window.open(`${API_URL}/transfer/download_encrypted/${data.transfer_id}`);
                    status.querySelector('#close-upload').onclick = () => navigate('dashboard');
                } else {
                    status.innerText = data.message;
                    status.style.color = '#ef4444';
                }
            } catch (e) { status.innerText = "Connection Refused: Secure Link Failed"; }
        };
    };

    const showLogs = async () => {
        const content = document.createElement('div');
        content.className = 'glass main-content fade-in';
        content.innerHTML = `
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:2rem">
                <h2 style="margin:0">Security Intelligence Audit</h2>
                <button id="export-logs" class="dl-btn dl-btn-enc" style="width:auto">
                    <i class="fas fa-file-download"></i> Export Analysis Report (.txt)
                </button>
            </div>
            <div id="log-list"></div>
        `;
        document.getElementById('dashboard-content').replaceChildren(content);

        const res = await fetch(`${API_URL}/admin/logs`);
        const logs = await res.json();

        content.querySelector('#export-logs').onclick = () => {
            const logText = logs.map(l => `[${new Date(l.time).toLocaleString()}] [${l.severity.toUpperCase()}] ${l.type.toUpperCase()}: ${l.desc}`).join('\n');
            const blob = new Blob([logText], { type: 'text/plain' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `SecureLeak_Audit_Report_${new Date().toISOString().split('T')[0]}.txt`;
            a.click();
            showToast("Security report generated locally", 'success');
        };

        const list = content.querySelector('#log-list');
        logs.forEach(l => {
            const div = document.createElement('div');
            div.className = `log-entry glass`;
            div.style.borderLeft = `4px solid ${l.severity === 'critical' ? 'var(--danger)' : 'var(--primary)'}`;
            div.innerHTML = `
                <div style="display:flex; justify-content:space-between; align-items:center">
                    <span style="font-weight:700; color:${l.severity === 'critical' ? 'var(--danger)' : 'var(--text-main)'}">${l.type.toUpperCase()}</span>
                    <small style="color:#94a3b8">${new Date(l.time).toLocaleString()}</small>
                </div>
                <div style="margin-top:0.5rem; font-size:0.9rem; color:#94a3b8">${l.desc}</div>
            `;
            list.appendChild(div);
        });
    };

    container.querySelector('#nav-files').onclick = (e) => { setActiveNav(e); showFiles(); };
    container.querySelector('#nav-upload').onclick = (e) => { setActiveNav(e); showUpload(); };
    container.querySelector('#nav-logs').onclick = (e) => { setActiveNav(e); showLogs(); };
    container.querySelector('#nav-logout').onclick = () => {
        localStorage.removeItem('user');
        state.user = null;
        navigate('login');
    };

    const setActiveNav = (e) => {
        container.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
        e.currentTarget.classList.add('active');
    };

    // Default view
    setTimeout(showFiles, 0);
    return container;
};

// Start app
render();
