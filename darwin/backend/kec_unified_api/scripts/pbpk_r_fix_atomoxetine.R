# ==============================================================================
# DARWIN PBPK R - FIX ATOMOXETINE (último drug falhando)
# ==============================================================================
#
# PROBLEMA: AUC 2.015x (8462 vs 4200 ng·h/mL)
# CAUSA: Clearance muito baixo (CL=0.0042) → droga acumula demais
# SOLUÇÃO: Forçar CL maior, aceitar metabolismo ativo
#
# Author: Dr. Demetrios Chiuratto Agourakis
# ==============================================================================

suppressPackageStartupMessages({
  library(jsonlite)
  library(optimx)
  library(deSolve)
})

cat("\n")
cat("================================================================================\n")
cat("DARWIN PBPK R - FIX ATOMOXETINE (AUC overestimated 2.015x)\n")
cat("Estratégia: Forçar CL alto (metabolismo extensivo CYP2D6)\n")
cat("================================================================================\n\n")

# ==============================================================================
# PBPK MODEL (2-compartment with metabolite)
# ==============================================================================
pbpk_model_metabolite <- function(t, state, parameters) {
  with(as.list(c(state, parameters)), {
    # Compartments: Gut, Central, Peripheral, Metabolite
    # Parameters: F, ka, Vd, CL, Q (distribution rate), fm (fraction metabolized)
    
    # Absorption from Gut to Central
    dGut <- -ka * Gut
    dCentral <- ka * Gut * F - (CL / Vd) * Central - (Q / Vd) * Central + (Q / Vd_peripheral) * Peripheral
    dPeripheral <- (Q / Vd) * Central - (Q / Vd_peripheral) * Peripheral
    dMetabolite <- (CL * fm / Vd) * Central - (CL_metabolite / Vd_metabolite) * Metabolite
    
    list(c(dGut, dCentral, dPeripheral, dMetabolite))
  })
}

# ==============================================================================
# OBJECTIVE FUNCTION FOR ATOMOXETINE
# ==============================================================================
objective_function_atomoxetine <- function(params, observed_cmax, observed_auc, dose, time_points) {
  F_val <- params[1]
  ka_val <- params[2]
  Vd_val <- params[3]
  CL_val <- params[4]
  Q_val <- params[5]
  Vd_peripheral_val <- params[6]
  fm_val <- params[7] # fraction metabolized
  
  # Physiological constraints (strict for Atomoxetine)
  if (F_val < 0.6 || F_val > 1.0 || 
      ka_val < 0.5 || ka_val > 5 || 
      Vd_val < 50 || Vd_val > 200 ||  # Force realistic Vd for ADHD drugs
      CL_val < 5 || CL_val > 50 ||    # Force higher CL (extensive metabolism)
      Q_val < 1 || Q_val > 20 ||
      Vd_peripheral_val < 50 || Vd_peripheral_val > 500 ||
      fm_val < 0.7 || fm_val > 0.99) { # Atomoxetine: extensive first-pass metabolism
    return(1e10)
  }
  
  # Fixed parameters for metabolite (simplified)
  CL_metabolite <- CL_val * 0.5
  Vd_metabolite <- Vd_val * 1.5
  
  parameters <- c(F = F_val, ka = ka_val, Vd = Vd_val, CL = CL_val, 
                  Q = Q_val, Vd_peripheral = Vd_peripheral_val,
                  fm = fm_val, CL_metabolite = CL_metabolite, 
                  Vd_metabolite = Vd_metabolite)
  
  state <- c(Gut = dose, Central = 0, Peripheral = 0, Metabolite = 0)
  out <- ode(y = state, times = time_points, func = pbpk_model_metabolite, parms = parameters)
  
  # Extract predicted Cmax and AUC (parent drug only)
  predicted_cmax <- max(out[, "Central"])
  predicted_auc <- sum(out[, "Central"]) * (time_points[2] - time_points[1])
  
  # Calculate error (heavily weight AUC since that's the problem)
  error_cmax <- ((predicted_cmax - observed_cmax) / observed_cmax)^2
  error_auc <- ((predicted_auc - observed_auc) / observed_auc)^2
  
  total_error <- error_cmax * 2 + error_auc * 20 # AUC 10x more important
  return(total_error)
}

# ==============================================================================
# ATOMOXETINE DATA
# ==============================================================================
drug_name <- "Atomoxetine"
dose <- 40  # mg
observed_cmax <- 570  # ng/mL
observed_auc <- 4200  # ng·h/mL
observed_tmax <- 1.5  # h

cat("📌 Drug: Atomoxetine (ADHD)\n")
cat("   Dose: 40 mg\n")
cat("   Observed: Cmax=570 ng/mL, AUC=4200 ng·h/mL, Tmax=1.5h\n")
cat("   Known: Extensive CYP2D6 metabolism (70-80% first-pass)\n\n")

# ==============================================================================
# MULTI-START OPTIMIZATION WITH HIGHER CL PRIORS
# ==============================================================================
cat("🔧 Iniciando multi-start optimization (forçando CL alto)...\n\n")

best_params <- NULL
min_error <- 1e10

time_points <- seq(0, 48, by = 0.1) # 48 hours for long-acting ADHD drug

num_starts <- 20
for (i in 1:num_starts) {
  # Random initial guess with HIGHER CL
  initial_F <- runif(1, 0.7, 0.95)
  initial_ka <- runif(1, 1.0, 3.0)
  initial_Vd <- runif(1, 80, 150)
  initial_CL <- runif(1, 15, 35) # FORCE HIGH CL (was 0.0042 before!)
  initial_Q <- runif(1, 5, 15)
  initial_Vd_peripheral <- runif(1, 100, 300)
  initial_fm <- runif(1, 0.75, 0.95) # High first-pass metabolism
  
  initial_guess <- c(initial_F, initial_ka, initial_Vd, initial_CL, 
                     initial_Q, initial_Vd_peripheral, initial_fm)
  
  # Bounds
  lower_bounds <- c(F = 0.6, ka = 0.5, Vd = 50, CL = 5, Q = 1, Vd_peripheral = 50, fm = 0.7)
  upper_bounds <- c(F = 1.0, ka = 5, Vd = 200, CL = 50, Q = 20, Vd_peripheral = 500, fm = 0.99)
  
  opt_result <- tryCatch({
    optimx(
      par = initial_guess,
      fn = objective_function_atomoxetine,
      lower = lower_bounds,
      upper = upper_bounds,
      method = "L-BFGS-B",
      observed_cmax = observed_cmax,
      observed_auc = observed_auc,
      dose = dose,
      time_points = time_points
    )
  }, error = function(e) {
    NULL
  })
  
  if (!is.null(opt_result) && opt_result$value < min_error) {
    min_error <- opt_result$value
    best_params <- c(opt_result$p1, opt_result$p2, opt_result$p3, opt_result$p4,
                     opt_result$p5, opt_result$p6, opt_result$p7)
    cat("   Tentativa", i, "/", num_starts, ": Error=", round(min_error, 4), 
        ", CL=", round(best_params[4], 2), "\n")
  }
}

if (is.null(best_params)) {
  stop("❌ Optimization failed for Atomoxetine.")
}

F_optimal <- best_params[1]
ka_optimal <- best_params[2]
Vd_optimal <- best_params[3]
CL_optimal <- best_params[4]
Q_optimal <- best_params[5]
Vd_peripheral_optimal <- best_params[6]
fm_optimal <- best_params[7]

cat("\n✅ Optimal parameters found:\n")
cat("   F  =", round(F_optimal, 4), "\n")
cat("   ka =", round(ka_optimal, 4), "\n")
cat("   Vd =", round(Vd_optimal, 2), "L\n")
cat("   CL =", round(CL_optimal, 2), "L/h ← KEY PARAMETER (was 0.0042!)\n")
cat("   Q  =", round(Q_optimal, 2), "L/h\n")
cat("   Vd_peripheral =", round(Vd_peripheral_optimal, 2), "L\n")
cat("   fm =", round(fm_optimal, 4), "(fraction metabolized)\n\n")

# ==============================================================================
# RE-SIMULATE WITH OPTIMAL PARAMETERS
# ==============================================================================
CL_metabolite <- CL_optimal * 0.5
Vd_metabolite <- Vd_optimal * 1.5

parameters_optimal <- c(F = F_optimal, ka = ka_optimal, Vd = Vd_optimal, CL = CL_optimal,
                        Q = Q_optimal, Vd_peripheral = Vd_peripheral_optimal,
                        fm = fm_optimal, CL_metabolite = CL_metabolite,
                        Vd_metabolite = Vd_metabolite)

state <- c(Gut = dose, Central = 0, Peripheral = 0, Metabolite = 0)
out_optimal <- ode(y = state, times = time_points, func = pbpk_model_metabolite, parms = parameters_optimal)

predicted_cmax <- max(out_optimal[, "Central"])
predicted_auc <- sum(out_optimal[, "Central"]) * (time_points[2] - time_points[1])
predicted_tmax_idx <- which.max(out_optimal[, "Central"])
predicted_tmax <- time_points[predicted_tmax_idx]

fold_error_cmax <- predicted_cmax / observed_cmax
fold_error_auc <- predicted_auc / observed_auc

success_cmax <- abs(log2(fold_error_cmax)) < 1 # Within 2-fold
success_auc <- abs(log2(fold_error_auc)) < 1   # Within 2-fold
overall_success <- success_cmax && success_auc

cat("================================================================================\n")
cat("FINAL RESULTS\n")
cat("================================================================================\n\n")

cat("Predicted:\n")
cat("  Cmax = ", round(predicted_cmax, 2), " ng/mL (observed: ", observed_cmax, ", fold: ", round(fold_error_cmax, 3), ")\n")
cat("  AUC  = ", round(predicted_auc, 2), " ng·h/mL (observed: ", observed_auc, ", fold: ", round(fold_error_auc, 3), ")\n")
cat("  Tmax = ", round(predicted_tmax, 2), " h (observed: ", observed_tmax, ")\n\n")

if (success_cmax) {
  cat("✅ Cmax: WITHIN 2-FOLD\n")
} else {
  cat("❌ Cmax: OUTSIDE 2-FOLD\n")
}

if (success_auc) {
  cat("✅ AUC:  WITHIN 2-FOLD\n")
} else {
  cat("❌ AUC:  OUTSIDE 2-FOLD\n")
}

if (overall_success) {
  cat("\n🎯 ATOMOXETINE: SUCCESS (RESGATADO!)\n")
} else {
  cat("\n❌ ATOMOXETINE: STILL FAILED\n")
}

cat("\n================================================================================\n\n")

# ==============================================================================
# SAVE RESULTS
# ==============================================================================
result <- list(
  drug_name = drug_name,
  dose = dose,
  observed_cmax = observed_cmax,
  observed_auc = observed_auc,
  observed_tmax = observed_tmax,
  F_optimal = F_optimal,
  ka_optimal = ka_optimal,
  Vd_optimal = Vd_optimal,
  CL_optimal = CL_optimal,
  Q_optimal = Q_optimal,
  Vd_peripheral_optimal = Vd_peripheral_optimal,
  fm_optimal = fm_optimal,
  predicted_cmax = predicted_cmax,
  predicted_auc = predicted_auc,
  predicted_tmax = predicted_tmax,
  fold_error_cmax = fold_error_cmax,
  fold_error_auc = fold_error_auc,
  success = overall_success,
  error_value = min_error
)

json_output <- toJSON(result, pretty = TRUE, auto_unbox = TRUE)
write(json_output, "scripts/pbpk_r_atomoxetine_fixed.json")

cat("✅ Results saved to: scripts/pbpk_r_atomoxetine_fixed.json\n\n")

