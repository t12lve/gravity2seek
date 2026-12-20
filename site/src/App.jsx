import { useState } from 'react'
import { Check, Copy, Github } from 'lucide-react'

const THINKING_LEVELS = ['default', 'none', 'low', 'medium', 'high', 'max']

const COPY = {
  en: {
    heroTitleA: 'Antigravity × ',
    heroTitleGrad: 'OpenCode',
    heroSubtitle:
      'Local stdio MCP bridge and /g2s skill. Orchestrate 1–10 parallel DeepSeek workers in the same workspace. No API keys, no OAuth sharing.',
    ctaPrimary: 'Install',
    ctaSecondary: 'Simulator',
    ctaGithub: 'GitHub',
    simTitle: 'Spawn Simulator',
    simDesc: 'Pick worker count and thinking strength. Preview the /g2s command.',
    workersLabel: 'Workers',
    thinkingLabel: 'Thinking',
    orchestratorNode: 'Antigravity',
    mcpNode: 'Gravity2seek MCP',
    copyCmd: 'Copy',
    copied: 'Copied',
    benefitsTitle: 'Why use it',
    benefits: [
      {
        title: 'No API keys, no OAuth',
        desc: 'Antigravity stays untouched. OpenCode keeps its own auth. Nothing is proxied.',
      },
      {
        title: '1–10 parallel workers',
        desc: 'g2s_spawn launches up to 10 OpenCode sessions in one call with per-worker thinking.',
      },
      {
        title: 'Compact returns',
        desc: 'No raw thinking dumps sent back. Antigravity keeps its context lean.',
      },
      {
        title: 'Shared workspace',
        desc: 'Every call validates working_directory so both apps stay on the same folder.',
      },
      {
        title: 'Live in OpenCode',
        desc: 'Sessions carry [G2S] titles and remain visible inside OpenCode Desktop.',
      },
      {
        title: 'Plain summaries',
        desc: 'The /g2s skill keeps reports short, direct, and free of raw JSON.',
      },
    ],
    toolsTitle: 'Tools',
    tools: [
      { name: 'g2s_status', desc: 'Checks OpenCode Desktop status, version, URL, and default model.' },
      { name: 'g2s_spawn', desc: 'Runs 1–10 parallel workers with per-worker thinking_strength.' },
      { name: 'g2s_delegate', desc: 'Runs a single task in the shared working directory.' },
      { name: 'g2s_followup', desc: 'Continues an existing session_id.' },
      { name: 'g2s_sessions', desc: 'Lists recent sessions for the workspace.' },
      { name: 'g2s_inspect_session', desc: 'Reads the latest messages from a session.' },
    ],
    installTitle: 'Install',
    installDesc: 'Python 3.10+, Antigravity, and OpenCode Desktop running locally.',
    tabs: [
      { id: 'mcp', label: 'MCP Config' },
      { id: 'skill', label: '/g2s Skill' },
      { id: 'pip', label: 'SDK' },
    ],
    footerLeft: 'Gravity2seek · MIT License',
    footerRight: 'Releases',
  },
  fr: {
    heroTitleA: 'Antigravity × ',
    heroTitleGrad: 'OpenCode',
    heroSubtitle:
      'Pont MCP stdio local et skill /g2s. Pilotez 1 à 10 workers DeepSeek en parallèle dans le même dossier. Zéro clé API, zéro OAuth.',
    ctaPrimary: 'Installer',
    ctaSecondary: 'Simulateur',
    ctaGithub: 'GitHub',
    simTitle: 'Simulateur',
    simDesc: 'Choisissez le nombre de workers et le niveau de réflexion.',
    workersLabel: 'Workers',
    thinkingLabel: 'Thinking',
    orchestratorNode: 'Antigravity',
    mcpNode: 'Gravity2seek MCP',
    copyCmd: 'Copier',
    copied: 'Copié',
    benefitsTitle: 'Points clés',
    benefits: [
      {
        title: 'Zéro clé API, zéro OAuth',
        desc: 'Antigravity reste intact. OpenCode garde son auth. Aucun proxy.',
      },
      {
        title: '1 à 10 workers parallèles',
        desc: 'g2s_spawn lance jusqu’à 10 sessions OpenCode en un seul appel.',
      },
      {
        title: 'Retours compacts',
        desc: 'Pas de blocs thinking renvoyés. Le contexte Antigravity reste léger.',
      },
      {
        title: 'Même dossier',
        desc: 'working_directory est vérifié à chaque appel sur les deux applis.',
      },
      {
        title: 'Visible dans OpenCode',
        desc: 'Les sessions [G2S] restent visibles en direct dans OpenCode Desktop.',
      },
      {
        title: 'Comptes-rendus clairs',
        desc: 'Le skill /g2s impose des retours courts et directs, sans JSON brut.',
      },
    ],
    toolsTitle: 'Outils',
    tools: [
      { name: 'g2s_status', desc: 'Vérifie OpenCode Desktop, version, URL et modèle par défaut.' },
      { name: 'g2s_spawn', desc: 'Lance 1 à 10 workers en parallèle avec thinking_strength.' },
      { name: 'g2s_delegate', desc: 'Envoie une tâche unique dans le dossier partagé.' },
      { name: 'g2s_followup', desc: 'Poursuit une session existante via session_id.' },
      { name: 'g2s_sessions', desc: 'Liste les sessions récentes du dossier.' },
      { name: 'g2s_inspect_session', desc: 'Lit les derniers échanges d’une session.' },
    ],
    installTitle: 'Installation',
    installDesc: 'Python 3.10+, Antigravity et OpenCode Desktop lancés en local.',
    tabs: [
      { id: 'mcp', label: 'Config MCP' },
      { id: 'skill', label: 'Skill /g2s' },
      { id: 'pip', label: 'SDK' },
    ],
    footerLeft: 'Gravity2seek · Licence MIT',
    footerRight: 'Releases',
  },
}

const SNIPPETS = {
  mcp: `{
  "mcpServers": {
    "gravity2seek": {
      "command": "python",
      "args": ["/path/to/gravity2seek/gravity2seek_server.py"]
    }
  }
}`,
  skill: `mkdir -p ~/.gemini/config/skills/g2s
cp skills/g2s/SKILL.md ~/.gemini/config/skills/g2s/SKILL.md`,
  pip: `pip install "mcp>=1.0.0"`,
}

function ChibiWhaleSvg({ id, className, size = 72, variant = 'blue', faceRight = false }) {
  const gradStart = variant === 'violet' ? '#8B5CF6' : '#4285F4'
  const gradMid = variant === 'violet' ? '#E879F9' : '#22D3EE'
  const gradEnd = variant === 'violet' ? '#38BDF8' : '#8B5CF6'

  return (
    <svg
      className={className}
      style={faceRight ? { transform: 'scaleX(-1)' } : undefined}
      width={size}
      height={size * 0.72}
      viewBox="0 0 120 86"
      fill="none"
      aria-hidden="true"
    >
      <defs>
        <linearGradient id={id} x1="8" y1="12" x2="112" y2="74" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor={gradStart} />
          <stop offset="52%" stopColor={gradMid} />
          <stop offset="100%" stopColor={gradEnd} />
        </linearGradient>
      </defs>
      <path
        className="whale-tail"
        d="M90 48C101 44 108 35 113 28C115 39 112 46 105 51C112 54 115 60 113 68C105 63 98 56 90 52Z"
        fill={`url(#${id})`}
      />
      <path
        d="M12 46C12 24 31 12 56 12C82 12 96 28 96 47C96 63 82 72 55 72C29 72 12 63 12 46Z"
        fill={`url(#${id})`}
      />
      <path
        d="M19 52C26 65 44 70 64 68C78 67 87 61 91 53C74 58 43 59 19 52Z"
        fill="rgba(255,255,255,0.28)"
      />
      <path
        className="whale-fin"
        d="M52 55C50 64 43 68 38 67C40 60 44 55 52 55Z"
        fill="rgba(255,255,255,0.25)"
      />
      <ellipse cx="38" cy="24" rx="14" ry="5.5" transform="rotate(-14 38 24)" fill="rgba(255,255,255,0.34)" />
      <g className="whale-eye">
        <circle cx="32" cy="41" r="4.5" fill="#0B1020" />
        <circle cx="33.5" cy="39.5" r="1.6" fill="#FFFFFF" />
      </g>
      <path d="M18 49C22 53 28 53 33 50" stroke="#0B1020" strokeWidth="2.2" strokeLinecap="round" opacity="0.65" />
      <circle className="whale-bubble-a" cx="22" cy="14" r="4" fill="rgba(56,189,248,0.65)" />
      <circle className="whale-bubble-b" cx="14" cy="22" r="2.6" fill="rgba(232,121,249,0.7)" />
    </svg>
  )
}

const SPACE_BUBBLES = [
  { left: '8%', size: 12, duration: '14s', delay: '0s' },
  { left: '19%', size: 8, duration: '19s', delay: '-5s' },
  { left: '32%', size: 16, duration: '22s', delay: '-9s' },
  { left: '47%', size: 10, duration: '16s', delay: '-2s' },
  { left: '61%', size: 14, duration: '20s', delay: '-12s' },
  { left: '74%', size: 9, duration: '15s', delay: '-6s' },
  { left: '86%', size: 15, duration: '24s', delay: '-10s' },
  { left: '93%', size: 11, duration: '18s', delay: '-4s' },
]

export default function App() {
  const initialLang =
    typeof navigator !== 'undefined' && navigator.language?.toLowerCase().startsWith('fr')
      ? 'fr'
      : 'en'
  const [lang, setLang] = useState(initialLang)
  const [workerCount, setWorkerCount] = useState(4)
  const [thinking, setThinking] = useState('default')
  const [installTab, setInstallTab] = useState('mcp')
  const [copiedId, setCopiedId] = useState(null)

  const t = COPY[lang]
  const g2sCommand =
    lang === 'fr'
      ? `/g2s ${workerCount} ${thinking} — refactor les modules`
      : `/g2s ${workerCount} ${thinking} — refactor modules`

  const handleCopy = (id, text) => {
    navigator.clipboard?.writeText(text)
    setCopiedId(id)
    setTimeout(() => setCopiedId(null), 1600)
  }

  return (
    <>
      <div className="aurora-bg" aria-hidden="true">
        <div className="aurora-orb one" />
        <div className="aurora-orb two" />
        <div className="aurora-orb three" />
        <div className="aurora-orb four" />
        <div className="cosmic-ring r1" />
        <div className="cosmic-ring r2" />
        <div className="starfield" />
        <div className="starfield-layer2" />
        {SPACE_BUBBLES.map((b, i) => (
          <div
            key={i}
            className="space-bubble"
            style={{
              left: b.left,
              width: b.size,
              height: b.size,
              animationDuration: b.duration,
              animationDelay: b.delay,
            }}
          />
        ))}
      </div>

      <div className="whale-layer" aria-hidden="true">
        <div className="whale-track t1">
          <ChibiWhaleSvg id="fw1" className="floating-whale" size={104} variant="violet" faceRight />
        </div>
        <div className="whale-track t2">
          <ChibiWhaleSvg id="fw2" className="floating-whale" size={88} variant="blue" />
        </div>
        <div className="whale-track t3">
          <ChibiWhaleSvg id="fw3" className="floating-whale" size={74} variant="blue" faceRight />
        </div>
        <div className="whale-track t4">
          <ChibiWhaleSvg id="fw4" className="floating-whale" size={80} variant="violet" />
        </div>
      </div>

      <div className="page-wrap">
        <header className="navbar">
          <a className="brand" href="#top">
            <img src="./assets/logo.jpg" alt="Gravity2seek" />
            <span className="brand-name">Gravity2seek</span>
          </a>

          <div className="nav-actions">
            <div className="lang-toggle" role="group" aria-label="Language">
              <button
                className={`lang-btn ${lang === 'en' ? 'active' : ''}`}
                onClick={() => setLang('en')}
              >
                EN
              </button>
              <button
                className={`lang-btn ${lang === 'fr' ? 'active' : ''}`}
                onClick={() => setLang('fr')}
              >
                FR
              </button>
            </div>
            <a
              className="nav-link"
              href="https://github.com/t12lve/gravity2seek"
              target="_blank"
              rel="noreferrer"
            >
              <Github size={15} />
              <span>GitHub</span>
            </a>
          </div>
        </header>

        <main id="top">
          <section className="hero">
            <h1>
              {t.heroTitleA}
              <span className="gradient-text">{t.heroTitleGrad}</span>
            </h1>

            <p className="hero-subtitle">{t.heroSubtitle}</p>

            <div className="hero-ctas">
              <a href="#install" className="btn btn-primary">
                {t.ctaPrimary}
              </a>
              <a href="#simulator" className="btn btn-secondary">
                {t.ctaSecondary}
              </a>
              <a
                href="https://github.com/t12lve/gravity2seek"
                target="_blank"
                rel="noreferrer"
                className="btn btn-secondary"
              >
                <Github size={16} />
                <span>{t.ctaGithub}</span>
              </a>
            </div>

            <div className="hero-banner-card">
              <div className="hero-banner-inner">
                <img
                  className="hero-banner-img"
                  src="./assets/hero-banner.jpg"
                  alt="Space whales clashing in Antigravity gradient"
                />
                <div className="banner-energy-sweep" aria-hidden="true" />
                {[
                  { left: '24%', top: '62%', size: 5, dur: '3.4s', delay: '0s' },
                  { left: '46%', top: '48%', size: 7, dur: '2.9s', delay: '-1.1s' },
                  { left: '54%', top: '40%', size: 4, dur: '3.8s', delay: '-0.6s' },
                  { left: '68%', top: '58%', size: 6, dur: '3.2s', delay: '-1.8s' },
                  { left: '36%', top: '36%', size: 4, dur: '4.1s', delay: '-2.2s' },
                  { left: '78%', top: '44%', size: 5, dur: '3.5s', delay: '-0.9s' },
                ].map((s, i) => (
                  <span
                    key={i}
                    className="banner-spark"
                    aria-hidden="true"
                    style={{
                      left: s.left,
                      top: s.top,
                      width: s.size,
                      height: s.size,
                      animationDuration: s.dur,
                      animationDelay: s.delay,
                    }}
                  />
                ))}
              </div>
            </div>
          </section>

          <section id="simulator" className="section">
            <div className="section-header">
              <h2>{t.simTitle}</h2>
              <p>{t.simDesc}</p>
            </div>

            <div className="sim-card">
              <div className="sim-controls">
                <div>
                  <div className="control-label">
                    <span>{t.workersLabel}</span>
                    <span className="control-value">{workerCount} / 10</span>
                  </div>
                  <input
                    className="range-slider"
                    type="range"
                    min="1"
                    max="10"
                    value={workerCount}
                    onChange={(e) => setWorkerCount(Number(e.target.value))}
                    aria-label={t.workersLabel}
                  />
                </div>

                <div>
                  <div className="control-label">
                    <span>{t.thinkingLabel}</span>
                    <span className="control-value">{thinking}</span>
                  </div>
                  <div className="strength-pills">
                    {THINKING_LEVELS.map((lvl) => (
                      <button
                        key={lvl}
                        className={`pill-btn ${thinking === lvl ? 'active' : ''}`}
                        onClick={() => setThinking(lvl)}
                      >
                        {lvl}
                      </button>
                    ))}
                  </div>
                </div>
              </div>

              <div className="sim-stage">
                <div className="flow-top">
                  <div className="node-box">{t.orchestratorNode}</div>
                  <div className="flow-connector" />
                  <div className="node-box mcp">{t.mcpNode}</div>
                  <div className="flow-connector" />
                </div>

                <div className="workers-grid">
                  {Array.from({ length: workerCount }, (_, idx) => (
                    <div
                      className="worker-chip"
                      key={idx}
                      style={{ animationDelay: `${idx * 0.04}s` }}
                    >
                      <strong>DeepSeek #{idx + 1}</strong>
                      <span>{thinking}</span>
                    </div>
                  ))}
                </div>

                <div className="cmd-preview">
                  <code>{g2sCommand}</code>
                  <button
                    className="copy-btn"
                    onClick={() => handleCopy('cmd', g2sCommand)}
                  >
                    {copiedId === 'cmd' ? <Check size={14} /> : <Copy size={14} />}
                    <span>{copiedId === 'cmd' ? t.copied : t.copyCmd}</span>
                  </button>
                </div>
              </div>
            </div>
          </section>

          <section id="benefits" className="section">
            <div className="section-header">
              <h2>{t.benefitsTitle}</h2>
            </div>

            <div className="features-grid">
              {t.benefits.map(({ title, desc }) => (
                <article className="feature-card" key={title}>
                  <h3>{title}</h3>
                  <p>{desc}</p>
                </article>
              ))}
            </div>
          </section>

          <section id="tools" className="section">
            <div className="section-header">
              <h2>{t.toolsTitle}</h2>
            </div>

            <div className="tools-list">
              {t.tools.map((tool) => (
                <div className="tool-card" key={tool.name}>
                  <div className="tool-name">{tool.name}</div>
                  <p>{tool.desc}</p>
                </div>
              ))}
            </div>
          </section>

          <section id="install" className="section">
            <div className="section-header">
              <h2>{t.installTitle}</h2>
              <p>{t.installDesc}</p>
            </div>

            <div className="install-card">
              <div className="tabs-row">
                {t.tabs.map((tab) => (
                  <button
                    key={tab.id}
                    className={`pill-btn ${installTab === tab.id ? 'active' : ''}`}
                    onClick={() => setInstallTab(tab.id)}
                  >
                    {tab.label}
                  </button>
                ))}
              </div>

              <div className="code-block">
                <button
                  className="copy-btn code-copy-abs"
                  onClick={() => handleCopy(installTab, SNIPPETS[installTab])}
                >
                  {copiedId === installTab ? <Check size={14} /> : <Copy size={14} />}
                  <span>{copiedId === installTab ? t.copied : t.copyCmd}</span>
                </button>
                <pre>{SNIPPETS[installTab]}</pre>
              </div>
            </div>
          </section>
        </main>

        <footer className="footer">
          <span>{t.footerLeft}</span>
          <a
            href="https://github.com/t12lve/gravity2seek/releases"
            target="_blank"
            rel="noreferrer"
          >
            {t.footerRight}
          </a>
        </footer>
      </div>
    </>
  )
}
