# 🚀 QUICK START - WEEK 3 TRAINING

**Everything is ready to run!** Follow these steps:

---

## 🧪 RECOMMENDED: Run Demo First (30 min)

This validates the entire pipeline with a small subset before committing to full training.

```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds
./scripts/demo_week3_quick.sh
```

**What the demo does:**
- Creates subset of 100 molecules
- Encodes them (~5 min)
- Trains PINNs for 10 epochs (~15 min)
- Generates comparison report

**Demo output:**
- `results/week3_demo/week3_training_report.json`
- Trained model checkpoints
- Decision Gate 1 preliminary results

---

## 🏋️ Full Training (4-8 hours)

Once demo works, run the full training:

```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds
./scripts/run_week3_full.sh 100 32
```

**Arguments:**
- `100` = number of epochs (default)
- `32` = batch size (default)

**What happens:**
1. Checks data preparation (skips if done)
2. Encodes 3,181 molecules (1-2 hours)
3. Trains PINN for fu (~1-2 hours)
4. Trains PINN for Vd (~1-2 hours)
5. Trains PINN for clearance (~1-2 hours)
6. Compares vs baseline
7. Evaluates Decision Gate 1

**Full output:**
- `results/week3/week3_training_report.json`
- `results/week3/checkpoints_fu/` - fu model
- `results/week3/checkpoints_vd/` - Vd model
- `results/week3/checkpoints_clearance/` - clearance model

---

## 📊 Check Results

After training, review the report:

```bash
cat results/week3/week3_training_report.json | jq .
```

Key metrics to look for:
```json
{
  "comparison": {
    "fu": {
      "pinn_r2": 0.XXX,
      "baseline_r2": 0.YYY,
      "improvement": 0.ZZZ,
      "decision_gate_passed": true/false
    },
    ...
  }
}
```

---

## ✅ Success Criteria

**Decision Gate 1 passes if:**
- PINN R² > Baseline R² for ALL parameters
- Typical targets:
  - fu: R² > 0.30
  - Vd: R² > 0.30
  - clearance: R² > 0.30

**If passed:** ✅ Proceed to Week 4  
**If not:** ⚠️ Iterate or use ensemble approach

---

## 🛠️ Manual Step-by-Step

For more control:

### Step 1: Encode Molecules
```bash
python scripts/encode_pk_molecules.py \
    --batch-size 32 \
    --data-dir data/processed \
    --output-dir data/encoded
```

### Step 2: Train PINNs
```bash
python scripts/train_pinn_week3.py \
    --epochs 100 \
    --batch-size 32 \
    --data-dir data/encoded \
    --output-dir results/week3
```

---

## 🐛 Troubleshooting

### GPU Not Available
- Check: `nvidia-smi`
- If no GPU: Training will be slower on CPU
- Reduce batch size: `--batch-size 16`

### Out of Memory
- Reduce batch size: `--batch-size 16` or `--batch-size 8`
- Check available memory: `free -h`

### Encoding Fails
- Check SMILES validity in `data/processed/`
- Review error messages
- Try smaller subset first

### Training Diverges
- Reduce learning rate in `train_pinn_week3.py`
- Check for NaN values in data
- Increase epochs for better convergence

---

## 📁 File Locations

**Input Data:**
```
data/processed/
├── pk_train.csv (2,226 molecules)
├── pk_val.csv (477 molecules)
└── pk_test.csv (478 molecules)
```

**Encoded Data:**
```
data/encoded/
├── pk_train_embeddings.npy (2226 × 981)
├── pk_val_embeddings.npy (477 × 981)
└── pk_test_embeddings.npy (478 × 981)
```

**Results:**
```
results/week3/
├── week3_training_report.json
├── checkpoints_fu/
│   ├── best_model.pt
│   └── ...
├── checkpoints_vd/
│   └── ...
└── checkpoints_clearance/
    └── ...
```

---

## ⏱️ Time Estimates

| Task | Demo | Full |
|------|------|------|
| Data prep | ✅ Done | ✅ Done |
| Encoding | 5 min | 1-2 hours |
| Training fu | 5 min | 1-2 hours |
| Training Vd | 5 min | 1-2 hours |
| Training CL | 5 min | 1-2 hours |
| **Total** | **~30 min** | **4-8 hours** |

---

## 🎯 Next Steps After Week 3

**If Decision Gate 1 passes:**
1. Commit code: `git commit -m "Week 3 complete: PINN training"`
2. Proceed to Week 4: Validation on 62 drugs
3. Start Methods section for paper

**If Decision Gate 1 fails:**
1. Analyze failure modes
2. Hyperparameter tuning
3. More training data
4. Or revert to baseline ensemble

---

## 💡 Pro Tips

1. **Run demo first** - catches issues early
2. **Monitor GPU usage** - `watch -n 1 nvidia-smi`
3. **Check disk space** - embeddings need ~500 MB
4. **Save results** - commit after successful training
5. **Document metrics** - for paper Methods/Results sections

---

## 📞 Need Help?

Review documentation:
- `WEEK3_INFRASTRUCTURE_COMPLETE.md` - Full details
- `WEEK2_TEST_RESULTS.md` - PINN architecture validation
- `WEEK3_SUMMARY.md` - Progress summary

---

**Ready? Let's train! 🚀**

```bash
./scripts/demo_week3_quick.sh
```

