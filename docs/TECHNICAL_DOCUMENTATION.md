# PBPK System Technical Documentation

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [System Components](#system-components)
3. [Database Schema](#database-schema)
4. [API Architecture](#api-architecture)
5. [Frontend Architecture](#frontend-architecture)
6. [Machine Learning Models](#machine-learning-models)
7. [WebSocket Implementation](#websocket-implementation)
8. [Security Implementation](#security-implementation)
9. [Performance Optimization](#performance-optimization)
10. [Deployment Guide](#deployment-guide)
11. [Monitoring and Logging](#monitoring-and-logging)
12. [Development Guidelines](#development-guidelines)

---

## Architecture Overview

### System Architecture

The PBPK System follows a modern microservices architecture with the following components:

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend       │    │   Database      │
│   (Next.js)     │◄──►│   (FastAPI)     │◄──►│   (SQLite)      │
│   Port: 3000    │    │   Port: 8091    │    │   Local File    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   WebSocket     │    │   ML Models     │    │   External      │
│   Real-time     │    │   (PyTorch)     │    │   APIs          │
│   Updates       │    │   GNN/Transformer│   │   DrugBank, etc │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### Technology Stack

**Backend:**
- **Framework**: FastAPI 0.104+
- **Language**: Python 3.11+
- **Database**: SQLite 3.40+
- **ML Framework**: PyTorch 2.0+, PyTorch Geometric
- **WebSocket**: FastAPI WebSocket support
- **Validation**: Pydantic 2.0+
- **Chemistry**: RDKit 2023.3+

**Frontend:**
- **Framework**: Next.js 15.0+
- **Language**: TypeScript 5.0+
- **Styling**: TailwindCSS 4.0+
- **UI Components**: Shadcn/ui
- **Animations**: Framer Motion
- **Visualization**: Plotly, D3.js, Three.js
- **State Management**: React Hooks

**Infrastructure:**
- **Containerization**: Docker, Docker Compose
- **Orchestration**: Kubernetes (planned)
- **Monitoring**: Custom health checks
- **Logging**: Python logging, structured logs

---

## System Components

### Backend Components

#### 1. Core Application (`app/main.py`)

```python
# Main FastAPI application
from fastapi import FastAPI
from app.routers import pbpk, statistics, websocket
from app.plugins import load_plugins

app = FastAPI(
    title="PBPK System API",
    version="1.0.0",
    description="Physiologically-Based Pharmacokinetic System"
)

# Load core routers
app.include_router(pbpk.router, prefix="/api/v1/pbpk")
app.include_router(statistics.router, prefix="/api/v1/statistics")
app.include_router(websocket.router, prefix="/ws")

# Load plugins
load_plugins(app)
```

#### 2. PBPK Engine (`app/services/pbpk_engine.py`)

```python
class PBPKEngine:
    """Core PBPK simulation engine"""
    
    def __init__(self):
        self.compartments = self._initialize_compartments()
        self.solver = self._initialize_solver()
    
    def simulate(self, drug: Drug, regimen: DosingRegimen) -> SimulationResult:
        """Run PBPK simulation"""
        # Implementation details...
```

#### 3. Plugin System (`app/plugins/base.py`)

```python
class DarwinPlugin:
    """Base class for all plugins"""
    
    def __init__(self):
        self.router = APIRouter()
        self.services = {}
    
    def get_metadata(self) -> PluginMetadata:
        """Return plugin metadata"""
        pass
    
    def initialize_services(self):
        """Initialize plugin services"""
        pass
```

### Frontend Components

#### 1. Main Layout (`src/app/layout.tsx`)

```typescript
export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body className={geistSans.className}>
        <ThemeProvider>
          <WebSocketProvider>
            {children}
          </WebSocketProvider>
        </ThemeProvider>
      </body>
    </html>
  )
}
```

#### 2. PBPK Simulator (`src/app/pbpk/page.tsx`)

```typescript
export default function PBPKSimulator() {
  const [simulation, setSimulation] = useState<Simulation | null>(null)
  const [isRunning, setIsRunning] = useState(false)
  
  const startSimulation = async (params: SimulationParams) => {
    // Implementation details...
  }
  
  return (
    <div className="pbpk-simulator">
      <DrugInput onDrugSelect={handleDrugSelect} />
      <DosingRegimen onRegimenChange={handleRegimenChange} />
      <SimulationControls onStart={startSimulation} />
      <CompartmentVisualization simulation={simulation} />
    </div>
  )
}
```

#### 3. WebSocket Client (`src/hooks/useWebSocket.ts`)

```typescript
export function useWebSocket(url: string) {
  const [socket, setSocket] = useState<WebSocket | null>(null)
  const [isConnected, setIsConnected] = useState(false)
  
  useEffect(() => {
    const ws = new WebSocket(url)
    
    ws.onopen = () => setIsConnected(true)
    ws.onclose = () => setIsConnected(false)
    ws.onmessage = (event) => {
      const data = JSON.parse(event.data)
      // Handle message...
    }
    
    setSocket(ws)
    return () => ws.close()
  }, [url])
  
  return { socket, isConnected }
}
```

---

## Database Schema

### SQLite Database Structure

#### 1. Compounds Table

```sql
CREATE TABLE compounds (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    smiles TEXT NOT NULL,
    molecular_weight REAL NOT NULL,
    logp REAL NOT NULL,
    tpsa REAL NOT NULL,
    hbd INTEGER NOT NULL,
    hba INTEGER NOT NULL,
    rotatable_bonds INTEGER NOT NULL,
    aromatic_rings INTEGER NOT NULL,
    formal_charge INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### 2. PK Parameters Table

```sql
CREATE TABLE pk_parameters (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    compound_id INTEGER NOT NULL,
    parameter_name TEXT NOT NULL,
    parameter_value REAL NOT NULL,
    parameter_unit TEXT NOT NULL,
    source TEXT,
    confidence_score REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (compound_id) REFERENCES compounds(id)
);
```

#### 3. Toxicity Data Table

```sql
CREATE TABLE toxicity_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    compound_id INTEGER NOT NULL,
    endpoint TEXT NOT NULL,
    value REAL NOT NULL,
    unit TEXT NOT NULL,
    species TEXT,
    route TEXT,
    duration TEXT,
    source TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (compound_id) REFERENCES compounds(id)
);
```

#### 4. Quantum Parameters Table

```sql
CREATE TABLE quantum_parameters (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    compound_id INTEGER NOT NULL,
    homo_energy REAL,
    lumo_energy REAL,
    ionization_potential REAL,
    electron_affinity REAL,
    chemical_hardness REAL,
    electrophilicity REAL,
    dipole_moment REAL,
    polarizability REAL,
    method TEXT,
    basis_set TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (compound_id) REFERENCES compounds(id)
);
```

### Database Relationships

```
compounds (1) ──→ (N) pk_parameters
compounds (1) ──→ (N) toxicity_data
compounds (1) ──→ (N) quantum_parameters
```

---

## API Architecture

### RESTful API Design

#### 1. Endpoint Structure

```
/api/v1/
├── health                    # System health
├── pbpk/                     # PBPK simulation
│   ├── simulate             # Run simulation
│   └── validate             # Validate model
├── plugins/                  # Plugin endpoints
│   ├── chemistry/           # Chemistry plugin
│   │   ├── compounds/       # Compound management
│   │   ├── ddi/            # DDI prediction
│   │   ├── metabolites/    # Metabolite analysis
│   │   └── ml/             # ML models
│   ├── psychiatry/          # Psychiatry plugin
│   ├── internal_medicine/   # Internal medicine plugin
│   ├── heliobiology/        # Heliobiology plugin
│   └── complex_systems/     # Complex systems plugin
├── statistics/               # Statistical analysis
└── websocket/               # WebSocket endpoints
```

#### 2. Request/Response Format

**Standard Request Format:**
```json
{
  "data": {
    "field1": "value1",
    "field2": "value2"
  },
  "metadata": {
    "timestamp": "2024-01-15T10:30:00Z",
    "request_id": "req_123456789"
  }
}
```

**Standard Response Format:**
```json
{
  "success": true,
  "data": {
    "result": "value"
  },
  "metadata": {
    "timestamp": "2024-01-15T10:30:00Z",
    "processing_time": 0.123,
    "request_id": "req_123456789"
  }
}
```

#### 3. Error Handling

**Error Response Format:**
```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid input data",
    "details": {
      "field": "smiles",
      "issue": "Invalid SMILES format"
    }
  },
  "metadata": {
    "timestamp": "2024-01-15T10:30:00Z",
    "request_id": "req_123456789"
  }
}
```

### WebSocket API

#### 1. Connection Management

```python
class WebSocketManager:
    def __init__(self):
        self.connections: Dict[str, WebSocket] = {}
        self.rooms: Dict[str, Set[str]] = {}
    
    async def connect(self, websocket: WebSocket, client_id: str):
        """Handle new WebSocket connection"""
        await websocket.accept()
        self.connections[client_id] = websocket
    
    async def disconnect(self, client_id: str):
        """Handle WebSocket disconnection"""
        if client_id in self.connections:
            del self.connections[client_id]
```

#### 2. Message Types

```typescript
interface WebSocketMessage {
  type: 'simulation_update' | 'dashboard_update' | 'notification'
  data: any
  timestamp: string
  client_id?: string
}
```

---

## Frontend Architecture

### Component Structure

```
src/
├── app/                      # Next.js app directory
│   ├── layout.tsx           # Root layout
│   ├── page.tsx             # Home page
│   ├── dashboard/           # Dashboard pages
│   ├── pbpk/                # PBPK simulator
│   └── [plugin]/            # Plugin pages
├── components/               # Reusable components
│   ├── ui/                  # Base UI components
│   ├── pbpk/                # PBPK-specific components
│   ├── charts/              # Chart components
│   └── forms/               # Form components
├── hooks/                    # Custom React hooks
│   ├── useWebSocket.ts      # WebSocket hook
│   ├── useSimulation.ts     # Simulation hook
│   └── useAPI.ts            # API hook
├── lib/                      # Utility libraries
│   ├── api.ts               # API client
│   ├── utils.ts             # Utility functions
│   └── constants.ts         # Constants
└── styles/                   # Styling
    ├── globals.css          # Global styles
    ├── tokens.css           # Design tokens
    └── effects.css          # Effects and animations
```

### State Management

#### 1. React Hooks Pattern

```typescript
// Custom hook for simulation state
export function useSimulation() {
  const [simulation, setSimulation] = useState<Simulation | null>(null)
  const [isRunning, setIsRunning] = useState(false)
  
  const startSimulation = useCallback(async (params: SimulationParams) => {
    setIsRunning(true)
    try {
      const result = await api.simulate(params)
      setSimulation(result)
    } finally {
      setIsRunning(false)
    }
  }, [])
  
  return { simulation, isRunning, startSimulation }
}
```

#### 2. Context Providers

```typescript
// WebSocket context
export const WebSocketContext = createContext<WebSocketContextType | null>(null)

export function WebSocketProvider({ children }: { children: React.ReactNode }) {
  const [connections, setConnections] = useState<Map<string, WebSocket>>(new Map())
  
  const connect = useCallback((url: string, id: string) => {
    const ws = new WebSocket(url)
    setConnections(prev => new Map(prev).set(id, ws))
    return ws
  }, [])
  
  return (
    <WebSocketContext.Provider value={{ connections, connect }}>
      {children}
    </WebSocketContext.Provider>
  )
}
```

### Design System

#### 1. Design Tokens (`styles/tokens.css`)

```css
:root {
  /* Colors */
  --color-primary: oklch(0.7 0.15 200);
  --color-secondary: oklch(0.6 0.12 250);
  --color-accent: oklch(0.8 0.2 300);
  
  /* Spacing */
  --space-xs: 0.25rem;    /* 4px */
  --space-sm: 0.5rem;     /* 8px */
  --space-md: 1rem;       /* 16px */
  --space-lg: 1.5rem;     /* 24px */
  --space-xl: 2rem;       /* 32px */
  
  /* Typography */
  --font-family-sans: 'Geist Sans', system-ui, sans-serif;
  --font-family-mono: 'Geist Mono', 'Fira Code', monospace;
  
  /* Border Radius */
  --radius-sm: 0.25rem;   /* 4px */
  --radius-md: 0.5rem;    /* 8px */
  --radius-lg: 0.75rem;   /* 12px */
  --radius-xl: 1rem;      /* 16px */
}
```

#### 2. Component Variants

```typescript
// Button component with variants
interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'outline' | 'ghost'
  size?: 'sm' | 'md' | 'lg'
  loading?: boolean
}

export function Button({ variant = 'primary', size = 'md', loading, ...props }: ButtonProps) {
  return (
    <button
      className={cn(
        'inline-flex items-center justify-center rounded-md font-medium transition-colors',
        'focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring',
        'disabled:pointer-events-none disabled:opacity-50',
        {
          'bg-primary text-primary-foreground hover:bg-primary/90': variant === 'primary',
          'bg-secondary text-secondary-foreground hover:bg-secondary/80': variant === 'secondary',
          'border border-input bg-background hover:bg-accent': variant === 'outline',
          'hover:bg-accent hover:text-accent-foreground': variant === 'ghost',
        },
        {
          'h-9 px-3 text-sm': size === 'sm',
          'h-10 px-4 py-2': size === 'md',
          'h-11 px-8 text-lg': size === 'lg',
        }
      )}
      disabled={loading}
      {...props}
    >
      {loading && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
      {props.children}
    </button>
  )
}
```

---

## Machine Learning Models

### Model Architecture

#### 1. Graph Neural Network (GNN)

```python
class GNNModel(nn.Module):
    """Graph Neural Network for partition coefficient prediction"""
    
    def __init__(self, input_dim: int, hidden_dim: int, output_dim: int, num_layers: int):
        super().__init__()
        self.convs = nn.ModuleList()
        self.convs.append(GCNConv(input_dim, hidden_dim))
        
        for _ in range(num_layers - 1):
            self.convs.append(GCNConv(hidden_dim, hidden_dim))
        
        self.attention = MultiHeadAttention(hidden_dim, num_heads=8)
        self.output_layers = nn.ModuleList([
            nn.Linear(hidden_dim, output_dim) for _ in range(6)  # 6 compartments
        ])
    
    def forward(self, x, edge_index, batch):
        # Graph convolutions
        for conv in self.convs:
            x = F.relu(conv(x, edge_index))
        
        # Attention mechanism
        x = self.attention(x, x, x)
        
        # Output predictions for each compartment
        outputs = {}
        compartment_names = ['liver', 'kidney', 'brain', 'muscle', 'adipose', 'skin']
        for i, (name, layer) in enumerate(zip(compartment_names, self.output_layers)):
            outputs[f'kp_{name}'] = torch.sigmoid(layer(x))
        
        return outputs
```

#### 2. Transformer Model

```python
class TransformerModel(nn.Module):
    """Transformer for clearance prediction"""
    
    def __init__(self, input_dim: int, hidden_dim: int, num_layers: int, num_heads: int):
        super().__init__()
        self.input_projection = nn.Linear(input_dim, hidden_dim)
        self.positional_encoding = PositionalEncoding(hidden_dim)
        
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=hidden_dim,
            nhead=num_heads,
            dim_feedforward=hidden_dim * 4,
            dropout=0.1
        )
        self.transformer = nn.TransformerEncoder(encoder_layer, num_layers=num_layers)
        
        self.output_layers = nn.ModuleList([
            nn.Linear(hidden_dim, 1) for _ in range(3)  # hepatic, renal, total clearance
        ])
    
    def forward(self, x):
        # Input projection
        x = self.input_projection(x)
        
        # Positional encoding
        x = self.positional_encoding(x)
        
        # Transformer encoding
        x = self.transformer(x)
        
        # Output predictions
        outputs = {}
        clearance_types = ['hepatic', 'renal', 'total']
        for i, (clearance_type, layer) in enumerate(zip(clearance_types, self.output_layers)):
            outputs[f'clearance_{clearance_type}'] = F.softplus(layer(x.mean(dim=1)))
        
        return outputs
```

### Training Pipeline

#### 1. Data Preparation

```python
class MolecularDataset(Dataset):
    """Dataset for molecular data"""
    
    def __init__(self, compounds: List[Dict], pk_parameters: List[Dict]):
        self.compounds = compounds
        self.pk_parameters = pk_parameters
        self.valid_compounds = self._filter_valid_compounds()
    
    def _filter_valid_compounds(self):
        """Filter compounds with valid SMILES and PK parameters"""
        valid = []
        for compound in self.compounds:
            if self._is_valid_smiles(compound['smiles']):
                valid.append(compound)
        return valid
    
    def __len__(self):
        return len(self.valid_compounds)
    
    def __getitem__(self, idx):
        compound = self.valid_compounds[idx]
        pk_params = self._get_pk_parameters(compound['id'])
        
        # Convert SMILES to molecular graph
        mol = Chem.MolFromSmiles(compound['smiles'])
        x, edge_index = self._mol_to_graph(mol)
        
        return {
            'x': x,
            'edge_index': edge_index,
            'pk_parameters': pk_params,
            'compound_id': compound['id']
        }
```

#### 2. Training Loop

```python
class TrainingPipeline:
    """Automated training pipeline"""
    
    def __init__(self, model: nn.Module, dataset: Dataset, config: TrainingConfig):
        self.model = model
        self.dataset = dataset
        self.config = config
        self.optimizer = torch.optim.AdamW(model.parameters(), lr=config.learning_rate)
        self.scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
            self.optimizer, mode='min', patience=10, factor=0.5
        )
    
    def train(self):
        """Train the model"""
        train_loader, val_loader, test_loader = self._create_data_loaders()
        
        best_val_loss = float('inf')
        patience_counter = 0
        
        for epoch in range(self.config.epochs):
            # Training phase
            train_loss = self._train_epoch(train_loader)
            
            # Validation phase
            val_loss = self._validate_epoch(val_loader)
            
            # Learning rate scheduling
            self.scheduler.step(val_loss)
            
            # Early stopping
            if val_loss < best_val_loss:
                best_val_loss = val_loss
                patience_counter = 0
                self._save_checkpoint(epoch, val_loss)
            else:
                patience_counter += 1
                if patience_counter >= self.config.patience:
                    break
            
            # Logging
            self._log_epoch(epoch, train_loss, val_loss)
        
        # Final evaluation
        test_loss = self._evaluate(test_loader)
        return test_loss
```

---

## WebSocket Implementation

### Connection Management

#### 1. WebSocket Manager

```python
class WebSocketManager:
    """Manages WebSocket connections and message routing"""
    
    def __init__(self):
        self.connections: Dict[str, WebSocket] = {}
        self.rooms: Dict[str, Set[str]] = {}
        self.message_queue: Dict[str, List[Dict]] = {}
    
    async def connect(self, websocket: WebSocket, client_id: str):
        """Handle new WebSocket connection"""
        await websocket.accept()
        self.connections[client_id] = websocket
        self.message_queue[client_id] = []
        
        # Send queued messages if any
        await self._send_queued_messages(client_id)
    
    async def disconnect(self, client_id: str):
        """Handle WebSocket disconnection"""
        if client_id in self.connections:
            del self.connections[client_id]
        
        # Remove from all rooms
        for room_id, clients in self.rooms.items():
            clients.discard(client_id)
    
    async def send_message(self, client_id: str, message: Dict):
        """Send message to specific client"""
        if client_id in self.connections:
            try:
                await self.connections[client_id].send_json(message)
            except ConnectionClosed:
                await self.disconnect(client_id)
        else:
            # Queue message for offline client
            self.message_queue[client_id].append(message)
    
    async def broadcast_to_room(self, room_id: str, message: Dict):
        """Broadcast message to all clients in a room"""
        if room_id in self.rooms:
            for client_id in self.rooms[room_id]:
                await self.send_message(client_id, message)
    
    async def _send_queued_messages(self, client_id: str):
        """Send queued messages to reconnected client"""
        if client_id in self.message_queue:
            for message in self.message_queue[client_id]:
                await self.send_message(client_id, message)
            self.message_queue[client_id] = []
```

#### 2. Simulation WebSocket Manager

```python
class SimulationWebSocketManager:
    """Manages WebSocket connections for simulation updates"""
    
    def __init__(self, websocket_manager: WebSocketManager):
        self.ws_manager = websocket_manager
        self.active_simulations: Dict[str, Simulation] = {}
    
    async def start_simulation(self, simulation_id: str, params: SimulationParams):
        """Start a new simulation with WebSocket updates"""
        # Create simulation
        simulation = Simulation(params)
        self.active_simulations[simulation_id] = simulation
        
        # Start simulation in background
        asyncio.create_task(self._run_simulation(simulation_id, simulation))
    
    async def _run_simulation(self, simulation_id: str, simulation: Simulation):
        """Run simulation with real-time updates"""
        try:
            while not simulation.is_complete:
                # Run simulation step
                simulation.step()
                
                # Send update to WebSocket clients
                update_message = {
                    'type': 'simulation_update',
                    'simulation_id': simulation_id,
                    'data': {
                        'progress': simulation.progress,
                        'current_time': simulation.current_time,
                        'concentrations': simulation.get_concentrations(),
                        'status': simulation.status
                    },
                    'timestamp': datetime.utcnow().isoformat()
                }
                
                await self.ws_manager.broadcast_to_room(f'simulation_{simulation_id}', update_message)
                
                # Wait for next step
                await asyncio.sleep(0.1)
            
            # Send completion message
            completion_message = {
                'type': 'simulation_complete',
                'simulation_id': simulation_id,
                'data': {
                    'results': simulation.get_results(),
                    'status': 'completed'
                },
                'timestamp': datetime.utcnow().isoformat()
            }
            
            await self.ws_manager.broadcast_to_room(f'simulation_{simulation_id}', completion_message)
            
        except Exception as e:
            # Send error message
            error_message = {
                'type': 'simulation_error',
                'simulation_id': simulation_id,
                'data': {
                    'error': str(e),
                    'status': 'error'
                },
                'timestamp': datetime.utcnow().isoformat()
            }
            
            await self.ws_manager.broadcast_to_room(f'simulation_{simulation_id}', error_message)
        
        finally:
            # Clean up
            if simulation_id in self.active_simulations:
                del self.active_simulations[simulation_id]
```

---

## Security Implementation

### Authentication and Authorization

#### 1. JWT Token Implementation

```python
class JWTAuth:
    """JWT-based authentication"""
    
    def __init__(self, secret_key: str, algorithm: str = "HS256"):
        self.secret_key = secret_key
        self.algorithm = algorithm
    
    def create_access_token(self, data: Dict, expires_delta: Optional[timedelta] = None):
        """Create JWT access token"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=15)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    def verify_token(self, token: str) -> Dict:
        """Verify JWT token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except JWTError:
            raise HTTPException(status_code=401, detail="Invalid token")
```

#### 2. Rate Limiting

```python
class RateLimiter:
    """Rate limiting implementation"""
    
    def __init__(self, max_requests: int, time_window: int):
        self.max_requests = max_requests
        self.time_window = time_window
        self.requests: Dict[str, List[float]] = {}
    
    def is_allowed(self, client_id: str) -> bool:
        """Check if request is allowed"""
        now = time.time()
        
        # Clean old requests
        if client_id in self.requests:
            self.requests[client_id] = [
                req_time for req_time in self.requests[client_id]
                if now - req_time < self.time_window
            ]
        else:
            self.requests[client_id] = []
        
        # Check rate limit
        if len(self.requests[client_id]) >= self.max_requests:
            return False
        
        # Add current request
        self.requests[client_id].append(now)
        return True
```

### Input Validation

#### 1. Pydantic Models

```python
class DrugModel(BaseModel):
    """Drug model with validation"""
    name: str = Field(..., min_length=1, max_length=100)
    smiles: str = Field(..., regex=r'^[A-Za-z0-9@+\-\[\]()=#\\/]+$')
    molecular_weight: float = Field(..., gt=0, le=10000)
    logp: float = Field(..., ge=-10, le=10)
    fu_plasma: float = Field(..., ge=0, le=1)
    clearance_hepatic: float = Field(..., ge=0, le=100)
    clearance_renal: float = Field(..., ge=0, le=100)
    
    @validator('smiles')
    def validate_smiles(cls, v):
        """Validate SMILES notation"""
        if not Chem.MolFromSmiles(v):
            raise ValueError('Invalid SMILES notation')
        return v
    
    @validator('molecular_weight')
    def validate_molecular_weight(cls, v):
        """Validate molecular weight"""
        if v < 10 or v > 5000:
            raise ValueError('Molecular weight must be between 10 and 5000 g/mol')
        return v
```

#### 2. SQL Injection Prevention

```python
class DatabaseManager:
    """Database manager with SQL injection prevention"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.connection = sqlite3.connect(db_path)
        self.connection.row_factory = sqlite3.Row
    
    def execute_query(self, query: str, params: Tuple = ()):
        """Execute query with parameterized statements"""
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, params)
            return cursor.fetchall()
        except sqlite3.Error as e:
            logger.error(f"Database error: {e}")
            raise HTTPException(status_code=500, detail="Database error")
    
    def get_compound_by_id(self, compound_id: int):
        """Get compound by ID with parameterized query"""
        query = "SELECT * FROM compounds WHERE id = ?"
        return self.execute_query(query, (compound_id,))
```

---

## Performance Optimization

### Caching Strategy

#### 1. Redis Cache Implementation

```python
class CacheManager:
    """Cache manager for performance optimization"""
    
    def __init__(self, redis_url: str):
        self.redis_client = redis.from_url(redis_url)
        self.default_ttl = 3600  # 1 hour
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        try:
            value = await self.redis_client.get(key)
            return json.loads(value) if value else None
        except Exception as e:
            logger.error(f"Cache get error: {e}")
            return None
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None):
        """Set value in cache"""
        try:
            ttl = ttl or self.default_ttl
            await self.redis_client.setex(key, ttl, json.dumps(value))
        except Exception as e:
            logger.error(f"Cache set error: {e}")
    
    async def delete(self, key: str):
        """Delete value from cache"""
        try:
            await self.redis_client.delete(key)
        except Exception as e:
            logger.error(f"Cache delete error: {e}")
```

#### 2. Model Caching

```python
class ModelCache:
    """Cache for ML model predictions"""
    
    def __init__(self, cache_manager: CacheManager):
        self.cache_manager = cache_manager
        self.cache_ttl = 86400  # 24 hours
    
    async def get_prediction(self, smiles: str, model_type: str) -> Optional[Dict]:
        """Get cached prediction"""
        cache_key = f"prediction:{model_type}:{hash(smiles)}"
        return await self.cache_manager.get(cache_key)
    
    async def cache_prediction(self, smiles: str, model_type: str, prediction: Dict):
        """Cache prediction result"""
        cache_key = f"prediction:{model_type}:{hash(smiles)}"
        await self.cache_manager.set(cache_key, prediction, self.cache_ttl)
```

### Database Optimization

#### 1. Connection Pooling

```python
class DatabasePool:
    """Database connection pool"""
    
    def __init__(self, db_path: str, pool_size: int = 10):
        self.db_path = db_path
        self.pool_size = pool_size
        self.pool = queue.Queue(maxsize=pool_size)
        self._initialize_pool()
    
    def _initialize_pool(self):
        """Initialize connection pool"""
        for _ in range(self.pool_size):
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            self.pool.put(conn)
    
    def get_connection(self) -> sqlite3.Connection:
        """Get connection from pool"""
        return self.pool.get()
    
    def return_connection(self, conn: sqlite3.Connection):
        """Return connection to pool"""
        self.pool.put(conn)
```

#### 2. Query Optimization

```python
class OptimizedQueries:
    """Optimized database queries"""
    
    def __init__(self, db_pool: DatabasePool):
        self.db_pool = db_pool
    
    def get_compounds_with_pk_params(self, limit: int = 100):
        """Optimized query with JOIN"""
        query = """
        SELECT c.*, p.parameter_name, p.parameter_value, p.parameter_unit
        FROM compounds c
        LEFT JOIN pk_parameters p ON c.id = p.compound_id
        ORDER BY c.created_at DESC
        LIMIT ?
        """
        conn = self.db_pool.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(query, (limit,))
            return cursor.fetchall()
        finally:
            self.db_pool.return_connection(conn)
```

---

## Deployment Guide

### Docker Deployment

#### 1. Dockerfile

```dockerfile
# Backend Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libffi-dev \
    libssl-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port
EXPOSE 8091

# Run application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8091"]
```

#### 2. Docker Compose

```yaml
version: '3.8'

services:
  backend:
    build: ./darwin/backend
    ports:
      - "8091:8091"
    environment:
      - DATABASE_URL=sqlite:///./data/pbpk.db
      - REDIS_URL=redis://redis:6379
    volumes:
      - ./data:/app/data
    depends_on:
      - redis

  frontend:
    build: ./darwin/frontend
    ports:
      - "3000:3000"
    environment:
      - NEXT_PUBLIC_API_URL=http://localhost:8091
    depends_on:
      - backend

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

volumes:
  redis_data:
```

### Kubernetes Deployment

#### 1. Backend Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: pbpk-backend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: pbpk-backend
  template:
    metadata:
      labels:
        app: pbpk-backend
    spec:
      containers:
      - name: backend
        image: pbpk-backend:latest
        ports:
        - containerPort: 8091
        env:
        - name: DATABASE_URL
          value: "sqlite:///./data/pbpk.db"
        - name: REDIS_URL
          value: "redis://redis-service:6379"
        resources:
          requests:
            memory: "512Mi"
            cpu: "250m"
          limits:
            memory: "1Gi"
            cpu: "500m"
        volumeMounts:
        - name: data-volume
          mountPath: /app/data
      volumes:
      - name: data-volume
        persistentVolumeClaim:
          claimName: pbpk-data-pvc
```

#### 2. Service Configuration

```yaml
apiVersion: v1
kind: Service
metadata:
  name: pbpk-backend-service
spec:
  selector:
    app: pbpk-backend
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8091
  type: LoadBalancer
```

---

## Monitoring and Logging

### Logging Configuration

#### 1. Structured Logging

```python
import logging
import json
from datetime import datetime

class StructuredLogger:
    """Structured logging implementation"""
    
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.INFO)
        
        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # Create handler
        handler = logging.StreamHandler()
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
    
    def log_event(self, level: str, event: str, **kwargs):
        """Log structured event"""
        log_data = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': level,
            'event': event,
            **kwargs
        }
        
        self.logger.log(getattr(logging, level.upper()), json.dumps(log_data))
    
    def log_api_request(self, method: str, path: str, status_code: int, 
                       processing_time: float, user_id: str = None):
        """Log API request"""
        self.log_event('info', 'api_request', 
                      method=method, path=path, status_code=status_code,
                      processing_time=processing_time, user_id=user_id)
    
    def log_simulation_start(self, simulation_id: str, drug_name: str, 
                           dose: float, route: str):
        """Log simulation start"""
        self.log_event('info', 'simulation_start',
                      simulation_id=simulation_id, drug_name=drug_name,
                      dose=dose, route=route)
    
    def log_error(self, error: Exception, context: Dict = None):
        """Log error with context"""
        self.log_event('error', 'application_error',
                      error_type=type(error).__name__,
                      error_message=str(error),
                      context=context or {})
```

#### 2. Health Monitoring

```python
class HealthMonitor:
    """System health monitoring"""
    
    def __init__(self):
        self.checks = {
            'database': self._check_database,
            'redis': self._check_redis,
            'ml_models': self._check_ml_models,
            'disk_space': self._check_disk_space,
            'memory': self._check_memory
        }
    
    async def check_health(self) -> Dict[str, Any]:
        """Check system health"""
        health_status = {
            'status': 'healthy',
            'timestamp': datetime.utcnow().isoformat(),
            'checks': {}
        }
        
        for check_name, check_func in self.checks.items():
            try:
                result = await check_func()
                health_status['checks'][check_name] = result
                
                if not result['healthy']:
                    health_status['status'] = 'unhealthy'
            except Exception as e:
                health_status['checks'][check_name] = {
                    'healthy': False,
                    'error': str(e)
                }
                health_status['status'] = 'unhealthy'
        
        return health_status
    
    async def _check_database(self) -> Dict[str, Any]:
        """Check database connectivity"""
        try:
            # Test database connection
            conn = sqlite3.connect('data/pbpk.db')
            cursor = conn.cursor()
            cursor.execute('SELECT 1')
            conn.close()
            
            return {'healthy': True, 'message': 'Database accessible'}
        except Exception as e:
            return {'healthy': False, 'error': str(e)}
    
    async def _check_redis(self) -> Dict[str, Any]:
        """Check Redis connectivity"""
        try:
            # Test Redis connection
            redis_client = redis.from_url('redis://localhost:6379')
            redis_client.ping()
            
            return {'healthy': True, 'message': 'Redis accessible'}
        except Exception as e:
            return {'healthy': False, 'error': str(e)}
```

---

## Development Guidelines

### Code Standards

#### 1. Python Code Style

```python
# Use type hints
def calculate_clearance(drug: Drug, compartment: str) -> float:
    """Calculate drug clearance for a compartment.
    
    Args:
        drug: Drug object with PK parameters
        compartment: Target compartment name
        
    Returns:
        Clearance value in L/h
        
    Raises:
        ValueError: If compartment is invalid
    """
    if compartment not in VALID_COMPARTMENTS:
        raise ValueError(f"Invalid compartment: {compartment}")
    
    # Implementation...
    return clearance_value

# Use dataclasses for data structures
@dataclass
class SimulationResult:
    """Result of PBPK simulation"""
    simulation_id: str
    concentrations: Dict[str, List[float]]
    time_points: List[float]
    pk_parameters: Dict[str, float]
    processing_time: float
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return asdict(self)
```

#### 2. TypeScript Code Style

```typescript
// Use interfaces for type definitions
interface SimulationParams {
  drug: Drug
  dose: number
  route: 'iv' | 'oral' | 'im' | 'sc'
  duration: number
  simulationTime: number
  timeStep: number
}

// Use enums for constants
enum SimulationStatus {
  PENDING = 'pending',
  RUNNING = 'running',
  COMPLETED = 'completed',
  ERROR = 'error'
}

// Use custom hooks for state management
export function useSimulation() {
  const [simulation, setSimulation] = useState<Simulation | null>(null)
  const [status, setStatus] = useState<SimulationStatus>(SimulationStatus.PENDING)
  
  const startSimulation = useCallback(async (params: SimulationParams) => {
    setStatus(SimulationStatus.RUNNING)
    try {
      const result = await api.simulate(params)
      setSimulation(result)
      setStatus(SimulationStatus.COMPLETED)
    } catch (error) {
      setStatus(SimulationStatus.ERROR)
      throw error
    }
  }, [])
  
  return { simulation, status, startSimulation }
}
```

### Testing Standards

#### 1. Unit Test Structure

```python
class TestPBPKEngine:
    """Test cases for PBPK engine"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.engine = PBPKEngine()
        self.test_drug = Drug(
            name="Test Drug",
            molecular_weight=300.0,
            logp=2.5,
            fu_plasma=0.1
        )
    
    def test_compartment_initialization(self):
        """Test compartment initialization"""
        # Arrange
        expected_compartments = 14
        
        # Act
        compartments = self.engine.get_compartments()
        
        # Assert
        assert len(compartments) == expected_compartments
        assert 'plasma' in compartments
        assert 'liver' in compartments
    
    def test_simulation_with_valid_drug(self):
        """Test simulation with valid drug"""
        # Arrange
        regimen = DosingRegimen(dose=100.0, route='iv')
        
        # Act
        result = self.engine.simulate(self.test_drug, regimen)
        
        # Assert
        assert result is not None
        assert result.simulation_id is not None
        assert len(result.concentrations) > 0
        assert result.pk_parameters['cmax'] > 0
```

#### 2. Integration Test Structure

```python
class TestAPIEndpoints:
    """Integration tests for API endpoints"""
    
    def setup_method(self):
        """Set up test client"""
        self.client = TestClient(app)
    
    def test_pbpk_simulation_endpoint(self):
        """Test PBPK simulation endpoint"""
        # Arrange
        simulation_data = {
            "drug": {
                "name": "Test Drug",
                "molecular_weight": 300.0,
                "logp": 2.5,
                "fu_plasma": 0.1,
                "clearance_hepatic": 0.5,
                "clearance_renal": 0.2
            },
            "dose": 100.0,
            "route": "iv",
            "simulation_time": 24.0
        }
        
        # Act
        response = self.client.post("/api/v1/pbpk/simulate", json=simulation_data)
        
        # Assert
        assert response.status_code == 200
        data = response.json()
        assert "simulation_id" in data
        assert "results" in data
        assert "concentrations" in data["results"]
```

### Documentation Standards

#### 1. API Documentation

```python
@router.post("/simulate", response_model=SimulationResponse)
async def simulate_pbpk(
    simulation_request: SimulationRequest,
    background_tasks: BackgroundTasks
) -> SimulationResponse:
    """Simulate PBPK model for a given drug and dosing regimen.
    
    This endpoint runs a comprehensive PBPK simulation using a 14-compartment
    physiological model. The simulation includes drug absorption, distribution,
    metabolism, and elimination processes.
    
    Args:
        simulation_request: Simulation parameters including drug properties,
                          dosing regimen, and simulation settings
        background_tasks: FastAPI background tasks for cleanup
        
    Returns:
        SimulationResponse: Complete simulation results including
                          concentrations, PK parameters, and metadata
        
    Raises:
        HTTPException: 400 if validation fails
        HTTPException: 500 if simulation fails
        
    Example:
        ```python
        response = requests.post("/api/v1/pbpk/simulate", json={
            "drug": {
                "name": "Warfarin",
                "molecular_weight": 308.33,
                "logp": 2.7,
                "fu_plasma": 0.01,
                "clearance_hepatic": 0.5,
                "clearance_renal": 0.1
            },
            "dose": 5.0,
            "route": "oral",
            "simulation_time": 24.0
        })
        ```
    """
    # Implementation...
```

#### 2. Code Documentation

```python
class PBPKEngine:
    """Physiologically-Based Pharmacokinetic simulation engine.
    
    This class provides the core functionality for running PBPK simulations
    using a 14-compartment physiological model. It handles drug administration,
    compartment transfer, elimination, and parameter calculation.
    
    Attributes:
        compartments: Dictionary of physiological compartments
        solver: Numerical solver for differential equations
        validation: Model validation framework
        
    Example:
        ```python
        engine = PBPKEngine()
        drug = Drug(name="Warfarin", molecular_weight=308.33, ...)
        regimen = DosingRegimen(dose=5.0, route="oral")
        result = engine.simulate(drug, regimen)
        ```
    """
    
    def __init__(self):
        """Initialize PBPK engine with default compartments and solver."""
        self.compartments = self._initialize_compartments()
        self.solver = self._initialize_solver()
        self.validation = ValidationFramework()
    
    def simulate(self, drug: Drug, regimen: DosingRegimen) -> SimulationResult:
        """Run PBPK simulation for given drug and dosing regimen.
        
        Args:
            drug: Drug object with physicochemical properties
            regimen: Dosing regimen with dose, route, and timing
            
        Returns:
            SimulationResult: Complete simulation results
            
        Raises:
            ValidationError: If drug or regimen validation fails
            SimulationError: If simulation fails to converge
        """
        # Implementation...
```

---

## Conclusion

This technical documentation provides comprehensive information about the PBPK System's architecture, implementation, and deployment. It serves as a reference for developers, system administrators, and technical stakeholders.

Key points to remember:

1. **Architecture**: Modern microservices with FastAPI backend and Next.js frontend
2. **Database**: SQLite with optimized queries and connection pooling
3. **ML Models**: PyTorch-based GNN and Transformer models
4. **WebSocket**: Real-time updates for simulations and monitoring
5. **Security**: JWT authentication, rate limiting, and input validation
6. **Performance**: Caching, connection pooling, and query optimization
7. **Deployment**: Docker and Kubernetes support
8. **Monitoring**: Structured logging and health checks
9. **Testing**: Comprehensive unit, integration, and E2E tests
10. **Documentation**: API docs, user guides, and technical references

For additional technical support or questions, please refer to the API documentation or contact the development team.
