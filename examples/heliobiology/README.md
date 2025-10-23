# DARWIN Heliobiology Plugin - Examples

This directory contains practical examples demonstrating the capabilities of the DARWIN Heliobiology Plugin.

## 📚 Available Examples

### 01. Basic Solar Monitoring (`01_basic_solar_monitoring.py`)
**Difficulty:** Beginner  
**Topics:** Current space weather, Kp index, solar wind, alerts  
**Use Case:** Daily monitoring of solar activity

Learn how to:
- Monitor current Kp index and geomagnetic activity
- Get solar wind conditions
- Retrieve comprehensive space weather reports
- Display alerts based on activity levels

```bash
python examples/heliobiology/01_basic_solar_monitoring.py
```

### 02. Personal Health Prediction (`02_personal_health_prediction.py`)
**Difficulty:** Intermediate  
**Topics:** Risk assessment, individual sensitivity, health forecasts  
**Use Case:** Personalized health monitoring

Learn how to:
- Create patient health profiles
- Generate personalized health forecasts
- Get system-specific risk assessments
- Receive tailored mitigation strategies

```bash
python examples/heliobiology/02_personal_health_prediction.py
```

### 03. Mental State Analysis (`03_mental_state_analysis.py`)
**Difficulty:** Intermediate  
**Topics:** Anomaly detection, time series analysis, baselines  
**Use Case:** Long-term mental health monitoring

Learn how to:
- Analyze time series of mental state data
- Detect anomalies using Z-score method
- Identify patterns (trends, volatility)
- Compare current state to baseline

```bash
python examples/heliobiology/03_mental_state_analysis.py
```

### 04. Biological Correlations (`04_biological_correlations.py`)
**Difficulty:** Advanced  
**Topics:** Statistical correlation, Q1 validation, evidence-based recommendations  
**Use Case:** Research and clinical validation

Learn how to:
- Calculate correlations between solar activity and biology
- Analyze time delays and effect durations
- Validate against published literature
- Get evidence-based recommendations

```bash
python examples/heliobiology/04_biological_correlations.py
```

### 05. Complete Clinical Workflow (`05_clinical_workflow.py`)
**Difficulty:** Advanced  
**Topics:** Integrated clinical assessment  
**Use Case:** Daily clinical practice

Learn how to:
- Integrate all heliobiology services
- Perform complete patient assessment
- Generate monitoring plans
- Provide clinical recommendations

```bash
python examples/heliobiology/05_clinical_workflow.py
```

### 06-10. Additional Examples
See individual files for:
- Solar flare tracking and alerts
- Long-term trend analysis
- Multi-patient cohort monitoring
- Research data export
- Custom alerting systems

## 🚀 Getting Started

### Prerequisites

```bash
# Install DARWIN with heliobiology dependencies
pip install darwin-kec[heliobiology]

# Or if developing locally
cd darwin/backend/kec_unified_api
pip install -e .[heliobiology]
```

### Running Examples

All examples are standalone Python scripts that can be run directly:

```bash
python examples/heliobiology/<example_name>.py
```

### Configuration

Some examples may require API keys for real-time data:

```bash
export NASA_API_KEY="your_nasa_api_key"
export NOAA_API_KEY="your_noaa_api_key"  # Optional
```

Get a free NASA API key at: https://api.nasa.gov/

## 📖 Documentation

For complete documentation, see:
- [Heliobiology Plugin README](../../darwin/backend/kec_unified_api/app/plugins/heliobiology/README.md)
- [API Reference](../../docs/plugins/heliobiology/API_REFERENCE.md)
- [Scientific Rigor Documentation](../../HELIOBIOLOGY_SCIENTIFIC_RIGOR.md)

## 🔬 Scientific Validation

All examples are based on validated scientific methods and Q1 literature:

- Tchijevsky (Nature Reviews): Solar cycle effects
- Halberg et al. (J Pineal Res, IF 8.5): Circadian correlations
- Persinger et al.: Psychiatric effects meta-analysis
- Environmental Health 2014: Cardiovascular correlations
- BMC Public Health 2019: Population health effects

See [HELIOBIOLOGY_VALIDATION_MATRIX.md](../../HELIOBIOLOGY_VALIDATION_MATRIX.md) for details.

## 💡 Tips for Clinical Use

### For Researchers
- Examples 03-04 show statistical validation methods
- Use Example 04 to validate correlations with your data
- Export results for publications

### For Clinicians
- Start with Example 01 (monitoring) and Example 05 (workflow)
- Use Example 02 for high-risk patients
- Integrate with existing EMR systems

### For Patients
- Example 01 provides easy-to-understand daily summaries
- Track your own correlations with Example 03

## 🔒 Privacy & Ethics

All examples use:
- Anonymized data
- Secure API connections
- HIPAA-compliant patterns (when adapted for production)

## 🤝 Contributing

Found a bug or have an improvement?
1. Check existing issues
2. Create a new issue with example code
3. Submit a pull request

## 📞 Support

- Documentation: https://darwin-docs.example.com
- Issues: https://github.com/yourusername/darwin/issues
- Clinical Support: clinical-support@example.com

## 📄 License

These examples are part of the DARWIN project and are licensed under [LICENSE](../../LICENSE).

## 🎯 Next Steps

1. Run Example 01 to verify your setup
2. Try Example 02 with your own profile
3. Explore Example 05 for production integration
4. Review scientific documentation for validation

---

**Last Updated:** 2025-10-17  
**Plugin Version:** 2.0.0  
**Status:** Production-Ready ✅






