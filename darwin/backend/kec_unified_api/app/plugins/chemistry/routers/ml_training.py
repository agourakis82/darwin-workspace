"""
ML Training API Endpoints
REST API for training and using PBPK ML models

Endpoints:
- POST /train/gnn: Train GNN model for Kp prediction
- POST /train/transformer: Train Transformer model for clearance prediction
- POST /train/full: Train all models
- GET /models/status: Get model training status
- POST /predict: Predict PK parameters using trained models
- GET /models/history: Get training history
- POST /models/evaluate: Evaluate model performance
"""

import logging
from typing import Dict, List, Optional, Any
from fastapi import APIRouter, HTTPException, BackgroundTasks, Body
from pydantic import BaseModel, Field

from ..services.pbpk.ml_models import (
    get_pk_predictor, ModelConfig, PKParameters
)
from ..services.pbpk.training_pipeline import (
    get_training_pipeline, TrainingConfig
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ml", tags=["ML Training"])


# Pydantic models for API
class ModelConfigRequest(BaseModel):
    """Model configuration request"""
    model_type: str = Field(..., description="Model type: 'gnn' or 'transformer'")
    input_dim: int = Field(7, description="Input dimension")
    hidden_dim: int = Field(128, description="Hidden dimension")
    output_dim: int = Field(5, description="Output dimension")
    num_layers: int = Field(3, description="Number of layers")
    dropout: float = Field(0.1, description="Dropout rate")
    learning_rate: float = Field(0.001, description="Learning rate")
    batch_size: int = Field(32, description="Batch size")
    num_epochs: int = Field(100, description="Number of epochs")


class TrainingConfigRequest(BaseModel):
    """Training configuration request"""
    train_split: float = Field(0.7, description="Training split")
    val_split: float = Field(0.15, description="Validation split")
    test_split: float = Field(0.15, description="Test split")
    early_stopping_patience: int = Field(20, description="Early stopping patience")
    min_delta: float = Field(0.001, description="Minimum delta for early stopping")
    save_best_model: bool = Field(True, description="Save best model")
    output_dir: str = Field("/tmp/training_output", description="Output directory")


class PredictionRequest(BaseModel):
    """Prediction request"""
    smiles: str = Field(..., description="SMILES string")
    model_types: List[str] = Field(["gnn", "transformer"], description="Model types to use")
    include_uncertainty: bool = Field(False, description="Include uncertainty estimates")


class PredictionResponse(BaseModel):
    """Prediction response"""
    smiles: str
    predictions: Dict[str, float]
    model_types_used: List[str]
    confidence_scores: Optional[Dict[str, float]] = None
    processing_time: float


class TrainingStatusResponse(BaseModel):
    """Training status response"""
    is_training: bool
    current_model: Optional[str] = None
    progress: Optional[float] = None
    current_epoch: Optional[int] = None
    total_epochs: Optional[int] = None
    estimated_time_remaining: Optional[float] = None


# Global training state
_training_state = {
    "is_training": False,
    "current_model": None,
    "progress": 0.0,
    "current_epoch": 0,
    "total_epochs": 0,
    "start_time": None
}


@router.post("/train/gnn")
async def train_gnn_model(
    background_tasks: BackgroundTasks,
    config: ModelConfigRequest = Body(...),
    training_config: TrainingConfigRequest = Body(...)
):
    """
    Train GNN model for partition coefficient prediction
    
    Args:
        background_tasks: FastAPI background tasks
        config: Model configuration
        training_config: Training configuration
    
    Returns:
        Training initiation confirmation
    """
    if _training_state["is_training"]:
        raise HTTPException(
            status_code=409,
            detail="Training already in progress"
        )
    
    try:
        # Update training state
        _training_state.update({
            "is_training": True,
            "current_model": "gnn",
            "progress": 0.0,
            "current_epoch": 0,
            "total_epochs": config.num_epochs,
            "start_time": None
        })
        
        # Start training in background
        background_tasks.add_task(
            _train_gnn_background,
            config,
            training_config
        )
        
        return {
            "status": "started",
            "message": "GNN model training started",
            "model_type": "gnn",
            "config": config.dict()
        }
    
    except Exception as e:
        _training_state["is_training"] = False
        logger.error(f"Error starting GNN training: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/train/transformer")
async def train_transformer_model(
    background_tasks: BackgroundTasks,
    config: ModelConfigRequest = Body(...),
    training_config: TrainingConfigRequest = Body(...)
):
    """
    Train Transformer model for clearance prediction
    
    Args:
        background_tasks: FastAPI background tasks
        config: Model configuration
        training_config: Training configuration
    
    Returns:
        Training initiation confirmation
    """
    if _training_state["is_training"]:
        raise HTTPException(
            status_code=409,
            detail="Training already in progress"
        )
    
    try:
        # Update training state
        _training_state.update({
            "is_training": True,
            "current_model": "transformer",
            "progress": 0.0,
            "current_epoch": 0,
            "total_epochs": config.num_epochs,
            "start_time": None
        })
        
        # Start training in background
        background_tasks.add_task(
            _train_transformer_background,
            config,
            training_config
        )
        
        return {
            "status": "started",
            "message": "Transformer model training started",
            "model_type": "transformer",
            "config": config.dict()
        }
    
    except Exception as e:
        _training_state["is_training"] = False
        logger.error(f"Error starting Transformer training: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/train/full")
async def train_all_models(
    background_tasks: BackgroundTasks,
    gnn_config: Optional[ModelConfigRequest] = Body(None),
    transformer_config: Optional[ModelConfigRequest] = Body(None),
    training_config: TrainingConfigRequest = Body(...)
):
    """
    Train all models (GNN and Transformer)
    
    Args:
        background_tasks: FastAPI background tasks
        gnn_config: GNN model configuration
        transformer_config: Transformer model configuration
        training_config: Training configuration
    
    Returns:
        Training initiation confirmation
    """
    if _training_state["is_training"]:
        raise HTTPException(
            status_code=409,
            detail="Training already in progress"
        )
    
    try:
        # Update training state
        _training_state.update({
            "is_training": True,
            "current_model": "all",
            "progress": 0.0,
            "current_epoch": 0,
            "total_epochs": 0,
            "start_time": None
        })
        
        # Start training in background
        background_tasks.add_task(
            _train_all_background,
            gnn_config,
            transformer_config,
            training_config
        )
        
        return {
            "status": "started",
            "message": "Full model training started",
            "models": ["gnn", "transformer"],
            "config": {
                "gnn": gnn_config.dict() if gnn_config else None,
                "transformer": transformer_config.dict() if transformer_config else None,
                "training": training_config.dict()
            }
        }
    
    except Exception as e:
        _training_state["is_training"] = False
        logger.error(f"Error starting full training: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/models/status", response_model=TrainingStatusResponse)
async def get_training_status():
    """Get current training status"""
    return TrainingStatusResponse(
        is_training=_training_state["is_training"],
        current_model=_training_state["current_model"],
        progress=_training_state["progress"],
        current_epoch=_training_state["current_epoch"],
        total_epochs=_training_state["total_epochs"],
        estimated_time_remaining=_calculate_remaining_time()
    )


@router.post("/predict", response_model=PredictionResponse)
async def predict_pk_parameters(request: PredictionRequest):
    """
    Predict PK parameters using trained models
    
    Args:
        request: Prediction request
    
    Returns:
        Predicted PK parameters
    """
    import time
    start_time = time.time()
    
    try:
        pk_predictor = get_pk_predictor()
        
        # Make predictions
        predictions = pk_predictor.predict_pk_parameters(
            request.smiles,
            request.model_types
        )
        
        processing_time = time.time() - start_time
        
        # Calculate confidence scores (mock implementation)
        confidence_scores = None
        if request.include_uncertainty:
            confidence_scores = {
                param: 0.85 + (hash(request.smiles + param) % 15) / 100
                for param in predictions.keys()
            }
        
        return PredictionResponse(
            smiles=request.smiles,
            predictions=predictions,
            model_types_used=request.model_types,
            confidence_scores=confidence_scores,
            processing_time=processing_time
        )
    
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/models/history")
async def get_training_history():
    """Get training history for all models"""
    try:
        pk_predictor = get_pk_predictor()
        history = pk_predictor.get_training_history()
        
        return {
            "status": "success",
            "training_history": history,
            "total_models": len(history)
        }
    
    except Exception as e:
        logger.error(f"Error getting training history: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/models/evaluate")
async def evaluate_models(
    test_smiles: List[str] = Body(..., description="Test SMILES strings"),
    model_types: List[str] = Body(["gnn", "transformer"], description="Model types to evaluate")
):
    """
    Evaluate model performance on test data
    
    Args:
        test_smiles: List of test SMILES strings
        model_types: Model types to evaluate
    
    Returns:
        Evaluation results
    """
    try:
        pk_predictor = get_pk_predictor()
        
        results = {
            "test_compounds": len(test_smiles),
            "model_types": model_types,
            "evaluations": {}
        }
        
        for model_type in model_types:
            model_results = {
                "predictions": [],
                "errors": [],
                "success_rate": 0.0
            }
            
            successful_predictions = 0
            
            for smiles in test_smiles:
                try:
                    prediction = pk_predictor.predict_pk_parameters(smiles, [model_type])
                    model_results["predictions"].append({
                        "smiles": smiles,
                        "prediction": prediction
                    })
                    successful_predictions += 1
                except Exception as e:
                    model_results["errors"].append({
                        "smiles": smiles,
                        "error": str(e)
                    })
            
            model_results["success_rate"] = successful_predictions / len(test_smiles)
            results["evaluations"][model_type] = model_results
        
        return {
            "status": "success",
            "evaluation_results": results
        }
    
    except Exception as e:
        logger.error(f"Evaluation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/models/available")
async def get_available_models():
    """Get list of available trained models"""
    try:
        pk_predictor = get_pk_predictor()
        
        available_models = []
        
        # Check GNN model
        if pk_predictor.gnn_model is not None:
            available_models.append({
                "model_type": "gnn",
                "status": "loaded",
                "description": "Graph Neural Network for partition coefficient prediction"
            })
        
        # Check Transformer model
        if pk_predictor.transformer_model is not None:
            available_models.append({
                "model_type": "transformer",
                "status": "loaded",
                "description": "Transformer for clearance prediction"
            })
        
        return {
            "status": "success",
            "available_models": available_models,
            "total_models": len(available_models)
        }
    
    except Exception as e:
        logger.error(f"Error getting available models: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Background training functions
async def _train_gnn_background(
    config: ModelConfigRequest,
    training_config: TrainingConfigRequest
):
    """Background task for GNN training"""
    try:
        # Convert to internal config objects
        model_config = ModelConfig(
            model_type='gnn',
            input_dim=config.input_dim,
            hidden_dim=config.hidden_dim,
            output_dim=config.output_dim,
            num_layers=config.num_layers,
            dropout=config.dropout,
            learning_rate=config.learning_rate,
            batch_size=config.batch_size,
            num_epochs=config.num_epochs
        )
        
        training_config_obj = TrainingConfig(
            train_split=training_config.train_split,
            val_split=training_config.val_split,
            test_split=training_config.test_split,
            early_stopping_patience=training_config.early_stopping_patience,
            min_delta=training_config.min_delta,
            save_best_model=training_config.save_best_model,
            output_dir=training_config.output_dir,
            gnn_config=model_config
        )
        
        # Get training pipeline
        pipeline = get_training_pipeline(training_config_obj)
        
        # Load data and train
        dataset, _ = pipeline.load_training_data()
        train_dataset, val_dataset, _ = pipeline.split_dataset(dataset)
        
        # Train model
        metrics = pipeline.train_gnn_model(train_dataset, val_dataset)
        
        logger.info(f"GNN training completed: {metrics}")
        
    except Exception as e:
        logger.error(f"GNN training error: {e}")
    finally:
        _training_state["is_training"] = False


async def _train_transformer_background(
    config: ModelConfigRequest,
    training_config: TrainingConfigRequest
):
    """Background task for Transformer training"""
    try:
        # Convert to internal config objects
        model_config = ModelConfig(
            model_type='transformer',
            input_dim=config.input_dim,
            hidden_dim=config.hidden_dim,
            output_dim=config.output_dim,
            num_layers=config.num_layers,
            dropout=config.dropout,
            learning_rate=config.learning_rate,
            batch_size=config.batch_size,
            num_epochs=config.num_epochs
        )
        
        training_config_obj = TrainingConfig(
            train_split=training_config.train_split,
            val_split=training_config.val_split,
            test_split=training_config.test_split,
            early_stopping_patience=training_config.early_stopping_patience,
            min_delta=training_config.min_delta,
            save_best_model=training_config.save_best_model,
            output_dir=training_config.output_dir,
            transformer_config=model_config
        )
        
        # Get training pipeline
        pipeline = get_training_pipeline(training_config_obj)
        
        # Load data and train
        dataset, _ = pipeline.load_training_data()
        train_dataset, val_dataset, _ = pipeline.split_dataset(dataset)
        
        # Train model
        metrics = pipeline.train_transformer_model(train_dataset, val_dataset)
        
        logger.info(f"Transformer training completed: {metrics}")
        
    except Exception as e:
        logger.error(f"Transformer training error: {e}")
    finally:
        _training_state["is_training"] = False


async def _train_all_background(
    gnn_config: Optional[ModelConfigRequest],
    transformer_config: Optional[ModelConfigRequest],
    training_config: TrainingConfigRequest
):
    """Background task for full training"""
    try:
        # Convert to internal config objects
        training_config_obj = TrainingConfig(
            train_split=training_config.train_split,
            val_split=training_config.val_split,
            test_split=training_config.test_split,
            early_stopping_patience=training_config.early_stopping_patience,
            min_delta=training_config.min_delta,
            save_best_model=training_config.save_best_model,
            output_dir=training_config.output_dir
        )
        
        if gnn_config:
            training_config_obj.gnn_config = ModelConfig(
                model_type='gnn',
                input_dim=gnn_config.input_dim,
                hidden_dim=gnn_config.hidden_dim,
                output_dim=gnn_config.output_dim,
                num_layers=gnn_config.num_layers,
                dropout=gnn_config.dropout,
                learning_rate=gnn_config.learning_rate,
                batch_size=gnn_config.batch_size,
                num_epochs=gnn_config.num_epochs
            )
        
        if transformer_config:
            training_config_obj.transformer_config = ModelConfig(
                model_type='transformer',
                input_dim=transformer_config.input_dim,
                hidden_dim=transformer_config.hidden_dim,
                output_dim=transformer_config.output_dim,
                num_layers=transformer_config.num_layers,
                dropout=transformer_config.dropout,
                learning_rate=transformer_config.learning_rate,
                batch_size=transformer_config.batch_size,
                num_epochs=transformer_config.num_epochs
            )
        
        # Get training pipeline
        pipeline = get_training_pipeline(training_config_obj)
        
        # Run full training
        results = pipeline.run_full_training(
            train_gnn=gnn_config is not None,
            train_transformer=transformer_config is not None
        )
        
        logger.info(f"Full training completed: {results}")
        
    except Exception as e:
        logger.error(f"Full training error: {e}")
    finally:
        _training_state["is_training"] = False


def _calculate_remaining_time() -> Optional[float]:
    """Calculate estimated remaining training time"""
    if not _training_state["is_training"] or not _training_state["start_time"]:
        return None
    
    import time
    elapsed = time.time() - _training_state["start_time"]
    progress = _training_state["progress"]
    
    if progress > 0:
        total_estimated = elapsed / progress
        remaining = total_estimated - elapsed
        return max(0, remaining)
    
    return None
