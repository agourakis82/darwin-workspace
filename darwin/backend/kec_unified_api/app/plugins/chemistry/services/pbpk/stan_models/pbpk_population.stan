/*
 * PBPK Population Model - Bayesian Hierarchical Calibration
 * =========================================================
 * 
 * Calibrates PBPK parameters using aggregated PK data from multiple drugs.
 * 
 * Data: Mean ± SD of Cmax and AUC for N drugs
 * 
 * Parameters to estimate:
 * - Population means for CL, Vd, ka
 * - Inter-drug variability (omega)
 * - Covariate effects (logP, molecular weight)
 * - Observation error (sigma)
 * 
 * Model structure:
 * - Log-normal random effects for drug-specific parameters
 * - Allometric scaling for molecular weight
 * - Lipophilicity effects (logP) on clearance and volume
 * 
 * Author: Dr. Demetrios Chiuratto Agourakis
 * Date: October 21, 2025
 */

data {
  int<lower=1> N_drugs;           // Number of drugs
  
  // Observed PK parameters (mean ± SD)
  vector[N_drugs] Cmax_obs;       // Observed Cmax (mean)
  vector<lower=0>[N_drugs] Cmax_sd;  // Cmax standard deviation
  vector[N_drugs] AUC_obs;        // Observed AUC (mean)
  vector<lower=0>[N_drugs] AUC_sd;   // AUC standard deviation
  
  // Dosing and molecular properties
  vector[N_drugs] dose;           // Dose (mg)
  vector[N_drugs] logP;           // LogP (lipophilicity)
  vector[N_drugs] mol_weight;     // Molecular weight (g/mol)
}

transformed data {
  // Standardize covariates for numerical stability
  vector[N_drugs] logP_std;
  vector[N_drugs] mw_std;
  real logP_mean = mean(logP);
  real logP_sd = sd(logP);
  real mw_mean = mean(mol_weight);
  real mw_sd = sd(mol_weight);
  
  logP_std = (logP - logP_mean) / logP_sd;
  mw_std = (mol_weight - mw_mean) / mw_sd;
}

parameters {
  // Population parameters (log-scale for positivity)
  real mu_log_CL;      // Population mean clearance (L/h)
  real mu_log_Vd;      // Population mean volume of distribution (L)
  real mu_log_ka;      // Population mean absorption rate (1/h)
  real mu_log_F;       // Population mean bioavailability (fraction)
  
  // Inter-drug variability (omega)
  real<lower=0> omega_CL;
  real<lower=0> omega_Vd;
  real<lower=0> omega_ka;
  real<lower=0> omega_F;
  
  // Drug-specific random effects (standardized)
  vector[N_drugs] eta_CL;
  vector[N_drugs] eta_Vd;
  vector[N_drugs] eta_ka;
  vector[N_drugs] eta_F;
  
  // Covariate effects
  real beta_CL_logP;      // Effect of logP on CL
  real beta_CL_mw;        // Effect of MW on CL (allometric scaling)
  real beta_Vd_logP;      // Effect of logP on Vd
  real beta_Vd_mw;        // Effect of MW on Vd
  real beta_F_logP;       // Effect of logP on bioavailability
  
  // Observation error
  real<lower=0> sigma_Cmax;  // Proportional error for Cmax
  real<lower=0> sigma_AUC;   // Proportional error for AUC
}

transformed parameters {
  // Drug-specific PK parameters
  vector[N_drugs] CL;
  vector[N_drugs] Vd;
  vector[N_drugs] ka;
  vector[N_drugs] F;
  
  // Predicted PK outcomes
  vector[N_drugs] Cmax_pred;
  vector[N_drugs] AUC_pred;
  
  // Calculate drug-specific parameters with covariates
  for (i in 1:N_drugs) {
    // Clearance: includes logP and MW effects
    CL[i] = exp(mu_log_CL 
                + beta_CL_logP * logP_std[i] 
                + beta_CL_mw * mw_std[i]
                + omega_CL * eta_CL[i]);
    
    // Volume: includes logP and MW effects
    Vd[i] = exp(mu_log_Vd 
                + beta_Vd_logP * logP_std[i]
                + beta_Vd_mw * mw_std[i]
                + omega_Vd * eta_Vd[i]);
    
    // Absorption rate
    ka[i] = exp(mu_log_ka + omega_ka * eta_ka[i]);
    
    // Bioavailability: affected by logP (lipophilicity)
    F[i] = inv_logit(mu_log_F 
                     + beta_F_logP * logP_std[i]
                     + omega_F * eta_F[i]);
  }
  
  // PBPK predictions (1-compartment approximation for calibration)
  for (i in 1:N_drugs) {
    // Cmax = (F * dose * ka) / (Vd * (ka - CL/Vd))  [oral dosing]
    real ke = CL[i] / Vd[i];  // Elimination rate constant
    
    if (ka[i] > ke) {
      Cmax_pred[i] = (F[i] * dose[i] * ka[i]) / (Vd[i] * (ka[i] - ke));
    } else {
      // Avoid numerical issues when ka ≈ ke
      Cmax_pred[i] = (F[i] * dose[i]) / (2 * Vd[i]);
    }
    
    // AUC = (F * dose) / CL
    AUC_pred[i] = (F[i] * dose[i]) / CL[i];
  }
}

model {
  // PRIORS (weakly informative, based on literature)
  
  // Population parameters (log-scale)
  mu_log_CL ~ normal(log(10), 1.5);    // CL ~ 10 L/h (range: 1-100)
  mu_log_Vd ~ normal(log(100), 1.5);   // Vd ~ 100 L (range: 10-1000)
  mu_log_ka ~ normal(log(1), 1);       // ka ~ 1 h^-1 (range: 0.1-10)
  mu_log_F ~ normal(0, 1);             // F ~ 0.5 (logit scale)
  
  // Inter-drug variability (moderate: 30-50% CV)
  omega_CL ~ normal(0, 0.5);
  omega_Vd ~ normal(0, 0.5);
  omega_ka ~ normal(0, 0.5);
  omega_F ~ normal(0, 0.5);
  
  // Random effects (standardized normal)
  eta_CL ~ normal(0, 1);
  eta_Vd ~ normal(0, 1);
  eta_ka ~ normal(0, 1);
  eta_F ~ normal(0, 1);
  
  // Covariate effects (regularized)
  beta_CL_logP ~ normal(0, 0.3);   // Higher logP → lower CL (renal clearance)
  beta_CL_mw ~ normal(-0.75, 0.2); // Allometric scaling (MW^-0.75)
  beta_Vd_logP ~ normal(0.5, 0.3); // Higher logP → higher Vd (lipophilicity)
  beta_Vd_mw ~ normal(1.0, 0.2);   // Allometric scaling (MW^1.0)
  beta_F_logP ~ normal(0, 0.3);    // LogP effect on absorption
  
  // Observation error (proportional)
  sigma_Cmax ~ normal(0, 0.3);  // ~30% CV
  sigma_AUC ~ normal(0, 0.3);   // ~30% CV
  
  // LIKELIHOOD (lognormal for positive PK data)
  // Using measurement error (Cmax_sd, AUC_sd) from data
  
  for (i in 1:N_drugs) {
    // Total variance = model error² + measurement error²
    real total_sd_Cmax = sqrt(square(sigma_Cmax * Cmax_pred[i]) + square(Cmax_sd[i]));
    real total_sd_AUC = sqrt(square(sigma_AUC * AUC_pred[i]) + square(AUC_sd[i]));
    
    // Lognormal likelihood
    Cmax_obs[i] ~ lognormal(log(Cmax_pred[i]), total_sd_Cmax / Cmax_pred[i]);
    AUC_obs[i] ~ lognormal(log(AUC_pred[i]), total_sd_AUC / AUC_pred[i]);
  }
}

generated quantities {
  // Posterior predictive checks
  vector[N_drugs] Cmax_pred_rep;
  vector[N_drugs] AUC_pred_rep;
  
  // Prediction error metrics
  vector[N_drugs] Cmax_fold_error;
  vector[N_drugs] AUC_fold_error;
  real within_2fold_Cmax;
  real within_2fold_AUC;
  
  // Back-transformed population parameters
  real CL_typical = exp(mu_log_CL);
  real Vd_typical = exp(mu_log_Vd);
  real ka_typical = exp(mu_log_ka);
  real F_typical = inv_logit(mu_log_F);
  
  // Generate replicated data and calculate fold errors
  for (i in 1:N_drugs) {
    real total_sd_Cmax = sqrt(square(sigma_Cmax * Cmax_pred[i]) + square(Cmax_sd[i]));
    real total_sd_AUC = sqrt(square(sigma_AUC * AUC_pred[i]) + square(AUC_sd[i]));
    
    Cmax_pred_rep[i] = lognormal_rng(log(Cmax_pred[i]), total_sd_Cmax / Cmax_pred[i]);
    AUC_pred_rep[i] = lognormal_rng(log(AUC_pred[i]), total_sd_AUC / AUC_pred[i]);
    
    // Fold errors
    Cmax_fold_error[i] = Cmax_pred[i] / Cmax_obs[i];
    AUC_fold_error[i] = AUC_pred[i] / AUC_obs[i];
  }
  
  // Within 2-fold percentage (element-wise check)
  {
    int count_Cmax = 0;
    int count_AUC = 0;
    for (i in 1:N_drugs) {
      if (Cmax_fold_error[i] >= 0.5 && Cmax_fold_error[i] <= 2.0)
        count_Cmax += 1;
      if (AUC_fold_error[i] >= 0.5 && AUC_fold_error[i] <= 2.0)
        count_AUC += 1;
    }
    within_2fold_Cmax = 1.0 * count_Cmax / N_drugs;
    within_2fold_AUC = 1.0 * count_AUC / N_drugs;
  }
}

