const LEARN_CAT_BY_ID = Object.fromEntries((typeof LEARN_CATEGORIES !== 'undefined' ? LEARN_CATEGORIES : []).map(c => [c.id, c]));

function normalizeLevelInt(rawLvl) {
  const m = String(rawLvl || '').match(/([1-5])/);
  return m ? parseInt(m[1], 10) : 1;
}

function resolveSubjectAndLevel(noun, fallbackSubj, fallbackLvl) {
  const c = findConceptForNoun(noun);
  const subjRaw = c ? ((LEARN_CAT_BY_ID[c.category] && LEARN_CAT_BY_ID[c.category].name) || c.category) : (fallbackSubj || 'General');
  const lvlNum = normalizeLevelInt(c ? c.level : fallbackLvl);
  return {
    subject: String(subjRaw || 'General'),
    level: lvlNum,
    levelCode: 'L' + lvlNum,
    concept: c
  };
}

// ============================================================
// TAB 1: RESUME & COVER LETTER GENERATOR (WORD-BASED INPUT & OUTPUT)
// ============================================================

const DEFAULT_CANDIDATE_PROFILE = {
  workExperience: [
    {
      company: '',
      position: '',
      from: '',
      to: '',
      location: '',
      desc: ''
    }
  ],
  projects: [
    {
      name: '',
      duration: '',
      content: ''
    }
  ],
  skills: '',
  certificate: '',
  others: '',
  coverLetter: ''
};

let CANDIDATE_PROFILE = JSON.parse(JSON.stringify(DEFAULT_CANDIDATE_PROFILE));
let ACTIVE_OUTPUT_POS_IDX = 0;

function initCandidateProfileInputs() {
  renderWorkExpInputs();
  renderProjectInputs();
  
  const elSkills = document.getElementById('input-skills');
  const elCert = document.getElementById('input-cert');
  const elOthers = document.getElementById('input-others');
  const elCover = document.getElementById('input-cover');

  if (elSkills) elSkills.value = CANDIDATE_PROFILE.skills || '';
  if (elCert) elCert.value = CANDIDATE_PROFILE.certificate || '';
  if (elOthers) elOthers.value = CANDIDATE_PROFILE.others || '';
  if (elCover) elCover.value = CANDIDATE_PROFILE.coverLetter || '';

  renderCustomizedOutput();
}

function renderWorkExpInputs() {
  const container = document.getElementById('work-exp-inputs-container');
  if (!container) return;

  container.innerHTML = CANDIDATE_PROFILE.workExperience.map((exp, idx) => `
    <div class="exp-input-card" style="background:var(--bg3);border:1px solid var(--bdr);border-radius:8px;padding:10px;position:relative;">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
        <span style="font-size:11px;font-weight:700;color:#93c5fd;">#${idx + 1} Work Experience</span>
        ${CANDIDATE_PROFILE.workExperience.length > 1 ? `
          <button type="button" class="btn-action" style="font-size:10px;padding:1px 6px;color:#f87171;" onclick="removeWorkExpBlock(${idx})" title="Remove this experience">&#x2715; Remove</button>
        ` : ''}
      </div>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:8px;">
        <div>
          <label style="font-size:10px;color:var(--ts);display:block;margin-bottom:2px;">Company *</label>
          <input type="text" class="input-dark" style="font-size:11px;padding:5px 8px;" value="${escapeHtml(exp.company || '')}" placeholder="Company Name" oninput="onWorkExpFieldChange(${idx}, 'company', this.value)" />
        </div>
        <div>
          <label style="font-size:10px;color:var(--ts);display:block;margin-bottom:2px;">Position *</label>
          <input type="text" class="input-dark" style="font-size:11px;padding:5px 8px;" value="${escapeHtml(exp.position || '')}" placeholder="Role / Title" oninput="onWorkExpFieldChange(${idx}, 'position', this.value)" />
        </div>
      </div>
      <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px;margin-bottom:8px;">
        <div>
          <label style="font-size:10px;color:var(--ts);display:block;margin-bottom:2px;">From</label>
          <input type="text" class="input-dark" style="font-size:11px;padding:5px 8px;" value="${escapeHtml(exp.from || '')}" placeholder="e.g. Jan 2024" oninput="onWorkExpFieldChange(${idx}, 'from', this.value)" />
        </div>
        <div>
          <label style="font-size:10px;color:var(--ts);display:block;margin-bottom:2px;">To</label>
          <input type="text" class="input-dark" style="font-size:11px;padding:5px 8px;" value="${escapeHtml(exp.to || '')}" placeholder="e.g. Present" oninput="onWorkExpFieldChange(${idx}, 'to', this.value)" />
        </div>
        <div>
          <label style="font-size:10px;color:var(--ts);display:block;margin-bottom:2px;">Location</label>
          <input type="text" class="input-dark" style="font-size:11px;padding:5px 8px;" value="${escapeHtml(exp.location || '')}" placeholder="e.g. Berlin, Germany" oninput="onWorkExpFieldChange(${idx}, 'location', this.value)" />
        </div>
      </div>
      <div>
        <label style="font-size:10px;color:var(--ts);display:block;margin-bottom:2px;">Job Description (Bullet points &amp; key achievements)</label>
        <textarea class="textarea-dark" rows="3" style="font-size:11px;" placeholder="• Delivered..." oninput="onWorkExpFieldChange(${idx}, 'desc', this.value)">${escapeHtml(exp.desc || '')}</textarea>
      </div>
    </div>
  `).join('');
}

function renderProjectInputs() {
  const container = document.getElementById('project-inputs-container');
  if (!container) return;

  container.innerHTML = CANDIDATE_PROFILE.projects.map((proj, idx) => `
    <div class="proj-input-card" style="background:var(--bg3);border:1px solid var(--bdr);border-radius:8px;padding:10px;position:relative;">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
        <span style="font-size:11px;font-weight:700;color:#93c5fd;">#${idx + 1} Project</span>
        ${CANDIDATE_PROFILE.projects.length > 1 ? `
          <button type="button" class="btn-action" style="font-size:10px;padding:1px 6px;color:#f87171;" onclick="removeProjectBlock(${idx})" title="Remove this project">&#x2715; Remove</button>
        ` : ''}
      </div>
      <div style="display:grid;grid-template-columns:2fr 1fr;gap:8px;margin-bottom:8px;">
        <div>
          <label style="font-size:10px;color:var(--ts);display:block;margin-bottom:2px;">Project Name *</label>
          <input type="text" class="input-dark" style="font-size:11px;padding:5px 8px;" value="${escapeHtml(proj.name || '')}" placeholder="Project Title" oninput="onProjectFieldChange(${idx}, 'name', this.value)" />
        </div>
        <div>
          <label style="font-size:10px;color:var(--ts);display:block;margin-bottom:2px;">Duration</label>
          <input type="text" class="input-dark" style="font-size:11px;padding:5px 8px;" value="${escapeHtml(proj.duration || '')}" placeholder="e.g. 2025 – Present" oninput="onProjectFieldChange(${idx}, 'duration', this.value)" />
        </div>
      </div>
      <div>
        <label style="font-size:10px;color:var(--ts);display:block;margin-bottom:2px;">Content (Methodologies, models, results)</label>
        <textarea class="textarea-dark" rows="3" style="font-size:11px;" placeholder="• Built..." oninput="onProjectFieldChange(${idx}, 'content', this.value)">${escapeHtml(proj.content || '')}</textarea>
      </div>
    </div>
  `).join('');
}

function onWorkExpFieldChange(idx, field, val) {
  if (CANDIDATE_PROFILE.workExperience[idx]) {
    CANDIDATE_PROFILE.workExperience[idx][field] = val;
    renderCustomizedOutput();
  }
}

function onProjectFieldChange(idx, field, val) {
  if (CANDIDATE_PROFILE.projects[idx]) {
    CANDIDATE_PROFILE.projects[idx][field] = val;
    renderCustomizedOutput();
  }
}

function addWorkExpBlock() {
  CANDIDATE_PROFILE.workExperience.push({
    company: '',
    position: '',
    from: '',
    to: '',
    location: '',
    desc: ''
  });
  renderWorkExpInputs();
  renderCustomizedOutput();
}

function removeWorkExpBlock(idx) {
  if (CANDIDATE_PROFILE.workExperience.length > 1) {
    CANDIDATE_PROFILE.workExperience.splice(idx, 1);
    renderWorkExpInputs();
    renderCustomizedOutput();
  }
}

function addProjectBlock() {
  CANDIDATE_PROFILE.projects.push({
    name: '',
    duration: '',
    content: ''
  });
  renderProjectInputs();
  renderCustomizedOutput();
}

function removeProjectBlock(idx) {
  if (CANDIDATE_PROFILE.projects.length > 1) {
    CANDIDATE_PROFILE.projects.splice(idx, 1);
    renderProjectInputs();
    renderCustomizedOutput();
  }
}

function onCandidateProfileChange() {
  const elSkills = document.getElementById('input-skills');
  const elCert = document.getElementById('input-cert');
  const elOthers = document.getElementById('input-others');
  const elCover = document.getElementById('input-cover');

  if (elSkills) CANDIDATE_PROFILE.skills = elSkills.value;
  if (elCert) CANDIDATE_PROFILE.certificate = elCert.value;
  if (elOthers) CANDIDATE_PROFILE.others = elOthers.value;
  if (elCover) CANDIDATE_PROFILE.coverLetter = elCover.value;

  renderCustomizedOutput();
}

function resetCandidateInputsToDefault() {
  CANDIDATE_PROFILE = JSON.parse(JSON.stringify(DEFAULT_CANDIDATE_PROFILE));
  initCandidateProfileInputs();
  showToast('&#x21BA; Reset inputs to authentic sample profile!');
}

function clearAllCandidateInputs() {
  CANDIDATE_PROFILE = {
    workExperience: [{ company: '', position: '', from: '', to: '', location: '', desc: '' }],
    projects: [{ name: '', duration: '', content: '' }],
    skills: '',
    certificate: '',
    others: '',
    coverLetter: ''
  };
  initCandidateProfileInputs();
  showToast('&#x1F5D1;&#xFE0F; Cleared all candidate profile inputs.');
}

function selectOutputPos(idx) {
  ACTIVE_OUTPUT_POS_IDX = idx;
  renderCustomizedOutput();
}

function applyRefinementsAndCustomize() {
  const fb = (document.getElementById('doc-feedback-input')?.value || '').trim();
  if (!fb) {
    showToast('Please enter a modification suggestion above.');
    return;
  }
  const lower = fb.toLowerCase();

  // If user says "change name to X instead of Y" or "change name to X"
  if (lower.includes('name') && (lower.includes('change') || lower.includes('replace') || lower.includes('set'))) {
    const toIdx = lower.indexOf(' to ');
    if (toIdx !== -1) {
      const rest = fb.substring(toIdx + 4).trim();
      const insteadIdx = rest.toLowerCase().indexOf(' instead of ');
      const newName = (insteadIdx !== -1 ? rest.substring(0, insteadIdx) : rest).replace(/[.,;!]$/, '').trim();
      if (newName) {
        CANDIDATE_PROFILE.others = (CANDIDATE_PROFILE.others || '') + ` | Full Name: ${newName}`;
        const elOthers = document.getElementById('input-others');
        if (elOthers) elOthers.value = CANDIDATE_PROFILE.others;
      }
    }
  }

  // If user says "emphasize X" or "highlight X"
  if (lower.includes('emphasize') || lower.includes('highlight')) {
    const term = fb.replace(/please|emphasize|highlight|in|experience|bullet|the/gi, '').trim();
    if (term) {
      if (CANDIDATE_PROFILE.workExperience.length > 0) {
        CANDIDATE_PROFILE.workExperience[0].desc += `\n• Spearheaded high-priority initiatives with special focus on ${term}, driving end-to-end operational improvements.`;
        renderWorkExpInputs();
      }
    }
  }

  renderCustomizedOutput();
  showToast('&#x26A1; Applied suggestions to profile and customized output!');
}


// ============================================================
// ADAPTIVE RESUME CUSTOMIZATION ENGINE (JD & TECH STACK ALIGNED)
// ============================================================
function adaptBulletPointToJD(rawBullet, activePos) {
  if (!rawBullet) return { html: '', wasAdapted: false };
  const targetSkills = (activePos.skills || []).map(s => s.proper_noun).filter(Boolean);

  let adapted = escapeHtml(rawBullet);
  let wasAdapted = false;

  // Highlight any candidate-entered skills or keywords that match the target position's JD competencies
  targetSkills.forEach(skill => {
    const cleanSkill = String(skill || '').trim();
    if (cleanSkill.length < 2) return;
    const escapedSkill = cleanSkill.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    const regex = new RegExp(`\\b(${escapedSkill})\\b`, 'gi');
    if (regex.test(adapted) && !adapted.includes(`>${cleanSkill}<`)) {
      adapted = adapted.replace(regex, `<mark class="adapted-mark" title="Target JD Match: ${escapeHtml(cleanSkill)}">$1</mark>`);
      wasAdapted = true;
    }
  });

  return { html: adapted, wasAdapted: wasAdapted };
}


const TECH_SYNONYMS = {
  python: ['python', 'scripting', 'pandas', 'numpy', 'scikit', 'matplotlib', 'seaborn', 'fastapi', 'flask', 'functions'],
  sql: ['sql', 'database', 'relational', 'ddl', 'dml', 'crud', 'query', 'postgres', 'mysql', 'window framing', 'joins'],
  bi: ['bi', 'dashboard', 'reporting', 'visualization', 'tableau', 'power bi', 'looker', 'plot', 'charts'],
  machine_learning: ['machine learning', 'ml', 'clustering', 'predictive', 'gradient', 'regression', 'classification', 'neural', 'trees'],
  etl: ['etl', 'pipeline', 'data quality', 'cleaning', 'imputation', 'ingestion', 'warehouse', 'dbt', 'airflow'],
  statistics: ['statistic', 'hypothesis', 'autoregressive', 'variance', 'probability', 'distribution']
};

function findSkillAlignment(candSkill, targetSkills) {
  const csLower = (candSkill || '').toLowerCase().trim();
  if (!csLower) return null;
  for (const ts of targetSkills) {
    const tsLower = (ts || '').toLowerCase().trim();
    if (csLower === tsLower || (csLower.length >= 3 && tsLower.includes(csLower)) || (tsLower.length >= 3 && csLower.includes(tsLower))) {
      return ts;
    }
    for (const cluster in TECH_SYNONYMS) {
      const kws = TECH_SYNONYMS[cluster];
      if (kws.some(k => csLower.includes(k)) && kws.some(k => tsLower.includes(k))) {
        return ts;
      }
    }
  }
  return null;
}

function renderCustomizedOutput() {
  const targets = getSelectedTargetPositions();
  if (!targets || targets.length === 0) return;

  if (ACTIVE_OUTPUT_POS_IDX >= targets.length) {
    ACTIVE_OUTPUT_POS_IDX = 0;
  }
  const activePos = targets[ACTIVE_OUTPUT_POS_IDX] || targets[0];

  // 1. Render Position Selector Tabs
  const tabsEl = document.getElementById('output-pos-tabs');
  if (tabsEl) {
    tabsEl.innerHTML = targets.map((p, idx) => {
      const act = (idx === ACTIVE_OUTPUT_POS_IDX) ? 'active' : '';
      return `<button type="button" class="doc-tab-btn ${act}" onclick="selectOutputPos(${idx})">${escapeHtml(p.company)} &bull; ${escapeHtml(p.position_name)}</button>`;
    }).join('');
  }

  // 2. Render Target Position JD Banner
  const bannerEl = document.getElementById('output-target-banner');
  const targetSkills = (activePos.skills || []).map(s => s.proper_noun).filter(Boolean);
  if (bannerEl) {
    bannerEl.innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:10px;flex-wrap:wrap;margin-bottom:6px;">
        <div>
          <span style="font-size:14px;font-weight:800;color:#fff;">${escapeHtml(activePos.position_name)}</span>
          <span style="font-size:13px;font-weight:700;color:#38bdf8;margin-left:6px;">@ ${escapeHtml(activePos.company)}</span>
          <div style="font-size:11px;color:var(--ts);margin-top:2px;">
            ${escapeHtml(activePos.location || activePos.city || '')}, ${escapeHtml(activePos.country || 'Germany')} &bull; ${escapeHtml(activePos.industry || 'Tech')} &bull; ATS: ${escapeHtml(activePos.ats_system || 'ATS')} &bull; &euro;${(activePos.salary || 85000).toLocaleString()}/yr
          </div>
        </div>
        <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
          <span class="st-pill st-prog" style="font-size:11px;font-weight:700;">Target Role Adapted</span>
          ${(activePos.status === 'open' && activePos.ats_url) ? `
            <a href="${escapeHtml(activePos.ats_url)}" target="_blank" rel="noopener noreferrer" class="btn-apply-link" style="font-size:11px;padding:3px 9px;" title="Apply directly on ${escapeHtml(activePos.ats_system)} portal">
              &#x1F517; Apply on ${escapeHtml(activePos.ats_system || 'ATS')} &nearr;
            </a>
          ` : '<span style="font-size:10.5px;color:#f87171;font-weight:600;">Position Closed</span>'}
        </div>
      </div>
      <div style="font-size:11px;color:#cbd5e1;line-height:1.4;margin-top:6px;background:rgba(0,0,0,0.2);padding:6px 10px;border-radius:6px;">
        <span style="color:#93c5fd;font-weight:700;">Job Description &amp; ATS Requirements:</span>
        <div style="margin-top:3px;font-size:11px;color:#e2e8f0;">${escapeHtml(activePos.job_description || 'Seeking a dedicated data professional with expertise in analytical modeling, enterprise reporting, automated data pipelines, and cross-functional stakeholder collaboration.')}</div>
      </div>
      <div style="display:flex;gap:5px;flex-wrap:wrap;margin-top:8px;align-items:center;">
        <span style="font-size:10.5px;color:var(--ts);font-weight:600;">Key Target Competencies:</span>
        ${targetSkills.slice(0, 8).map(sk => `<span class="work-link-badge" style="font-size:9.5px;padding:2px 7px;background:rgba(56,189,248,0.18);border-color:rgba(56,189,248,0.4);color:#7dd3fc;">${escapeHtml(sk)}</span>`).join('')}
      </div>
    `;
  }

  // Revision Legend Banner
  const legendBanner = `
    <div style="background:rgba(56,189,248,0.08);border:1px solid rgba(56,189,248,0.25);border-radius:6px;padding:8px 12px;margin-bottom:12px;display:flex;align-items:center;gap:10px;flex-wrap:wrap;font-size:11px;color:#cbd5e1;">
      <span style="font-weight:700;color:#38bdf8;display:inline-flex;align-items:center;gap:5px;">&#x2728; Customization &amp; Revision Legend:</span>
      <span><mark class="adapted-mark" style="font-size:10.5px;padding:1px 5px;">Highlighted Words</mark> = Content specifically revised and customized to align with ${escapeHtml(activePos.company)}'s Job Description &amp; Tech Stack.</span>
      <span style="color:#94a3b8;font-size:10.5px;margin-left:auto;">Faithful to your authentic experience &amp; Working System learning roadmap.</span>
    </div>
  `;

  // 3. Customize Work Experience
  const expOutEl = document.getElementById('output-work-experience');
  if (expOutEl) {
    const candidateExps = CANDIDATE_PROFILE.workExperience || [];
    if (candidateExps.length === 0 || (candidateExps.length === 1 && !candidateExps[0].company && !candidateExps[0].position)) {
      expOutEl.innerHTML = '<div style="color:var(--ts);font-size:11.5px;font-style:italic;">No work experience entered on the left.</div>';
    } else {
      const expCards = candidateExps.map(exp => {
        const rawBullets = (exp.desc || '').split('\n').map(b => b.trim()).filter(Boolean);
        const tailoredBullets = rawBullets.map((bullet) => {
          const res = adaptBulletPointToJD(bullet, activePos);
          const badge = res.wasAdapted ? `<span class="adapted-badge" title="Content customized for ${escapeHtml(activePos.company)} JD">[Adapted for ${escapeHtml(activePos.company)}]</span>` : '';
          return `<div style="margin:5px 0 5px 14px;font-size:11.5px;line-height:1.5;color:#e2e8f0;text-indent:-10px;">
            ${res.html} ${badge}
          </div>`;
        }).join('');

        const dur = [exp.from, exp.to].filter(Boolean).join(' – ');
        return `
          <div style="border-bottom:1px solid rgba(255,255,255,0.06);padding-bottom:12px;margin-bottom:12px;">
            <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:6px;">
              <span style="font-size:13px;font-weight:700;color:#fff;">${escapeHtml(exp.company || 'Company')}</span>
              <span style="font-size:11px;color:#93c5fd;font-weight:600;">${escapeHtml(dur)}</span>
            </div>
            <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:6px;margin:2px 0 8px;">
              <span style="font-size:11.5px;font-weight:600;color:#38bdf8;font-style:italic;">${escapeHtml(exp.position || 'Position')}</span>
              <span style="font-size:11px;color:var(--ts);">${escapeHtml(exp.location || '')}</span>
            </div>
            <div>${tailoredBullets || '<div style="color:var(--ts);font-size:11px;">No description provided.</div>'}</div>
          </div>
        `;
      }).join('');
      expOutEl.innerHTML = legendBanner + expCards;
    }
  }

  // 4. Customize Projects
  const projOutEl = document.getElementById('output-projects');
  if (projOutEl) {
    const candidateProjs = CANDIDATE_PROFILE.projects || [];
    if (candidateProjs.length === 0 || (candidateProjs.length === 1 && !candidateProjs[0].name)) {
      projOutEl.innerHTML = '<div style="color:var(--ts);font-size:11.5px;font-style:italic;">No projects entered on the left.</div>';
    } else {
      projOutEl.innerHTML = candidateProjs.map(proj => {
        const rawBullets = (proj.content || '').split('\n').map(b => b.trim()).filter(Boolean);
        const tailoredBullets = rawBullets.map((bullet) => {
          const res = adaptBulletPointToJD(bullet, activePos);
          const badge = res.wasAdapted ? `<span class="adapted-badge" title="Content customized for ${escapeHtml(activePos.company)} Tech Stack">[Tech Stack Aligned]</span>` : '';
          return `<div style="margin:5px 0 5px 14px;font-size:11.5px;line-height:1.5;color:#e2e8f0;text-indent:-10px;">
            ${res.html} ${badge}
          </div>`;
        }).join('');

        return `
          <div style="border-bottom:1px solid rgba(255,255,255,0.06);padding-bottom:12px;margin-bottom:12px;">
            <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:6px;margin-bottom:6px;">
              <span style="font-size:13px;font-weight:700;color:#fff;">${escapeHtml(proj.name || 'Project')}</span>
              <span style="font-size:11px;color:#93c5fd;font-weight:600;">${escapeHtml(proj.duration || '')}</span>
            </div>
            <div>${tailoredBullets || '<div style="color:var(--ts);font-size:11px;">No content provided.</div>'}</div>
          </div>
        `;
      }).join('');
    }
  }

  // 5. Customize Skills
  const skillsOutEl = document.getElementById('output-skills');
  if (skillsOutEl) {
    const rawSkills = (CANDIDATE_PROFILE.skills || '').split(/[,\n]/).map(s => s.trim()).filter(Boolean);
    const targetSkills = (activePos.skills || []).map(s => s.proper_noun).filter(Boolean);

    const alignedSkills = [];
    const coreSkills = [];
    rawSkills.forEach(s => {
      const match = findSkillAlignment(s, targetSkills);
      if (match) {
        alignedSkills.push({ skill: s, alignedJd: match });
      } else {
        coreSkills.push(s);
      }
    });

    skillsOutEl.innerHTML = `
      <div style="margin-bottom:12px;">
        <div style="font-size:11px;font-weight:700;color:#4ade80;margin-bottom:6px;display:flex;align-items:center;gap:6px;">
          <span>&#x2714; Target Position ATS Matches &amp; Adapted Skills (${alignedSkills.length}):</span>
          <span style="font-size:9.5px;color:var(--ts);font-weight:normal;">(Skills customized &amp; mapped to ${escapeHtml(activePos.company)} JD competencies)</span>
        </div>
        <div style="display:flex;flex-wrap:wrap;gap:6px;">
          ${alignedSkills.length > 0 ? alignedSkills.map(item => `
            <span class="st-pill st-done" style="font-size:10.5px;font-weight:700;padding:3px 9px;border:1px solid rgba(74,222,128,0.4);display:inline-flex;align-items:center;gap:4px;" title="Aligned with JD: ${escapeHtml(item.alignedJd)}">
              &#x2714; <mark class="adapted-mark" style="background:transparent;color:#4ade80;border-bottom:1px solid #4ade80;padding:0;font-weight:700;">${escapeHtml(item.skill)}</mark>
              <span style="font-size:8.5px;background:rgba(34,197,94,0.3);padding:1px 5px;border-radius:3px;margin-left:4px;">[Target JD Match]</span>
            </span>
          `).join('') : '<span style="font-size:11px;color:var(--ts);font-style:italic;">No direct ATS matches found in current profile.</span>'}
        </div>
      </div>

      <div>
        <div style="font-size:11px;font-weight:700;color:#cbd5e1;margin-bottom:6px;">
          Additional Technical &amp; Quantitative Competencies (${coreSkills.length}):
        </div>
        <div style="display:flex;flex-wrap:wrap;gap:5px;">
          ${coreSkills.map(s => `<span class="track-pill" style="font-size:10px;">${escapeHtml(s)}</span>`).join('')}
        </div>
      </div>
    `;
  }

  // 6. Certificate Output
  const certOutEl = document.getElementById('output-certificate');
  if (certOutEl) {
    const rawCerts = (CANDIDATE_PROFILE.certificate || '').split(/[,\n]/).map(s => s.trim()).filter(Boolean);
    certOutEl.innerHTML = rawCerts.length > 0 ? `
      <ul style="margin:0 0 0 16px;padding:0;font-size:11.5px;color:#e2e8f0;line-height:1.5;">
        ${rawCerts.map(c => `<li>${escapeHtml(c)}</li>`).join('')}
      </ul>
    ` : '<div style="color:var(--ts);font-size:11.5px;font-style:italic;">None specified.</div>';
  }

  // 7. Others Output
  const othersOutEl = document.getElementById('output-others');
  if (othersOutEl) {
    const val = (CANDIDATE_PROFILE.others || '').trim();
    othersOutEl.innerHTML = val ? `
      <div style="font-size:11.5px;color:#e2e8f0;line-height:1.45;background:rgba(255,255,255,0.03);padding:8px 10px;border-radius:6px;">
        ${escapeHtml(val)}
        <div style="margin-top:4px;font-size:10.5px;color:#38bdf8;font-weight:600;">
          &bull; Mobility Status: Relocation-ready for ${escapeHtml(activePos.location || activePos.city || 'target location')}, ${escapeHtml(activePos.country || 'Germany')}
        </div>
      </div>
    ` : '<div style="color:var(--ts);font-size:11.5px;font-style:italic;">None specified.</div>';
  }

  // 8. Customized Cover Letter Output
  const coverOutEl = document.getElementById('output-cover-letter');
  if (coverOutEl) {
    const company = activePos.company || 'Hiring Team';
    const roleTitle = activePos.position_name || 'Data Scientist';
    const location = [activePos.location || activePos.city, activePos.country].filter(Boolean).join(', ') || 'Germany';
    const primaryExp = (CANDIDATE_PROFILE.workExperience || []).find(e => (e.company || '').trim() || (e.position || '').trim() || (e.desc || '').trim()) || null;
    const primaryProj = (CANDIDATE_PROFILE.projects || []).find(pr => (pr.name || '').trim() || (pr.content || '').trim()) || null;
    const skillsPreview = (CANDIDATE_PROFILE.skills || '').split(/[,\n]/).map(s => s.trim()).filter(Boolean).slice(0, 3).join(', ');
    const userCover = (CANDIDATE_PROFILE.coverLetter || '').trim();
    const hasAnyInput = Boolean(primaryExp || primaryProj || skillsPreview || userCover || (CANDIDATE_PROFILE.certificate || '').trim() || (CANDIDATE_PROFILE.others || '').trim());

    if (!hasAnyInput) {
      coverOutEl.innerHTML = '<div style="color:var(--ts);font-size:11.5px;font-style:italic;">Enter your profile details on the left to generate a tailored cover letter.</div>';
    } else {
      const candidateName = (CANDIDATE_PROFILE.others || '').includes('Full Name:')
        ? CANDIDATE_PROFILE.others.split('Full Name:')[1].split('|')[0].trim()
        : '[Candidate Name]';
      const introLine = userCover || `I am writing to express my strong interest in the ${roleTitle} position in ${location} at ${company}.`;
      const expSentence = primaryExp
        ? `At ${primaryExp.company || 'my previous organization'}, ${primaryExp.position ? `serving as ${primaryExp.position}, ` : ''}I delivered measurable analytical and data-driven outcomes.`
        : '';
      const projSentence = primaryProj
        ? `Through ${primaryProj.name || 'my hands-on data projects'}${skillsPreview ? ` utilizing ${skillsPreview}` : ''}, I demonstrated practical capability in building reliable analytical solutions.`
        : (skillsPreview ? `My core technical skillset includes ${skillsPreview}.` : '');

      const customLetter = [
        `Dear Hiring Team at ${company},`,
        '',
        introLine,
        '',
        [expSentence, projSentence].filter(Boolean).join(' '),
        '',
        `My background aligns closely with the requirements of your ${roleTitle} role in the ${activePos.industry || 'technology'} domain, and I would welcome the opportunity to discuss how I can contribute to your team.`,
        '',
        'Sincerely,',
        candidateName,
        `Candidate for ${roleTitle}`
      ].filter((line, i, arr) => !(line === '' && arr[i - 1] === '')).join('\n');

      coverOutEl.innerHTML = `
        <div style="font-family:'Inter',sans-serif;font-size:11.5px;line-height:1.6;color:#e2e8f0;background:rgba(0,0,0,0.25);border:1px solid var(--bdr);border-radius:6px;padding:14px 16px;white-space:pre-wrap;">${escapeHtml(customLetter)}</div>
      `;
    }
  }
}
