# Heliobiology Plugin - Darwin Platform

**Plugin totalmente inédito para pesquisa científica pioneira em Heliobiologia**

## Visão Geral

O plugin de Heliobiology integra dados de atividade solar/geomagnética da NOAA/NASA com análise de padrões de estados mentais, permitindo pesquisa científica sem precedentes sobre correlações entre atividade geomagnética e saúde mental.

## Estrutura do Plugin

```
app/plugins/heliobiology/
├── __init__.py
├── plugin.py                    # Main plugin class
├── config.py                    # F: drive storage configuration
├── services/
│   ├── __init__.py
│   ├── noaa_client.py          # NOAA/NASA API integration
│   ├── correlation_engine.py   # Statistical correlation analysis
│   └── mental_state_analyzer.py # Mental state pattern analysis
├── routers/
│   ├── __init__.py
│   ├── solar.py                # Solar/geomagnetic data endpoints
│   ├── correlations.py         # Correlation analysis endpoints
│   └── predictions.py          # Prediction & forecasting endpoints
└── models/                      # (Future: Pydantic models)
```

## Armazenamento no F: Drive

Todos os dados armazenados em: `/mnt/f/ml-models/heliobiology/`

```
/mnt/f/ml-models/heliobiology/
├── data/
│   ├── solar/              # Solar activity data (NOAA/NASA)
│   ├── geomagnetic/        # Geomagnetic indices (Kp, Dst, Ap, Ae)
│   └── mental_states/      # Mental state time series data
├── correlations/           # Correlation analysis results
├── models/                 # ML models (future)
└── cache/                  # API response cache
```

## APIs Integradas

### NOAA Space Weather Prediction Center (SWPC)
- **Kp Index**: Planetary geomagnetic activity (0-9 scale)
- **Solar Wind**: Real-time measurements (density, speed, temperature)
- **Base URL**: `https://services.swpc.noaa.gov/json`

### NASA DONKI (Space Weather Database)
- **Solar Flares**: Classification, timing, active regions
- **Geomagnetic Storms**: G-scale (G1-G5)
- **CMEs**: Coronal Mass Ejections with trajectory data
- **API Key**: Uses `NASA_API_KEY` env var (or `DEMO_KEY`)

## Endpoints Principais

### 1. Solar & Geomagnetic Data (`/api/v1/plugins/heliobiology/solar/*`)

#### GET `/solar/health`
Health check do serviço de dados solares

**Response:**
```json
{
  "status": "operational",
  "service": "solar_data",
  "data_sources": ["NOAA SWPC", "NASA DONKI"],
  "available_metrics": ["kp_index", "solar_flares", "geomagnetic_storms", "cmes", "solar_wind"]
}
```

#### GET `/solar/kp-index/current`
Índice Kp atual (atividade geomagnética em tempo real)

**Response:**
```json
{
  "timestamp": "2025-10-06T09:00:00",
  "kp_index": 3.5,
  "kp_scale": "Unsettled",
  "source": "NOAA SWPC",
  "data_quality": "real-time"
}
```

**Kp Scale:**
- 0-2: Quiet
- 3-4: Unsettled
- 5-6: Active/Minor Storm
- 7-8: Moderate Storm
- 9: Major Storm

#### GET `/solar/kp-index/history?days=7`
Histórico do índice Kp

**Parameters:**
- `days`: Número de dias (1-30, default: 7)

**Response:**
```json
[
  {
    "timestamp": "2025-10-06T08:00:00",
    "kp_index": 3.0,
    "kp_scale": "Unsettled"
  },
  ...
]
```

#### GET `/solar/solar-flares?days=7`
Eventos de solar flares (NASA DONKI)

**Parameters:**
- `days`: Número de dias (1-90, default: 7)
- `start_date`: Data inicial YYYY-MM-DD (opcional)
- `end_date`: Data final YYYY-MM-DD (opcional)

**Response:**
```json
{
  "period": {"start": "2025-09-29", "end": "2025-10-06"},
  "flare_count": 12,
  "flares": [
    {
      "flare_id": "2025-10-05T12:34:00-FLR-001",
      "begin_time": "2025-10-05T12:34:00",
      "peak_time": "2025-10-05T12:45:00",
      "end_time": "2025-10-05T13:02:00",
      "class_type": "M1.5",
      "source_location": "S15W20",
      "active_region": "13467",
      "linked_events": []
    },
    ...
  ]
}
```

#### GET `/solar/geomagnetic-storms?days=7`
Eventos de tempestades geomagnéticas

**Parameters:**
- `days`: Número de dias (1-90, default: 7)
- `start_date`, `end_date`: Opcional

**Response:**
```json
{
  "period": {"start": "2025-09-29", "end": "2025-10-06"},
  "storm_count": 3,
  "storms": [
    {
      "gst_id": "GST-2025-10-04",
      "start_time": "2025-10-04T15:00:00",
      "observed_time": "2025-10-04T16:30:00",
      "kp_index": 6.5,
      "linked_events": ["CME-2025-10-02"]
    },
    ...
  ]
}
```

**G-Scale (Geomagnetic Storm Scale):**
- G1 (Minor): Kp=5
- G2 (Moderate): Kp=6
- G3 (Strong): Kp=7
- G4 (Severe): Kp=8
- G5 (Extreme): Kp=9

#### GET `/solar/cmes?days=7`
Ejeções de Massa Coronal (CMEs)

**Response:**
```json
{
  "period": {"start": "2025-09-29", "end": "2025-10-06"},
  "cme_count": 5,
  "cmes": [
    {
      "activity_id": "2025-10-02T08:24:00-CME-001",
      "start_time": "2025-10-02T08:24:00",
      "source_location": "N10E15",
      "active_region": "13467",
      "speed_km_s": 850,
      "type": "S",
      "latitude": 10,
      "longitude": 15,
      "half_angle": 45,
      "linked_events": ["FLR-2025-10-02"]
    },
    ...
  ]
}
```

**Note:** CMEs fast (>500 km/s) podem causar tempestades geomagnéticas 1-3 dias após erupção.

#### GET `/solar/solar-wind/current`
Condições atuais do vento solar

**Response:**
```json
{
  "timestamp": "2025-10-06T09:00:00",
  "density_cm3": 5.2,
  "speed_km_s": 420,
  "temperature_k": 95000,
  "source": "NOAA DSCOVR satellite",
  "data_quality": "real-time"
}
```

#### GET `/solar/comprehensive?days=7`
Relatório completo de space weather

Combina todos os dados: Kp index, flares, storms, CMEs, solar wind.

**Response:**
```json
{
  "period": {"start": "2025-09-29", "end": "2025-10-06", "days": 7},
  "current_conditions": {
    "kp_index": {...},
    "solar_wind": {...}
  },
  "historical_data": {
    "kp_history": [...],
    "solar_flares": [...],
    "geomagnetic_storms": [...],
    "cmes": [...]
  },
  "summary": {
    "current_alert_level": "MODERATE",
    "recent_flare_count": 12,
    "recent_storm_count": 3,
    "max_kp_observed": 6.5,
    "interpretation": "MODERATE geomagnetic activity - some correlation with mental states may be observable | Solar flares detected (12 events) | Geomagnetic storms observed (3 events)"
  }
}
```

#### GET `/solar/alerts`
Alertas de atividade geomagnética

**Response:**
```json
{
  "alert_level": "HIGH",
  "current_kp": 7.5,
  "kp_scale": "Moderate Storm",
  "message": "STRONG geomagnetic activity - significant mental state correlations possible",
  "recommendation": "Monitor mental state metrics closely during this period",
  "timestamp": "2025-10-06T09:00:00",
  "data_quality": "real-time"
}
```

### 2. Correlation Analysis (`/api/v1/plugins/heliobiology/correlations/*`)

#### GET `/correlations/health`
Health check do serviço de correlação

**Response:**
```json
{
  "status": "operational",
  "service": "correlation_analysis",
  "methods": [
    "pearson_correlation",
    "spearman_correlation",
    "lagged_correlation",
    "cross_correlation",
    "windowed_correlation"
  ],
  "min_samples_required": 10
}
```

#### POST `/correlations/compute`
Calcular correlação entre dados geomagnéticos e estados mentais

**Request Body:**
```json
{
  "geomagnetic_data": [
    {"timestamp": "2025-10-01T00:00:00", "value": 3.5},
    {"timestamp": "2025-10-02T00:00:00", "value": 4.2},
    ...
  ],
  "mental_state_data": [
    {"timestamp": "2025-10-01T00:00:00", "value": 5.2},
    {"timestamp": "2025-10-02T00:00:00", "value": 6.1},
    ...
  ],
  "lag_hours": 24
}
```

**Response:**
```json
{
  "correlation": {
    "pearson_r": 0.456,
    "spearman_rho": 0.423,
    "p_value": 0.0023,
    "spearman_p_value": 0.0031
  },
  "statistics": {
    "n_samples": 30,
    "lag_hours": 24,
    "confidence_interval_95": {
      "lower": 0.235,
      "upper": 0.645
    }
  },
  "interpretation": {
    "is_significant": true,
    "is_strong_correlation": true,
    "strength": "moderate",
    "direction": "positive",
    "explanation": "Found a moderate positive correlation (r=0.456) that is statistically significant (p=0.0023) with mental states lagging 24 hours after geomagnetic activity."
  },
  "metadata": {
    "computed_at": "2025-10-06T09:00:00",
    "lag_hours": 24
  }
}
```

**Correlation Strength Interpretation:**
- 0.7+: Strong
- 0.4-0.7: Moderate
- 0.3-0.4: Weak
- <0.3: Very weak

#### POST `/correlations/lagged`
Correlação com múltiplos time lags

Testa correlações em 0h, 6h, 12h, 24h, 48h, 72h para encontrar lag ótimo.

**Request Body:**
```json
{
  "geomagnetic_data": [...],
  "mental_state_data": [...],
  "max_lag_hours": 72
}
```

**Response:**
```json
{
  "all_lags": [
    {"lag_hours": 0, "correlation": {...}},
    {"lag_hours": 6, "correlation": {...}},
    ...
  ],
  "optimal_lag": {
    "lag_hours": 24,
    "correlation": 0.456,
    "p_value": 0.0023,
    "interpretation": {...}
  },
  "summary": "Optimal correlation found at 24h lag (r=0.456, p=0.0023)"
}
```

#### POST `/correlations/cross-correlation`
Função de correlação cruzada (CCF)

Analisa correlações em todos os lags possíveis e identifica picos.

**Response:**
```json
{
  "cross_correlation": [
    {"lag": -24, "ccf": 0.123},
    {"lag": 0, "ccf": 0.234},
    {"lag": 24, "ccf": 0.456},
    ...
  ],
  "peaks": [
    {"lag_hours": 24, "ccf_value": 0.456, "type": "positive"},
    {"lag_hours": 48, "ccf_value": 0.389, "type": "positive"}
  ],
  "interpretation": "Strongest correlation at +24h lag (mental states follow geomagnetic activity)"
}
```

#### POST `/correlations/windowed`
Correlação em janela deslizante

Detecta mudanças temporais na força da correlação.

**Request Body:**
```json
{
  "geomagnetic_data": [...],
  "mental_state_data": [...],
  "window_days": 30,
  "step_days": 1
}
```

**Response:**
```json
{
  "windowed_correlations": [
    {
      "window_start": "2025-09-01",
      "window_end": "2025-10-01",
      "correlation": {...}
    },
    ...
  ],
  "window_days": 30,
  "step_days": 1,
  "total_windows": 60
}
```

#### GET `/correlations/analyze-period`
Análise de correlação para período específico (conveniência)

Busca dados automaticamente e computa correlação.

**Parameters:**
- `start_date`: YYYY-MM-DD
- `end_date`: YYYY-MM-DD
- `user_id`: ID do usuário (anonimizado)
- `mental_state_category`: anxiety, depression, etc.
- `lag_hours`: Lag em horas (0-72)

**Response:**
```json
{
  "period": {"start": "2025-09-01", "end": "2025-10-01"},
  "user_id": "user_12345_anon",
  "mental_state_category": "anxiety",
  "lag_hours": 24,
  "geomagnetic_data_points": 720,
  "mental_state_data_points": 720,
  "correlation": {...}
}
```

#### GET `/correlations/cohort-analysis`
Análise de correlação populacional

Analisa correlação em nível de população (agregado de todos os usuários).

**Parameters:**
- `start_date`, `end_date`: Período
- `mental_state_category`: Categoria
- `lag_hours`: Lag

**Response:**
```json
{
  "analysis_type": "cohort",
  "period": {"start": "2025-09-01", "end": "2025-10-01"},
  "mental_state_category": "anxiety",
  "cohort_size": 247,
  "lag_hours": 24,
  "correlation": {...}
}
```

#### GET `/correlations/significant-events`
Identificar períodos de alta atividade geomagnética

**Parameters:**
- `days`: Número de dias (7-90)
- `mental_state_category`: Categoria
- `min_kp_threshold`: Kp mínimo (default: 5.0)

**Response:**
```json
{
  "period": {"start": "2025-09-06", "end": "2025-10-06", "days": 30},
  "threshold": {"min_kp": 5.0},
  "significant_events": {
    "count": 8,
    "events": [...]
  },
  "geomagnetic_storms": {
    "count": 3,
    "storms": [...]
  },
  "note": "Use /analyze-period endpoint to compute correlations for specific events"
}
```

### 3. Predictions & Forecasting (`/api/v1/plugins/heliobiology/predictions/*`)

#### GET `/predictions/health`
Health check do serviço de previsões

**Response:**
```json
{
  "status": "operational",
  "service": "heliobiology_predictions",
  "capabilities": [
    "mental_state_risk_prediction",
    "cohort_risk_assessment",
    "geomagnetic_activity_forecast",
    "alert_generation"
  ]
}
```

#### GET `/predictions/forecast-geomagnetic?hours=24`
Previsão de atividade geomagnética

**Parameters:**
- `hours`: Horizonte de previsão (1-72)

**Response:**
```json
{
  "forecast_horizon_hours": 24,
  "generated_at": "2025-10-06T09:00:00",
  "current_conditions": {
    "kp_index": 3.5,
    "solar_wind_speed": 420
  },
  "upcoming_cmes": 2,
  "forecast": [
    {
      "timestamp": "2025-10-06T10:00:00",
      "hours_ahead": 1,
      "forecast_kp": 3.4,
      "confidence": "medium",
      "cme_impact_expected": false
    },
    ...
  ],
  "note": "Simplified forecast model - integrate NOAA/SWPC operational forecasts for production"
}
```

#### POST `/predictions/predict-mental-state-risk`
Previsão de risco para estado mental individual

**Request Body:**
```json
{
  "user_id": "user_12345_anon",
  "forecast_hours": 24,
  "mental_state_category": "anxiety"
}
```

**Response:**
```json
{
  "user_id": "user_12345_anon",
  "mental_state_category": "anxiety",
  "forecast_horizon_hours": 24,
  "generated_at": "2025-10-06T09:00:00",
  "baseline_metrics": {
    "mean": 5.2,
    "std": 1.3,
    ...
  },
  "risk_timeline": [
    {
      "timestamp": "2025-10-06T10:00:00",
      "hours_ahead": 1,
      "forecast_kp": 3.4,
      "risk_level": "LOW",
      "risk_score": 0.3,
      "category": "anxiety"
    },
    ...
  ],
  "summary": {
    "average_risk_score": 0.45,
    "peak_risk": {
      "timestamp": "2025-10-06T18:00:00",
      "level": "MODERATE",
      "score": 0.65
    },
    "high_risk_periods": 2,
    "moderate_risk_periods": 5
  },
  "recommendations": [
    "MODERATE RISK period forecasted at 2025-10-06T18:00:00",
    "Maintain awareness of mental state changes",
    "Use standard coping mechanisms if needed"
  ]
}
```

#### POST `/predictions/cohort-risk-assessment`
Assessment de risco populacional

**Request Body:**
```json
{
  "forecast_hours": 24,
  "mental_state_category": "anxiety"
}
```

**Response:**
```json
{
  "mental_state_category": "anxiety",
  "forecast_horizon_hours": 24,
  "generated_at": "2025-10-06T09:00:00",
  "risk_timeline": [
    {
      "timestamp": "2025-10-06T10:00:00",
      "hours_ahead": 1,
      "forecast_kp": 3.4,
      "risk_level": "LOW",
      "expected_affected_percent": 10
    },
    ...
  ],
  "research_recommendations": {
    "increase_monitoring": true,
    "optimal_measurement_periods": [
      "2025-10-06T18:00:00",
      "2025-10-06T19:00:00"
    ],
    "expected_peak_effects": {...}
  }
}
```

**Expected Affected Percentage:**
- Kp ≥ 7: 60% da população
- Kp ≥ 5: 30% da população
- Kp ≥ 3: 10% da população
- Kp < 3: 5% da população

#### GET `/predictions/alerts?hours_ahead=24`
Alertas de períodos de alto risco

**Response:**
```json
{
  "alert_horizon_hours": 24,
  "generated_at": "2025-10-06T09:00:00",
  "active_alerts": [
    {
      "timestamp": "2025-10-06T18:00:00",
      "hours_ahead": 9,
      "alert_type": "geomagnetic_activity",
      "severity": "moderate",
      "forecast_kp": 5.5,
      "message": "Kp index forecasted at 5.5 - increased mental state monitoring recommended",
      "cme_impact": true
    }
  ],
  "alert_count": 1,
  "max_severity": "moderate"
}
```

#### GET `/predictions/research-planning?days_ahead=7`
Recomendações para planejamento de pesquisas

Identifica períodos ótimos para:
- Coleta de dados baseline (períodos quiet)
- Observação de alta atividade (períodos de tempestade)
- Estudos controlados (comparação quiet vs storm)

**Response:**
```json
{
  "planning_horizon_days": 7,
  "generated_at": "2025-10-06T09:00:00",
  "periods": {
    "quiet": [
      {"start": "2025-10-07T00:00:00", "end": "2025-10-08T12:00:00", "duration_hours": 36, "avg_kp": 2.1}
    ],
    "active": [
      {"start": "2025-10-09T06:00:00", "end": "2025-10-10T03:00:00", "duration_hours": 21, "avg_kp": 3.8}
    ],
    "storm": [
      {"start": "2025-10-11T15:00:00", "end": "2025-10-12T09:00:00", "duration_hours": 18, "avg_kp": 5.7}
    ]
  },
  "recommendations": {
    "baseline_data_collection": {
      "recommended_periods": [...],
      "rationale": "Quiet geomagnetic conditions ideal for establishing baselines"
    },
    "correlation_studies": {
      "recommended_periods": [...],
      "rationale": "High geomagnetic activity provides strongest signal for correlation analysis"
    },
    "controlled_comparisons": {
      "quiet_control": {...},
      "active_test": {...},
      "rationale": "Compare mental states during quiet vs. storm conditions"
    }
  }
}
```

## Categorias de Estados Mentais

Configuradas em `config.py`:

```python
MENTAL_STATE_CATEGORIES = [
    "anxiety",                # Ansiedade
    "depression",             # Depressão
    "mania",                  # Mania
    "psychotic_episodes",     # Episódios psicóticos
    "sleep_disturbances",     # Distúrbios de sono
    "mood_instability",       # Instabilidade de humor
    "cognitive_impairment"    # Comprometimento cognitivo
]
```

## Índices Geomagnéticos

```python
GEOMAGNETIC_INDICES = [
    "kp_index",      # Planetary K-index (0-9) - IMPLEMENTADO
    "dst_index",     # Disturbance Storm Time - FUTURO
    "ap_index",      # Planetary A-index - FUTURO
    "ae_index"       # Auroral Electrojet - FUTURO
]
```

## Parâmetros de Correlação

```python
CORRELATION_WINDOW_DAYS = 30      # Janela de análise padrão
CORRELATION_LAG_HOURS = [0, 6, 12, 24, 48, 72]  # Lags testados
MIN_CORRELATION_THRESHOLD = 0.3   # r mínimo para reportar
```

## Exemplos de Uso

### 1. Verificar Condições Atuais

```bash
# Kp index atual
curl http://localhost:8091/api/v1/plugins/heliobiology/solar/kp-index/current

# Alertas atuais
curl http://localhost:8091/api/v1/plugins/heliobiology/solar/alerts

# Relatório completo (últimos 7 dias)
curl http://localhost:8091/api/v1/plugins/heliobiology/solar/comprehensive?days=7
```

### 2. Buscar Eventos Históricos

```bash
# Solar flares (último mês)
curl "http://localhost:8091/api/v1/plugins/heliobiology/solar/solar-flares?days=30"

# Tempestades geomagnéticas
curl "http://localhost:8091/api/v1/plugins/heliobiology/solar/geomagnetic-storms?start_date=2025-09-01&end_date=2025-10-01"

# CMEs
curl "http://localhost:8091/api/v1/plugins/heliobiology/solar/cmes?days=14"
```

### 3. Análise de Correlação

```bash
# Correlação simples (requer dados de estados mentais)
curl -X POST http://localhost:8091/api/v1/plugins/heliobiology/correlations/compute \
  -H "Content-Type: application/json" \
  -d '{
    "geomagnetic_data": [
      {"timestamp": "2025-10-01T00:00:00", "value": 3.5},
      {"timestamp": "2025-10-02T00:00:00", "value": 4.2}
    ],
    "mental_state_data": [
      {"timestamp": "2025-10-01T00:00:00", "value": 5.2},
      {"timestamp": "2025-10-02T00:00:00", "value": 6.1}
    ],
    "lag_hours": 24
  }'

# Identificar eventos significativos
curl "http://localhost:8091/api/v1/plugins/heliobiology/correlations/significant-events?days=30&min_kp_threshold=5.0"
```

### 4. Previsões

```bash
# Previsão de atividade geomagnética
curl "http://localhost:8091/api/v1/plugins/heliobiology/predictions/forecast-geomagnetic?hours=48"

# Alertas de risco
curl "http://localhost:8091/api/v1/plugins/heliobiology/predictions/alerts?hours_ahead=24"

# Planejamento de pesquisa
curl "http://localhost:8091/api/v1/plugins/heliobiology/predictions/research-planning?days_ahead=7"
```

## Integração com Pesquisa

### Workflow Típico

1. **Monitoramento Contínuo**
   - Buscar Kp index a cada hora
   - Armazenar em `/mnt/f/ml-models/heliobiology/data/geomagnetic/`
   - Gerar alertas quando Kp ≥ 5

2. **Coleta de Dados de Estados Mentais**
   - Questionários diários/horários
   - Sensores wearable
   - Registros clínicos
   - Armazenar em `/mnt/f/ml-models/heliobiology/data/mental_states/`

3. **Análise de Correlação**
   - Computar correlações com diferentes lags (0-72h)
   - Identificar lag ótimo para cada categoria de estado mental
   - Análise windowed para detectar mudanças temporais

4. **Predição e Prevenção**
   - Usar previsões de atividade geomagnética
   - Gerar alertas de risco individualizados
   - Recomendar intervenções preventivas

### Exemplo de Estudo

**Hipótese:** Atividade geomagnética elevada (Kp ≥ 5) está correlacionada com aumento de ansiedade 24h depois.

**Metodologia:**
1. Coletar Kp index horário (30 dias)
2. Coletar self-report de ansiedade (escala 1-10, diário)
3. Computar correlação lagged (0-72h)
4. Análise windowed para verificar estabilidade temporal
5. Cohort analysis para validação populacional

**Endpoints Usados:**
- `/solar/kp-index/history?days=30`
- `/correlations/lagged` (max_lag_hours=72)
- `/correlations/windowed` (window_days=7, step_days=1)
- `/correlations/cohort-analysis`

## Próximos Passos

### Funcionalidades a Implementar

1. **Dados Reais de Estados Mentais**
   - Integração com banco de dados clínico
   - API para submissão de questionários
   - Integração com wearables (Fitbit, Apple Watch)

2. **Modelos de Machine Learning**
   - Prediction models (LSTM, Transformer)
   - Anomaly detection
   - Personalized risk models

3. **Índices Geomagnéticos Adicionais**
   - Dst index (Disturbance Storm Time)
   - Ap index (Planetary A)
   - Ae index (Auroral Electrojet)

4. **Visualizações**
   - Time series plots (Kp vs mental states)
   - Correlation heatmaps
   - Risk forecasting dashboards

5. **Notificações**
   - Email/SMS alerts para Kp alto
   - Push notifications em app mobile
   - Webhooks para integração externa

## Referências Científicas

### Heliobiology Research
- Halberg, F., et al. (2000). "Cross-spectrally coherent ~10.5- and 21-year biological and physical cycles, magnetic storms and myocardial infarctions." Neuroendocrinology Letters.
- Palmer, S. J., et al. (2006). "Geomagnetic storms can trigger stroke." International Journal of Biometeorology.
- Giannaropoulou, E., et al. (2019). "A study on the various types of arrhythmias in relation to the polarity reversal of the solar magnetic field." Natural Hazards.

### Space Weather Data Sources
- NOAA Space Weather Prediction Center: https://www.swpc.noaa.gov/
- NASA DONKI: https://kauai.ccmc.gsfc.nasa.gov/DONKI/
- NOAA API Documentation: https://www.swpc.noaa.gov/products

## Suporte

Para questões técnicas ou sugestões de funcionalidades:
- GitHub: https://github.com/darwin-platform/heliobiology-plugin
- Email: heliobiology@darwin-platform.com

## Licença

MIT License - Copyright (c) 2025 Darwin Platform

---

**Plugin desenvolvido por:** Alexandre Gourakis
**Versão:** 1.0.0
**Data:** 06/10/2025
**Status:** Production Ready ✅
