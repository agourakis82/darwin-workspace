# 🎨 DARWIN - Plano Completo de Frontend Moderno

**Data:** 2025-10-12
**Versão:** 1.0
**Autor:** Claude Code + Agourakis
**Status:** Aprovado para Execução

---

## 📊 ANÁLISE COMPLETA DA ARQUITETURA ATUAL

### Backend Darwin Mapeado (30+ Endpoints)

#### Routers Core:
- **KEC Metrics** - Métricas Knowledge-Entropy-Curvature
- **Score Contracts** - Execução segura de contratos Python
- **Tree Search PUCT** - Algoritmos MCTS avançados
- **RAG++** - Enhanced Research (full/basic modes)
- **Scientific Discovery** - Orquestração de descobertas
- **Knowledge Graph** - Grafo de conhecimento
- **Multi-AI Hub** - Orquestração multi-modelo
- **AI Agents Research Team** - AutoGen Multi-Agent
- **Ultra-Performance JAX** - Engine de alta performance
- **Data Pipeline Million Scaffold** - Pipeline de dados massivos
- **Monitoring Dashboard** - Monitoramento do sistema
- **MCP (Model Context Protocol)** - Integração Claude Desktop
- **Custom GPT** - Integração ChatGPT Actions
- **Export Tools** - Ferramentas de exportação
- **Alerts** - Sistema de alertas inteligentes
- **Trends** - Visualização de tendências emergentes
- **Multi-AI Comparison** - Comparação de modelos IA
- **Auth/OAuth** - Autenticação e autorização
- **Memory** - Sistema de memória semântica
- **Benchmark** - Benchmarking de modelos

#### Plugins Científicos (10+ domínios):

1. **Heliobiology**
   - NOAA/NASA solar activity data
   - Mental state correlation analysis
   - Biological rhythms research

2. **Psychiatry & Neuroscience**
   - Mental-BERT NLP models
   - Clinical assessments analyzer
   - Neuroimaging integration
   - Diagnostic support engine
   - Cognitive profiler

3. **Complex Systems**
   - Network analysis (NetworkX)
   - Agent-based simulation
   - Emergence detection

4. **Internal Medicine**
   - Clinical analyzer
   - Biomarker interpreter
   - Patient data integration

5. **Philosophy**
   - Argument analysis
   - Concept mapping
   - Logic reasoning

6. **Meta-Discovery**
   - Cross-domain hypothesis generator
   - Autonomous experiment designer
   - Real-time research synthesizer
   - Dynamic knowledge graph
   - Novelty detector
   - Plugin orchestrator

7. **Physics**
   - Quantum mechanics
   - Classical mechanics
   - Thermodynamics

8. **Chemistry**
   - Molecular structure analysis
   - Reaction prediction
   - Property calculation

9. **Biomaterials**
   - Scaffold analysis
   - Material properties
   - Biocompatibility prediction

10. **Quantum Mechanics**
    - Quantum circuit design
    - Quantum algorithm optimization

### Frontend Atual (Estado Base)

**Stack Atual:**
- Next.js 14.2.0
- React 18.3.1
- TypeScript 5.6.2
- Tailwind CSS 3.4.10
- Radix UI (primitives)
- shadcn/ui components
- Framer Motion 11.11.1
- Zustand 5.0.0
- TanStack React Query 5.59.0

**Estrutura:**
- 97 arquivos TypeScript/TSX
- Componentes básicos criados
- Sistema de autenticação funcional
- Dashboard inicial implementado
- Integração com backend via API routes

**Componentes Existentes:**
- DarwinDashboard, DarwinAuth, DarwinSidebar
- KECDashboard, KnowledgeGraphViz
- RAGPlusInterface, MultiAIChat
- DiscoveryDashboard, PUCTOptimizer
- ResearchTeamDashboard, JAXPerformanceDashboard
- ConsciousnessChat, QuantumLayout

---

## 🏆 PESQUISA: TECNOLOGIAS PREMIADAS 2024/2025

### Design Trends 2024/2025

#### 1. Minimalism + Data Storytelling
- Interfaces limpas que reduzem clutter
- Foco nos dados mais críticos
- Narrativas visuais interativas
- Combinação de visualização + storytelling

#### 2. 3D Interactive Visualizations
- React Three Fiber para WebGL
- Framer Motion 3D para animações
- Dados científicos em 3D
- Interação gestual

#### 3. Glass Morphism
- Transparências com blur
- Gradientes sutis
- Bordas refinadas
- Efeito de profundidade

#### 4. Dark Mode First
- Temas escuros como padrão
- Melhor para plataformas científicas
- Redução de fadiga visual
- P3 color space support

#### 5. AI-Native Interfaces
- Design focado em IA
- Automação inteligente
- Assistentes contextuais
- Feedback em tempo real

### Stack Moderna (2025)

#### Next.js 15.5 (Released Jan 2025)
**Features:**
- React 19 support estável
- Turbopack production builds (beta)
- 5x faster full builds
- 100x faster incremental builds
- Oxide engine (reescrito do zero)
- Zero configuration
- Automatic content detection
- CSS-first configuration
- Built-in Lightning CSS
- @property, cascade layers, color-mix()

#### Tailwind CSS v4 (Released Jan 2025)
**Features:**
- Performance brutal: 5x faster
- Oxide engine (reescrito em Rust)
- Zero configuration
- CSS-first config (@theme)
- oklch color space (cores vibrantes)
- P3 color support
- Automatic vendor prefixing
- Built-in nesting support
- Built-in @import handling
- Modernized color palette

#### React 19
**Features:**
- React Compiler (experimental)
- Actions (async state transitions)
- Enhanced forms
- useOptimistic hook
- use() hook para promises
- Improved error handling
- Better hydration

#### Framer Motion + Three.js
**Features:**
- Animações 3D científicas
- React Three Fiber integration
- Gesture support
- Physics simulation
- Performance optimizado

#### shadcn/ui v2 + Radix UI
**Features:**
- Copy-paste architecture
- Full ownership do código
- WAI-ARIA compliant
- Unstyled primitives
- Tremor para dashboards científicos
- 35+ components

#### Zustand
**Features:**
- State management ultra-leve
- Sem boilerplate
- TypeScript-first
- DevTools integration
- Persist middleware

---

## 🎯 PLANO DE IMPLEMENTAÇÃO COMPLETO

### FASE 1: Upgrade Stack Moderna (2 semanas)

#### 1.1 Core Upgrades

**Semana 1:**
```bash
# Upgrade Next.js
npm install next@15.5 react@19 react-dom@19

# Upgrade Tailwind CSS
npm install tailwindcss@4 @tailwindcss/postcss@4

# Update TypeScript
npm install typescript@latest @types/react@latest @types/react-dom@latest
```

**Tarefas:**
- [ ] Migrar para Next.js 15.5
- [ ] Converter para App Router (se ainda usa Pages)
- [ ] Configurar Turbopack (next.config.ts)
- [ ] Testar React 19 features
- [ ] Ativar React Compiler (experimental)
- [ ] Migrar Tailwind CSS v3 → v4
- [ ] Converter tailwind.config.ts → globals.css (@theme)
- [ ] Testar builds de produção com Turbopack (beta)

**Semana 2:**
- [ ] Resolver breaking changes
- [ ] Otimizar performance
- [ ] Configurar error boundaries
- [ ] Testar SSR/SSG
- [ ] Configurar middleware
- [ ] Update CI/CD pipelines

#### 1.2 Design System Darwin

**Estrutura:**
```
styles/
├── globals.css           # Tailwind v4 config
├── themes/
│   ├── colors.css       # oklch colors
│   ├── typography.css   # Font system
│   └── effects.css      # Glass morphism
└── tokens/
    └── darwin.json      # Design tokens
```

**Paleta de Cores (oklch):**
```css
@theme {
  /* Primary Colors */
  --color-darwin-primary: oklch(65% 0.25 270);      /* Purple */
  --color-darwin-secondary: oklch(75% 0.15 200);    /* Blue */
  --color-darwin-accent: oklch(70% 0.20 150);       /* Cyan */

  /* Semantic Colors */
  --color-darwin-success: oklch(70% 0.18 145);      /* Green */
  --color-darwin-warning: oklch(75% 0.20 85);       /* Orange */
  --color-darwin-error: oklch(65% 0.25 25);         /* Red */
  --color-darwin-info: oklch(70% 0.20 250);         /* Blue */

  /* Glass Effects */
  --glass-bg: oklch(20% 0.02 270 / 0.05);
  --glass-border: oklch(80% 0.05 270 / 0.1);
  --glass-blur: 12px;
  --glass-shadow: 0 8px 32px oklch(0% 0 0 / 0.15);

  /* Gradients */
  --gradient-primary: linear-gradient(135deg,
    oklch(65% 0.25 270),
    oklch(70% 0.20 250));
  --gradient-secondary: linear-gradient(135deg,
    oklch(75% 0.15 200),
    oklch(70% 0.20 150));
}
```

**Typography:**
```css
@theme {
  --font-display: 'Inter Display', system-ui;
  --font-body: 'Inter', system-ui;
  --font-mono: 'JetBrains Mono', monospace;
}
```

#### 1.3 Estrutura de Projeto Reorganizada

```
darwin-frontend/
├── app/                              # Next.js 15 App Router
│   ├── (auth)/                       # Auth group route
│   │   ├── login/
│   │   └── register/
│   ├── (dashboard)/                  # Main dashboard group
│   │   ├── layout.tsx               # Dashboard layout
│   │   ├── page.tsx                 # Dashboard home
│   │   ├── kec-metrics/
│   │   ├── multi-ai/
│   │   ├── rag-plus/
│   │   ├── knowledge-graph/
│   │   ├── tree-search/
│   │   ├── discovery/
│   │   ├── performance/
│   │   └── monitoring/
│   ├── (plugins)/                    # Plugin-specific routes
│   │   ├── heliobiology/
│   │   ├── psychiatry/
│   │   ├── physics/
│   │   ├── chemistry/
│   │   ├── biomaterials/
│   │   ├── philosophy/
│   │   ├── complex-systems/
│   │   ├── internal-medicine/
│   │   └── meta-discovery/
│   ├── api/                          # API routes
│   │   ├── auth/
│   │   ├── proxy/                    # Backend proxy
│   │   └── mcp/
│   ├── layout.tsx                    # Root layout
│   └── globals.css                   # Global styles
│
├── components/
│   ├── ui/                           # shadcn/ui base components
│   │   ├── button.tsx
│   │   ├── card.tsx
│   │   ├── dialog.tsx
│   │   ├── dropdown-menu.tsx
│   │   ├── select.tsx
│   │   ├── tabs.tsx
│   │   ├── toast.tsx
│   │   └── ... (30+ components)
│   │
│   ├── darwin/                       # Darwin custom components
│   │   ├── command-palette.tsx       # ⌘K navigation
│   │   ├── notification-center.tsx   # Alerts center
│   │   ├── theme-switcher.tsx        # Dark/light mode
│   │   ├── status-badge.tsx          # Status indicators
│   │   ├── progress-tracker.tsx      # Progress bars
│   │   └── search-bar.tsx            # Global search
│   │
│   ├── visualizations/               # Data visualization
│   │   ├── chart-3d.tsx              # 3D charts
│   │   ├── graph-visualization.tsx   # Network graphs
│   │   ├── knowledge-graph-3d.tsx    # 3D knowledge graph
│   │   ├── molecule-viewer-3d.tsx    # 3D molecules
│   │   ├── network-analyzer.tsx      # Network analysis
│   │   └── data-table.tsx            # Interactive tables
│   │
│   ├── plugins/                      # Plugin-specific components
│   │   ├── heliobiology/
│   │   │   ├── solar-activity-chart.tsx
│   │   │   ├── mental-state-analyzer.tsx
│   │   │   └── correlation-viewer.tsx
│   │   ├── psychiatry/
│   │   │   ├── neuroimaging-viewer.tsx
│   │   │   ├── clinical-form.tsx
│   │   │   ├── diagnostic-panel.tsx
│   │   │   └── cognitive-profile.tsx
│   │   ├── physics/
│   │   │   ├── quantum-circuit.tsx
│   │   │   └── simulation-viewer.tsx
│   │   ├── chemistry/
│   │   │   ├── molecule-editor.tsx
│   │   │   └── reaction-viewer.tsx
│   │   ├── biomaterials/
│   │   │   ├── scaffold-explorer.tsx
│   │   │   └── material-properties.tsx
│   │   ├── philosophy/
│   │   │   ├── argument-flowchart.tsx
│   │   │   └── concept-map.tsx
│   │   ├── complex-systems/
│   │   │   ├── network-graph.tsx
│   │   │   └── agent-simulator.tsx
│   │   └── meta-discovery/
│   │       ├── hypothesis-generator.tsx
│   │       ├── experiment-designer.tsx
│   │       └── novelty-detector.tsx
│   │
│   ├── features/                     # Feature-specific components
│   │   ├── multi-ai/
│   │   │   ├── chat-interface.tsx
│   │   │   ├── model-selector.tsx
│   │   │   ├── comparison-view.tsx
│   │   │   └── benchmark-panel.tsx
│   │   ├── rag-plus/
│   │   │   ├── search-interface.tsx
│   │   │   ├── document-viewer.tsx
│   │   │   ├── sources-list.tsx
│   │   │   └── conversation-history.tsx
│   │   ├── knowledge-graph/
│   │   │   ├── graph-canvas.tsx
│   │   │   ├── node-inspector.tsx
│   │   │   └── relationship-editor.tsx
│   │   └── performance/
│   │       ├── jax-monitor.tsx
│   │       ├── profiler.tsx
│   │       └── metrics-dashboard.tsx
│   │
│   └── layouts/                      # Layout components
│       ├── darwin-sidebar.tsx        # Main sidebar
│       ├── top-bar.tsx               # Top navigation
│       ├── breadcrumb-nav.tsx        # Breadcrumbs
│       ├── quick-actions.tsx         # Quick action menu
│       ├── user-profile.tsx          # User menu
│       ├── settings-panel.tsx        # Settings drawer
│       ├── plugin-selector.tsx       # Plugin switcher
│       └── workspace-manager.tsx     # Workspace tabs
│
├── lib/
│   ├── api/                          # API clients
│   │   ├── darwin-client.ts          # Main API client
│   │   ├── plugins/                  # Plugin-specific clients
│   │   └── types/                    # API types
│   │
│   ├── hooks/                        # Custom React hooks
│   │   ├── use-auth.ts
│   │   ├── use-darwin-api.ts
│   │   ├── use-command-palette.ts
│   │   ├── use-notifications.ts
│   │   ├── use-theme.ts
│   │   └── use-realtime.ts
│   │
│   ├── stores/                       # Zustand stores
│   │   ├── auth-store.ts
│   │   ├── ui-store.ts
│   │   ├── plugin-store.ts
│   │   └── workspace-store.ts
│   │
│   └── utils/                        # Utilities
│       ├── cn.ts                     # Tailwind merge
│       ├── format.ts                 # Formatters
│       ├── validation.ts             # Validators
│       └── three-helpers.ts          # Three.js helpers
│
├── styles/
│   ├── globals.css                   # Tailwind v4 config
│   ├── themes/                       # Theme files
│   └── animations.css                # Framer Motion presets
│
├── public/
│   ├── icons/                        # App icons
│   ├── images/                       # Static images
│   └── models/                       # 3D models
│
└── types/
    ├── darwin.d.ts                   # Darwin types
    ├── plugins.d.ts                  # Plugin types
    └── three.d.ts                    # Three.js types
```

---

### FASE 2: UI/UX Premium (3-4 semanas)

#### 2.1 Dashboard Principal Real-Time

**Componentes:**

1. **Main Dashboard** (`app/(dashboard)/page.tsx`)
```tsx
- Real-time metrics cards (KEC, performance)
- Quick actions panel
- Recent activity feed
- System status overview
- Plugin grid/list view
```

2. **Command Palette** (`components/darwin/command-palette.tsx`)
```tsx
- ⌘K/Ctrl+K global shortcut
- Fuzzy search
- Navigation shortcuts
- Actions dispatcher
- Recent searches
- Keyboard shortcuts (g d, g p, g a)
```

3. **Notification Center** (`components/darwin/notification-center.tsx`)
```tsx
- Smart alerts aggregation
- Real-time updates
- Toast notifications
- Priority filtering
- Mark as read/unread
- Action buttons
```

4. **Trends Visualization** (`components/features/trends/`)
```tsx
- Emerging trends charts (Recharts)
- Time series analysis
- Topic clustering
- Heatmaps
- Animations (Framer Motion)
```

#### 2.2 Visualizações Científicas 3D

**Stack 3D:**
```bash
npm install three @react-three/fiber @react-three/drei
npm install @react-three/postprocessing
```

**Componentes:**

1. **Knowledge Graph 3D** (`components/visualizations/knowledge-graph-3d.tsx`)
```tsx
- React Three Fiber canvas
- Force-directed layout 3D
- Node/edge interactions
- Hover tooltips
- Click navigation
- Zoom/pan controls
- Search highlighting
```

2. **Network Analysis 3D** (`components/visualizations/network-analyzer.tsx`)
```tsx
- Complex network visualization
- Community detection colors
- Centrality metrics
- Path highlighting
- Node filtering
```

3. **Molecule Viewer 3D** (`components/visualizations/molecule-viewer-3d.tsx`)
```tsx
- PDB/MOL file parsing
- Ball-and-stick model
- Space-filling model
- Rotation/zoom controls
- Atom labeling
```

4. **Data Visualization 3D** (`components/visualizations/chart-3d.tsx`)
```tsx
- 3D scatter plots
- Surface plots
- Volume rendering
- Animations
```

#### 2.3 Multi-AI Hub Interface

**Localização:** `app/(dashboard)/multi-ai/`

**Componentes:**

1. **Chat Interface** (`components/features/multi-ai/chat-interface.tsx`)
```tsx
- Markdown rendering
- Code highlighting (Prism.js)
- LaTeX math (KaTeX)
- Streaming responses
- Message history
- Copy/share buttons
```

2. **Model Selector** (`components/features/multi-ai/model-selector.tsx`)
```tsx
- Available models list
- Provider badges (Ollama, Vertex AI, etc)
- Performance indicators
- Auto-routing toggle
- Model info tooltips
```

3. **Comparison View** (`components/features/multi-ai/comparison-view.tsx`)
```tsx
- Side-by-side chat
- Unified prompt input
- Response diff highlighting
- Performance metrics
- Quality scoring
```

4. **Benchmark Panel** (`components/features/multi-ai/benchmark-panel.tsx`)
```tsx
- Real-time benchmarks
- Latency charts
- Token usage tracking
- Cost estimation
- Model leaderboard
```

#### 2.4 RAG++ Interface

**Localização:** `app/(dashboard)/rag-plus/`

**Componentes:**

1. **Search Interface** (`components/features/rag-plus/search-interface.tsx`)
```tsx
- Advanced search bar
- Filters (domain, date, type)
- Search mode selector (semantic/keyword)
- Top-k slider
- Profile selector
```

2. **Document Viewer** (`components/features/rag-plus/document-viewer.tsx`)
```tsx
- PDF viewer (@react-pdf-viewer)
- Markdown renderer
- Code highlighting
- Image gallery
- Download button
```

3. **Sources List** (`components/features/rag-plus/sources-list.tsx`)
```tsx
- Source cards with previews
- Relevance scores
- Citations formatter
- Quick preview drawer
- Save to collection
```

4. **Conversation History** (`components/features/rag-plus/conversation-history.tsx`)
```tsx
- Search history
- Saved conversations
- Filtering/sorting
- Export options
```

---

### FASE 3: Plugin UIs (4-5 semanas)

#### 3.1 Heliobiology Plugin UI

**Localização:** `app/(plugins)/heliobiology/`

**Componentes:**

1. **Solar Activity Dashboard** (`components/plugins/heliobiology/solar-activity-chart.tsx`)
```tsx
- Real-time solar data (NOAA/NASA APIs)
- Sunspot number chart
- Solar flare timeline
- Geomagnetic index (Kp)
- Calendar heatmap
- Alert notifications
```

2. **Mental State Analyzer** (`components/plugins/heliobiology/mental-state-analyzer.tsx`)
```tsx
- Correlation graphs
- Mood tracking timeline
- Statistical analysis
- Predictive charts
- Export data button
```

3. **Correlation Viewer** (`components/plugins/heliobiology/correlation-viewer.tsx`)
```tsx
- Scatter plots (solar vs mental)
- Regression lines
- Confidence intervals
- Time lag analysis
```

#### 3.2 Psychiatry & Neuroscience Plugin UI

**Localização:** `app/(plugins)/psychiatry/`

**Componentes:**

1. **Mental Health NLP** (`components/plugins/psychiatry/nlp-analyzer.tsx`)
```tsx
- Text input area
- Sentiment analysis results
- Entity extraction (symptoms, medications)
- Risk assessment indicators
- Mental-BERT insights
```

2. **Clinical Assessments** (`components/plugins/psychiatry/clinical-form.tsx`)
```tsx
- Structured forms (PHQ-9, GAD-7, etc)
- Dynamic form builder
- Score calculator
- Progress tracking
- Report generation
```

3. **Neuroimaging Viewer** (`components/plugins/psychiatry/neuroimaging-viewer.tsx`)
```tsx
- DICOM viewer
- Multi-slice view
- Annotation tools
- Measurement tools
- Region highlighting
```

4. **Diagnostic Panel** (`components/plugins/psychiatry/diagnostic-panel.tsx`)
```tsx
- Symptoms checklist
- DSM-5 criteria matching
- Differential diagnosis
- Confidence scores
- Treatment suggestions
```

5. **Cognitive Profile** (`components/plugins/psychiatry/cognitive-profile.tsx`)
```tsx
- Cognitive test results
- Domain scores (memory, attention, etc)
- Radar chart visualization
- Normative comparisons
```

#### 3.3 Scientific Discovery Plugin UI

**Localização:** `app/(plugins)/meta-discovery/`

**Componentes:**

1. **Hypothesis Generator** (`components/plugins/meta-discovery/hypothesis-generator.tsx`)
```tsx
- Input form (domain, constraints)
- Generated hypotheses list
- Novelty scores
- Feasibility indicators
- Save/export buttons
- Cross-domain connections
```

2. **Experiment Designer** (`components/plugins/meta-discovery/experiment-designer.tsx`)
```tsx
- Wizard interface (multi-step)
- Method selection
- Parameter configuration
- Resource estimation
- Protocol generation
- Timeline planner
```

3. **Research Synthesizer** (`components/plugins/meta-discovery/research-synthesizer.tsx`)
```tsx
- Real-time synthesis view
- Source aggregation
- Key findings extraction
- Contradiction detection
- Gap analysis
```

4. **Novelty Detector** (`components/plugins/meta-discovery/novelty-detector.tsx`)
```tsx
- Novelty score meter
- Similar work comparison
- Innovation indicators
- Patent landscape
```

#### 3.4 Physics, Chemistry & Biomaterials UIs

**Localização:** `app/(plugins)/physics/`, `/chemistry/`, `/biomaterials/`

**Componentes:**

1. **Quantum Circuit Designer** (`components/plugins/physics/quantum-circuit.tsx`)
```tsx
- Circuit builder (drag-drop gates)
- Qubit visualization
- State vector display
- Measurement results
- Export to Qiskit/Cirq
```

2. **Molecular Structure Viewer** (`components/plugins/chemistry/molecule-editor.tsx`)
```tsx
- 3D molecule viewer (Three.js)
- Atom manipulation
- Bond editing
- Property calculator
- Export to various formats (PDB, MOL, etc)
```

3. **Scaffold Explorer** (`components/plugins/biomaterials/scaffold-explorer.tsx`)
```tsx
- 3D scaffold visualization
- Porosity analysis
- Mechanical properties display
- Biocompatibility scores
- Manufacturing parameters
```

4. **Material Properties Analyzer** (`components/plugins/biomaterials/material-properties.tsx`)
```tsx
- Property charts
- Comparison tables
- Parameter optimization
- Prediction models
```

#### 3.5 Philosophy & Complex Systems UIs

**Localização:** `app/(plugins)/philosophy/`, `/complex-systems/`

**Componentes:**

1. **Argument Flowchart** (`components/plugins/philosophy/argument-flowchart.tsx`)
```tsx
- Interactive flowchart (React Flow)
- Premise/conclusion nodes
- Validity checking
- Fallacy detection
- Export diagram
```

2. **Concept Map** (`components/plugins/philosophy/concept-map.tsx`)
```tsx
- Concept nodes with relationships
- Hierarchical layout
- Search/filter
- Collaborative editing
```

3. **Network Graph** (`components/plugins/complex-systems/network-graph.tsx`)
```tsx
- Interactive network (sigma.js or React Flow)
- Community detection
- Centrality metrics
- Dynamic layout algorithms
- Node/edge filtering
```

4. **Agent Simulator** (`components/plugins/complex-systems/agent-simulator.tsx`)
```tsx
- Agent-based model visualization
- Parameter controls
- Time controls (play/pause/reset)
- Statistics panel
- Export simulation data
```

---

### FASE 4: Performance & Features (2-3 semanas)

#### 4.1 Ultra-Performance JAX Monitor

**Localização:** `app/(dashboard)/performance/`

**Componentes:**

1. **JAX Dashboard** (`components/features/performance/jax-monitor.tsx`)
```tsx
- Real-time performance metrics
- JIT compilation status
- Operation profiling table
- Memory usage charts
- GPU utilization
- Benchmark history
```

2. **Profiler** (`components/features/performance/profiler.tsx`)
```tsx
- Flamegraph visualization
- Call stack analysis
- Time distribution
- Bottleneck detection
```

3. **Metrics Dashboard** (`components/features/performance/metrics-dashboard.tsx`)
```tsx
- Key metrics cards
- Historical trends
- Comparison charts
- Export reports
```

#### 4.2 Data Pipeline Dashboard

**Localização:** `app/(dashboard)/data-pipeline/`

**Componentes:**

1. **Pipeline Status** (`components/features/data-pipeline/pipeline-status.tsx`)
```tsx
- Pipeline stages visualization
- Progress bars per stage
- Status indicators (running/complete/error)
- Log viewer
- Re-run controls
```

2. **Throughput Metrics** (`components/features/data-pipeline/throughput-metrics.tsx`)
```tsx
- Real-time throughput chart
- Batch processing stats
- Queue length
- ETA calculator
```

3. **Error Handler** (`components/features/data-pipeline/error-handler.tsx`)
```tsx
- Error list
- Error details
- Stack traces
- Retry button
- Bulk actions
```

#### 4.3 Export & Integration

**Localização:** `app/(dashboard)/export/`, `/integrations/`

**Componentes:**

1. **Export Tools** (`components/features/export/export-tools.tsx`)
```tsx
- Format selector (JSON, CSV, PDF, etc)
- Data selection
- Template chooser
- Download button
- Schedule exports
```

2. **Custom GPT Panel** (`components/features/integrations/custom-gpt-panel.tsx`)
```tsx
- ChatGPT Actions config
- OAuth setup
- API key management
- Test connection button
```

3. **MCP Config** (`components/features/integrations/mcp-config.tsx`)
```tsx
- Claude Desktop settings
- MCP server status
- Connection test
- Logs viewer
```

#### 4.4 Admin & Monitoring

**Localização:** `app/(dashboard)/admin/`, `/monitoring/`

**Componentes:**

1. **User Management** (`components/features/admin/user-management.tsx`)
```tsx
- User list/table
- Add/edit/delete users
- Role assignment
- Permission management
```

2. **API Keys** (`components/features/admin/api-keys.tsx`)
```tsx
- Key list
- Generate new key
- Revoke key
- Usage statistics
```

3. **System Health** (`components/features/monitoring/system-health.tsx`)
```tsx
- Component status grid
- Health check results
- Error logs
- Uptime monitoring
```

4. **Usage Analytics** (`components/features/monitoring/usage-analytics.tsx`)
```tsx
- Request volume charts
- Endpoint popularity
- User activity
- Resource consumption
```

---

### FASE 5: Polish & Deployment (2 semanas)

#### 5.1 Animações & Micro-interações

**Framer Motion Presets:**

```tsx
// styles/animations.css
export const animations = {
  fadeIn: {
    initial: { opacity: 0 },
    animate: { opacity: 1 },
    exit: { opacity: 0 },
  },
  slideUp: {
    initial: { y: 20, opacity: 0 },
    animate: { y: 0, opacity: 1 },
    exit: { y: -20, opacity: 0 },
  },
  scaleIn: {
    initial: { scale: 0.9, opacity: 0 },
    animate: { scale: 1, opacity: 1 },
    exit: { scale: 0.9, opacity: 0 },
  },
  // ... more presets
}
```

**Implementações:**
- [ ] Page transitions (Framer Motion)
- [ ] Component animations (hover, focus, active)
- [ ] Chart animations (enter/exit)
- [ ] Loading skeletons (shimmer effect)
- [ ] Gesture interactions (swipe, pinch)
- [ ] Scroll animations (parallax, reveal)

#### 5.2 Acessibilidade & SEO

**Checklist WCAG 2.1 AA:**
- [ ] Keyboard navigation completa (Tab, Enter, Esc)
- [ ] Focus indicators visíveis
- [ ] ARIA labels em todos os interactivos
- [ ] Alt text em imagens
- [ ] Contrast ratio mínimo 4.5:1
- [ ] Headings hierárquicos (h1 → h6)
- [ ] Form labels associados
- [ ] Error messages descritivos
- [ ] Screen reader support
- [ ] Skip navigation links

**SEO:**
- [ ] Meta tags (title, description)
- [ ] Open Graph tags
- [ ] Twitter Cards
- [ ] Structured data (JSON-LD)
- [ ] Sitemap.xml
- [ ] Robots.txt
- [ ] Canonical URLs

**Mobile Responsive:**
- [ ] Breakpoints Tailwind (sm, md, lg, xl, 2xl)
- [ ] Touch-friendly targets (min 44x44px)
- [ ] Mobile navigation (drawer/hamburger)
- [ ] Responsive images (srcset)
- [ ] Responsive typography

#### 5.3 Testing & CI/CD

**Unit Tests (Vitest):**
```bash
npm install -D vitest @testing-library/react @testing-library/jest-dom
```

```tsx
// Example test
import { render, screen } from '@testing-library/react'
import { Button } from '@/components/ui/button'

test('Button renders correctly', () => {
  render(<Button>Click me</Button>)
  expect(screen.getByText('Click me')).toBeInTheDocument()
})
```

**E2E Tests (Playwright):**
```bash
npm install -D @playwright/test
```

```tsx
// Example E2E test
import { test, expect } from '@playwright/test'

test('Login flow', async ({ page }) => {
  await page.goto('http://localhost:3000/login')
  await page.fill('[name="username"]', 'testuser')
  await page.fill('[name="password"]', 'password123')
  await page.click('[type="submit"]')
  await expect(page).toHaveURL('http://localhost:3000/dashboard')
})
```

**Visual Regression (Chromatic):**
```bash
npm install -D chromatic
```

**CI/CD Pipeline (GitHub Actions):**
```yaml
# .github/workflows/ci.yml
name: CI/CD

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
        with:
          node-version: '20'
      - run: npm ci
      - run: npm run lint
      - run: npm run test
      - run: npm run build

  playwright:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
        with:
          node-version: '20'
      - run: npm ci
      - run: npx playwright install --with-deps
      - run: npm run test:e2e

  deploy:
    needs: [test, playwright]
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    steps:
      - uses: actions/checkout@v3
      - run: npm ci
      - run: npm run build
      - run: npm run deploy
```

**Docker Deployment:**
```dockerfile
# Dockerfile
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM node:20-alpine AS runner
WORKDIR /app
ENV NODE_ENV production
COPY --from=builder /app/public ./public
COPY --from=builder /app/.next/standalone ./
COPY --from=builder /app/.next/static ./.next/static
EXPOSE 3000
CMD ["node", "server.js"]
```

#### 5.4 Documentation

**Storybook:**
```bash
npm install -D @storybook/react @storybook/addon-essentials
npx storybook init
```

**Component Stories:**
```tsx
// Button.stories.tsx
import type { Meta, StoryObj } from '@storybook/react'
import { Button } from './button'

const meta: Meta<typeof Button> = {
  title: 'UI/Button',
  component: Button,
  tags: ['autodocs'],
}

export default meta
type Story = StoryObj<typeof Button>

export const Primary: Story = {
  args: {
    variant: 'default',
    children: 'Button',
  },
}
```

**User Guide:**
- [ ] Getting started guide
- [ ] Feature walkthrough
- [ ] Video tutorials (Loom/YouTube)
- [ ] FAQ section
- [ ] Troubleshooting guide

**Developer Documentation:**
- [ ] Setup instructions
- [ ] Architecture overview
- [ ] API documentation
- [ ] Component library docs
- [ ] Contributing guide

---

## 📦 COMPONENTES PRINCIPAIS A CRIAR (60+ TOTAL)

### Core UI Components (20+)

1. **CommandPalette** - Global search and navigation (⌘K)
2. **NotificationCenter** - Toast notifications and alerts center
3. **ThemeSwitcher** - Dark/light mode toggle with smooth transition
4. **DataTable** - Interactive sortable/filterable table
5. **Chart3D** - 3D charts with Three.js
6. **GraphVisualization** - Network graph with zoom/pan
7. **ModelSelector** - AI model selection dropdown
8. **ChatInterface** - Chat UI with markdown/code support
9. **CodeEditor** - Monaco editor integration
10. **FileUploader** - Drag-drop file upload with progress
11. **ProgressTracker** - Multi-step progress indicator
12. **StatusBadge** - Status pills with animations
13. **FilterPanel** - Advanced filtering sidebar
14. **SearchBar** - Global search with autocomplete
15. **DateRangePicker** - Date range selection
16. **LoadingSkeleton** - Shimmer loading placeholder
17. **EmptyState** - Empty state illustrations
18. **ErrorBoundary** - Error fallback UI
19. **ConfirmDialog** - Confirmation modal
20. **Tooltip** - Enhanced tooltip with rich content

### Plugin-Specific Components (30+)

#### Heliobiology (3):
1. **SolarActivityChart** - Real-time solar data visualization
2. **MentalStateAnalyzer** - Correlation analysis interface
3. **CorrelationViewer** - Statistical correlation plots

#### Psychiatry & Neuroscience (5):
4. **NeuroimagingViewer** - DICOM/NIfTI viewer
5. **ClinicalForm** - Dynamic clinical assessment forms
6. **DiagnosticPanel** - DSM-5 criteria matching interface
7. **CognitiveProfile** - Cognitive domain radar chart
8. **MentalNLPAnalyzer** - Text analysis with Mental-BERT

#### Physics (2):
9. **QuantumCircuit** - Quantum circuit builder
10. **SimulationViewer** - Physics simulation player

#### Chemistry (2):
11. **MoleculeEditor** - 3D molecular structure editor
12. **ReactionViewer** - Chemical reaction visualization

#### Biomaterials (2):
13. **ScaffoldExplorer** - 3D scaffold viewer
14. **MaterialProperties** - Property analyzer dashboard

#### Philosophy (2):
15. **ArgumentFlowchart** - Logical argument visualization
16. **ConceptMap** - Philosophy concept mapper

#### Complex Systems (2):
17. **NetworkGraph** - Complex network analysis
18. **AgentSimulator** - Agent-based model viewer

#### Meta-Discovery (4):
19. **HypothesisGenerator** - Hypothesis generation interface
20. **ExperimentDesigner** - Experiment design wizard
21. **ResearchSsynthesizer** - Research synthesis dashboard
22. **NoveltyDetector** - Novelty score visualizer

#### Internal Medicine (2):
23. **ClinicalAnalyzer** - Clinical data analyzer
24. **BiomarkerInterpreter** - Biomarker interpretation dashboard

#### Other (6):
25. **KnowledgeGraph3D** - 3D knowledge graph viewer
26. **NetworkAnalyzer** - Network topology analyzer
27. **MultiAIComparison** - Side-by-side AI comparison
28. **RAGSearchInterface** - Advanced RAG search
29. **DocumentViewer** - PDF/markdown viewer
30. **SourcesList** - Research sources list with citations

### Layout & Navigation Components (10+)

1. **DarwinSidebar** - Main sidebar with plugin navigation
2. **TopBar** - Top navigation bar with breadcrumbs
3. **BreadcrumbNav** - Hierarchical breadcrumb navigation
4. **QuickActions** - Quick action floating menu
5. **UserProfile** - User profile dropdown menu
6. **SettingsPanel** - Settings drawer/modal
7. **PluginSelector** - Plugin switcher with search
8. **WorkspaceManager** - Workspace tabs manager
9. **Footer** - Footer with links and status
10. **MobileNav** - Mobile hamburger menu

---

## 🎨 DESIGN SYSTEM COMPLETO

### Colors (oklch)

```css
/* Primary Palette */
--color-darwin-primary: oklch(65% 0.25 270);        /* Purple */
--color-darwin-primary-light: oklch(75% 0.20 270);  /* Light Purple */
--color-darwin-primary-dark: oklch(55% 0.30 270);   /* Dark Purple */

/* Secondary Palette */
--color-darwin-secondary: oklch(75% 0.15 200);      /* Blue */
--color-darwin-secondary-light: oklch(85% 0.10 200);
--color-darwin-secondary-dark: oklch(65% 0.20 200);

/* Accent */
--color-darwin-accent: oklch(70% 0.20 150);         /* Cyan */
--color-darwin-accent-light: oklch(80% 0.15 150);
--color-darwin-accent-dark: oklch(60% 0.25 150);

/* Semantic Colors */
--color-darwin-success: oklch(70% 0.18 145);        /* Green */
--color-darwin-warning: oklch(75% 0.20 85);         /* Orange */
--color-darwin-error: oklch(65% 0.25 25);           /* Red */
--color-darwin-info: oklch(70% 0.20 250);           /* Blue */

/* Neutrals (Dark Theme) */
--color-darwin-bg: oklch(15% 0.02 270);             /* Background */
--color-darwin-surface: oklch(20% 0.03 270);        /* Surface */
--color-darwin-border: oklch(30% 0.04 270);         /* Border */
--color-darwin-text: oklch(90% 0.02 270);           /* Text */
--color-darwin-text-muted: oklch(70% 0.03 270);     /* Muted text */

/* Glass Effects */
--glass-bg: oklch(20% 0.02 270 / 0.05);
--glass-border: oklch(80% 0.05 270 / 0.1);
--glass-blur: 12px;
--glass-shadow: 0 8px 32px oklch(0% 0 0 / 0.15);

/* Gradients */
--gradient-primary: linear-gradient(135deg,
  oklch(65% 0.25 270),
  oklch(70% 0.20 250));

--gradient-secondary: linear-gradient(135deg,
  oklch(75% 0.15 200),
  oklch(70% 0.20 150));

--gradient-accent: linear-gradient(135deg,
  oklch(70% 0.20 150),
  oklch(75% 0.18 120));

--gradient-glow: radial-gradient(circle at center,
  oklch(65% 0.25 270 / 0.3),
  transparent 70%);
```

### Typography

```css
/* Font Families */
--font-display: 'Inter Display', system-ui, sans-serif;
--font-body: 'Inter', system-ui, sans-serif;
--font-mono: 'JetBrains Mono', 'Fira Code', monospace;

/* Font Sizes */
--text-xs: 0.75rem;      /* 12px */
--text-sm: 0.875rem;     /* 14px */
--text-base: 1rem;       /* 16px */
--text-lg: 1.125rem;     /* 18px */
--text-xl: 1.25rem;      /* 20px */
--text-2xl: 1.5rem;      /* 24px */
--text-3xl: 1.875rem;    /* 30px */
--text-4xl: 2.25rem;     /* 36px */
--text-5xl: 3rem;        /* 48px */

/* Font Weights */
--font-normal: 400;
--font-medium: 500;
--font-semibold: 600;
--font-bold: 700;

/* Line Heights */
--leading-tight: 1.25;
--leading-normal: 1.5;
--leading-relaxed: 1.75;
```

### Spacing

```css
/* Tailwind default scale */
--spacing-0: 0;
--spacing-1: 0.25rem;    /* 4px */
--spacing-2: 0.5rem;     /* 8px */
--spacing-3: 0.75rem;    /* 12px */
--spacing-4: 1rem;       /* 16px */
--spacing-5: 1.25rem;    /* 20px */
--spacing-6: 1.5rem;     /* 24px */
--spacing-8: 2rem;       /* 32px */
--spacing-10: 2.5rem;    /* 40px */
--spacing-12: 3rem;      /* 48px */
--spacing-16: 4rem;      /* 64px */
--spacing-20: 5rem;      /* 80px */
--spacing-24: 6rem;      /* 96px */
```

### Border Radius

```css
--radius-sm: 0.25rem;    /* 4px */
--radius: 0.5rem;        /* 8px */
--radius-md: 0.75rem;    /* 12px */
--radius-lg: 1rem;       /* 16px */
--radius-xl: 1.5rem;     /* 24px */
--radius-full: 9999px;   /* Circle */
```

### Shadows

```css
--shadow-sm: 0 1px 2px oklch(0% 0 0 / 0.05);
--shadow: 0 1px 3px oklch(0% 0 0 / 0.1),
          0 1px 2px oklch(0% 0 0 / 0.06);
--shadow-md: 0 4px 6px oklch(0% 0 0 / 0.07),
             0 2px 4px oklch(0% 0 0 / 0.06);
--shadow-lg: 0 10px 15px oklch(0% 0 0 / 0.1),
             0 4px 6px oklch(0% 0 0 / 0.05);
--shadow-xl: 0 20px 25px oklch(0% 0 0 / 0.1),
             0 10px 10px oklch(0% 0 0 / 0.04);
--shadow-2xl: 0 25px 50px oklch(0% 0 0 / 0.25);
```

### Animations

```css
/* Durations */
--duration-fast: 150ms;
--duration-base: 300ms;
--duration-slow: 500ms;

/* Easings */
--ease-in: cubic-bezier(0.4, 0, 1, 1);
--ease-out: cubic-bezier(0, 0, 0.2, 1);
--ease-in-out: cubic-bezier(0.4, 0, 0.2, 1);
--ease-bounce: cubic-bezier(0.68, -0.55, 0.265, 1.55);
```

---

## 📈 MÉTRICAS DE SUCESSO

### Performance Targets

- ⚡ **First Contentful Paint (FCP)**: < 1.0s
- 🎯 **Time to Interactive (TTI)**: < 2.0s
- 📊 **Largest Contentful Paint (LCP)**: < 2.5s
- 🔄 **Cumulative Layout Shift (CLS)**: < 0.1
- ⏱️ **First Input Delay (FID)**: < 100ms
- 📦 **Total Bundle Size**: < 200KB (gzipped)
- 🔥 **Lighthouse Score**: > 95/100

### Quality Targets

- ♿ **Accessibility Score**: 100/100 (WCAG 2.1 AA)
- 📱 **Mobile Responsive**: 100% (all breakpoints)
- 🧪 **Test Coverage**: > 80%
- 🎨 **Design System**: 100% complete
- 📚 **Documentation**: 100% of components
- 🌐 **i18n Ready**: Yes (pt-BR/en structure)

### User Experience Targets

- ⌨️ **Keyboard Navigation**: 100% accessible
- 🖱️ **Mouse Navigation**: Smooth interactions
- 👆 **Touch Navigation**: Mobile-optimized
- 🎭 **Animations**: < 60fps (smooth)
- 📊 **Data Visualization**: Interactive + responsive
- 🔍 **Search**: < 200ms response time
- 💬 **Chat**: Streaming responses
- 📱 **Mobile UX**: Native-like experience

---

## ⏱️ CRONOGRAMA DETALHADO (13-16 SEMANAS)

### Sprint 1 (Semana 1-2): Stack Upgrade + Design System
**Objetivos:**
- Upgrade Next.js 15.5, React 19, Tailwind v4
- Criar design system Darwin
- Configurar Turbopack
- Setup inicial do projeto

**Entregáveis:**
- ✅ Next.js 15.5 funcionando
- ✅ Tailwind v4 configurado (oklch colors)
- ✅ Design tokens definidos
- ✅ Storybook setup
- ✅ CI/CD pipeline básico

### Sprint 2 (Semana 3-4): Dashboard Principal
**Objetivos:**
- Dashboard real-time
- Command palette
- Notification center
- System health monitor

**Entregáveis:**
- ✅ Dashboard principal funcional
- ✅ Command palette (⌘K)
- ✅ Notification system
- ✅ Real-time updates

### Sprint 3 (Semana 5-6): Visualizações 3D
**Objetivos:**
- Knowledge Graph 3D
- Network analysis 3D
- Chart components 3D
- React Three Fiber setup

**Entregáveis:**
- ✅ Knowledge Graph 3D interativo
- ✅ Network visualizations
- ✅ 3D chart library
- ✅ Performance otimizada

### Sprint 4 (Semana 7-8): Multi-AI & RAG++
**Objetivos:**
- Multi-AI chat interface
- Model comparison
- RAG++ search interface
- Document viewer

**Entregáveis:**
- ✅ Chat interface funcional
- ✅ Model selector
- ✅ RAG++ advanced search
- ✅ PDF viewer integrado

### Sprint 5-6 (Semana 9-12): Plugin UIs (Paralelo)
**Objetivos:**
- Heliobiology UI
- Psychiatry UI
- Physics/Chemistry/Biomaterials UIs
- Philosophy/Complex Systems UIs
- Meta-Discovery UI

**Entregáveis:**
- ✅ 10+ plugin UIs completos
- ✅ 30+ componentes especializados
- ✅ Integração com backend
- ✅ Testes unitários

### Sprint 7 (Semana 13-14): Performance & Features
**Objetivos:**
- JAX Performance Monitor
- Data Pipeline Dashboard
- Export tools
- Admin panel
- Monitoring dashboard

**Entregáveis:**
- ✅ Performance monitor funcional
- ✅ Pipeline dashboard
- ✅ Export functionality
- ✅ Admin tools

### Sprint 8 (Semana 15-16): Polish & Deploy
**Objetivos:**
- Animações Framer Motion
- Accessibility audit
- Mobile responsive
- Testing (unit + E2E)
- Documentation
- Production deployment

**Entregáveis:**
- ✅ Animações polidas
- ✅ WCAG 2.1 AA compliance
- ✅ 80%+ test coverage
- ✅ Complete documentation
- ✅ Production-ready build
- ✅ Deployed to production

---

## 💡 DIFERENCIAIS COMPETITIVOS

### 1. Único no Mercado
**10+ Domínios Científicos Integrados:**
- Nenhuma outra plataforma oferece Heliobiology + Psychiatry + Physics + Chemistry + Biomaterials + Philosophy + Complex Systems + Meta-Discovery em uma única interface
- Plugin system extensível para adicionar novos domínios
- Cross-domain research capability

### 2. Design Premiado 2024/2025
**Baseado em Award-Winning Trends:**
- Minimalism + Data Storytelling (A' Design Award)
- Glass Morphism (UX Design Awards 2024)
- Dark Mode First (Scientific Platform Standard)
- 3D Interactive Visualizations (Awwwards)
- AI-Native Interface Design

### 3. Performance Brutal
**Next.js 15 + Tailwind v4 + Turbopack:**
- 100x faster incremental builds
- 5x faster full builds
- < 1s First Contentful Paint
- < 200KB bundle size (gzipped)
- Server Components optimization
- Edge Runtime support

### 4. Visualizações 3D Científicas
**React Three Fiber + Framer Motion 3D:**
- Knowledge graphs em 3D navegáveis
- Molecular structures interativas
- Network topology em 3D
- Quantum circuits visualizations
- Physics simulations
- Brain imaging 3D

### 5. AI-Native Multi-Model
**Multi-AI Hub com Comparação Real-time:**
- Ollama (local models)
- Vertex AI (Google)
- OpenAI (optional)
- Anthropic Claude (optional)
- Side-by-side comparison
- Auto-routing inteligente
- Performance benchmarks

### 6. Data Storytelling Avançado
**Dashboards que Contam Histórias:**
- Interactive narratives
- Guided explorations
- Progressive disclosure
- Context-aware insights
- Animated transitions
- Responsive design

### 7. Plugin Architecture
**Extensível e Modular:**
- Hot-reload de plugins
- Isolamento de dependências
- API padronizada
- UI components reusáveis
- Auto-discovery
- Version management

### 8. Developer Experience
**DX de Primeira Classe:**
- TypeScript strict mode
- Auto-completion total
- Component library (Storybook)
- Hot Module Replacement
- Error boundaries
- DevTools integration

---

## 🚀 PRÓXIMOS PASSOS IMEDIATOS

### Semana 1 - Setup Inicial

**Dia 1-2: Upgrade Stack**
```bash
# Backup do projeto atual
git checkout -b feat/frontend-upgrade-2025

# Upgrade dependencies
npm install next@15.5 react@19 react-dom@19
npm install tailwindcss@4 @tailwindcss/postcss@4
npm install typescript@latest @types/react@latest @types/react-dom@latest

# Install new dependencies
npm install three @react-three/fiber @react-three/drei
npm install framer-motion@latest
npm install zustand@latest
npm install @tanstack/react-query@latest

# Dev dependencies
npm install -D vitest @testing-library/react @testing-library/jest-dom
npm install -D @playwright/test
npm install -D @storybook/react @storybook/addon-essentials
```

**Dia 3-4: Configuração**
- [ ] Converter para App Router (se necessário)
- [ ] Configurar Turbopack
- [ ] Migrar Tailwind config para CSS
- [ ] Setup Storybook
- [ ] Configurar CI/CD

**Dia 5: Design System**
- [ ] Criar design tokens (colors, typography, spacing)
- [ ] Configurar oklch colors
- [ ] Criar glass morphism styles
- [ ] Setup theme provider

### Semana 2 - Design System

**Dia 1-3: Core UI Components**
- [ ] Atualizar shadcn/ui components
- [ ] Criar componentes Darwin customizados
- [ ] Documentar no Storybook
- [ ] Testes unitários

**Dia 4-5: Layouts**
- [ ] Criar layouts base
- [ ] Sidebar navigation
- [ ] Top bar
- [ ] Mobile navigation

---

## 📞 CONTATO E SUPORTE

**Documentação Online:**
- GitHub: `/docs/`
- Storybook: `http://localhost:6006`
- API Docs: `http://localhost:8091/docs`

**Changelog:**
- Versão será mantida em `CHANGELOG.md`
- Semantic versioning (semver.org)

**Issues & Feedback:**
- GitHub Issues para bugs
- GitHub Discussions para features
- Email para suporte urgente

---

## 📝 NOTAS FINAIS

**Este plano foi criado em:** 2025-10-12
**Última atualização:** 2025-10-12
**Versão:** 1.0

**Equipe:**
- Claude Code (AI Assistant)
- Agourakis (Product Owner)

**Status:** ✅ APROVADO PARA EXECUÇÃO

**Importante:**
- Este é um plano vivo e será atualizado conforme necessário
- Prioridades podem mudar baseado em feedback
- Performance é crítica - sempre medir
- Accessibility é não-negociável
- Testes são obrigatórios
- Documentação é parte do trabalho

**Lembre-se:**
> "Design is not just what it looks like and feels like. Design is how it works."
> — Steve Jobs

**Vamos construir algo incrível! 🚀**
