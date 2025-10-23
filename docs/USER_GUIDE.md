# PBPK System User Guide

## Table of Contents

1. [Introduction](#introduction)
2. [Getting Started](#getting-started)
3. [PBPK Simulator](#pbpk-simulator)
4. [Drug-Drug Interaction (DDI) Prediction](#drug-drug-interaction-ddi-prediction)
5. [Metabolite Analysis](#metabolite-analysis)
6. [Machine Learning Models](#machine-learning-models)
7. [Plugin Dashboards](#plugin-dashboards)
8. [Advanced Features](#advanced-features)
9. [Troubleshooting](#troubleshooting)
10. [Best Practices](#best-practices)

---

## Introduction

The PBPK (Physiologically-Based Pharmacokinetic) System is a comprehensive platform for drug simulation, interaction prediction, and pharmacokinetic analysis. This guide will help you understand and use all the features of the system effectively.

### Key Features

- **PBPK Simulation**: 14-compartment physiological model with real-time visualization
- **DDI Prediction**: CYP450 and transporter interaction prediction with severity classification
- **Metabolite Analysis**: Parent and metabolite PBPK modeling with toxicity assessment
- **ML Models**: Graph Neural Networks and Transformers for PK parameter prediction
- **Plugin Dashboards**: Specialized interfaces for different medical domains
- **Real-time Updates**: WebSocket-based live simulation updates
- **Validation Framework**: Scientific validation against benchmark drugs

---

## Getting Started

### System Requirements

- **Browser**: Chrome 90+, Firefox 88+, Safari 14+, Edge 90+
- **Internet**: Stable connection for real-time updates
- **Screen Resolution**: 1920x1080 or higher recommended

### Accessing the System

1. **Open your browser** and navigate to: `http://localhost:3000`
2. **Wait for the system to load** (you'll see the main dashboard)
3. **Check system status** in the top-right corner (should show "Healthy")

### Navigation

- **Main Dashboard**: Overview of system status and quick actions
- **PBPK Simulator**: Drug simulation and visualization
- **Chemistry**: Compound registry, DDI prediction, metabolite analysis
- **Plugin Dashboards**: Specialized interfaces for different domains

---

## PBPK Simulator

### Overview

The PBPK Simulator allows you to simulate drug pharmacokinetics using a 14-compartment physiological model with real-time visualization.

### Step-by-Step Guide

#### 1. Access the Simulator

- Click on **"PBPK Simulator"** in the main navigation
- You'll see the simulator interface with drug input, dosing regimen, and visualization areas

#### 2. Select a Drug

**Option A: Search for Existing Drug**
- Click on the **"Drug Search"** field
- Type the drug name (e.g., "Warfarin", "Aspirin")
- Select from the dropdown list

**Option B: Register New Drug**
- Click **"Register New Drug"**
- Fill in the required information:
  - **Name**: Drug name
  - **SMILES**: Chemical structure notation
  - **Molecular Weight**: In g/mol
  - **LogP**: Lipophilicity parameter
- Click **"Register"**

#### 3. Configure Dosing Regimen

- **Route**: Select administration route (IV, Oral, IM, SC)
- **Dose**: Enter dose amount (mg)
- **Frequency**: Select dosing frequency (Once, Daily, BID, TID, QID)
- **Duration**: Enter treatment duration (days)

#### 4. Set Simulation Parameters

- **Simulation Time**: Total simulation duration (hours)
- **Time Step**: Simulation resolution (hours)
- **Expert Mode**: Toggle for advanced parameter override

#### 5. Start Simulation

- Click **"Start Simulation"**
- Watch the real-time progress bar
- Observe the compartment visualization updating live

#### 6. Analyze Results

**Summary Panel:**
- **Cmax**: Maximum concentration
- **Tmax**: Time to maximum concentration
- **AUC**: Area under the curve
- **Half-life**: Elimination half-life
- **Clearance**: Total clearance
- **Volume of Distribution**: Apparent volume

**PK Curves:**
- **Plasma Concentration**: Main pharmacokinetic curve
- **Compartment Concentrations**: Individual compartment levels
- **Comparison**: Multiple simulation comparison

**Compartment Visualization:**
- **Interactive Body Diagram**: Click compartments for details
- **Color-coded Heatmap**: Concentration visualization
- **Real-time Metrics**: Live concentration updates

### Advanced Features

#### Expert Mode

Enable expert mode to override default parameters:

- **Clearance Parameters**: Hepatic and renal clearance
- **Volume Parameters**: Compartment volumes
- **Partition Coefficients**: Tissue distribution
- **Binding Parameters**: Protein binding

#### Simulation Controls

- **Play/Pause**: Control simulation playback
- **Reset**: Restart simulation
- **Speed Control**: Adjust playback speed (0.5x to 5x)
- **Time Slider**: Jump to specific time points

---

## Drug-Drug Interaction (DDI) Prediction

### Overview

The DDI prediction system identifies potential interactions between drugs, including CYP450 enzyme interactions and transporter-mediated interactions.

### Step-by-Step Guide

#### 1. Access DDI Prediction

- Navigate to **"Chemistry"** → **"DDI Prediction"**
- You'll see the DDI prediction interface

#### 2. Enter Drug Pair

- **Drug 1**: Enter the first drug name
- **Drug 2**: Enter the second drug name
- **Include Transporters**: Check to include transporter interactions
- **Include Pharmacodynamic**: Check for pharmacodynamic interactions

#### 3. Run Prediction

- Click **"Predict DDI"**
- Wait for the analysis to complete (usually 1-5 seconds)

#### 4. Review Results

**Interaction Summary:**
- **Overall Severity**: Minor, Moderate, Major, or Contraindicated
- **Risk Score**: 0-1 scale (higher = more risk)
- **Clinical Recommendation**: Specific guidance for clinical practice

**Detailed Interactions:**
- **Perpetrator Drug**: Drug causing the interaction
- **Victim Drug**: Drug affected by the interaction
- **Interaction Type**: Inhibition, Induction, or Substrate
- **Target**: Specific enzyme or transporter
- **Mechanism**: Detailed interaction mechanism
- **AUC Ratio**: Fold change in exposure
- **IC50**: Inhibition constant

**Monitoring Parameters:**
- **Drug Levels**: Recommended monitoring
- **Adverse Effects**: Watch for specific side effects
- **Laboratory Tests**: Relevant lab monitoring

### Batch DDI Prediction

#### 1. Access Batch Prediction

- Click **"Batch Prediction"** tab
- Enter multiple drug pairs

#### 2. Configure Options

- **Include Transporters**: Check for transporter interactions
- **Severity Threshold**: Filter by minimum severity level

#### 3. Run Batch Analysis

- Click **"Run Batch Prediction"**
- Review the summary and individual predictions

### Medication List Screening

#### 1. Access Medication List Screening

- Click **"Medication List"** tab
- Enter all medications in the patient's regimen

#### 2. Configure Screening

- **Include Transporters**: Check for transporter interactions
- **Severity Threshold**: Set minimum severity for reporting

#### 3. Run Screening

- Click **"Screen Medications"**
- Review the comprehensive interaction report

---

## Metabolite Analysis

### Overview

The metabolite analysis system simulates the formation, distribution, and elimination of drug metabolites using PBPK modeling.

### Step-by-Step Guide

#### 1. Access Metabolite Analysis

- Navigate to **"Chemistry"** → **"Metabolite Analysis"**
- You'll see the metabolite analysis interface

#### 2. Select Parent Drug

- **Parent Drug**: Enter or select the parent drug
- **Simulation Time**: Set total simulation duration
- **Time Step**: Set simulation resolution

#### 3. Set Initial Concentrations

- **Plasma**: Parent drug concentration in plasma
- **Liver**: Parent drug concentration in liver
- **Kidney**: Parent drug concentration in kidney
- **Other Compartments**: Set as needed

#### 4. Start Simulation

- Click **"Start Metabolite Simulation"**
- Watch the real-time metabolite formation and elimination

#### 5. Analyze Results

**Metabolite Concentrations:**
- **Individual Metabolites**: Concentration in each compartment
- **Formation Rates**: Rate of metabolite formation
- **Elimination Rates**: Rate of metabolite elimination

**Active Metabolite Effects:**
- **Active Metabolites**: Metabolites with pharmacological activity
- **Activity Ratio**: Relative activity compared to parent drug
- **Exposure Assessment**: Total active metabolite exposure

**Toxicity Risk:**
- **Toxicity Score**: 0-1 scale (higher = more toxic)
- **Risk Assessment**: Low, Moderate, High, or Extreme
- **Monitoring Recommendations**: Specific monitoring guidance

### Metabolite Information

#### 1. View Metabolite Details

- Click **"View Metabolites"** for the selected drug
- Review metabolite information:
  - **Metabolite Type**: Primary, Secondary, or Tertiary
  - **Formation Pathway**: CYP450, UGT, or other
  - **Formation Enzyme**: Specific enzyme responsible
  - **Elimination Rate**: Rate of metabolite elimination
  - **Activity Status**: Active or inactive metabolite

#### 2. Add Metabolite Information

- Click **"Add Metabolite"** to add new metabolite data
- Fill in the required information:
  - **Metabolite Name**: Common name
  - **SMILES**: Chemical structure
  - **Formation Pathway**: Metabolic pathway
  - **Activity Status**: Active or inactive
  - **Toxicity Score**: 0-1 scale

---

## Machine Learning Models

### Overview

The system includes two ML models for PK parameter prediction:
- **Graph Neural Network (GNN)**: For partition coefficients (Kp)
- **Transformer**: For clearance prediction

### Step-by-Step Guide

#### 1. Access ML Prediction

- Navigate to **"Chemistry"** → **"ML Prediction"**
- You'll see the ML prediction interface

#### 2. Enter Drug Information

- **SMILES**: Enter the chemical structure notation
- **Model Types**: Select GNN, Transformer, or both
- **Include Uncertainty**: Check to include confidence scores

#### 3. Run Prediction

- Click **"Predict PK Parameters"**
- Wait for the ML models to process (usually 1-3 seconds)

#### 4. Review Results

**Predicted Parameters:**
- **Partition Coefficients (Kp)**: Tissue distribution
  - Liver, Kidney, Brain, Muscle, Adipose
- **Clearance Parameters**: Elimination rates
  - Hepatic, Renal, Total clearance

**Confidence Scores:**
- **Model Confidence**: 0-1 scale for each prediction
- **Uncertainty Bounds**: Upper and lower confidence intervals

### Model Training

#### 1. Access Model Training

- Navigate to **"Chemistry"** → **"ML Training"**
- You'll see the training interface

#### 2. Configure GNN Model

- **Hidden Dimension**: Number of hidden units (default: 128)
- **Number of Layers**: GNN layers (default: 3)
- **Learning Rate**: Training rate (default: 0.001)
- **Epochs**: Training iterations (default: 100)

#### 3. Configure Transformer Model

- **Hidden Dimension**: Number of hidden units (default: 256)
- **Number of Layers**: Transformer layers (default: 6)
- **Learning Rate**: Training rate (default: 0.0001)
- **Epochs**: Training iterations (default: 100)

#### 4. Start Training

- Click **"Start Training"**
- Monitor the training progress:
  - **Current Epoch**: Training progress
  - **Loss**: Training loss value
  - **Validation Loss**: Validation performance
  - **Estimated Time**: Remaining training time

#### 5. Review Training Results

- **Final Loss**: Final training loss
- **Validation Performance**: Model validation metrics
- **Training History**: Loss curves over time
- **Model Performance**: Accuracy and error metrics

---

## Plugin Dashboards

### Psychiatry Dashboard

#### Overview

The Psychiatry Dashboard provides tools for mental health assessment and clinical diagnostics.

#### Features

**Patient Management:**
- **Patient List**: View all patients
- **Patient Details**: Comprehensive patient information
- **Assessment History**: Previous assessment results

**Mental Health Assessments:**
- **PHQ-9**: Depression screening
- **GAD-7**: Anxiety screening
- **YMRS**: Mania rating scale
- **PANSS**: Schizophrenia assessment

**Clinical Features:**
- **Assessment Scoring**: Automatic score calculation
- **Clinical Interpretation**: AI-powered interpretation
- **Treatment Recommendations**: Evidence-based suggestions
- **Progress Tracking**: Longitudinal assessment tracking

#### Usage

1. **Select Patient**: Choose from patient list
2. **New Assessment**: Click "New Assessment" tab
3. **Select Assessment Type**: Choose appropriate scale
4. **Fill Responses**: Answer all questions
5. **Add Notes**: Include clinical observations
6. **Submit Assessment**: Save and score assessment
7. **Review Results**: Interpret scores and recommendations

### Internal Medicine Dashboard

#### Overview

The Internal Medicine Dashboard provides tools for clinical diagnosis and patient monitoring.

#### Features

**Patient Management:**
- **Patient List**: View all patients
- **Patient Details**: Comprehensive patient information
- **Medical History**: Previous diagnoses and treatments

**Clinical Features:**
- **Laboratory Results**: Lab test analysis
- **Vital Signs**: Blood pressure, heart rate, temperature
- **AI Diagnosis**: AI-powered diagnostic suggestions
- **Drug Interactions**: Medication interaction checking

#### Usage

1. **Select Patient**: Choose from patient list
2. **Vital Signs**: Navigate to vital signs tab
3. **Add Measurements**: Enter current vital signs
4. **Add Notes**: Include clinical observations
5. **Submit Data**: Save vital signs
6. **Review Trends**: Analyze vital sign trends
7. **AI Diagnosis**: Get diagnostic suggestions

### Heliobiology Dashboard

#### Overview

The Heliobiology Dashboard monitors solar activity and its potential health effects.

#### Features

**Solar Monitoring:**
- **Solar Activity**: Real-time solar activity levels
- **Geomagnetic Data**: Geomagnetic field measurements
- **Space Weather**: Space weather conditions
- **Health Correlations**: Solar-health correlations

**Health Features:**
- **Health Alerts**: Solar-related health warnings
- **Correlation Analysis**: Solar-health relationship analysis
- **Risk Assessment**: Health risk evaluation
- **Prevention Recommendations**: Protective measures

#### Usage

1. **Select Timeframe**: Choose monitoring period
2. **View Solar Data**: Review solar activity data
3. **Check Health Correlations**: Analyze solar-health relationships
4. **Review Alerts**: Check for health warnings
5. **Assess Risk**: Evaluate health risks
6. **Get Recommendations**: Receive protective advice

### Complex Systems Dashboard

#### Overview

The Complex Systems Dashboard provides tools for network analysis and system dynamics.

#### Features

**Network Analysis:**
- **Network Types**: Biological, social, technological networks
- **Network Metrics**: Centrality, clustering, connectivity
- **System Dynamics**: Dynamic system behavior
- **Complexity Metrics**: System complexity measures

**Analysis Features:**
- **Network Visualization**: Interactive network graphs
- **Metric Calculation**: Network metric computation
- **Dynamics Simulation**: System behavior simulation
- **Stability Analysis**: System stability assessment

#### Usage

1. **Select Network Type**: Choose network category
2. **Load Network Data**: Import network data
3. **Calculate Metrics**: Compute network metrics
4. **Visualize Network**: View network structure
5. **Simulate Dynamics**: Run system dynamics
6. **Analyze Stability**: Assess system stability

---

## Advanced Features

### WebSocket Real-time Updates

#### Overview

The system uses WebSocket connections for real-time updates during simulations and monitoring.

#### Features

- **Live Simulation Updates**: Real-time simulation progress
- **Dashboard Status**: Live system status updates
- **Notification System**: Real-time notifications
- **Connection Management**: Automatic reconnection

#### Usage

The WebSocket connections are automatically established when you:
- Start a PBPK simulation
- Open the main dashboard
- Enable real-time monitoring

### Validation Framework

#### Overview

The validation framework ensures scientific accuracy by comparing predictions against known benchmark drugs.

#### Features

- **Benchmark Drugs**: 5 validated reference drugs
- **Validation Metrics**: RMSE, MAE, R² calculations
- **Pass/Fail Criteria**: 2-fold rule and R² > 0.7
- **Comprehensive Reports**: Detailed validation results

#### Usage

1. **Access Validation**: Go to compound registry
2. **Run Validation**: Click "Validate PBPK Model"
3. **Review Results**: Check validation report
4. **Interpret Metrics**: Understand validation scores

### Expert Mode

#### Overview

Expert mode allows advanced users to override default parameters and customize simulations.

#### Features

- **Parameter Override**: Custom PK parameters
- **Advanced Settings**: Detailed configuration options
- **Custom Models**: User-defined models
- **Batch Processing**: Multiple simulation runs

#### Usage

1. **Enable Expert Mode**: Toggle expert mode switch
2. **Override Parameters**: Modify default values
3. **Custom Settings**: Configure advanced options
4. **Run Simulation**: Execute with custom parameters

---

## Troubleshooting

### Common Issues

#### Simulation Not Starting

**Symptoms:**
- Simulation button doesn't respond
- Progress bar doesn't move
- Error messages appear

**Solutions:**
1. **Check Drug Selection**: Ensure a valid drug is selected
2. **Verify Parameters**: Check all required parameters are filled
3. **Refresh Page**: Reload the page and try again
4. **Check System Status**: Verify system is healthy

#### Slow Performance

**Symptoms:**
- Slow page loading
- Delayed responses
- Timeout errors

**Solutions:**
1. **Check Internet Connection**: Ensure stable connection
2. **Close Other Tabs**: Reduce browser resource usage
3. **Clear Browser Cache**: Clear cached data
4. **Restart Browser**: Close and reopen browser

#### WebSocket Connection Issues

**Symptoms:**
- No real-time updates
- Connection error messages
- Stale data display

**Solutions:**
1. **Check Network**: Verify internet connection
2. **Refresh Page**: Reload to reestablish connection
3. **Check Firewall**: Ensure WebSocket ports are open
4. **Contact Support**: Report persistent issues

### Error Messages

#### "Drug Not Found"

**Cause:** The entered drug name is not in the database

**Solution:** 
- Check spelling
- Try alternative names
- Register the drug if needed

#### "Invalid SMILES"

**Cause:** The SMILES notation is malformed

**Solution:**
- Verify SMILES format
- Use valid chemical notation
- Check for special characters

#### "Simulation Failed"

**Cause:** Internal simulation error

**Solution:**
- Check all parameters
- Verify drug properties
- Try with different settings
- Contact support if persistent

### Getting Help

#### Support Resources

- **Documentation**: This user guide and API documentation
- **Error Logs**: Check browser console for detailed errors
- **System Status**: Monitor system health indicators
- **Contact Support**: Email support@your-domain.com

#### Reporting Issues

When reporting issues, include:
- **Description**: What you were trying to do
- **Steps**: Exact steps to reproduce
- **Error Messages**: Any error messages received
- **Browser**: Browser type and version
- **System**: Operating system information

---

## Best Practices

### Simulation Best Practices

#### Parameter Selection

- **Use Validated Data**: Prefer drugs with known PK parameters
- **Check Units**: Ensure consistent units (mg, hours, L)
- **Verify Ranges**: Use realistic parameter ranges
- **Document Sources**: Keep track of parameter sources

#### Simulation Settings

- **Appropriate Time Steps**: Use 0.1-0.5 hour steps for accuracy
- **Sufficient Duration**: Run simulations for 3-5 half-lives
- **Multiple Scenarios**: Test different dosing regimens
- **Validation**: Compare against known data when possible

### DDI Analysis Best Practices

#### Drug Selection

- **Complete Drug Names**: Use full, accurate drug names
- **Check Spelling**: Verify drug name spelling
- **Include All Medications**: Consider all patient medications
- **Update Regularly**: Keep medication lists current

#### Interpretation

- **Consider Severity**: Pay attention to severity levels
- **Review Mechanisms**: Understand interaction mechanisms
- **Check Evidence**: Consider evidence levels
- **Clinical Context**: Apply clinical judgment

### Metabolite Analysis Best Practices

#### Data Quality

- **Accurate Concentrations**: Use measured concentrations when possible
- **Complete Information**: Include all relevant metabolite data
- **Validated Pathways**: Use established metabolic pathways
- **Current Literature**: Keep metabolite data current

#### Analysis

- **Consider All Metabolites**: Include all significant metabolites
- **Assess Activity**: Evaluate metabolite pharmacological activity
- **Monitor Toxicity**: Watch for toxic metabolites
- **Clinical Relevance**: Focus on clinically relevant metabolites

### ML Model Best Practices

#### Data Preparation

- **Clean SMILES**: Use valid, clean SMILES notation
- **Consistent Format**: Ensure consistent data format
- **Quality Control**: Validate input data quality
- **Documentation**: Keep track of data sources

#### Model Usage

- **Understand Limitations**: Know model limitations
- **Validate Predictions**: Compare against known data
- **Consider Uncertainty**: Account for prediction uncertainty
- **Update Models**: Use latest trained models

### General Best Practices

#### System Usage

- **Regular Updates**: Keep system updated
- **Backup Data**: Regularly backup important data
- **Monitor Performance**: Watch system performance
- **Report Issues**: Report problems promptly

#### Data Management

- **Organize Data**: Keep data well-organized
- **Version Control**: Track data versions
- **Documentation**: Document all analyses
- **Quality Assurance**: Implement quality checks

#### Collaboration

- **Share Results**: Share findings with team
- **Document Methods**: Document analysis methods
- **Peer Review**: Have results reviewed
- **Continuous Learning**: Stay updated on best practices

---

## Conclusion

This user guide provides comprehensive information about using the PBPK System effectively. For additional support or questions, please refer to the API documentation or contact support.

Remember to:
- **Start Simple**: Begin with basic features
- **Practice Regularly**: Use the system frequently
- **Stay Updated**: Keep up with new features
- **Seek Help**: Don't hesitate to ask for assistance

The PBPK System is a powerful tool for pharmacokinetic analysis and drug development. With proper use and understanding, it can significantly enhance your research and clinical work.
