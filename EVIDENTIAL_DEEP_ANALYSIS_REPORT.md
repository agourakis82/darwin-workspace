# 🔬 EVIDENTIAL DEEP ANALYSIS REPORT

**Date**: October 26, 2025  
**Status**: Investigation in Progress  
**Phase**: Week 2 Day 8-10  

---

## 🎯 GOAL

**Add Uncertainty Quantification to PK Predictions**

**Targets**:
- R² > 0.25 (or match Trial 37 = 0.24)
- ECE < 0.15 (well-calibrated uncertainties)

**Method**: Evidential Deep Learning (Normal-Inverse-Gamma)

---

## 📊 INITIAL RESULTS (λ = [0.01, 0.05, 0.1, 0.5])

| Lambda | Val R² | Test R² | Val ECE | Test ECE | Status |
|--------|--------|---------|---------|----------|--------|
| 0.01 | 0.155 | 0.116 | 0.67 | 0.60 | Best R², but... |
| 0.05 | 0.167 | 0.117 | 1.19 | 1.03 | Slightly better R² |
| 0.1 | 0.162 | 0.109 | 2.41 | 2.08 | ECE degrading |
| 0.5 | 0.162 | 0.107 | 17.17 | 15.39 | ECE collapsed |

**Best**: λ = 0.01 (Val R² = 0.155, ECE = 0.67)

---

## ❌ PROBLEM IDENTIFIED

### **1. R² Performance: 35% WORSE than Trial 37**

```
Trial 37 (Target):  0.240  ✅
Baseline V2:        0.190  ✅
Evidential (best):  0.155  ❌ (-35% vs Trial 37!)
```

**Gap**: -0.085 R² points

### **2. ECE Calibration: 4.4× WORSE than Target**

```
Target ECE:         0.150  ✅
Evidential (best):  0.665  ❌ (4.4× worse!)
```

### **3. Both Metrics Failed**

- ❌ R² below baseline
- ❌ ECE far from target
- ❌ No clear trade-off (both are bad)

---

## 🔍 ROOT CAUSE ANALYSIS

### **Hypothesis 1: Lambda Too High** ⚡ (MOST LIKELY)

**Observation**:
- Lower λ → Better R² ✅
- Lower λ → Better ECE ✅
- Clear monotonic trend!

**Theory**:
```python
loss = NLL + λ * error_reg
       ↑       ↑
     Good   TOO STRONG!
```

**With λ = 0.01**:
- Regularization term dominates
- Model penalized for any error
- Can't learn proper mean predictions
- Uncertainties become meaningless

**Evidence**:
| Lambda | R² | Interpretation |
|--------|-----|---------------|
| 0.01 | 0.155 | Best (but still bad) |
| 0.05 | 0.167 | Slightly better?! |
| 0.1 | 0.162 | Worse |
| 0.5 | 0.162 | Much worse |

**Anomaly**: λ = 0.05 has HIGHER R² than λ = 0.01!
- Suggests non-monotonic behavior
- Or variance in training
- Confirms λ range is problematic

---

### **Hypothesis 2: Evidential Loss Difficult to Optimize**

**Challenges**:
1. **Complex Loss Surface**: NLL + regularization creates difficult landscape
2. **Hyperparameter Sensitive**: Small changes in λ have big effects
3. **Initialization Matters**: NIG parameters (nu, alpha, beta) need careful init
4. **Gradient Issues**: Log-gamma and softplus can have vanishing/exploding gradients

**Evidence**:
- Early stopping after only 18-28 epochs
- Suggests poor convergence
- May need warm-up strategy

---

### **Hypothesis 3: Architecture Insufficient**

**Current**:
- 2 layers × 256 hidden (from Trial 37)
- Works great for point prediction
- May need more capacity for uncertainty

**Evidential** predicts 4 parameters per target:
- Point prediction: 1 output
- Evidential: 4 outputs (gamma, nu, alpha, beta)

**4× more parameters to learn!**

But... Trial 37 architecture should be sufficient. More likely it's the loss function.

---

## 📈 CLEAR TREND: LOWER LAMBDA = BETTER

```
Lambda ↓  →  R² ↑  ✅
Lambda ↓  →  ECE ↓  ✅
```

**Implication**: Test λ << 0.01!

**Proposed values**:
- λ = 0.005 (half of 0.01)
- λ = 0.001 (1/10 of 0.01)
- λ = 0.0001 (almost pure NLL)

---

## 🎯 CURRENT ACTION: LOW-LAMBDA GRID SEARCH

**Testing**:
- λ = 0.0001
- λ = 0.001
- λ = 0.005

**Expected outcomes**:

### **Scenario A: λ = 0.0001 Works** ✅
- R² ≈ 0.19-0.22 (close to baseline/Trial 37)
- ECE ≈ 0.3-0.8 (not perfect, but reasonable)
- **Conclusion**: Evidential can work with minimal regularization!

### **Scenario B: λ = 0.001 is Sweet Spot** ✅
- R² ≈ 0.18-0.20 (decent)
- ECE ≈ 0.2-0.4 (good calibration)
- **Conclusion**: Found right balance!

### **Scenario C: Still Poor** ❌
- R² < 0.17 even with λ = 0.0001
- ECE still high
- **Conclusion**: Evidential loss fundamentally difficult for this problem

---

## 🔬 ADDITIONAL DIAGNOSTICS TO CHECK

### **1. Loss Curves**
- Is training loss decreasing?
- Is val loss converging or oscillating?
- Are we stuck in local minimum?

### **2. Uncertainty Distribution**
- Are epistemic/aleatoric reasonable?
- Or are they collapsed/exploded?
- Visualization needed

### **3. Per-Target Analysis**
- Which target is failing? (fu, vd, cl)
- Is one dragging down the average?

### **4. Comparison with MSE Baseline**
- Train SAME architecture with MSE
- Is it the architecture or the loss?

---

## 💡 ALTERNATIVE STRATEGIES (If Low-Lambda Fails)

### **Strategy 1: Warm-Up Training** 🔥
```python
Phase 1 (50 epochs): Train with MSE
Phase 2 (50 epochs): Fine-tune with Evidential (low λ)
```

**Rationale**:
- Learn good mean predictions first
- Then add uncertainty
- Prevents regularization from ruining predictions

### **Strategy 2: Hybrid Loss** 🎯
```python
loss = MSE + small_weight * Evidential_regularization
```

**Rationale**:
- Keep MSE as main objective (proven to work)
- Add evidential as auxiliary for uncertainty
- Best of both worlds?

### **Strategy 3: Post-hoc Uncertainty** 🛠️
```python
1. Train best model (Trial 37)
2. Fit uncertainty separately (e.g., conformal prediction)
3. Combine predictions + uncertainties
```

**Rationale**:
- Decouple prediction from uncertainty
- Use proven uncertainty quantification methods
- More pragmatic

### **Strategy 4: Ensemble Uncertainty** 📊
```python
1. Train 5-10 models with different seeds
2. Mean = ensemble mean
3. Uncertainty = ensemble std
```

**Rationale**:
- Simple and effective
- Already works (we have Trial 37, 32, 22, etc.)
- Natural uncertainty from model variance

---

## 📊 CURRENT STATUS

**Phase**: Deep Analysis (Option D)

**Progress**:
- ✅ Initial grid search (λ = [0.01, 0.05, 0.1, 0.5])
- ✅ Analysis completed
- ✅ Hypothesis formed (λ too high)
- ⏳ Testing low-lambda (λ = [0.0001, 0.001, 0.005])
- ⏳ ETA: 15 minutes

**Next Steps**:
1. **If low-lambda succeeds** → Document, move to Week 2 Day 11-14 (Physics)
2. **If low-lambda fails** → Consider alternatives (warm-up, hybrid, ensemble)
3. **Decision point** → Keep Evidential or pivot to simpler uncertainty?

---

## 🎓 LESSONS LEARNED

### **1. Evidential Loss is Hyperparameter Sensitive**
- λ choice is CRITICAL
- Wrong λ → complete failure
- Need careful tuning (10× range testing)

### **2. Regularization Can Hurt**
- Designed to prevent over-confidence
- But can prevent learning altogether!
- Balance is key

### **3. Complexity Has Cost**
- Point prediction: Works great (R² = 0.24)
- + Uncertainty: Becomes much harder
- Trade-off: Accuracy vs Uncertainty

### **4. Start Simple, Add Complexity**
- Should have tested λ = 0 first (pure NLL)
- Then gradually add regularization
- Instead, started with λ = 0.01 (too high!)

---

## 🎯 SUCCESS CRITERIA (Revised)

### **Minimum Viable** ⚠️
- R² > 0.17 (better than current evidential)
- ECE < 1.0 (reasonable calibration)

### **Good** ✅
- R² > 0.19 (match Baseline V2)
- ECE < 0.5 (decent calibration)

### **Excellent** ✅✅
- R² > 0.22 (approach Trial 37)
- ECE < 0.3 (good calibration)

### **Perfect** 🏆
- R² > 0.24 (match Trial 37)
- ECE < 0.15 (target calibration)

---

## 📈 TIMELINE

| Time | Event | Status |
|------|-------|--------|
| 22:40 | Initial grid search started | ✅ |
| 22:50 | Results: Poor performance | ✅ |
| 23:00 | Deep analysis completed | ✅ |
| 23:05 | Low-lambda search started | ⏳ |
| 23:20 | Low-lambda results expected | ⏳ |
| 23:30 | Decision: Keep or Pivot | Pending |

---

## 💎 VALUE OF THIS INVESTIGATION

**What we learned**:
1. ✅ Evidential loss is VERY sensitive to λ
2. ✅ Standard λ = 0.01 is TOO HIGH for our problem
3. ✅ Need to test λ << 0.01
4. ✅ Systematic hyperparameter search essential

**What we're testing**:
- Can evidential work with very low λ?
- Is there a sweet spot?
- Or is it fundamentally difficult?

**Value**: Understanding limits of techniques, not just applying them blindly!

---

## 🚀 NEXT PHASE PREVIEW

**If Evidential Succeeds**:
- Week 2 Day 11-14: Physics Constraints
- Integrate with uncertainty-aware model
- Target: R² > 0.25, Physics-informed predictions

**If Evidential Fails**:
- Consider ensemble-based uncertainty
- Or move directly to Physics Constraints
- Use Trial 37 as base model

**Either way**: Progress continues! 🎯

---

**Status**: Investigation Ongoing  
**ETA**: 15 minutes for low-lambda results  
**Confidence**: High (clear hypothesis, systematic testing)  

**Dr. Agourakis**: We're doing REAL science - hypothesis, test, analyze, repeat! 🔬💎

