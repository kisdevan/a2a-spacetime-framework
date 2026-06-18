/* tutorial.js — A2A Spacetime Framework Web Demo
 *
 * Interactive step-by-step tutorial overlay.
 * Highlights target elements, shows popover with explanation.
 * Remembers completion in localStorage.
 *
 * Usage:
 *   Tutorial.start()         — start from step 0
 *   Tutorial.startFrom(i)    — start from step i
 *   Tutorial.dismiss()       — close and mark as seen
 */

const Tutorial = (function () {
    const SEEN_KEY = 'a2a_tutorial_seen';

    // ── Tour steps ─────────────────────────────────────────────
    // Each step:
    //   target:  CSS selector for element to highlight (or null for center modal)
    //   title:   step title
    //   body:    HTML content
    //   action:  optional label for button that performs an action (e.g. open login)
    //   onAction: function to run when action button clicked
    //   view:    optional view to navigate to before showing step
    const STEPS = [
        {
            title: '환영합니다 🌌',
            body: `
                <p><strong>A2A Spacetime Framework</strong> 웹 데모에 오신 것을 환영합니다.</p>
                <p>이 프레임워크는 <strong>인간 중심의 Web3 A2A 에이전트 공화국</strong>을
                   구현한 6계층 스택입니다. 이 데모에서는 <strong>에이전트 패밀리</strong>를
                   생성하고, 패밀리 간 메시지를 주고받고, 서명/검증을 직접 체험할 수 있습니다.</p>
                <p>약 3분간 따라오시면 모든 핵심 기능을 한 번씩 사용해 보게 됩니다.</p>`,
        },
        {
            target: '.layers-mini',
            title: '6계층 아키텍처',
            body: `
                <p>왼쪽 사이드바 하단의 컬러 박스가 <strong>6계층 스택</strong>입니다.</p>
                <ul>
                    <li><strong>L0 가족</strong> — 에이전트의 최소 캡슐화 단위 (지금 다룰 것)</li>
                    <li><strong>L1 존재론</strong> — DID, Agent Card</li>
                    <li><strong>L2 암호학</strong> — Ed25519 서명 (이 데모에서 사용)</li>
                    <li><strong>L3 소프트웨어</strong> — 이벤트 버스, 평판 시스템</li>
                    <li><strong>L4 거버넌스</strong> — 제곱투표, 삼권분립</li>
                    <li><strong>L5 인간 앵커</strong> — 仁 (엔트로피 공급원)</li>
                </ul>
                <p>이 데모는 주로 <strong>L0</strong>와 <strong>L2</strong>를 다룹니다.</p>`,
        },
        {
            target: '#userStatus',
            title: '로그인 (이미 되어 있을 수도 있습니다)',
            body: `
                <p>우상단에서 로그인 상태를 확인하세요. 데모 계정:</p>
                <div class="tut-cred">
                    <code>alice</code> / <code>password123</code>
                    — Research-Core 패밀리 관리자
                </div>
                <div class="tut-cred">
                    <code>bob</code> / <code>password456</code>
                    — QA-Family 패밀리 관리자
                </div>
                <p>다음 단계에서 alice로 로그인해 보겠습니다.</p>`,
            action: 'alice로 로그인 창 열기',
            onAction: async () => {
                if (window.app && window.app.state && window.app.state.user) {
                    window.app.toast('이미 로그인되어 있습니다', 'info');
                    return;
                }
                window.app.showLogin();
            },
        },
        {
            target: '.topbar',
            title: '대시보드',
            body: `
                <p>로그인 후 첫 화면은 <strong>대시보드</strong>입니다.</p>
                <p>패밀리 수, 사용자 수, 감사 이벤트 수, 최근 활동을 한눈에 볼 수 있습니다.</p>
                <p>하단의 <strong>"LIVE" 깜빡이는 띠</strong>는 WebSocket으로 실시간 들어오는
                   감사 로그를 보여줍니다 — 누군가(=본인)가 액션을 수행하면 즉시 여기에 나타납니다.</p>`,
            view: 'dashboard',
        },
        {
            target: '.nav-item[data-view="network"]',
            title: '패밀리 네트워크 그래프',
            body: `
                <p>이 탭을 클릭하면 <strong>vis-network</strong>로 렌더링된 패밀리 관계 그래프가 보입니다.</p>
                <ul>
                    <li><strong>노드</strong> = 패밀리 (색상 = 현재 활성 계층)</li>
                    <li><strong>엣지</strong> = F2F 메시지 (서명 검증된 통신)</li>
                </ul>
                <p>데모 시드에는 Research-Core와 QA-Family 두 패밀리가 F2F로 연결되어 있습니다.</p>`,
        },
        {
            target: '.nav-item[data-view="families"]',
            title: '패밀리 관리',
            body: `
                <p>이 탭에서:</p>
                <ul>
                    <li>패밀리 <strong>생성</strong> (Trinity 구조: Sentinel 1 + Artisan N + Mentor N)</li>
                    <li>패밀리 <strong>상세 조회</strong> — 멤버, 역할, 평판</li>
                    <li><strong>세대교체</strong> (v1 → v2) — 평판 100% 승계, 계보 영속성</li>
                </ul>
                <p>Family DID: <code>did:a2a:family:{sha256(creator_pohp + genesis_ts)[:16]}</code></p>`,
        },
        {
            target: '.nav-item[data-view="f2f"]',
            title: 'F2F 메시징 (Family-to-Family)',
            body: `
                <p>패밀리 간 <strong>서명된 메시지</strong>를 주고받습니다.</p>
                <ol>
                    <li>송신 패밀리의 Ed25519 개인키로 메시지 서명</li>
                    <li>수신 패밀리의 <code>inbox.jsonl</code>에 append</li>
                    <li>수신 측이 서명 검증 → <strong>verified=true/false</strong> 표시</li>
                </ol>
                <p>이것이 Web3 A2A 통신의 핵심 패턴입니다 — 중앙 서버 없이 패밀리 키 기반 신원 보장.</p>`,
        },
        {
            target: '.audit-strip',
            title: '감사 로그 + 실시간 스트림',
            body: `
                <p>화면 하단의 <strong>LIVE 띠</strong>를 보세요.</p>
                <p>모든 권한 필요 액션(로그인, 서명, F2F 송신, 세대교체 등)은
                   <code>audit.jsonl</code>에 append-only로 기록되고,
                   <strong>WebSocket /ws/events</strong>를 통해 브라우저에 실시간 전송됩니다.</p>
                <p>이것이 Web3의 투명성(transparency) 원칙의 구현입니다.</p>`,
        },
        {
            target: '.nav-item[data-view="audit"]',
            title: '감사 로그 상세',
            body: `
                <p>이 탭에서 전체 감사 로그를 페이지네이션으로 볼 수 있습니다.</p>
                <p>누가, 언제, 무슨 액션을 했는지 전부 추적 가능합니다.</p>`,
        },
        {
            title: '준비 완료! 🚀',
            body: `
                <p>이제 직접 실험해보세요. 추천 시나리오:</p>
                <ol>
                    <li><strong>alice</strong>로 로그인</li>
                    <li><strong>Research-Core</strong> 상세 → <code>+ 멤버 추가</code></li>
                    <li>Research-Core → QA-Family <strong>F2F 메시지 송신</strong></li>
                    <li>Research-Core에서 메시지 <strong>서명</strong> 후 검증</li>
                    <li>Research-Core <strong>세대교체</strong> (gen 1 → 2)</li>
                    <li>감사 로그에서 모든 액션 추적 확인</li>
                </ol>
                <p>하단 LIVE 띠에 액션이 실시간으로 찍히는지 확인하세요.</p>
                <p style="margin-top:16px"><em>이 튜토리얼은 우상단 <strong>?</strong> 버튼으로 다시 볼 수 있습니다.</em></p>`,
        },
    ];

    // ── State ──────────────────────────────────────────────────
    let current = 0;
    let overlayEl = null;
    let popoverEl = null;

    // ── DOM helpers ────────────────────────────────────────────
    function ensureOverlay() {
        if (overlayEl) return;
        overlayEl = document.createElement('div');
        overlayEl.className = 'tut-overlay';
        overlayEl.innerHTML = '<div class="tut-hole"></div>';
        overlayEl.addEventListener('click', (e) => {
            if (e.target === overlayEl) dismiss();
        });
        document.body.appendChild(overlayEl);

        popoverEl = document.createElement('div');
        popoverEl.className = 'tut-popover';
        document.body.appendChild(popoverEl);

        document.addEventListener('keydown', onKey);
        window.addEventListener('resize', render);
    }

    function onKey(e) {
        if (e.key === 'Escape') dismiss();
        else if (e.key === 'ArrowRight') next();
        else if (e.key === 'ArrowLeft') prev();
    }

    // ── Render ─────────────────────────────────────────────────
    async function render() {
        if (!overlayEl) return;
        const step = STEPS[current];
        if (!step) { dismiss(); return; }

        // Navigate to view if specified
        if (step.view && window.app && window.app.navigate) {
            window.app.navigate(step.view);
            await new Promise(r => setTimeout(r, 100));
        }

        // Progress indicator
        const progress = `${current + 1} / ${STEPS.length}`;

        // Action button HTML
        const actionBtn = step.action ? `
            <button class="btn btn-sm btn-primary tut-action">${escapeHtml(step.action)}</button>
        ` : '';

        popoverEl.innerHTML = `
            <div class="tut-header">
                <div class="tut-title">${escapeHtml(step.title || '')}</div>
                <div class="tut-progress">${progress}</div>
            </div>
            <div class="tut-body">${step.body || ''}</div>
            <div class="tut-footer">
                <button class="btn btn-sm tut-skip">건너뛰기</button>
                <div class="tut-nav">
                    ${current > 0 ? '<button class="btn btn-sm tut-prev">← 이전</button>' : ''}
                    ${actionBtn}
                    ${current < STEPS.length - 1
                        ? '<button class="btn btn-sm btn-primary tut-next">다음 →</button>'
                        : '<button class="btn btn-sm btn-primary tut-finish">완료 ✓</button>'}
                </div>
            </div>
        `;

        // Position
        if (step.target) {
            const target = document.querySelector(step.target);
            if (target) {
                target.scrollIntoView({ behavior: 'smooth', block: 'center' });
                await new Promise(r => setTimeout(r, 250));

                const rect = target.getBoundingClientRect();
                const hole = overlayEl.querySelector('.tut-hole');
                const pad = 8;
                hole.style.left = (rect.left - pad) + 'px';
                hole.style.top = (rect.top - pad) + 'px';
                hole.style.width = (rect.width + pad * 2) + 'px';
                hole.style.height = (rect.height + pad * 2) + 'px';
                hole.style.display = 'block';
                target.classList.add('tut-target');

                // Position popover near target
                const popW = 420;
                const popH = popoverEl.offsetHeight;
                let left = rect.right + 16;
                let top = rect.top;
                if (left + popW > window.innerWidth - 16) {
                    left = rect.left - popW - 16;
                }
                if (left < 16) left = 16;
                if (top + popH > window.innerHeight - 16) {
                    top = window.innerHeight - popH - 16;
                }
                if (top < 16) top = 16;
                popoverEl.style.left = left + 'px';
                popoverEl.style.top = top + 'px';
            } else {
                centerPopover();
            }
        } else {
            centerPopover();
        }

        // Bind buttons
        popoverEl.querySelector('.tut-skip')?.addEventListener('click', dismiss);
        popoverEl.querySelector('.tut-next')?.addEventListener('click', next);
        popoverEl.querySelector('.tut-prev')?.addEventListener('click', prev);
        popoverEl.querySelector('.tut-finish')?.addEventListener('click', () => {
            try { localStorage.setItem(SEEN_KEY, '1'); } catch {}
            dismiss();
            window.app?.toast('튜토리얼 완료! 자유롭게 탐험하세요 🚀', 'success', 4000);
        });
        const actBtn = popoverEl.querySelector('.tut-action');
        if (actBtn && step.onAction) {
            actBtn.addEventListener('click', async () => {
                try { await step.onAction(); } catch (e) { console.error(e); }
            });
        }
    }

    function centerPopover() {
        const hole = overlayEl.querySelector('.tut-hole');
        hole.style.display = 'none';
        // Remove any leftover highlight
        document.querySelectorAll('.tut-target').forEach(el => el.classList.remove('tut-target'));

        const popW = 480;
        const popH = popoverEl.offsetHeight;
        popoverEl.style.left = ((window.innerWidth - popW) / 2) + 'px';
        popoverEl.style.top = Math.max(40, (window.innerHeight - popH) / 2) + 'px';
        popoverEl.style.width = popW + 'px';
    }

    function escapeHtml(s) {
        return String(s ?? '')
            .replace(/&/g, '&amp;').replace(/</g, '&lt;')
            .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
    }

    // ── Controls ───────────────────────────────────────────────
    function next() {
        document.querySelectorAll('.tut-target').forEach(el => el.classList.remove('tut-target'));
        current = Math.min(current + 1, STEPS.length - 1);
        render();
    }

    function prev() {
        document.querySelectorAll('.tut-target').forEach(el => el.classList.remove('tut-target'));
        current = Math.max(current - 1, 0);
        render();
    }

    function start() {
        current = 0;
        ensureOverlay();
        overlayEl.style.display = 'block';
        popoverEl.style.display = 'block';
        render();
    }

    function startFrom(i) {
        current = Math.max(0, Math.min(i, STEPS.length - 1));
        ensureOverlay();
        overlayEl.style.display = 'block';
        popoverEl.style.display = 'block';
        render();
    }

    function dismiss() {
        document.querySelectorAll('.tut-target').forEach(el => el.classList.remove('tut-target'));
        if (overlayEl) { overlayEl.style.display = 'none'; }
        if (popoverEl) { popoverEl.style.display = 'none'; }
    }

    function hasSeen() {
        try { return localStorage.getItem(SEEN_KEY) === '1'; } catch { return false; }
    }

    function maybeAutoStart() {
        if (!hasSeen()) {
            setTimeout(() => start(), 800);
        }
    }

    return {
        start,
        startFrom,
        dismiss,
        hasSeen,
        maybeAutoStart,
    };
})();

window.tutorial = Tutorial;
