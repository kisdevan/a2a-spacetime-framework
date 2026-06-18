/* app.js — A2A Spacetime Framework Web Demo
 *
 * Vanilla JS SPA: view switching, API calls, WebSocket, rendering.
 * Korean UI.
 */

const App = (function () {
    const state = {
        view: 'dashboard',
        user: null,           // {username, session, roles}
        families: [],
        auditWs: null,
        recentAudit: [],      // last N audit entries (for strip)
        auditBadge: 0,
    };

    const VIEWS = {
        dashboard: { title: '대시보드', render: renderDashboard },
        network:   { title: '패밀리 네트워크', render: renderNetwork },
        families:  { title: '패밀리 관리', render: renderFamilies },
        f2f:       { title: 'F2F 메시징', render: renderF2F },
        audit:     { title: '감사 로그', render: renderAudit },
    };

    // ── Utility ──────────────────────────────────────────────

    async function api(method, path, body) {
        const opts = {
            method,
            headers: { 'Content-Type': 'application/json' },
            credentials: 'include',
        };
        if (body) opts.body = JSON.stringify(body);
        const res = await fetch(path, opts);
        const data = await res.json().catch(() => ({ error: 'ParseError' }));
        if (!res.ok) {
            const msg = data.detail?.message || data.detail?.error || data.error || `HTTP ${res.status}`;
            throw new Error(msg);
        }
        return data;
    }

    function fmtTs(ts) {
        if (!ts) return '—';
        const d = new Date(ts * 1000);
        return d.toLocaleString('ko-KR', {
            month: '2-digit', day: '2-digit',
            hour: '2-digit', minute: '2-digit', second: '2-digit',
        });
    }

    function fmtRelative(ts) {
        if (!ts) return '';
        const now = Date.now() / 1000;
        const diff = now - ts;
        if (diff < 60) return `${Math.floor(diff)}초 전`;
        if (diff < 3600) return `${Math.floor(diff / 60)}분 전`;
        if (diff < 86400) return `${Math.floor(diff / 3600)}시간 전`;
        return `${Math.floor(diff / 86400)}일 전`;
    }

    function fmtShortDid(did) {
        if (!did) return '';
        if (did.startsWith('did:a2a:')) return did.split(':').pop().slice(0, 12);
        return did.slice(-12);
    }

    function escape(s) {
        return String(s ?? '')
            .replace(/&/g, '&amp;').replace(/</g, '&lt;')
            .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
    }

    function toast(msg, type = 'info', duration = 3000) {
        const el = document.getElementById('toast');
        el.className = `toast ${type}`;
        el.textContent = msg;
        el.style.display = 'block';
        clearTimeout(toast._t);
        toast._t = setTimeout(() => { el.style.display = 'none'; }, duration);
    }

    // ── Modal ────────────────────────────────────────────────

    function openModal(title, html) {
        document.getElementById('modalContent').innerHTML =
            `<div class="modal-title">${escape(title)}</div>${html}
             <div class="modal-actions">
                 <button class="btn" onclick="window.app.closeModal()">닫기</button>
             </div>`;
        document.getElementById('modal').style.display = 'flex';
    }

    function closeModal() {
        document.getElementById('modal').style.display = 'none';
    }

    // ── User status ──────────────────────────────────────────

    async function refreshUser() {
        try {
            const data = await api('GET', '/api/auth/whoami');
            if (data.authenticated) {
                state.user = data;
            } else {
                state.user = null;
            }
        } catch {
            state.user = null;
        }
        renderUserStatus();
    }

    function renderUserStatus() {
        const el = document.getElementById('userStatus');
        if (state.user) {
            const roleCount = Object.keys(state.user.roles || {}).length;
            const roleList = Object.values(state.user.roles || {})
                .slice(0, 2)
                .map(r => `<span class="role-badge badge-${r.role}">${r.role}</span>`)
                .join(' ');
            const more = roleCount > 2 ? ` +${roleCount - 2}` : '';

            el.innerHTML = `
                <div class="user-pill">
                    <span>👤 ${escape(state.user.username)}</span>
                    ${roleList}${more}
                </div>
                <button class="btn btn-sm" onclick="window.app.logout()">로그아웃</button>
            `;
        } else {
            el.innerHTML = `
                <button class="btn btn-sm" onclick="window.app.showLogin()">로그인</button>
                <button class="btn btn-sm btn-primary" onclick="window.app.showRegister()">회원가입</button>
            `;
        }
    }

    // ── Auth modals ──────────────────────────────────────────

    function showLogin() {
        openModal('로그인', `
            <form onsubmit="window.app.doLogin(event)">
                <div class="form-group">
                    <label class="form-label">사용자명</label>
                    <input class="form-input" id="loginUsername" required autocomplete="username">
                </div>
                <div class="form-group">
                    <label class="form-label">비밀번호</label>
                    <input class="form-input" id="loginPassword" type="password" required autocomplete="current-password">
                </div>
                <div class="modal-actions">
                    <button type="button" class="btn" onclick="window.app.closeModal()">취소</button>
                    <button type="submit" class="btn btn-primary">로그인</button>
                </div>
            </form>
        `);
        setTimeout(() => document.getElementById('loginUsername').focus(), 50);
    }

    function showRegister() {
        openModal('회원가입', `
            <form onsubmit="window.app.doRegister(event)">
                <div class="form-group">
                    <label class="form-label">사용자명 (3-32자, 영숫자/-/_)</label>
                    <input class="form-input" id="regUsername" required pattern="[a-zA-Z0-9_\-]{3,32}">
                </div>
                <div class="form-group">
                    <label class="form-label">비밀번호 (8자 이상)</label>
                    <input class="form-input" id="regPassword" type="password" required minlength="8">
                </div>
                <div class="role-info">
                    가입 후 패밀리를 생성하면 자동으로 <strong>admin</strong> 권한이 부여됩니다.
                </div>
                <div class="modal-actions">
                    <button type="button" class="btn" onclick="window.app.closeModal()">취소</button>
                    <button type="submit" class="btn btn-primary">가입</button>
                </div>
            </form>
        `);
        setTimeout(() => document.getElementById('regUsername').focus(), 50);
    }

    async function doRegister(e) {
        e.preventDefault();
        const username = document.getElementById('regUsername').value;
        const password = document.getElementById('regPassword').value;
        try {
            await api('POST', '/api/auth/register', { username, password });
            toast('가입 완료. 자동 로그인합니다.', 'success');
            // Auto-login
            await api('POST', '/api/auth/login', { username, password });
            await refreshUser();
            closeModal();
            await refreshAll();
        } catch (err) {
            toast(`가입 실패: ${err.message}`, 'error');
        }
    }

    async function doLogin(e) {
        e.preventDefault();
        const username = document.getElementById('loginUsername').value;
        const password = document.getElementById('loginPassword').value;
        try {
            await api('POST', '/api/auth/login', { username, password });
            toast(`환영합니다, ${username}!`, 'success');
            await refreshUser();
            closeModal();
            await refreshAll();
        } catch (err) {
            toast(`로그인 실패: ${err.message}`, 'error');
        }
    }

    async function logout() {
        await api('POST', '/api/auth/logout');
        state.user = null;
        renderUserStatus();
        toast('로그아웃됨');
        navigate('dashboard');
    }

    function requireAuth(action = '이 작업') {
        if (!state.user) {
            toast(`${action}하려면 로그인이 필요합니다.`, 'error');
            showLogin();
            return false;
        }
        return true;
    }

    // ── Navigation ───────────────────────────────────────────

    function navigate(view) {
        if (!VIEWS[view]) view = 'dashboard';
        state.view = view;

        // Update nav
        document.querySelectorAll('.nav-item').forEach(el => {
            el.classList.toggle('active', el.dataset.view === view);
        });

        // Update title
        document.getElementById('viewTitle').textContent = VIEWS[view].title;

        // Render
        VIEWS[view].render();
    }

    // ── Data refresh ─────────────────────────────────────────

    async function refreshFamilies() {
        try {
            const data = await api('GET', '/api/families?include_archived=true');
            state.families = data.families || [];
        } catch {
            state.families = [];
        }
    }

    async function refreshAll() {
        await refreshFamilies();
        if (VIEWS[state.view]) {
            VIEWS[state.view].render();
        }
    }

    // ── View: Dashboard ──────────────────────────────────────

    async function renderDashboard() {
        const view = document.getElementById('view');
        view.innerHTML = `<div class="empty-state"><div class="icon">○</div>불러오는 중…</div>`;

        try {
            const [stats, audit] = await Promise.all([
                api('GET', '/api/audit/stats'),
                api('GET', '/api/audit?limit=10'),
            ]);

            const roleCount = state.user ? Object.keys(state.user.roles || {}).length : 0;

            view.innerHTML = `
                <div class="stat-grid">
                    <div class="stat-card l0">
                        <div class="stat-value">${stats.families_total}</div>
                        <div class="stat-label">패밀리 (전체)</div>
                    </div>
                    <div class="stat-card l3">
                        <div class="stat-value">${stats.families_active}</div>
                        <div class="stat-label">활성 패밀리</div>
                    </div>
                    <div class="stat-card l5">
                        <div class="stat-value">${stats.users_count}</div>
                        <div class="stat-label">등록 사용자</div>
                    </div>
                    <div class="stat-card l1">
                        <div class="stat-value">${stats.total_members}</div>
                        <div class="stat-label">총 멤버</div>
                    </div>
                    <div class="stat-card l2">
                        <div class="stat-value">${stats.audit_total}</div>
                        <div class="stat-label">감사 이벤트</div>
                    </div>
                </div>

                <div class="grid-2">
                    <div class="card">
                        <div class="card-title">최근 활동</div>
                        ${audit.entries.length === 0
                            ? '<div class="empty-state"><div class="icon">○</div>이벤트 없음</div>'
                            : `<div class="timeline">
                                ${audit.entries.slice().reverse().map(e => `
                                    <div class="timeline-item">
                                        <div class="timeline-time">${fmtTs(e.ts)}</div>
                                        <div>
                                            <span class="timeline-action">${escape(e.action)}</span>
                                            <span class="muted">by</span>
                                            <span class="timeline-user">${escape(e.username)}</span>
                                        </div>
                                    </div>
                                `).join('')}
                            </div>`
                        }
                    </div>
                    <div class="card">
                        <div class="card-title">내 권한</div>
                        ${!state.user
                            ? `<div class="empty-state"><div class="icon">🔒</div>로그인이 필요합니다</div>
                               <button class="btn btn-primary" onclick="window.app.showLogin()">로그인</button>`
                            : `<div style="margin-bottom: 10px">
                                <strong>${escape(state.user.username)}</strong>
                                <span class="muted">님은 ${roleCount}개 패밀리에 접근 가능</span>
                              </div>
                              ${Object.values(state.user.roles || {}).length === 0
                                ? '<div class="muted">아직 권한이 없습니다. 패밀리를 생성하세요.</div>'
                                : `<table class="table">
                                    <thead><tr><th>패밀리</th><th>역할</th><th>DID</th></tr></thead>
                                    <tbody>
                                        ${Object.values(state.user.roles).map(r => `
                                            <tr>
                                                <td>${escape(r.family_name)}</td>
                                                <td><span class="badge badge-${r.role}">${r.role}</span></td>
                                                <td class="mono">${fmtShortDid(r.family_did)}</td>
                                            </tr>
                                        `).join('')}
                                    </tbody>
                                </table>`
                              }
                              <div style="margin-top: 12px">
                                <button class="btn btn-primary btn-sm" onclick="window.app.showCreateFamily()">+ 새 패밀리</button>
                              </div>`
                        }
                    </div>
                </div>
            `;
        } catch (err) {
            view.innerHTML = `<div class="empty-state"><div class="icon">×</div>${escape(err.message)}</div>`;
        }
    }

    // ── View: Network graph ──────────────────────────────────

    async function renderNetwork() {
        const view = document.getElementById('view');
        view.innerHTML = `
            <div class="flex-between" style="margin-bottom: 12px">
                <div class="muted">패밀리 간 F2F 메시지 흐름 시각화. 노드를 더블클릭하면 상세로 이동.</div>
                <button class="btn btn-sm" onclick="window.app.refreshNetwork()">↻ 새로고침</button>
            </div>
            <div id="networkGraph"></div>
            <div class="card" style="margin-top: 12px">
                <div class="card-title">범례</div>
                <div class="flex" style="gap: 20px; font-size: 12px">
                    <div class="flex"><span class="badge" style="background:#f39c12;color:#0e0c14">●</span> 활성 패밀리</div>
                    <div class="flex"><span class="badge" style="background:#4a4458;color:#f2eee4">●</span> 보관됨</div>
                    <div class="flex"><span style="color:#27ae60">─→</span> 검증된 메시지</div>
                    <div class="flex"><span style="color:#e74c3c">-→</span> 검증 실패</div>
                </div>
            </div>
        `;

        FamilyGraph.init('networkGraph');
        FamilyGraph.clear();
        FamilyGraph.setFamilies(state.families);

        // Load all F2F messages across families
        try {
            for (const fam of state.families) {
                const inbox = await api('GET', `/api/f2f/inbox/${fam.short_id}`);
                FamilyGraph.setF2FMessages(fam.short_id, inbox.messages, state.families.map(f => f.short_id));
            }
        } catch (err) {
            console.warn('inbox load failed', err);
        }
    }

    async function refreshNetwork() {
        await refreshFamilies();
        await renderNetwork();
        toast('그래프 새로고침 완료');
    }

    // ── View: Families management ────────────────────────────

    async function renderFamilies() {
        const view = document.getElementById('view');
        view.innerHTML = `
            <div class="flex-between" style="margin-bottom: 12px">
                <div class="muted">${state.families.length}개 패밀리</div>
                <div class="flex">
                    <button class="btn btn-sm" onclick="window.app.refreshFamiliesView()">↻ 새로고침</button>
                    <button class="btn btn-sm btn-primary" onclick="window.app.showCreateFamily()">+ 새 패밀리</button>
                </div>
            </div>
            ${state.families.length === 0
                ? `<div class="card">
                    <div class="empty-state">
                        <div class="icon">⬢</div>
                        <h3>패밀리가 없습니다</h3>
                        <p>첫 패밀리를 생성해서 L0 캡슐화를 시작하세요.</p>
                        <button class="btn btn-primary" onclick="window.app.showCreateFamily()">+ 패밀리 생성</button>
                    </div>
                </div>`
                : `<table class="table">
                    <thead>
                        <tr>
                            <th>이름</th>
                            <th>세대</th>
                            <th>멤버</th>
                            <th>Sentinel</th>
                            <th>상태</th>
                            <th>DID</th>
                            <th>업데이트</th>
                            <th></th>
                        </tr>
                    </thead>
                    <tbody>
                        ${state.families.map(f => `
                            <tr>
                                <td><strong>${escape(f.family_name)}</strong></td>
                                <td><span class="badge badge-gen">gen ${f.generation}</span></td>
                                <td>${f.member_count}</td>
                                <td class="mono">${escape(f.sentinel_did)}</td>
                                <td>${f.archived
                                        ? '<span class="badge badge-archived">archived</span>'
                                        : '<span class="badge badge-active">active</span>'}</td>
                                <td class="mono">${escape(f.short_id)}</td>
                                <td class="muted">${fmtRelative(f.updated_ts)}</td>
                                <td>
                                    <button class="btn btn-sm" onclick="window.app.showFamilyDetail('${f.short_id}')">상세</button>
                                </td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>`
            }
        `;
    }

    async function refreshFamiliesView() {
        await refreshFamilies();
        await renderFamilies();
    }

    function showCreateFamily() {
        if (!requireAuth('패밀리 생성')) return;

        openModal('새 패밀리 생성 (L0)', `
            <form onsubmit="window.app.doCreateFamily(event)">
                <div class="form-group">
                    <label class="form-label">패밀리 이름</label>
                    <input class="form-input" id="famName" required maxlength="64" placeholder="Research-Core">
                </div>
                <div class="form-group">
                    <label class="form-label">Creator PoHP (Proof-of-Human-Presence)</label>
                    <input class="form-input" id="famPohp" required minlength="4" placeholder="0xPoHP...">
                </div>
                <div class="form-group">
                    <label class="form-label">Sentinel 이름</label>
                    <input class="form-input" id="famSentinel" value="Sentinel">
                </div>
                <div class="form-group">
                    <label class="form-label">설명</label>
                    <textarea class="form-textarea" id="famDesc" maxlength="200"></textarea>
                </div>
                <div class="role-info">
                    생성자 <strong>${escape(state.user.username)}</strong>님은 자동으로 <strong>admin</strong> 권한을 받습니다.
                </div>
                <div class="modal-actions">
                    <button type="button" class="btn" onclick="window.app.closeModal()">취소</button>
                    <button type="submit" class="btn btn-primary">생성</button>
                </div>
            </form>
        `);
    }

    async function doCreateFamily(e) {
        e.preventDefault();
        const body = {
            name: document.getElementById('famName').value,
            creator_pohp: document.getElementById('famPohp').value,
            sentinel_name: document.getElementById('famSentinel').value || 'Sentinel',
            description: document.getElementById('famDesc').value,
        };
        try {
            const fam = await api('POST', '/api/families', body);
            toast(`패밀리 생성: ${fam.family_name} (admin)`, 'success');
            closeModal();
            await refreshAll();
            showFamilyDetail(fam.short_id);
        } catch (err) {
            toast(`생성 실패: ${err.message}`, 'error');
        }
    }

    async function showFamilyDetail(shortId) {
        try {
            const [fam, members, lineage, inbox] = await Promise.all([
                api('GET', `/api/families/${shortId}`),
                api('GET', `/api/families/${shortId}/members`),
                api('GET', `/api/families/${shortId}/lineage`),
                api('GET', `/api/f2f/inbox/${shortId}`),
            ]);

            const myRole = state.user?.roles?.[shortId]?.role;

            openModal(`${escape(fam.family_name)} <span class="badge badge-gen">gen ${fam.generation}</span>`, `
                <div class="grid-2">
                    <div>
                        <div class="card-title">패밀리 정보</div>
                        <table class="table">
                            <tr><td class="muted">DID</td><td class="mono">${escape(fam.family_did)}</td></tr>
                            <tr><td class="muted">생성</td><td>${fmtTs(fam.genesis_timestamp)}</td></tr>
                            <tr><td class="muted">세대</td><td>${fam.generation}</td></tr>
                            <tr><td class="muted">평판</td><td>${fam.family_reputation.toFixed(3)}</td></tr>
                            <tr><td class="muted">상태</td><td>${fam.archived
                                ? '<span class="badge badge-archived">archived</span>'
                                : '<span class="badge badge-active">active</span>'}</td></tr>
                            <tr><td class="muted">설명</td><td>${escape(fam.description || '—')}</td></tr>
                            <tr><td class="muted">내 역할</td><td>${myRole
                                ? `<span class="badge badge-${myRole}">${myRole}</span>`
                                : '<span class="muted">없음</span>'}</td></tr>
                        </table>
                    </div>
                    <div>
                        <div class="flex-between">
                            <div class="card-title">멤버 (${fam.member_count})</div>
                            ${state.user && (myRole === 'admin' || myRole === 'signer' || myRole === 'operator')
                                ? `<button class="btn btn-sm" onclick="window.app.showAddMember('${shortId}')">+ 멤버 추가</button>`
                                : ''}
                        </div>
                        <table class="table">
                            <thead><tr><th>이름</th><th>역할</th><th>기능</th><th>DID</th></tr></thead>
                            <tbody>
                                ${fam.members.map(m => `
                                    <tr>
                                        <td><strong>${escape(m.name)}</strong></td>
                                        <td><span class="badge badge-${m.role}">${m.role}</span></td>
                                        <td class="mono" style="font-size:11px">${m.capabilities.join(', ') || '—'}</td>
                                        <td class="mono">${escape(m.short_did || fmtShortDid(m.agent_did))}</td>
                                    </tr>
                                `).join('')}
                            </tbody>
                        </table>
                    </div>
                </div>

                <div class="card-title" style="margin-top:16px">계보 (Lineage)</div>
                <table class="table">
                    <thead><tr><th>세대</th><th>시작</th><th>종료</th><th>Sentinel DID</th></tr></thead>
                    <tbody>
                        ${fam.lineage.map(l => `
                            <tr>
                                <td><span class="badge badge-gen">gen ${l.generation}</span></td>
                                <td class="muted">${fmtTs(l.start_ts)}</td>
                                <td class="muted">${l.end_ts ? fmtTs(l.end_ts) : '—'}</td>
                                <td class="mono">${escape((l.sentinel_did || '').slice(-12))}</td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>

                <div class="flex-between" style="margin-top:16px">
                    <div class="card-title">F2F 수신함 (${inbox.count})</div>
                    <div class="flex">
                        ${state.user && (myRole === 'admin' || myRole === 'signer' || myRole === 'operator')
                            ? `<button class="btn btn-sm" onclick="window.app.showSendF2F('${shortId}')">↗ 메시지 송신</button>`
                            : ''}
                        <button class="btn btn-sm" onclick="window.app.showSignForm('${shortId}')">✎ 서명</button>
                        ${state.user && myRole === 'admin'
                            ? `<button class="btn btn-sm btn-primary" onclick="window.app.doUpgrade('${shortId}')">⤴ 세대교체</button>`
                            : ''}
                    </div>
                </div>
                ${inbox.count === 0
                    ? '<div class="empty-state"><div class="icon">📭</div>받은 메시지 없음</div>'
                    : `<table class="table">
                        <thead><tr><th>시간</th><th>발신</th><th>메시지</th><th>검증</th><th>서명</th></tr></thead>
                        <tbody>
                            ${inbox.messages.map(m => `
                                <tr>
                                    <td class="muted">${fmtTs(m.timestamp)}</td>
                                    <td><strong>${escape(m.from_family_name)}</strong><br><span class="mono muted">${escape((m.from_family_did||'').slice(-12))}</span></td>
                                    <td>${escape(m.message)}</td>
                                    <td>${m.verified === true ? '<span class="badge badge-active">✓</span>'
                                          : m.verified === false ? '<span class="badge badge-archived">✗</span>'
                                          : '<span class="muted">—</span>'}</td>
                                    <td class="mono" style="font-size:10px;color:#6e6878">${escape((m.signature || '').slice(0, 24))}…</td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>`}
            `);
        } catch (err) {
            toast(`상세 조회 실패: ${err.message}`, 'error');
        }
    }

    function showAddMember(familyId) {
        openModal('멤버 추가', `
            <form onsubmit="window.app.doAddMember(event, '${familyId}')">
                <div class="form-group">
                    <label class="form-label">이름</label>
                    <input class="form-input" id="memberName" required maxlength="64" placeholder="Coder-1">
                </div>
                <div class="form-group">
                    <label class="form-label">역할 (Trinity)</label>
                    <select class="form-select" id="memberRole">
                        <option value="artisan">artisan — 내부 워커 (N)</option>
                        <option value="mentor">mentor — 교육/계보 (N)</option>
                        <option value="sentinel">sentinel — 외부 인터페이스 (1)</option>
                    </select>
                </div>
                <div class="form-group">
                    <label class="form-label">기능 (쉼표 구분)</label>
                    <input class="form-input" id="memberCaps" placeholder="python,review,research">
                </div>
                <div class="role-info">
                    <strong>sentinel</strong>은 패밀리당 1명만 가능. 기존 sentinel은 artisan으로 강등됩니다.
                </div>
                <div class="modal-actions">
                    <button type="button" class="btn" onclick="window.app.closeModal()">취소</button>
                    <button type="submit" class="btn btn-primary">추가</button>
                </div>
            </form>
        `);
    }

    async function doAddMember(e, familyId) {
        e.preventDefault();
        const body = {
            name: document.getElementById('memberName').value,
            role: document.getElementById('memberRole').value,
            capabilities: document.getElementById('memberCaps').value
                .split(',').map(s => s.trim()).filter(Boolean),
        };
        try {
            await api('POST', `/api/families/${familyId}/members`, body);
            toast(`멤버 추가: ${body.name} (${body.role})`, 'success');
            closeModal();
            showFamilyDetail(familyId);
            await refreshFamilies();
        } catch (err) {
            toast(`추가 실패: ${err.message}`, 'error');
        }
    }

    async function doUpgrade(familyId) {
        if (!confirm('세대교체(v_n → v_{n+1}) 실행? 평판 100% 승계, 부모는 archived 됩니다.')) return;
        try {
            const child = await api('POST', `/api/families/${familyId}/upgrade`, {});
            toast(`세대교체 완료: gen ${child.generation}`, 'success');
            closeModal();
            await refreshAll();
            showFamilyDetail(familyId);
        } catch (err) {
            toast(`세대교체 실패: ${err.message}`, 'error');
        }
    }

    // ── View: F2F messaging ─────────────────────────────────

    async function renderF2F() {
        const view = document.getElementById('view');
        view.innerHTML = `
            <div class="grid-2">
                <div class="card">
                    <div class="card-title">메시지 송신</div>
                    <form onsubmit="window.app.doSendF2F(event)">
                        <div class="form-group">
                            <label class="form-label">발신 패밀리 (내가 signer+ 권한 필요)</label>
                            <select class="form-select" id="f2fFrom" required>
                                ${mySignerFamilies().map(f => `<option value="${f.short_id}">${escape(f.family_name)} (${f.short_id})</option>`).join('') || '<option disabled>권한 있는 패밀리 없음</option>'}
                            </select>
                        </div>
                        <div class="form-group">
                            <label class="form-label">수신 패밀리</label>
                            <select class="form-select" id="f2fTo" required>
                                ${state.families.map(f => `<option value="${f.short_id}">${escape(f.family_name)} (${f.short_id})</option>`).join('')}
                            </select>
                        </div>
                        <div class="form-group">
                            <label class="form-label">메시지</label>
                            <textarea class="form-textarea" id="f2fMsg" required maxlength="4096" placeholder="검토 요청서 #42 첨부합니다."></textarea>
                        </div>
                        <button type="submit" class="btn btn-primary">↗ 서명 + 송신</button>
                    </form>
                </div>
                <div class="card">
                    <div class="flex-between">
                        <div class="card-title">수신함 조회</div>
                        <select class="form-select" id="f2fInboxFamily" style="width:auto" onchange="window.app.loadInbox()">
                            ${state.families.map(f => `<option value="${f.short_id}">${escape(f.family_name)}</option>`).join('')}
                        </select>
                    </div>
                    <div id="f2fInboxList"><div class="empty-state">패밀리를 선택하세요</div></div>
                </div>
            </div>
        `;
        if (state.families.length > 0) {
            loadInbox();
        }
    }

    function mySignerFamilies() {
        if (!state.user) return [];
        return state.families.filter(f => {
            const r = state.user.roles?.[f.short_id]?.role;
            return r === 'admin' || r === 'operator' || r === 'signer';
        });
    }

    async function loadInbox() {
        const sel = document.getElementById('f2fInboxFamily');
        if (!sel || !sel.value) return;
        const list = document.getElementById('f2fInboxList');
        list.innerHTML = '<div class="empty-state">불러오는 중…</div>';
        try {
            const inbox = await api('GET', `/api/f2f/inbox/${sel.value}`);
            if (inbox.count === 0) {
                list.innerHTML = '<div class="empty-state">📥 받은 메시지 없음</div>';
                return;
            }
            list.innerHTML = `
                <table class="table">
                    <thead><tr><th>시간</th><th>발신</th><th>메시지</th><th>검증</th></tr></thead>
                    <tbody>
                        ${inbox.messages.map(m => `
                            <tr>
                                <td class="muted">${fmtTs(m.timestamp)}</td>
                                <td><strong>${escape(m.from_family_name)}</strong></td>
                                <td>${escape(m.message)}</td>
                                <td>${m.verified === true ? '<span class="badge badge-active">✓</span>'
                                      : m.verified === false ? '<span class="badge badge-archived">✗</span>'
                                      : '<span class="muted">—</span>'}</td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            `;
        } catch (err) {
            list.innerHTML = `<div class="empty-state">${escape(err.message)}</div>`;
        }
    }

    async function doSendF2F(e) {
        e.preventDefault();
        if (!requireAuth('F2F 송신')) return;
        const body = {
            from_family: document.getElementById('f2fFrom').value,
            to_family: document.getElementById('f2fTo').value,
            message: document.getElementById('f2fMsg').value,
        };
        if (!body.from_family || !body.to_family) {
            toast('발신/수신 패밀리를 선택하세요', 'error');
            return;
        }
        if (body.from_family === body.to_family) {
            toast('같은 패밀리로는 송신 불가', 'error');
            return;
        }
        try {
            const env = await api('POST', '/api/f2f/send', body);
            toast(`송신 완료: ${env.msg_id}`, 'success');
            document.getElementById('f2fMsg').value = '';
            await loadInbox();
            if (state.view === 'network') {
                FamilyGraph.addEdge(body.from_family, body.to_family, env.message, { color: '#27ae60' });
            }
        } catch (err) {
            toast(`송신 실패: ${err.message}`, 'error');
        }
    }

    // ── Sign form ────────────────────────────────────────────

    function showSignForm(familyId) {
        if (!requireAuth('서명')) return;
        openModal('패밀리 서명 (Ed25519)', `
            <form onsubmit="window.app.doSign(event, '${familyId}')">
                <div class="form-group">
                    <label class="form-label">메시지</label>
                    <textarea class="form-textarea" id="signMsg" required maxlength="4096" placeholder="proposal #42 ready"></textarea>
                </div>
                <div class="role-info">
                    Family 프라이빗 키로 Ed25519 서명. base64url 인코딩 (JWS 호환).
                </div>
                <div class="modal-actions">
                    <button type="button" class="btn" onclick="window.app.closeModal()">취소</button>
                    <button type="submit" class="btn btn-primary">서명 생성</button>
                </div>
            </form>
        `);
    }

    async function doSign(e, familyId) {
        e.preventDefault();
        const msg = document.getElementById('signMsg').value;
        try {
            const bundle = await api('POST', '/api/crypto/sign', { family: familyId, message: msg });
            openModal('서명 결과', `
                <table class="table">
                    <tr><td class="muted">패밀리</td><td>${escape(bundle.family_name)}</td></tr>
                    <tr><td class="muted">DID</td><td class="mono">${escape(bundle.family_did)}</td></tr>
                    <tr><td class="muted">알고리즘</td><td>${escape(bundle.algorithm)}</td></tr>
                    <tr><td class="muted">타임스탬프</td><td>${fmtTs(bundle.timestamp)}</td></tr>
                </table>
                <div class="card-title">메시지</div>
                <div class="code-block">${escape(bundle.message)}</div>
                <div class="card-title">서명 (base64url)</div>
                <div class="code-block">${escape(bundle.signature)}</div>
            `);
        } catch (err) {
            toast(`서명 실패: ${err.message}`, 'error');
        }
    }

    function showSendF2F(familyId) {
        navigate('f2f');
        setTimeout(() => {
            const sel = document.getElementById('f2fFrom');
            if (sel) sel.value = familyId;
        }, 100);
    }

    // ── View: Audit log ──────────────────────────────────────

    async function renderAudit() {
        const view = document.getElementById('view');
        view.innerHTML = `<div class="empty-state"><div class="icon">☰</div>불러오는 중…</div>`;
        state.auditBadge = 0;
        updateAuditBadge();
        try {
            const [audit, stats] = await Promise.all([
                api('GET', '/api/audit?limit=100'),
                api('GET', '/api/audit/stats'),
            ]);
            const actionColors = {
                login: 'badge-admin',
                logout: 'badge-archived',
                user_register: 'badge-gen',
                family_create_admin: 'badge-admin',
                spawn_member: 'badge-artisan',
                f2f_send: 'badge-signer',
                family_upgrade: 'badge-mentor',
                grant_role: 'badge-operator',
                sign_as_family: 'badge-signer',
            };
            view.innerHTML = `
                <div class="stat-grid">
                    <div class="stat-card l2">
                        <div class="stat-value">${stats.audit_total}</div>
                        <div class="stat-label">총 이벤트</div>
                    </div>
                    <div class="stat-card l0">
                        <div class="stat-value">${Object.keys(stats.audit_by_action || {}).length}</div>
                        <div class="stat-label">액션 종류</div>
                    </div>
                    <div class="stat-card l1">
                        <div class="stat-value">${Object.keys(stats.audit_by_user || {}).length}</div>
                        <div class="stat-label">참여 사용자</div>
                    </div>
                </div>

                <div class="grid-2">
                    <div class="card">
                        <div class="card-title">액션별 분포</div>
                        ${Object.entries(stats.audit_by_action || {})
                            .sort((a, b) => b[1] - a[1])
                            .map(([action, count]) => {
                                const max = Math.max(...Object.values(stats.audit_by_action || {}));
                                const pct = (count / max * 100).toFixed(0);
                                return `
                                    <div style="margin-bottom: 8px">
                                        <div class="flex-between" style="font-size:12px">
                                            <span>${escape(action)}</span>
                                            <span class="muted">${count}</span>
                                        </div>
                                        <div style="background: var(--bg); height: 6px; border-radius: 3px; overflow: hidden; margin-top: 3px">
                                            <div style="background: var(--accent); height: 100%; width: ${pct}%"></div>
                                        </div>
                                    </div>
                                `;
                            }).join('') || '<div class="muted">데이터 없음</div>'}
                    </div>
                    <div class="card">
                        <div class="card-title">사용자별 활동</div>
                        <table class="table">
                            <thead><tr><th>사용자</th><th>이벤트 수</th></tr></thead>
                            <tbody>
                                ${Object.entries(stats.audit_by_user || {})
                                    .sort((a, b) => b[1] - a[1])
                                    .map(([user, count]) => `
                                        <tr>
                                            <td>${escape(user)}</td>
                                            <td>${count}</td>
                                        </tr>
                                    `).join('')}
                            </tbody>
                        </table>
                    </div>
                </div>

                <div class="card">
                    <div class="card-title">최근 100개 이벤트</div>
                    <table class="table">
                        <thead>
                            <tr>
                                <th>시간</th>
                                <th>사용자</th>
                                <th>액션</th>
                                <th>패밀리</th>
                                <th>상세</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${audit.entries.slice().reverse().map(e => `
                                <tr>
                                    <td class="muted" style="font-size:11px">${fmtTs(e.ts)}</td>
                                    <td>${escape(e.username)}</td>
                                    <td><span class="badge ${actionColors[e.action] || 'badge-archived'}">${escape(e.action)}</span></td>
                                    <td class="mono">${e.family_did ? escape(e.family_did.slice(-12)) : '—'}</td>
                                    <td class="mono" style="font-size:11px;color:var(--text-mute)">${Object.keys(e.details || {}).length ? escape(JSON.stringify(e.details).slice(0, 60)) : '—'}</td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                </div>
            `;
        } catch (err) {
            view.innerHTML = `<div class="empty-state">${escape(err.message)}</div>`;
        }
    }

    // ── Audit strip (live) ──────────────────────────────────

    function pushAuditStrip(entry) {
        state.recentAudit.unshift(entry);
        if (state.recentAudit.length > 5) state.recentAudit.pop();
        state.auditBadge++;
        updateAuditBadge();
        renderAuditStrip();
    }

    function updateAuditBadge() {
        const el = document.getElementById('auditBadge');
        if (state.auditBadge > 0 && state.view !== 'audit') {
            el.textContent = state.auditBadge;
            el.style.display = 'inline-block';
        } else {
            el.style.display = 'none';
        }
    }

    function renderAuditStrip() {
        const stream = document.getElementById('auditStream');
        if (!stream) return;
        if (state.recentAudit.length === 0) {
            stream.innerHTML = '<span class="muted">감사 이벤트 대기 중…</span>';
            return;
        }
        stream.innerHTML = state.recentAudit.slice(0, 5).map(e => `
            <span class="audit-event">
                <span style="color: var(--accent)">${escape(e.action)}</span>
                <span class="muted">·</span>
                <span>${escape(e.username)}</span>
                <span class="muted">${fmtRelative(e.ts)}</span>
            </span>
        `).join('<span class="muted">·</span>');
    }

    // ── WebSocket ───────────────────────────────────────────

    function connectWs() {
        const proto = location.protocol === 'https:' ? 'wss:' : 'ws:';
        const url = `${proto}//${location.host}/ws/events`;
        try {
            state.auditWs = new WebSocket(url);
        } catch (e) {
            console.warn('WebSocket failed, retry in 5s', e);
            setTimeout(connectWs, 5000);
            return;
        }

        state.auditWs.onmessage = (ev) => {
            try {
                const payload = JSON.parse(ev.data);
                if (payload.type === 'audit' && payload.data) {
                    pushAuditStrip(payload.data);
                    // If on audit view, could refresh
                    if (state.view === 'audit') {
                        // Light refresh — prepend to DOM
                    }
                }
            } catch (e) {
                console.warn('bad ws message', e);
            }
        };

        state.auditWs.onclose = () => {
            console.log('WebSocket closed, reconnect in 3s');
            setTimeout(connectWs, 3000);
        };

        state.auditWs.onerror = (e) => {
            console.warn('WebSocket error', e);
        };
    }

    // ── Nav click handler ───────────────────────────────────

    function bindNav() {
        document.querySelectorAll('.nav-item').forEach(el => {
            el.addEventListener('click', (e) => {
                e.preventDefault();
                navigate(el.dataset.view);
            });
        });
    }

    // ── Init ────────────────────────────────────────────────

    async function init() {
        bindNav();
        renderAuditStrip();
        await refreshUser();
        await refreshFamilies();
        navigate('dashboard');
        connectWs();

        // Periodic refresh (cheap)
        setInterval(async () => {
            await refreshFamilies();
            if (state.view === 'dashboard' || state.view === 'families') {
                // Refresh visible view softly
            }
        }, 15000);

        // Auto-start tutorial on first visit
        if (window.tutorial) {
            window.tutorial.maybeAutoStart();
        }
    }

    return {
        init,
        navigate,
        showLogin,
        showRegister,
        doLogin,
        doRegister,
        logout,
        showCreateFamily,
        doCreateFamily,
        showFamilyDetail,
        showAddMember,
        doAddMember,
        doUpgrade,
        doSendF2F,
        loadInbox,
        showSignForm,
        doSign,
        showSendF2F,
        refreshNetwork,
        refreshFamiliesView,
        refreshFamilies,
        closeModal,
        toast,
        state,  // expose for tutorial.js
    };
})();

window.app = App;

document.addEventListener('DOMContentLoaded', () => App.init());
