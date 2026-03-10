/**
 * TalentLens AI™ v2.0 — Main JavaScript
 * Drag-and-drop, AI processing overlay, animated counters, keyboard shortcuts
 */

document.addEventListener('DOMContentLoaded', () => {

    // ── Auto-dismiss flash messages after 6s ──────────────────────────────────
    document.querySelectorAll('.flash').forEach(el => {
        setTimeout(() => el.remove(), 6000);
    });

    // ── Animated score counters ───────────────────────────────────────────────
    document.querySelectorAll('.counter[data-target]').forEach(el => {
        const target = parseInt(el.dataset.target, 10);
        if (isNaN(target)) return;
        let current = 0;
        const step = Math.max(1, Math.ceil(target / 40));
        const interval = setInterval(() => {
            current = Math.min(current + step, target);
            el.textContent = current;
            if (current >= target) clearInterval(interval);
        }, 30);
    });

    // ── Drag-and-Drop ─────────────────────────────────────────────────────────
    const dropZone = document.getElementById('dropZone');
    const resumeInput = document.getElementById('resumeInput');
    const fileList = document.getElementById('fileList');

    if (dropZone && resumeInput) {
        let selectedFiles = [];

        ['dragenter', 'dragover'].forEach(e => {
            dropZone.addEventListener(e, ev => { ev.preventDefault(); dropZone.classList.add('drag-over'); });
        });
        ['dragleave', 'drop'].forEach(e => {
            dropZone.addEventListener(e, ev => { ev.preventDefault(); dropZone.classList.remove('drag-over'); });
        });

        dropZone.addEventListener('drop', ev => {
            const files = Array.from(ev.dataTransfer.files).filter(f => /\.(pdf|docx|txt)$/i.test(f.name));
            addFiles(files);
        });

        resumeInput.addEventListener('change', () => {
            const files = Array.from(resumeInput.files);
            addFiles(files);
        });

        function addFiles(newFiles) {
            newFiles.forEach(f => {
                if (!selectedFiles.find(x => x.name === f.name && x.size === f.size)) {
                    selectedFiles.push(f);
                }
            });
            syncInputFiles();
            renderFileList();
        }

        function removeFile(index) {
            selectedFiles.splice(index, 1);
            syncInputFiles();
            renderFileList();
        }

        function syncInputFiles() {
            const dt = new DataTransfer();
            selectedFiles.forEach(f => dt.items.add(f));
            resumeInput.files = dt.files;
        }

        function formatSize(bytes) {
            if (bytes < 1024) return bytes + ' B';
            if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
            return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
        }

        function renderFileList() {
            if (!fileList) return;
            fileList.innerHTML = '';
            selectedFiles.forEach((f, i) => {
                const item = document.createElement('div');
                item.className = 'file-item';
                const ext = f.name.split('.').pop().toLowerCase();
                const extEmoji = ext === 'pdf' ? '📄' : ext === 'docx' ? '📝' : '📃';
                item.innerHTML = `
          <span>${extEmoji}</span>
          <span class="file-item-name" title="${f.name}">${f.name}</span>
          <span class="file-item-size">${formatSize(f.size)}</span>
          <button class="file-remove" data-index="${i}" title="Remove">×</button>
        `;
                fileList.appendChild(item);
            });

            fileList.querySelectorAll('.file-remove').forEach(btn => {
                btn.addEventListener('click', e => {
                    e.preventDefault();
                    removeFile(parseInt(btn.dataset.index));
                });
            });
        }
    }

    // ── JD File name display ──────────────────────────────────────────────────
    const jdFile = document.getElementById('jdFile');
    const jdFileName = document.getElementById('jdFileName');
    if (jdFile && jdFileName) {
        jdFile.addEventListener('change', () => {
            jdFileName.textContent = jdFile.files[0] ? `📎 ${jdFile.files[0].name}` : '';
        });
    }

    // ── JD Character Counter ──────────────────────────────────────────────────
    const jdTextarea = document.getElementById('jdTextarea');
    const charCounter = document.getElementById('charCounter');
    if (jdTextarea && charCounter) {
        const update = () => {
            const len = jdTextarea.value.length;
            charCounter.textContent = `${len.toLocaleString()} character${len !== 1 ? 's' : ''}`;
            charCounter.style.color = len > 5000 ? 'var(--accent-amber)' : 'var(--text-muted)';
        };
        jdTextarea.addEventListener('input', update);
        update();
    }

    // ── AI Processing Overlay ─────────────────────────────────────────────────
    const uploadForm = document.getElementById('uploadForm');
    const processingOverlay = document.getElementById('processingOverlay');
    const evaluateBtn = document.getElementById('evaluateBtn');

    if (uploadForm && processingOverlay) {
        const steps = [
            { id: 'procStep1', label: 'Parsing resume content', duration: 1800 },
            { id: 'procStep2', label: 'NLP preprocessing & skill extraction', duration: 2200 },
            { id: 'procStep3', label: 'Gemini AI deep evaluation', duration: 4000 },
            { id: 'procStep4', label: 'Generating scorecard & report', duration: 1500 },
        ];
        const progressFill = document.getElementById('procProgressFill');

        uploadForm.addEventListener('submit', (e) => {
            const hasFiles = resumeInput && resumeInput.files.length > 0;
            const hasJD = document.getElementById('jdTextarea')?.value.trim() ||
                document.getElementById('jdFile')?.files.length > 0;
            if (!hasFiles || !hasJD) return; // Let native validation handle it

            processingOverlay.style.display = 'flex';
            if (evaluateBtn) evaluateBtn.disabled = true;

            let elapsed = 0;
            const totalDuration = steps.reduce((a, s) => a + s.duration, 0);
            let currentStep = 0;

            function activateStep(index) {
                const el = document.getElementById(steps[index].id);
                if (el) el.classList.add('active');
                if (index > 0) {
                    const prev = document.getElementById(steps[index - 1].id);
                    if (prev) { prev.classList.remove('active'); prev.classList.add('done'); }
                }
            }

            activateStep(0);

            let acc = 0;
            steps.forEach((step, i) => {
                const delay = acc;
                acc += step.duration;
                setTimeout(() => {
                    if (i > 0) activateStep(i);
                    const progress = Math.round((acc / totalDuration) * 90); // max 90%
                    if (progressFill) progressFill.style.width = progress + '%';
                }, delay + step.duration * 0.6);
            });

            // ── Timeout guard: if no response after 3 minutes, unblock user ──
            const TIMEOUT_MS = 3 * 60 * 1000; // 3 minutes
            setTimeout(() => {
                processingOverlay.style.display = 'none';
                if (evaluateBtn) evaluateBtn.disabled = false;
                // Show a friendly error at the top of the page
                let errDiv = document.getElementById('timeoutError');
                if (!errDiv) {
                    errDiv = document.createElement('div');
                    errDiv.id = 'timeoutError';
                    errDiv.style.cssText = [
                        'position:fixed', 'top:20px', 'left:50%', 'transform:translateX(-50%)',
                        'background:#ef4444', 'color:#fff', 'padding:1rem 1.5rem',
                        'border-radius:10px', 'z-index:9999', 'font-size:0.95rem',
                        'box-shadow:0 4px 20px rgba(0,0,0,0.4)', 'max-width:520px',
                        'text-align:center', 'line-height:1.5'
                    ].join(';');
                    document.body.appendChild(errDiv);
                }
                errDiv.innerHTML = '⚠️ <strong>Evaluation timed out.</strong> The AI API is taking too long to respond (likely a quota limit). Please try again in a few minutes or check your API key quota.';
                setTimeout(() => errDiv.remove(), 12000);
            }, TIMEOUT_MS);
        });
    }

    // ── Ctrl+K → Focus search ─────────────────────────────────────────────────
    document.addEventListener('keydown', (e) => {
        if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
            e.preventDefault();
            const search = document.getElementById('candidateSearch');
            if (search) { search.focus(); search.select(); }
        }
    });

    // ── Animate sub-score bars on load ────────────────────────────────────────
    const fills = document.querySelectorAll('.sub-score-fill, .risk-bar-fill');
    if (fills.length) {
        requestAnimationFrame(() => {
            fills.forEach(el => {
                const target = el.style.width;
                el.style.width = '0%';
                setTimeout(() => { el.style.width = target; }, 150);
            });
        });
    }

});
