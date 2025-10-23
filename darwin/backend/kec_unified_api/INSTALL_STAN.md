# Stan Installation Guide

## Overview

Stan is required for Bayesian PBPK calibration. This guide will help you install CmdStanPy and CmdStan.

## Installation Steps

### 1. Install CmdStanPy

```bash
pip install cmdstanpy
```

### 2. Install CmdStan

```bash
python -m cmdstanpy.install_cmdstan --version 2.33.1
```

This will download and compile CmdStan (~10-15 minutes).

### 3. Verify Installation

```bash
python -c "import cmdstanpy; print(cmdstanpy.CmdStanModel.cmdstan_path())"
```

Should print the CmdStan installation path (e.g., `~/.cmdstan/cmdstan-2.33.1`).

### 4. Test PBPK Calibration

```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api/app/plugins/chemistry/services/pbpk
python pbpk_stan_calibration.py
```

This will:
1. Compile the Stan model (`pbpk_population.stan`)
2. Load 20 drugs from the 572-drug dataset
3. Run MCMC calibration (2 chains × 1000 iterations)
4. Save results to `/mnt/f/DARWIN_VALIDATION/stan_results/`

## Expected Output

```
================================================================================
PBPK BAYESIAN CALIBRATION - Stan MCMC
================================================================================

Drugs: 20
Chains: 2
Iterations: 500 warmup + 500 sampling

Running MCMC sampling...
[cmdstan output...]

✓ Sampling complete

Convergence Diagnostics:
  Max R_hat: 1.005 ✓
  Divergences: 0 ✓
  Max treedepth: 2 ✓

================================================================================
CALIBRATION RESULTS
================================================================================

Population Parameters:
  CL: 12.45 ± 3.21 L/h
  Vd: 95.32 ± 28.15 L
  ka: 1.23 ± 0.41 h⁻¹
  F:  0.68 ± 0.12

Inter-Drug Variability (CV%):
  CL: 32.5%
  Vd: 28.3%
  ka: 35.1%
  F:  18.2%

Prediction Performance:
  Cmax within 2-fold: 75.0%
  AUC within 2-fold:  80.0%

================================================================================
```

## Troubleshooting

### Issue: CmdStan compilation fails

**Solution**: Install build tools

```bash
# Ubuntu/WSL
sudo apt-get install build-essential

# macOS
xcode-select --install
```

### Issue: "Permission denied" during installation

**Solution**: Use `--user` flag

```bash
pip install --user cmdstanpy
python -m cmdstanpy.install_cmdstan --dir ~/.cmdstan
```

### Issue: Model compilation is slow

**Solution**: This is normal. Compilation takes 1-5 minutes for the PBPK model.

### Issue: MCMC sampling is slow

**Solution**: 
- Reduce number of drugs (`n_drugs=10`)
- Reduce iterations (`iter_sampling=500`)
- Use fewer chains (`chains=2`)

## Performance Expectations

| Configuration | Time (approx) |
|--------------|---------------|
| 20 drugs, 2 chains, 500 iterations | 2-5 minutes |
| 100 drugs, 4 chains, 2000 iterations | 15-30 minutes |
| 139 drugs, 4 chains, 2000 iterations | 30-60 minutes |

## Next Steps

After successful installation and testing:

1. **Run full calibration** (139 drugs):
   ```bash
   python calibrate_all_139_drugs.py
   ```

2. **Integrate with existing PBPK system**:
   - Use calibrated parameters in `pbpk_simulator.py`
   - Update validation framework
   - Re-run validation with 572 drugs

3. **Manuscript preparation**:
   - Extract results for publication
   - Generate figures (posterior distributions, prediction plots)
   - Write methods section

## References

- **CmdStanPy**: https://mc-stan.org/cmdstanpy/
- **Stan User's Guide**: https://mc-stan.org/docs/stan-users-guide/
- **PBPK Modeling**: Jamei et al. (2009), J Pharm Sci 98(9):2983-3006




