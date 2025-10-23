# DARWIN Plugin: Biomaterials

> Independent microservice for biomaterials research and KEC 2.0 analysis

## Features

- **KEC 2.0 Analysis**: H_spectral, k_forman, k_ollivier, sigma, phi, d_perc
- **MicroCT Processing**: 3D scaffold image processing
- **GNN Prediction**: Neural network for scaffold optimization
- **Percolation Analysis**: Connectivity and percolation diameter

## gRPC Interface

### KECService

```protobuf
service KECService {
  rpc Analyze(ScaffoldAnalysisRequest) returns (ScaffoldAnalysisResponse);
  rpc StreamData(stream DataChunk) returns (stream DataChunk);
}
```

### Results

```python
{
  "H_spectral": 0.78,        # von Neumann entropy
  "k_forman_mean": 0.45,     # Forman curvature
  "k_ollivier_mean": 0.52,   # Ollivier-Ricci curvature (approx)
  "sigma": 1.45,             # Small-worldness
  "phi": 0.68,               # Small-World Propensity
  "d_perc_um": 185.5,        # Percolation diameter (μm)
  "sigma_Q": 0.42            # Quantum coherence (optional)
}
```

## Requirements

- **GPU**: 1x NVIDIA with 8+ GB VRAM
- **RAM**: 16-32 GB
- **CPU**: 4-8 cores
- **CUDA**: 11.8+

## Build

```bash
docker build -t darwin-plugin-biomaterials:2.0.0 .
```

## Deploy

```bash
kubectl apply -f k8s/deployment.yaml
```

## Test

```bash
# Port forward
kubectl port-forward -n darwin svc/darwin-plugin-biomaterials 50052:50052

# Test gRPC
grpcurl -plaintext localhost:50052 darwin.kec.v1.KECService/Analyze \
  -d '{"dataset_id":"test001","include_ollivier_ricci":true}'
```

## Development

### Local Run

```bash
# Install dependencies
pip install -r requirements.txt

# Generate protos
python3 -m grpc_tools.protoc -I./protos --python_out=./app/protos --grpc_python_out=./app/protos protos/kec/v1/kec.proto protos/plugin/v1/plugin.proto

# Run
cd app && uvicorn main:app --host 0.0.0.0 --port 8001
```

## Scientific Compliance

Implements KEC 2.0 as per approved research project:
- **Spectral Entropy** (von Neumann)
- **Forman-Ricci Curvature**
- **Ollivier-Ricci Curvature** (approximated, optional)
- **Small-Worldness** (σ, Humphries & Gurney)
- **Small-World Propensity** (φ)
- **Percolation Diameter** (d_perc)
- **Quantum Coherence** (σ_Q, gated feature)

## License

MIT

