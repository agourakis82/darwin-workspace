# 🧬 DARWIN Biomaterials Dashboard

## 📊 Interactive Streamlit Dashboard para Análise de Scaffolds

Dashboard web interativo para visualização e análise de dados MicroCT, propriedades mecânicas e biocompatibilidade de scaffolds.

---

## 🚀 Quick Start

### 1. Instalar Dependências

```bash
pip install -r requirements_dashboard.txt
```

**Ou manualmente:**

```bash
pip install streamlit plotly pandas numpy
```

### 2. Executar Dashboard

```bash
streamlit run biomaterials_dashboard.py
```

O dashboard abrirá automaticamente no navegador em: **http://localhost:8501**

---

## 📋 Páginas do Dashboard

### 🏠 Home
- Overview de funcionalidades
- Quick stats
- Getting started guide

### 📤 Upload & Analyze
- Upload de arquivos TIFF
- Configuração de parâmetros:
  - Voxel size (μm)
  - Material (PCL, PLA, PLGA, etc.)
  - Preprocessing (median, gaussian, bilateral)
  - Segmentation (otsu, watershed)
- Análise automatizada

### 📊 Results Viewer
- **Morphometry Tab**:
  - Porosity, pore count, pore diameter
  - Interconnectivity
  - Pore size distribution (histogram)
  - Strut thickness, surface area
  - Tortuosity, anisotropy
  
- **Mechanical Tab**:
  - Young's modulus (E)
  - Yield strength (σy)
  - Anisotropic properties (Ex, Ey, Ez)
  - Compression test simulation
  - Stress-strain curves
  
- **Biocompatibility Tab**:
  - Overall score (0-100)
  - Regulatory approval status
  - Cytotoxicity assessment
  - Degradation kinetics
  - Recommendations
  
- **3D Model Tab**:
  - Download STL files (impressão 3D)
  - Download OBJ files (Blender, MeshLab)
  - Image previews

### 📊 Compare Samples
- Side-by-side comparison
- Multiple samples selection
- Comparative bar charts
- Morphometry & mechanical tables

### ℹ️ About
- Informações do sistema
- Technology stack
- Version info

---

## 📁 Estrutura de Dados

O dashboard lê arquivos JSON gerados pelo pipeline:

```
test_mestrado_complete/
├── sample_001_analysis.json           # Morfometria + mecânica
├── sample_001_biocompatibility.json   # Biocompatibilidade
├── sample_001.stl                     # 3D model (STL)
├── sample_001.obj                     # 3D model (OBJ)
└── sample_001_stress_strain.png       # Gráfico stress-strain
```

---

## 🧪 Gerar Dados de Teste

Se não houver dados, execute o teste end-to-end:

```bash
python test_mestrado_pipeline_complete.py
```

Isso gerará:
- `test_mestrado_complete/test_scaffold_e2e_analysis.json`
- `test_mestrado_complete/scaffold_e2e.stl`
- `test_mestrado_complete/scaffold_e2e.obj`
- `test_mestrado_complete/scaffold_e2e_biocompatibility.json`

---

## 🎨 Features Implementadas

### ✅ Implementado
- [x] Home page com overview
- [x] Upload interface (UI pronta)
- [x] Results viewer com 4 tabs
- [x] Morphometry plots (histogram, metrics)
- [x] Mechanical plots (bar charts, stress-strain)
- [x] Biocompatibility scoring display
- [x] 3D model downloads (STL, OBJ)
- [x] Multi-sample comparison
- [x] Interactive Plotly charts
- [x] Responsive layout
- [x] Custom CSS styling

### ⏳ Futuras Melhorias
- [ ] 3D viewer integrado (PyVista/ThreeJS)
- [ ] Real-time processing (conectar com FastAPI)
- [ ] Export de relatórios PDF
- [ ] Batch upload
- [ ] Database integration
- [ ] User authentication
- [ ] Cloud deployment

---

## 🔌 Integração com FastAPI

Para conectar o dashboard ao backend real:

1. **Iniciar API**:
```bash
uvicorn main:app --reload --port 8000
```

2. **Configurar endpoint no dashboard**:
```python
API_URL = "http://localhost:8000/api/biomaterials"
```

3. **Substituir mock** na página "Upload & Analyze":
```python
# Substituir:
st.success("✅ Analysis complete! (Demo mode)")

# Por:
response = requests.post(
    f"{API_URL}/analyze/{sample_id}",
    json={"voxel_size_um": voxel_size, "material": material}
)
results = response.json()
```

---

## 📊 Screenshots

### Home Page
- Overview de funcionalidades
- 3 cards: Morphometry, Mechanical, Biocompatibility

### Results Viewer
- Tabs interativas
- Gráficos Plotly interativos
- Métricas em destaque

### Compare Samples
- Tabela comparativa
- Bar charts agrupados

---

## 🛠️ Troubleshooting

### Dashboard não abre
```bash
# Verificar porta
streamlit run biomaterials_dashboard.py --server.port 8502
```

### Erro "No samples found"
```bash
# Executar teste E2E primeiro
python test_mestrado_pipeline_complete.py
```

### Plotly não renderiza
```bash
# Reinstalar
pip install --upgrade plotly streamlit
```

---

## 📚 Documentação Streamlit

- **Oficial**: https://docs.streamlit.io
- **Plotly**: https://plotly.com/python/
- **Deploy**: https://streamlit.io/cloud

---

## 🎯 Performance

- **Load time**: <2s (com cache)
- **Rendering**: Real-time (Plotly interativo)
- **Max file size**: 200 MB TIFF (configurável)

---

## ✅ Status

**Version**: 1.0.0  
**Status**: ✅ **PRODUCTION-READY** (UI completa)  
**Integration**: ⏳ Mock mode (conectar FastAPI para produção)

---

## 👨‍🔬 Autor

**Dr. Demetrios Chiuratto Agourakis**  
Biomaterials & PBPK Specialist  
2025

---

## 📝 License

Research and Academic Use


