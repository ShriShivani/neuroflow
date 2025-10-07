#!/usr/bin/env python3
"""
NeuroFlow Trained ML Service
Integrates trained Random Forest models with existing algorithmic AI
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import numpy as np
import joblib
import os
import sys

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

app = FastAPI(
    title="NeuroFlow Trained ADHD ML Service",
    description="AI-powered task prioritization using trained machine learning models + algorithmic fallback",
    version="2.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Global variables for models
trained_models = None
model_metadata = None
feature_columns = None

def load_trained_models():
    """Load trained ML models on startup"""
    global trained_models, model_metadata, feature_columns
    
    model_path = "neuroflow_adhd_ml_models.joblib"
    
    try:
        if os.path.exists(model_path):
            print(f"📦 Loading trained models from {model_path}...")
            model_package = joblib.load(model_path)
            
            trained_models = {
                'priority': model_package['priority_model'],
                'completion': model_package['completion_model'],
                'encoders': model_package.get('encoders', {}),
            }
            
            model_metadata = model_package.get('model_metadata', {})
            feature_columns = model_package.get('feature_columns', [])
            
            print(f"✅ Trained models loaded successfully!")
            print(f"   Priority model R²: {model_metadata.get('priority_r2_score', 'N/A'):.3f}")
            print(f"   Completion model R²: {model_metadata.get('completion_r2_score', 'N/A'):.3f}")
            print(f"   Training date: {model_metadata.get('training_date', 'Unknown')}")
            print(f"   Features: {len(feature_columns)}")
            
            return True
            
        else:
            print(f"⚠️  Trained model file not found: {model_path}")
            print("🔄 Will use algorithmic fallback for all predictions")
            return False
            
    except Exception as e:
        print(f"❌ Error loading trained models: {e}")
        print("🔄 Will use algorithmic fallback for all predictions")
        return False

# Load models on startup
models_loaded = load_trained_models()

class TaskData(BaseModel):
    title: str
    estimatedDurationMin: Optional[int] = 30
    importance: Optional[float] = 0.5
    urgency: Optional[float] = 0.5
    dueDate: Optional[str] = None
    category: Optional[str] = "work"
    energyRequired: Optional[str] = "medium"
    contextSwitchingDifficulty: Optional[float] = 0.5

class UserStateData(BaseModel):
    mood: Optional[float] = 0.5
    energy: Optional[float] = 0.5
    focus: Optional[float] = 0.5
    avgFocusHours: Optional[float] = 1.0
    distractions: Optional[int] = 0
    medicationTaken: Optional[bool] = False
    sleepQuality: Optional[float] = 0.7
    stressLevel: Optional[float] = 0.5

class PredictRequest(BaseModel):
    task: TaskData
    userState: Optional[UserStateData] = UserStateData()

# Add this new class after PredictRequest
class BatchPredictRequest(BaseModel):
    tasks: List[TaskData]
    userState: Optional[UserStateData] = UserStateData()

class SubTask(BaseModel):
    title: str
    duration: int
    type: str
    order: int

class BatchPredictionResult(BaseModel):
    task: TaskData
    priorityScore: float
    completionLikelihood: float
    subtasks: List[SubTask]
    recommendations: List[str]
    predictionSource: str

class BatchPredictResponse(BaseModel):
    predictions: List[BatchPredictionResult]
    total_tasks: int
    high_priority_count: int
    suggested_order: List[str]
    user_state: Dict[str, Any]

# Add this NEW ENDPOINT after /predict
@app.post("/predict-batch", response_model=BatchPredictResponse)
def predict_batch(request: BatchPredictRequest):
    """
    Predict priorities for multiple tasks, rank them, and generate subtasks
    """
    
    predictions = []
    user_state = request.userState or UserStateData()
    
    for task in request.tasks:
        try:
            # Get ML prediction
            if models_loaded and trained_models:
                pred_response = predict_with_trained_models(task, user_state)
            else:
                pred_response = predict_with_algorithmic_ai(task, user_state)
            
            # Generate subtasks
            subtasks = generate_subtasks(task)
            
            # Generate recommendations
            recommendations = generate_adhd_recommendations(
                task, user_state, 
                pred_response.priorityScore, 
                pred_response.completionLikelihood
            )
            
            predictions.append(BatchPredictionResult(
                task=task,
                priorityScore=pred_response.priorityScore,
                completionLikelihood=pred_response.completionLikelihood,
                subtasks=subtasks,
                recommendations=recommendations,
                predictionSource=pred_response.predictionSource
            ))
            
        except Exception as e:
            print(f"Error predicting for task '{task.title}': {e}")
            continue
    
    # Sort by priority (highest first)
    predictions.sort(key=lambda x: x.priorityScore, reverse=True)
    
    # Count high priority tasks
    high_priority_count = len([p for p in predictions if p.priorityScore > 0.7])
    
    # Create suggested order
    suggested_order = [p.task.title for p in predictions]
    
    return BatchPredictResponse(
        predictions=predictions,
        total_tasks=len(predictions),
        high_priority_count=high_priority_count,
        suggested_order=suggested_order,
        user_state=user_state.dict()
    )


def generate_subtasks(task: TaskData) -> List[SubTask]:
    """
    Generate subtasks based on task complexity and duration
    Uses ADHD-friendly task breakdown strategies
    """
    
    subtasks = []
    duration = task.estimatedDurationMin or 30
    title = task.title
    
    # For short tasks (< 25 min) - just do it
    if duration <= 25:
        subtasks.append(SubTask(
            title=f"Complete: {title}",
            duration=duration,
            type="simple",
            order=1
        ))
    
    # For medium tasks (25-60 min) - break into Pomodoro
    elif duration <= 60:
        subtasks.append(SubTask(
            title=f"Step 1: Prepare materials and workspace for {title}",
            duration=5,
            type="setup",
            order=1
        ))
        
        subtasks.append(SubTask(
            title=f"Step 2: Work session - {title}",
            duration=25,
            type="work",
            order=2
        ))
        
        subtasks.append(SubTask(
            title=f"Step 3: Review and finalize {title}",
            duration=duration - 30,
            type="review",
            order=3
        ))
    
    # For long tasks (> 60 min) - break into multiple Pomodoros
    else:
        # Setup phase
        subtasks.append(SubTask(
            title=f"Step 1: Gather everything needed for {title}",
            duration=5,
            type="setup",
            order=1
        ))
        
        # Calculate number of 25-minute work sessions
        remaining_time = duration - 10  # Reserve 5 for setup + 5 for review
        num_sessions = max(1, int(remaining_time / 30))  # 25 min work + 5 min break
        
        for i in range(num_sessions):
            subtasks.append(SubTask(
                title=f"Step {i+2}: Work session {i+1} - {title}",
                duration=25,
                type="work",
                order=i+2
            ))
            
            # Add break after each work session (except last)
            if i < num_sessions - 1:
                subtasks.append(SubTask(
                    title=f"Break {i+1}: Rest and recharge (5 min)",
                    duration=5,
                    type="break",
                    order=i+3
                ))
        
        # Wrap-up phase
        subtasks.append(SubTask(
            title=f"Final Step: Review, clean up, and complete {title}",
            duration=5,
            type="review",
            order=len(subtasks)+1
        ))
    
    return subtasks


class PredictResponse(BaseModel):
    priorityScore: float
    completionLikelihood: float
    reasoning: Optional[Dict[str, Any]] = None
    predictionSource: str
    confidence: Optional[str] = None

@app.get("/")
def root():
    return {
        "message": "NeuroFlow Trained ADHD ML Service v2.0 🧠🤖",
        "status": "healthy",
        "models_loaded": models_loaded,
        "version": "2.0.0",
        "timestamp": datetime.now().isoformat(),
        "prediction_methods": [
            "Trained Random Forest Models (primary)",
            "Algorithmic ADHD AI (fallback)",
            "Hybrid predictions with confidence scoring"
        ]
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "NeuroFlow Trained ML Service",
        "models_loaded": models_loaded,
        "features_available": len(feature_columns) if feature_columns else 0
    }

@app.get("/model-info")
def get_model_info():
    """Get information about loaded models"""
    if not models_loaded:
        return {"error": "No trained models loaded"}
    
    return {
        "model_metadata": model_metadata,
        "feature_count": len(feature_columns),
        "feature_columns": feature_columns[:10] if feature_columns else [],  # First 10 features
        "model_types": list(trained_models.keys()) if trained_models else [],
        "status": "loaded and ready"
    }

@app.post("/predict", response_model=PredictResponse)
def predict_task_priority(request: PredictRequest):
    """
    Predict task priority and completion likelihood
    Uses trained ML models if available, falls back to algorithmic AI
    """
    
    task = request.task
    user_state = request.userState or UserStateData()
    
    try:
        if models_loaded and trained_models:
            # Use trained ML models
            return predict_with_trained_models(task, user_state)
        else:
            # Fallback to algorithmic AI
            return predict_with_algorithmic_ai(task, user_state)
            
    except Exception as e:
        print(f"⚠️  ML prediction failed: {e}")
        # Always fallback to algorithmic AI if ML fails
        return predict_with_algorithmic_ai(task, user_state)

def predict_with_trained_models(task: TaskData, user_state: UserStateData) -> PredictResponse:
    """Make predictions using trained Random Forest models"""
    
    try:
        # Prepare feature vector
        features = prepare_feature_vector_for_trained_model(task, user_state)
        
        # Make predictions
        priority_pred = trained_models['priority'].predict([features])[0]
        completion_pred = trained_models['completion'].predict([features])[0]
        
        # Ensure valid ranges
        priority_score = np.clip(priority_pred, 0.0, 1.0)
        completion_likelihood = np.clip(completion_pred, 0.0, 1.0)
        
        # Generate reasoning
        reasoning = generate_trained_model_reasoning(task, user_state, priority_score, completion_likelihood)
        
        return PredictResponse(
            priorityScore=priority_score,
            completionLikelihood=completion_likelihood,
            reasoning=reasoning,
            predictionSource="trained_ml_models",
            confidence="high"
        )
        
    except Exception as e:
        print(f"❌ Trained model prediction failed: {e}")
        # Fallback to algorithmic AI
        return predict_with_algorithmic_ai(task, user_state)

def predict_with_algorithmic_ai(task: TaskData, user_state: UserStateData) -> PredictResponse:
    """Fallback to your original algorithmic ADHD AI"""
    
    try:
        priority_score, completion_likelihood = calculate_adhd_priority_algorithmic(task, user_state)
        
        reasoning = generate_algorithmic_reasoning(task, user_state, priority_score, completion_likelihood)
        
        return PredictResponse(
            priorityScore=priority_score,
            completionLikelihood=completion_likelihood,
            reasoning=reasoning,
            predictionSource="algorithmic_ai",
            confidence="medium"
        )
        
    except Exception as e:
        print(f"❌ Algorithmic AI failed: {e}")
        # Last resort - return safe defaults
        return PredictResponse(
            priorityScore=0.5,
            completionLikelihood=0.5,
            reasoning={"error": "All prediction methods failed", "using": "safe_defaults"},
            predictionSource="fallback_defaults",
            confidence="low"
        )

def prepare_feature_vector_for_trained_model(task: TaskData, user_state: UserStateData) -> List[float]:
    """Convert task and user state to feature vector for trained model"""
    
    # Map categorical values (must match training encoding)
    adhd_type_map = {'inattentive': 0, 'hyperactive': 1, 'combined': 2}
    task_type_map = {'email': 0, 'coding': 1, 'meetings': 2, 'admin': 3, 'creative': 4, 
                     'learning': 5, 'health': 6, 'exercise': 7, 'social': 8, 'work': 1}  # default to coding
    energy_req_map = {'low': 0.2, 'medium': 0.5, 'high': 0.8}
    
    # Basic features
    mood = user_state.mood or 0.5
    energy = user_state.energy or 0.5
    focus = user_state.focus or 0.5
    medication_taken = 1 if user_state.medicationTaken else 0
    distractions = user_state.distractions or 0
    sleep_quality = user_state.sleepQuality or 0.7
    stress_level = user_state.stressLevel or 0.5
    
    # Time features
    hour_of_day = datetime.now().hour
    day_of_week = datetime.now().weekday() + 1  # 1=Monday
    is_weekend = 1 if day_of_week in [6, 7] else 0
    
    # Task features
    duration_min = task.estimatedDurationMin or 30
    importance = task.importance or 0.5
    urgency = task.urgency or 0.5
    required_energy = energy_req_map.get(task.energyRequired, 0.5)
    context_difficulty = task.contextSwitchingDifficulty or 0.5
    
    # Calculate hours until due
    hours_until_due = 24  # default 1 day
    if task.dueDate:
        try:
            due_date = datetime.fromisoformat(task.dueDate.replace('Z', '+00:00'))
            hours_until_due = max(0.1, (due_date - datetime.now()).total_seconds() / 3600)
        except:
            pass
    
    # Derived features (must match training data)
    energy_match = 1.0 - abs(energy - required_energy)
    
    # Time productivity based on hour
    time_productivity_map = {
        6: 0.3, 7: 0.5, 8: 0.7, 9: 0.8, 10: 0.9, 11: 0.85,
        12: 0.6, 13: 0.5, 14: 0.7, 15: 0.8, 16: 0.75, 17: 0.6,
        18: 0.4, 19: 0.3, 20: 0.4, 21: 0.5, 22: 0.3
    }
    time_productivity = time_productivity_map.get(hour_of_day, 0.6)
    
    # Duration factor
    if duration_min <= 15:
        duration_factor = 1.2
    elif duration_min <= 30:
        duration_factor = 1.0
    elif duration_min <= 60:
        duration_factor = 0.8
    else:
        duration_factor = 0.6
    
    # Time urgency
    if hours_until_due <= 1:
        time_urgency = 1.0
    elif hours_until_due <= 6:
        time_urgency = 0.9
    else:
        time_urgency = max(0.2, 1 - (hours_until_due / 168))
    
    context_penalty = context_difficulty * (distractions / 10) if distractions > 0 else 0
    
    # Encoded categorical features
    adhd_type_encoded = 2  # assume combined
    task_type_encoded = task_type_map.get(task.category, 1)
    
    # Engineered features (must match training exactly)
    focus_energy_interaction = focus * energy
    medication_focus_boost = medication_taken * focus
    stress_distraction_load = stress_level + (distractions / 15)
    urgency_importance_product = urgency * importance
    sleep_mood_interaction = sleep_quality * mood
    
    # Boolean features
    is_morning = 1 if hour_of_day < 12 else 0
    is_afternoon = 1 if 12 <= hour_of_day < 17 else 0
    is_evening = 1 if hour_of_day >= 17 else 0
    is_short_task = 1 if duration_min <= 20 else 0
    is_long_task = 1 if duration_min > 60 else 0
    is_urgent = 1 if hours_until_due <= 2 else 0
    
    # Create feature vector in the EXACT order used during training
    # This must match the feature_columns from training
    features = [
        # Core features
        mood, energy, focus, medication_taken, distractions,
        sleep_quality, stress_level, hour_of_day, day_of_week, is_weekend,
        
        # Task features
        duration_min, importance, urgency, required_energy, context_difficulty, hours_until_due,
        
        # Derived features
        energy_match, time_productivity, duration_factor, time_urgency, context_penalty,
        
        # Encoded features
        adhd_type_encoded, task_type_encoded,
        
        # Engineered features
        focus_energy_interaction, medication_focus_boost, stress_distraction_load,
        urgency_importance_product, sleep_mood_interaction,
        
        # Boolean features
        is_morning, is_afternoon, is_evening, is_short_task, is_long_task, is_urgent
    ]
    
    return features

def calculate_adhd_priority_algorithmic(task: TaskData, user_state: UserStateData) -> tuple:
    """
    Your original algorithmic ADHD AI (fallback method)
    Copy from your simple_ml_service.py
    """
    
    # Time urgency calculation
    time_urgency = 0.3
    if task.dueDate:
        try:
            due_date = datetime.fromisoformat(task.dueDate.replace('Z', '+00:00'))
            hours_until_due = (due_date - datetime.now()).total_seconds() / 3600
            
            if hours_until_due <= 0:
                time_urgency = 1.0
            elif hours_until_due <= 1:
                time_urgency = 0.95
            elif hours_until_due <= 4:
                time_urgency = 0.85
            elif hours_until_due <= 24:
                time_urgency = 0.65
            else:
                time_urgency = max(0.1, 1 - (hours_until_due / (24 * 14)))
        except:
            pass
    
    # Energy matching
    energy_map = {"low": 0.2, "medium": 0.5, "high": 0.8}
    required_energy = energy_map.get(task.energyRequired, 0.5)
    current_energy = user_state.energy or 0.5
    energy_match = 1.0 - abs(current_energy - required_energy)
    
    # Other factors
    medication_boost = 0.2 if user_state.medicationTaken else 0
    mood_boost = ((user_state.mood or 0.5) - 0.5) * 0.3
    stress_penalty = (user_state.stressLevel or 0.5) * 0.15
    
    # Duration factor
    duration_min = task.estimatedDurationMin or 30
    if duration_min <= 15:
        duration_factor = 1.2
    elif duration_min <= 25:
        duration_factor = 1.0
    else:
        duration_factor = 0.8
    
    # Calculate priority
    priority_score = (
        (task.importance or 0.5) * 0.25 +
        (task.urgency or 0.5) * 0.15 +
        time_urgency * 0.25 +
        energy_match * 0.2 +
        medication_boost +
        mood_boost
    ) * duration_factor - stress_penalty
    
    priority_score = max(0.0, min(1.0, priority_score))
    
    # Calculate completion likelihood
    completion_likelihood = (
        energy_match * 0.3 +
        (user_state.focus or 0.5) * 0.25 +
        (user_state.mood or 0.5) * 0.2 +
        (1 - (user_state.stressLevel or 0.5)) * 0.15 +
        (medication_boost * 0.5)
    ) * duration_factor
    
    completion_likelihood = max(0.0, min(1.0, completion_likelihood))
    
    return priority_score, completion_likelihood

def generate_trained_model_reasoning(task: TaskData, user_state: UserStateData, 
                                   priority_score: float, completion_likelihood: float) -> dict:
    """Generate reasoning for trained model predictions"""
    
    reasoning = {
        "method": "trained_random_forest_models",
        "model_info": {
            "training_date": model_metadata.get("training_date", "unknown"),
            "priority_r2": model_metadata.get("priority_r2_score", 0),
            "completion_r2": model_metadata.get("completion_r2_score", 0),
            "features_used": len(feature_columns) if feature_columns else 0
        },
        "priority_explanation": generate_priority_explanation(priority_score),
        "completion_explanation": generate_completion_explanation(completion_likelihood),
        "adhd_recommendations": generate_adhd_recommendations(task, user_state, priority_score, completion_likelihood)
    }
    
    return reasoning

def generate_algorithmic_reasoning(task: TaskData, user_state: UserStateData,
                                 priority_score: float, completion_likelihood: float) -> dict:
    """Generate reasoning for algorithmic AI predictions"""
    
    reasoning = {
        "method": "algorithmic_adhd_ai",
        "note": "Using research-based ADHD algorithms (ML models unavailable)",
        "priority_explanation": generate_priority_explanation(priority_score),
        "completion_explanation": generate_completion_explanation(completion_likelihood),
        "adhd_recommendations": generate_adhd_recommendations(task, user_state, priority_score, completion_likelihood)
    }
    
    return reasoning

def generate_priority_explanation(priority_score: float) -> str:
    """Generate human-readable priority explanation"""
    if priority_score > 0.8:
        return "🔥 HIGH PRIORITY - This task needs immediate attention!"
    elif priority_score > 0.6:
        return "⚡ MEDIUM-HIGH PRIORITY - Good time to tackle this task"
    elif priority_score > 0.4:
        return "📋 MEDIUM PRIORITY - Work on this when ready"
    else:
        return "📅 LOW PRIORITY - Can wait or break into smaller pieces"

def generate_completion_explanation(completion_likelihood: float) -> str:
    """Generate human-readable completion explanation"""
    if completion_likelihood > 0.8:
        return "💪 Excellent chance of success - you're in great shape for this!"
    elif completion_likelihood > 0.6:
        return "👍 Good likelihood of completion - conditions are favorable"
    elif completion_likelihood > 0.4:
        return "🤔 Moderate chance - might need some support or energy boost"
    else:
        return "😅 Challenging task for current state - consider easier alternatives"

def generate_adhd_recommendations(task: TaskData, user_state: UserStateData, 
                                priority_score: float, completion_likelihood: float) -> List[str]:
    """Generate ADHD-specific recommendations"""
    
    recommendations = []
    
    # Medication recommendations
    if not user_state.medicationTaken:
        recommendations.append("💊 Consider taking ADHD medication if prescribed")
    
    # Energy matching
    energy_map = {"low": 0.2, "medium": 0.5, "high": 0.8}
    required_energy = energy_map.get(task.energyRequired, 0.5)
    current_energy = user_state.energy or 0.5
    
    if abs(current_energy - required_energy) > 0.3:
        if current_energy < required_energy:
            recommendations.append("⚡ Energy too low for task - try easier tasks first or take energizing break")
        else:
            recommendations.append("🚀 High energy perfect for challenging tasks!")
    
    # Stress management
    if (user_state.stressLevel or 0.5) > 0.7:
        recommendations.append("🧘 High stress detected - try 5-minute breathing exercise")
    
    # Distraction management
    if (user_state.distractions or 0) > 6:
        recommendations.append("📵 Many distractions - find quieter environment")
    
    # Task duration
    duration = task.estimatedDurationMin or 30
    if duration > 60 and completion_likelihood < 0.5:
        recommendations.append("✂️ Long task with low success chance - break into 25-minute chunks")
    
    # Focus optimization
    if (user_state.focus or 0.5) > 0.8 and (user_state.energy or 0.5) > 0.7:
        recommendations.append("🎯 Excellent focus state - perfect for complex work!")
    
    return recommendations

if __name__ == "__main__":
    import uvicorn
    
    print("🧠 Starting NeuroFlow Trained ADHD ML Service...")
    print(f"🤖 Models loaded: {models_loaded}")
    print("🎯 Ready for intelligent ADHD task prioritization!")
    
    uvicorn.run(app, host="0.0.0.0", port=8001, reload=False)
