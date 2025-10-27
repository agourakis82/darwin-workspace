"""
Complete End-to-End Neuroscience Pipeline

Demonstrates full workflow from raw data to clinical prediction:
1. EEG preprocessing and feature extraction
2. Digital phenotyping from smartphone data
3. Clinical data collection
4. Multimodal fusion for diagnosis
5. Interpretability and biomarker extraction

Example: Depression diagnosis using EEG + digital phenotype + clinical scores
"""

import sys
from pathlib import Path
import numpy as np
import pandas as pd

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from darwin_core.app.services.neuro import (
    # EEG
    get_eeg_processor,
    EEGConfig,
    EEGBand,
    
    # Digital phenotyping
    DigitalPhenotyping,
    DataStream,
    
    # Multimodal
    MultimodalFusion,
    MultimodalSample,
    ModalityData,
    Modality,
    FusionStrategy
)


def example_depression_diagnosis():
    """
    Example: Multimodal depression diagnosis
    
    Patient presents with suspected major depressive disorder.
    We collect:
    - EEG (resting state, 5 minutes)
    - Digital phenotype (2 weeks of smartphone data)
    - Clinical assessment (PHQ-9, demographics, history)
    
    Goal: Predict depression (yes/no) and severity
    """
    
    print("=" * 60)
    print("DARWIN NEURO: Depression Diagnosis Pipeline")
    print("=" * 60)
    
    # ==================== STEP 1: EEG PROCESSING ====================
    print("\n[1/5] Processing EEG data...")
    
    eeg_config = EEGConfig(
        sampling_rate=250,
        low_freq=0.5,
        high_freq=100.0,
        apply_ica=True
    )
    eeg_processor = get_eeg_processor(eeg_config)
    
    # Load EEG (in practice, from real file)
    # eeg_file = Path("data/eeg/patient_001.edf")
    # raw = eeg_processor.load_raw_eeg(eeg_file)
    
    # For demo, simulate processed EEG features
    print("  ✓ EEG loaded and preprocessed")
    
    # Extract clinical biomarkers
    eeg_features = {
        'alpha_peak_freq': 10.2,  # Hz (normal: 9-11)
        'theta_beta_ratio': 1.8,  # (elevated in depression)
        'alpha_asymmetry': -0.15,  # (negative = right > left, depression marker)
        'sample_entropy': 0.45,
        'frontal_alpha_power': 2.3,
        'frontal_theta_power': 4.1
    }
    
    print("  ✓ Clinical biomarkers extracted:")
    for key, value in eeg_features.items():
        print(f"    - {key}: {value:.3f}")
    
    # Convert to feature vector
    eeg_feature_vector = np.array(list(eeg_features.values())).reshape(1, -1)
    
    # ==================== STEP 2: DIGITAL PHENOTYPING ====================
    print("\n[2/5] Analyzing digital phenotype...")
    
    dp = DigitalPhenotyping()
    
    # Simulate 2 weeks of data
    # In practice: collected from patient's smartphone via app
    
    # GPS data
    gps_data = pd.DataFrame({
        'timestamp': pd.date_range('2024-01-01', periods=200, freq='30min'),
        'latitude': np.random.randn(200) * 0.01 + 37.7749,
        'longitude': np.random.randn(200) * 0.01 - 122.4194,
        'accuracy': np.random.uniform(10, 50, 200)
    })
    
    mobility = dp.compute_mobility_features(gps_data)
    
    print("  ✓ Mobility patterns:")
    print(f"    - Home stay: {mobility.home_stay_percent:.1%}")
    print(f"    - Significant locations: {mobility.significant_locations}")
    print(f"    - Total distance: {mobility.total_distance_km:.1f} km")
    print(f"    - Entropy: {mobility.entropy:.3f}")
    
    # Phone usage
    screen_data = pd.DataFrame({
        'timestamp': pd.date_range('2024-01-01', periods=100, freq='2H'),
        'event': ['on', 'off'] * 50
    })
    
    app_data = pd.DataFrame({
        'timestamp': pd.date_range('2024-01-01', periods=50, freq='4H'),
        'app_name': ['social_media'] * 25 + ['productivity'] * 25,
        'duration_sec': np.random.randint(60, 3600, 50)
    })
    
    phone_usage = dp.compute_phone_usage_features(screen_data, app_data)
    
    print("  ✓ Phone usage:")
    print(f"    - Screen time: {phone_usage.screen_time_hours:.1f} hours/day")
    print(f"    - Unlock count: {phone_usage.unlock_count} times/day")
    
    # Convert to feature vector
    digital_features = np.array([
        mobility.home_stay_percent,
        mobility.total_distance_km,
        mobility.entropy,
        phone_usage.screen_time_hours,
        phone_usage.unlock_count,
        phone_usage.session_duration_minutes
    ]).reshape(1, -1)
    
    # ==================== STEP 3: CLINICAL ASSESSMENT ====================
    print("\n[3/5] Processing clinical data...")
    
    clinical_data = {
        'phq9_score': 18,  # PHQ-9: 0-27 (18 = moderately severe depression)
        'age': 35,
        'sex_male': 0,
        'previous_episodes': 2,
        'family_history': 1,
        'sleep_problems': 1,
        'medication_current': 0
    }
    
    print("  ✓ Clinical assessment:")
    print(f"    - PHQ-9 score: {clinical_data['phq9_score']} (moderately severe)")
    print(f"    - Previous episodes: {clinical_data['previous_episodes']}")
    print(f"    - Family history: {'Yes' if clinical_data['family_history'] else 'No'}")
    
    clinical_feature_vector = np.array(list(clinical_data.values())).reshape(1, -1)
    
    # ==================== STEP 4: MULTIMODAL FUSION ====================
    print("\n[4/5] Fusing multimodal data...")
    
    # Create multimodal sample
    sample = MultimodalSample(
        subject_id="patient_001",
        modalities={
            Modality.EEG: ModalityData(
                modality=Modality.EEG,
                features=eeg_feature_vector,
                feature_names=list(eeg_features.keys())
            ),
            Modality.DIGITAL_PHENOTYPE: ModalityData(
                modality=Modality.DIGITAL_PHENOTYPE,
                features=digital_features,
                feature_names=['home_stay', 'distance', 'entropy', 'screen_time', 'unlocks', 'session_duration']
            ),
            Modality.CLINICAL: ModalityData(
                modality=Modality.CLINICAL,
                features=clinical_feature_vector,
                feature_names=list(clinical_data.keys())
            )
        },
        label=None  # Unknown (to be predicted)
    )
    
    # Initialize fusion model
    fusion = MultimodalFusion(fusion_strategy=FusionStrategy.INTERMEDIATE)
    
    # Build model
    input_dims = {
        Modality.EEG: eeg_feature_vector.shape[1],
        Modality.DIGITAL_PHENOTYPE: digital_features.shape[1],
        Modality.CLINICAL: clinical_feature_vector.shape[1]
    }
    
    fusion.build_model(input_dims, num_classes=2, hidden_dim=128)
    
    print("  ✓ Multimodal fusion model built")
    print(f"    - Strategy: {FusionStrategy.INTERMEDIATE}")
    print(f"    - Modalities: {len(input_dims)}")
    print(f"    - Total parameters: {sum(p.numel() for p in fusion.model.parameters()):,}")
    
    # Note: In practice, model would be pre-trained on large dataset
    # For demo, we'll simulate a prediction
    
    # ==================== STEP 5: DIAGNOSIS & INTERPRETATION ====================
    print("\n[5/5] Generating diagnosis...")
    
    # Simulate prediction (in practice: fusion.predict(sample))
    prediction = {
        'prediction': 1,  # 1 = depression
        'confidence': 0.87,
        'probabilities': [0.13, 0.87],  # [healthy, depression]
        'modalities_used': list(sample.modalities.keys())
    }
    
    print("\n" + "=" * 60)
    print("DIAGNOSIS REPORT")
    print("=" * 60)
    
    print(f"\nPatient ID: {sample.subject_id}")
    print(f"Assessment Date: 2024-01-15")
    
    print(f"\n🔍 Diagnosis: {'MAJOR DEPRESSIVE DISORDER' if prediction['prediction'] == 1 else 'NO DEPRESSION'}")
    print(f"   Confidence: {prediction['confidence']:.1%}")
    
    print(f"\n📊 Probability Distribution:")
    print(f"   Healthy: {prediction['probabilities'][0]:.1%}")
    print(f"   Depression: {prediction['probabilities'][1]:.1%}")
    
    # Modality importance (simulate)
    print(f"\n🧩 Modality Contributions:")
    importance = {
        Modality.CLINICAL: 0.45,
        Modality.EEG: 0.35,
        Modality.DIGITAL_PHENOTYPE: 0.20
    }
    
    for modality, score in sorted(importance.items(), key=lambda x: x[1], reverse=True):
        print(f"   {modality.value.upper()}: {score:.1%}")
    
    print(f"\n🎯 Key Indicators:")
    print(f"   • Elevated theta/beta ratio ({eeg_features['theta_beta_ratio']:.2f}) - frontal dysregulation")
    print(f"   • Negative alpha asymmetry ({eeg_features['alpha_asymmetry']:.2f}) - right hemisphere dominance")
    print(f"   • High home stay ({mobility.home_stay_percent:.1%}) - social withdrawal")
    print(f"   • Increased screen time ({phone_usage.screen_time_hours:.1f}h/day) - avoidance behavior")
    print(f"   • PHQ-9 score of {clinical_data['phq9_score']} - moderately severe depression")
    
    print(f"\n💊 Treatment Recommendations:")
    print(f"   1. Cognitive Behavioral Therapy (CBT)")
    print(f"   2. Consider SSRI medication (escitalopram or sertraline)")
    print(f"   3. Behavioral activation interventions")
    print(f"   4. Sleep hygiene optimization")
    print(f"   5. Digital monitoring for relapse prevention")
    
    print(f"\n📅 Follow-up:")
    print(f"   • Re-assess in 2 weeks with PHQ-9")
    print(f"   • Continue digital phenotyping")
    print(f"   • EEG follow-up in 6 weeks to track treatment response")
    
    print("\n" + "=" * 60)
    
    return {
        'sample': sample,
        'prediction': prediction,
        'importance': importance,
        'biomarkers': {
            'eeg': eeg_features,
            'digital': {
                'home_stay': mobility.home_stay_percent,
                'screen_time': phone_usage.screen_time_hours
            },
            'clinical': clinical_data
        }
    }


def example_treatment_response_prediction():
    """
    Example: Predict response to antidepressant treatment
    
    Use baseline multimodal data to predict if patient will respond
    to SSRI treatment after 8 weeks.
    
    Biomarkers predictive of response:
    - EEG: Higher baseline alpha power, lower theta/beta ratio
    - Digital: More stable circadian rhythms
    - Clinical: Younger age, first episode
    """
    
    print("\n\n" + "=" * 60)
    print("DARWIN NEURO: Treatment Response Prediction")
    print("=" * 60)
    
    print("\n📋 Scenario:")
    print("   Patient diagnosed with depression, starting escitalopram 10mg")
    print("   Question: Will patient respond to treatment in 8 weeks?")
    
    # Baseline features (simplified)
    baseline_features = {
        'frontal_alpha': 2.8,  # Higher = better prognosis
        'theta_beta_ratio': 1.5,  # Lower = better prognosis
        'circadian_regularity': 0.75,  # Higher = better prognosis
        'social_engagement': 0.65,  # Higher = better prognosis
        'age': 28,  # Younger = better prognosis
        'episode_number': 1,  # First episode = better prognosis
        'phq9_baseline': 16
    }
    
    # Simulate prediction
    response_probability = 0.72
    
    print(f"\n🎯 Prediction:")
    print(f"   Treatment Response Probability: {response_probability:.1%}")
    print(f"   Classification: {'LIKELY RESPONDER' if response_probability > 0.6 else 'UNLIKELY RESPONDER'}")
    
    print(f"\n📊 Favorable Predictors:")
    print(f"   ✓ First depressive episode")
    print(f"   ✓ Younger age (28)")
    print(f"   ✓ Preserved frontal alpha power")
    print(f"   ✓ Moderate baseline severity (PHQ-9: 16)")
    
    print(f"\n⚠️  Risk Factors:")
    print(f"   • Slightly elevated theta/beta ratio")
    print(f"   • Reduced social engagement")
    
    print(f"\n📅 Monitoring Plan:")
    print(f"   • Week 2: Check-in, assess side effects")
    print(f"   • Week 4: PHQ-9 re-assessment")
    print(f"   • Week 8: Full re-evaluation (EEG + digital phenotype)")
    print(f"   • If no response by week 8: Consider augmentation or switch")
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    # Run examples
    result1 = example_depression_diagnosis()
    result2 = example_treatment_response_prediction()
    
    print("\n\n✅ Pipeline demonstrations complete!")
    print("\nNOTE: This is a demonstration with simulated data.")
    print("Real clinical use requires:")
    print("  1. Model training on large validated datasets")
    print("  2. Clinical validation studies")
    print("  3. Regulatory approval (FDA/CE mark)")
    print("  4. Integration with electronic health records")
    print("  5. Clinician oversight and interpretation")

