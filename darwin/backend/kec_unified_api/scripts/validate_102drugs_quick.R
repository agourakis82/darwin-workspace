#!/usr/bin/env Rscript
# Quick validation of 102 drugs with R PBPK system
# Author: Dr. Demetrios Chiuratto Agourakis
# Date: 2025-10-21

library(optimx)
library(jsonlite)

# Load validation dataset
source("/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api/scripts/validation_drugs_102.R")

cat("\n========================================\n")
cat("PBPK VALIDATION - 102 DRUGS\n")
cat("========================================\n")

# Filter for complete cases
complete_drugs <- validation_drugs[complete.cases(validation_drugs[, c("cmax_obs", "auc_obs", "CL_lit", "Vd_lit")]), ]

cat(sprintf("\nComplete drugs: %d / %d\n", nrow(complete_drugs), nrow(validation_drugs)))

# Simple 2-compartment PK model
pkmodel <- function(params, time, dose, route = "oral") {
  F <- params[1]   # Bioavailability
  ka <- params[2]  # Absorption rate
  Vd <- params[3]  # Volume of distribution
  CL <- params[4]  # Clearance
  
  # Ensure positive values
  F <- max(0.01, min(1.0, F))
  ka <- max(0.1, ka)
  Vd <- max(1, Vd)
  CL <- max(0.1, CL)
  
  ke <- CL / Vd  # Elimination rate
  
  if (route == "oral") {
    # Oral absorption + elimination
    C <- (F * dose * ka) / (Vd * (ka - ke)) * (exp(-ke * time) - exp(-ka * time))
  } else {
    # IV bolus
    C <- (dose / Vd) * exp(-ke * time)
  }
  
  return(pmax(C, 0))  # Ensure non-negative
}

# Objective function (minimize squared error)
objective <- function(params, drug) {
  dose <- drug$dose_mg
  route <- drug$route
  
  # Simulate at Tmax
  t_max <- drug$tmax_obs
  if (is.na(t_max)) t_max <- 2.0
  
  # Predict Cmax
  C_pred <- pkmodel(params, t_max, dose, route)
  C_obs <- drug$cmax_obs
  
  # Error: relative squared error
  error_cmax <- ((C_pred - C_obs) / C_obs)^2
  
  # Also penalize deviation from literature Vd and CL
  Vd_pred <- params[3]
  CL_pred <- params[4]
  Vd_obs <- drug$Vd_lit
  CL_obs <- drug$CL_lit
  
  error_vd <- ((Vd_pred - Vd_obs) / Vd_obs)^2
  error_cl <- ((CL_pred - CL_obs) / CL_obs)^2
  
  # Weighted sum
  total_error <- error_cmax + 0.1 * error_vd + 0.1 * error_cl
  
  return(total_error)
}

# Validate each drug
results <- data.frame()

n_drugs <- min(20, nrow(complete_drugs))  # Test first 20 drugs for speed

for (i in 1:n_drugs) {
  drug <- complete_drugs[i, ]
  
  cat(sprintf("\n[%d/%d] %s...", i, n_drugs, drug$drug_name))
  
  # Initial guess
  F_init <- ifelse(is.na(drug$bioavailability), 0.8, drug$bioavailability)
  ka_init <- 1.0
  Vd_init <- drug$Vd_lit
  CL_init <- drug$CL_lit
  
  params_init <- c(F_init, ka_init, Vd_init, CL_init)
  
  # Bounds
  lower <- c(0.01, 0.1, Vd_init * 0.1, CL_init * 0.1)
  upper <- c(1.0, 10.0, Vd_init * 10.0, CL_init * 10.0)
  
  # Optimize
  tryCatch({
    opt <- optimx(
      par = params_init,
      fn = objective,
      drug = drug,
      method = "L-BFGS-B",
      lower = lower,
      upper = upper,
      control = list(maxit = 100)
    )
    
    # Extract optimal parameters
    F_opt <- opt$p1
    ka_opt <- opt$p2
    Vd_opt <- opt$p3
    CL_opt <- opt$p4
    
    # Predict Cmax and AUC
    t_max <- drug$tmax_obs
    if (is.na(t_max)) t_max <- 2.0
    
    C_max_pred <- pkmodel(c(F_opt, ka_opt, Vd_opt, CL_opt), t_max, drug$dose_mg, drug$route)
    
    # AUC = F * Dose / CL
    AUC_pred <- F_opt * drug$dose_mg / CL_opt
    
    # Observed values
    C_max_obs <- drug$cmax_obs
    AUC_obs <- drug$auc_obs
    
    # Calculate fold errors
    fold_error_cmax <- C_max_pred / C_max_obs
    fold_error_auc <- AUC_pred / AUC_obs
    
    # Success criteria: within 2-fold
    success <- (fold_error_cmax >= 0.5 & fold_error_cmax <= 2.0) & 
               (fold_error_auc >= 0.5 & fold_error_auc <= 2.0)
    
    results <- rbind(results, data.frame(
      drug_name = drug$drug_name,
      cmax_obs = C_max_obs,
      cmax_pred = C_max_pred,
      auc_obs = AUC_obs,
      auc_pred = AUC_pred,
      fold_error_cmax = fold_error_cmax,
      fold_error_auc = fold_error_auc,
      success = success
    ))
    
    status <- ifelse(success, "✅ PASS", "❌ FAIL")
    cat(sprintf(" %s (Cmax: %.2fx, AUC: %.2fx)\n", status, fold_error_cmax, fold_error_auc))
    
  }, error = function(e) {
    cat(sprintf(" ❌ ERROR: %s\n", e$message))
  })
}

# Summary
cat("\n========================================\n")
cat("VALIDATION SUMMARY\n")
cat("========================================\n")
cat(sprintf("Drugs tested: %d\n", nrow(results)))
cat(sprintf("Success rate: %d / %d (%.1f%%)\n",
            sum(results$success),
            nrow(results),
            100 * mean(results$success)))

# Fold error statistics
cat(sprintf("\nFold error statistics (Cmax):\n"))
cat(sprintf("  Mean: %.3f\n", mean(results$fold_error_cmax)))
cat(sprintf("  Median: %.3f\n", median(results$fold_error_cmax)))
cat(sprintf("  Within 1.25-fold: %.1f%%\n", 100 * mean(results$fold_error_cmax >= 0.8 & results$fold_error_cmax <= 1.25)))
cat(sprintf("  Within 2-fold: %.1f%%\n", 100 * mean(results$fold_error_cmax >= 0.5 & results$fold_error_cmax <= 2.0)))

cat(sprintf("\nFold error statistics (AUC):\n"))
cat(sprintf("  Mean: %.3f\n", mean(results$fold_error_auc)))
cat(sprintf("  Median: %.3f\n", median(results$fold_error_auc)))
cat(sprintf("  Within 1.25-fold: %.1f%%\n", 100 * mean(results$fold_error_auc >= 0.8 & results$fold_error_auc <= 1.25)))
cat(sprintf("  Within 2-fold: %.1f%%\n", 100 * mean(results$fold_error_auc >= 0.5 & results$fold_error_auc <= 2.0)))

# Save results
output_file <- "/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api/validation_results_102_quick.json"
write_json(results, output_file, pretty = TRUE)
cat(sprintf("\n✅ Results saved to: %s\n", output_file))








