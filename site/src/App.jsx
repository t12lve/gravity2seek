import { useState } from 'react'
import {
  Check,
  Copy,
  FolderSync,
  Github,
  Layers,
  ShieldCheck,
  Sparkles,
  Terminal,
  Zap,
  Eye,
  Gauge,
} from 'lucide-react'

const THINKING_LEVELS = ['default', 'none', 'low', 'medium', 'high', 'max']

const COPY = {
  en: {
    pill: 'MCP stdio + /g2s Skill · v1.1.0 · MIT Open Source',
    heroTitleA: 'Let ',
    heroTitleGrad: 'Antigravity',
    heroTitleB: ' orchestrate up to ',
    heroTitleGrad2: '10 DeepSeek whales',
    heroSubtitle:
      'A sleek, local, ToS-compliant MCP bridge connecting your running Antigravity window to your running OpenCode Desktop instance — zero API keys, zero OAuth sharing, same workspace, maximum token economy.',
    ctaPrimary: 'Quick Install',
    ctaSecondary: 'Try /g2s Simulator',
    ctaGithub: 'View on GitHub',
    stats: ['0 API Keys', '0 OAuth Tokens', '1–10 Parallel Workers', 'Same Workspace'],
    simEyebrow: 'Interactive Preview',
    simTitle: 'Spawn 1 to 10 Chibi Workers in One Call',
    simDesc:
      'Slide the pod size and pick a thinking strength. Gravity2seek dispatches every worker in parallel into your running OpenCode Desktop window and returns a single compact report.',
    workersLabel: 'Parallel DeepSeek Workers',
    thinkingLabel: 'Thinking Strength',
    orchestratorNode: 'Antigravity (Orchestrator)',
    mcpNode: 'Gravity2seek MCP (local stdio)',
    copyCmd: 'Copy',
    copied: 'Copied!',
    benefitsEyebrow: 'Why Gravity2seek',
    benefitsTitle: 'Built for speed, clarity, and strict compliance',
    benefitsDesc:
      'No hacks, no proxies, no hidden credentials — just two running apps cooperating cleanly through official interfaces.',
    benefits: [
      {
        icon: ShieldCheck,
        title: 'Zero API Keys & Zero OAuth',
        desc: 'Antigravity stays unmodified and OpenCode keeps its own auth. Gravity2seek never touches tokens or acts as a model proxy.',
      },
      {
        icon: Layers,
        title: '1 to 10 Parallel Workers',
        desc: 'Run up to 10 OpenCode/DeepSeek sessions side-by-side via g2s_spawn, each with its own thinking strength and disjoint files.',
      },
      {
        icon: Gauge,
        title: 'Token Economy by Design',
        desc: 'One MCP call launches the whole pod. Compact responses keep Antigravity focused while DeepSeek does the heavy reading and coding.',
      },
      {
        icon: FolderSync,
        title: 'Exact Same Workspace',
        desc: 'Every call requires and validates working_directory so both Antigravity and OpenCode always work on the exact same project folder.',
      },
      {
        icon: Eye,
        title: 'Live Visibility in OpenCode',
        desc: 'Sessions are prefixed [G2S] and stay visible right inside your OpenCode Desktop window so you can watch every whale work live.',
      },
      {
        icon: Zap,
        title: 'Plain-Language Reports',
        desc: 'The /g2s skill instructs Antigravity to synthesize results clearly and briefly — no noisy raw JSON dumps.',
      },
    ],
    toolsEyebrow: 'MCP Toolset',
    toolsTitle: '6 focused tools, zero bloat',
    toolsDesc: 'Everything Antigravity needs to check, spawn, follow up, and review OpenCode sessions.',
    tools: [
      { name: 'g2s_status', desc: 'Verifies OpenCode Desktop is running, version, local URL, and detected default model.' },
      { name: 'g2s_spawn', desc: 'Launches 1 to 10 parallel OpenCode workers with per-worker thinking_strength and compact reports.' },
      { name: 'g2s_delegate', desc: 'Sends a single focused task to OpenCode in the shared working directory.' },
      { name: 'g2s_followup', desc: 'Continues an existing session_id for revisions, fixes, or review iterations.' },
      { name: 'g2s_sessions', desc: 'Lists recent OpenCode sessions for the active workspace.' },
      { name: 'g2s_inspect_session', desc: 'Reads the latest exchanges of a session when Antigravity needs a closer review.' },
    ],
    installEyebrow: 'Setup in 60 seconds',
    installTitle: 'Drop it into Antigravity',
    installDesc: 'Requires Python 3.10+ (`pip install mcp`) with both Antigravity and OpenCode Desktop running.',
    tabs: [
      { id: 'mcp', label: '1. MCP Config' },
      { id: 'skill', label: '2. /g2s Skill' },
      { id: 'pip', label: '3. Install SDK' },
    ],
    footerLeft: 'Gravity2seek · Open Source MIT License · Crafted with floating chibi whales',
    footerRight: 'Both Antigravity and OpenCode Desktop must be running locally.',
  },
  fr: {
    pill: 'MCP stdio + Skill /g2s · v1.1.0 · Open Source MIT',
    heroTitleA: 'Laissez ',
    heroTitleGrad: 'Antigravity',
    heroTitleB: ' orchestrer jusqu’à ',
    heroTitleGrad2: '10 baleines DeepSeek',
    heroSubtitle:
      'Un pont MCP local, fluide et conforme aux CGU entre votre fenêtre Antigravity active et votre OpenCode Desktop en route — zéro clé API, zéro OAuth partagé, même dossier de travail, économie maximale de tokens.',
    ctaPrimary: 'Installation rapide',
    ctaSecondary: 'Tester le simulateur /g2s',
    ctaGithub: 'Voir sur GitHub',
    stats: ['0 Clé API', '0 Token OAuth', '1–10 Workers parallèles', 'Même workspace'],
    simEyebrow: 'Aperçu interactif',
    simTitle: 'Faites spawn 1 à 10 baleines en un seul appel',
    simDesc:
      'Ajustez le nombre de workers et le niveau de réflexion. Gravity2seek lance chaque session en parallèle dans votre fenêtre OpenCode Desktop et renvoie un unique rapport compact.',
    workersLabel: 'Workers DeepSeek en parallèle',
    thinkingLabel: 'Thinking Strength',
    orchestratorNode: 'Antigravity (Orchestrateur)',
    mcpNode: 'Gravity2seek MCP (stdio local)',
    copyCmd: 'Copier',
    copied: 'Copié !',
    benefitsEyebrow: 'Pourquoi Gravity2seek',
    benefitsTitle: 'Pensé pour la fluidité, la clarté et la conformité',
    benefitsDesc:
      'Pas de bricolage, pas de proxy, aucun identifiant exposé — simplement deux applis actives qui coopèrent proprement.',
    benefits: [
      {
        icon: ShieldCheck,
        title: 'Zéro clé API & zéro OAuth',
        desc: 'Antigravity reste non modifié et OpenCode garde sa propre config. Gravity2seek ne manipule jamais vos jetons ni ne sert de proxy.',
      },
      {
        icon: Layers,
        title: '1 à 10 workers parallèles',
        desc: 'Lancez jusqu’à 10 sessions OpenCode/DeepSeek simultanées via g2s_spawn, chacune avec son propre thinking strength.',
      },
      {
        icon: Gauge,
        title: 'Économie de tokens intégrée',
        desc: 'Un seul appel MCP pilote toute la flotte. Les réponses compactes préservent le contexte d’Antigravity pendant que DeepSeek lit et code.',
      },
      {
        icon: FolderSync,
        title: 'Même dossier de travail',
        desc: 'Chaque appel exige et vérifie working_directory afin qu’Antigravity et OpenCode travaillent toujours dans le même projet.',
      },
      {
        icon: Eye,
        title: 'Visible en direct dans OpenCode',
        desc: 'Les sessions sont préfixées [G2S] et restent visibles dans OpenCode Desktop pour suivre chaque baleine en temps réel.',
      },
      {
        icon: Zap,
        title: 'Comptes-rendus vulgarisés',
        desc: 'Le skill /g2s demande à Antigravity de synthétiser les résultats clairement et simplement — sans dumps JSON indigestes.',
      },
    ],
    toolsEyebrow: 'Boîte à outils MCP',
    toolsTitle: '6 outils ciblés, zéro superflu',
    toolsDesc: 'Tout ce dont Antigravity a besoin pour vérifier, lancer, suivre et relire vos sessions OpenCode.',
    tools: [
      { name: 'g2s_status', desc: 'Vérifie qu’OpenCode Desktop est actif, sa version, son URL locale et le modèle par défaut détecté.' },
      { name: 'g2s_spawn', desc: 'Lance 1 à 10 workers OpenCode en parallèle avec thinking_strength par worker et rapport compact.' },
      { name: 'g2s_delegate', desc: 'Confie une tâche unique à OpenCode dans le dossier de travail partagé.' },
      { name: 'g2s_followup', desc: 'Poursuit une session existante pour les corrections, ajustements et revues.' },
      { name: 'g2s_sessions', desc: 'Liste les sessions OpenCode récentes du workspace actif.' },
      { name: 'g2s_inspect_session', desc: 'Relit les derniers échanges d’une session si Antigravity a besoin de creuser.' },
    ],
    installEyebrow: 'Prêt en 60 secondes',
    installTitle: 'Ajoutez-le à Antigravity',
    installDesc: 'Nécessite Python 3.10+ (`pip install mcp`) avec Antigravity et OpenCode Desktop tous deux en route.',
    tabs: [
      { id: 'mcp', label: '1. Config MCP' },
      { id: 'skill', label: '2. Skill /g2s' },
      { id: 'pip', label: '3. Installer SDK' },
    ],
    footerLeft: 'Gravity2seek · Licence MIT Open Source · Propulsé par des baleines chibi en apesanteur',
    footerRight: 'Antigravity et OpenCode Desktop doivent être lancés localement.',
  },
}

const SNIPPETS = {
  mcp: `{
  "mcpServers": {
    "gravity2seek": {
      "command": "python",
      "args": [
        "/path/to/gravity2seek/gravity2seek_server.py"
      ]
    }
  }
}`,
  skill: `# Copy the /g2s trigger skill into Antigravity global skills
mkdir -p ~/.gemini/config/skills/g2s
cp skills/g2s/SKILL.md ~/.gemini/config/skills/g2s/SKILL.md`,
  pip: `pip install "mcp>=1.0.0"
# Then launch OpenCode Desktop + reload MCP servers in Antigravity`,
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
      {/* Tail (animated wag) */}
      <path
        className="whale-tail"
        d="M90 48C101 44 108 35 113 28C115 39 112 46 105 51C112 54 115 60 113 68C105 63 98 56 90 52Z"
        fill={`url(#${id})`}
      />
      {/* Chibi round body */}
      <path
        d="M12 46C12 24 31 12 56 12C82 12 96 28 96 47C96 63 82 72 55 72C29 72 12 63 12 46Z"
        fill={`url(#${id})`}
      />
      {/* Soft belly */}
      <path
        d="M19 52C26 65 44 70 64 68C78 67 87 61 91 53C74 58 43 59 19 52Z"
        fill="rgba(255,255,255,0.28)"
      />
      {/* Little fin (animated flutter) */}
      <path
        className="whale-fin"
        d="M52 55C50 64 43 68 38 67C40 60 44 55 52 55Z"
        fill="rgba(255,255,255,0.25)"
      />
      {/* Glossy highlight */}
      <ellipse cx="38" cy="24" rx="14" ry="5.5" transform="rotate(-14 38 24)" fill="rgba(255,255,255,0.34)" />
      {/* Cute chibi eye (blinking) */}
      <g className="whale-eye">
        <circle cx="32" cy="41" r="4.5" fill="#0B1020" />
        <circle cx="33.5" cy="39.5" r="1.6" fill="#FFFFFF" />
      </g>
      {/* Blush */}
      <ellipse cx="42" cy="46" rx="4.2" ry="2.2" fill="rgba(244,114,182,0.55)" />
      {/* Smile */}
      <path d="M18 49C22 53 28 53 33 50" stroke="#0B1020" strokeWidth="2.2" strokeLinecap="round" opacity="0.65" />
      {/* Animated rising zero-G bubbles */}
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
      ? `/g2s ${workerCount} ${thinking} — analyse et refactor les modules en parallèle`
      : `/g2s ${workerCount} ${thinking} — analyze and refactor modules in parallel`

  const handleCopy = (id, text) => {
    navigator.clipboard?.writeText(text)
    setCopiedId(id)
    setTimeout(() => setCopiedId(null), 1600)
  }

  return (
    <>
      {/* Ambient Aurora Backdrop */}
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

      {/* Floating Animated Chibi Whales gliding through space */}
      <div className="whale-layer" aria-hidden="true">
        <div className="whale-track t1">
          <ChibiWhaleSvg id="fw1" className="floating-whale" size={108} variant="violet" faceRight />
        </div>
        <div className="whale-track t2">
          <ChibiWhaleSvg id="fw2" className="floating-whale" size={92} variant="blue" />
        </div>
        <div className="whale-track t3">
          <ChibiWhaleSvg id="fw3" className="floating-whale" size={76} variant="blue" faceRight />
        </div>
        <div className="whale-track t4">
          <ChibiWhaleSvg id="fw4" className="floating-whale" size={84} variant="violet" />
        </div>
        <div className="whale-track t5">
          <ChibiWhaleSvg id="fw5" className="floating-whale" size={64} variant="violet" faceRight />
        </div>
        <div className="whale-track t6">
          <ChibiWhaleSvg id="fw6" className="floating-whale" size={58} variant="blue" />
        </div>
      </div>

      <div className="page-wrap">
        {/* Navbar */}
        <header className="navbar">
          <a className="brand" href="#top">
            <img src="./assets/logo.jpg" alt="Gravity2seek logo" />
            <span className="brand-name">Gravity2seek</span>
            <span className="brand-badge">v1.1.0</span>
          </a>

          <div className="nav-actions">
            <div className="lang-toggle" role="group" aria-label="Language switch">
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
              <Github size={16} />
              <span>GitHub</span>
            </a>
          </div>
        </header>

        {/* Hero Section */}
        <main id="top">
          <section className="hero">
            <div className="hero-pill">
              <span className="pulse-dot" />
              <span>{t.pill}</span>
            </div>

            <h1>
              {t.heroTitleA}
              <span className="gradient-text">{t.heroTitleGrad}</span>
              {t.heroTitleB}
              <span className="gradient-text">{t.heroTitleGrad2}</span>
            </h1>

            <p className="hero-subtitle">{t.heroSubtitle}</p>

            <div className="hero-ctas">
              <a href="#install" className="btn btn-primary">
                <Sparkles size={18} />
                <span>{t.ctaPrimary}</span>
              </a>
              <a href="#simulator" className="btn btn-secondary">
                <Terminal size={18} />
                <span>{t.ctaSecondary}</span>
              </a>
              <a
                href="https://github.com/t12lve/gravity2seek"
                target="_blank"
                rel="noreferrer"
                className="btn btn-secondary"
              >
                <Github size={18} />
                <span>{t.ctaGithub}</span>
              </a>
            </div>

            <div className="hero-banner-card">
              <div className="hero-banner-inner">
                <img
                  className="hero-banner-img"
                  src="./assets/hero-banner.jpg"
                  alt="Badass cosmic space whales clashing in Antigravity aurora gradient"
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
                <div className="hero-banner-overlay">
                  <div className="stat-strip">
                    {t.stats.map((s) => (
                      <span className="stat-chip" key={s}>
                        {s}
                      </span>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          </section>

          {/* Interactive Spawn Simulator */}
          <section id="simulator" className="section">
            <div className="section-header">
              <div className="section-eyebrow">{t.simEyebrow}</div>
              <h2>{t.simTitle}</h2>
              <p>{t.simDesc}</p>
            </div>

            <div className="sim-card">
              <div className="sim-controls">
                <div>
                  <div className="control-label">
                    <span>{t.workersLabel}</span>
                    <span className="control-value">
                      {workerCount} / 10
                    </span>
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
                  <div className="node-box">
                    <ChibiWhaleSvg id="sim-orch" size={32} variant="violet" />
                    <span>{t.orchestratorNode}</span>
                  </div>
                  <div className="flow-connector" />
                  <div className="node-box mcp">
                    <Sparkles size={16} color="#22d3ee" />
                    <span>{t.mcpNode}</span>
                  </div>
                  <div className="flow-connector" />
                </div>

                <div className="workers-grid">
                  {Array.from({ length: workerCount }, (_, idx) => (
                    <div
                      className="worker-chip"
                      key={idx}
                      style={{ animationDelay: `${idx * 0.04}s` }}
                    >
                      <ChibiWhaleSvg
                        id={`sim-w-${idx}`}
                        size={42}
                        variant={idx % 2 === 0 ? 'blue' : 'violet'}
                      />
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

          {/* Benefits */}
          <section id="benefits" className="section">
            <div className="section-header">
              <div className="section-eyebrow">{t.benefitsEyebrow}</div>
              <h2>{t.benefitsTitle}</h2>
              <p>{t.benefitsDesc}</p>
            </div>

            <div className="features-grid">
              {t.benefits.map(({ icon: Icon, title, desc }) => (
                <article className="feature-card" key={title}>
                  <div className="feature-icon">
                    <Icon size={22} />
                  </div>
                  <h3>{title}</h3>
                  <p>{desc}</p>
                </article>
              ))}
            </div>
          </section>

          {/* MCP Tools */}
          <section id="tools" className="section">
            <div className="section-header">
              <div className="section-eyebrow">{t.toolsEyebrow}</div>
              <h2>{t.toolsTitle}</h2>
              <p>{t.toolsDesc}</p>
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

          {/* Install */}
          <section id="install" className="section">
            <div className="section-header">
              <div className="section-eyebrow">{t.installEyebrow}</div>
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
          <span>
            {t.footerRight}{' '}
            <a
              href="https://github.com/t12lve/gravity2seek/releases"
              target="_blank"
              rel="noreferrer"
            >
              Releases
            </a>
          </span>
        </footer>
      </div>
    </>
  )
}
