#!/usr/bin/env python3
"""
NeuroFlow Enhanced ADHD ML Service
Supports both trained Random Forest models and algorithmic AI fallback
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from datetime import datetime
import numpy as np
import json
import math
import os
import sys

# Try to import ML libraries for trained models
try:
    import joblib
    import pandas as pd
    ML_LIBRARIES_AVAILABLE = True
except ImportError:
    print("⚠️ ML libraries not available - will use algorithmic AI only")
    ML_LIBRARIES_AVAILABLE = False

app = FastAPI(
    title="NeuroFlow Enhanced ADHD ML Service",
    description="AI-powered task prioritization using trained ML models + algorithmic fallback",
    version="2.0.0"
)

# Global variables for trained models
trained_models = None
model_metadata = None
feature_columns = None
models_loaded = False

def load_trained_models():
    """Load trained ML models on startup"""
    global trained_models, model_metadata, feature_columns, models_loaded
    
    if not ML_LIBRARIES_AVAILABLE:
        print("📊 ML libraries not available - using algorithmic AI only")
        return False
    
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
            
            models_loaded = True
            
            print(f"✅ Trained models loaded successfully!")
            print(f"   Priority model R²: {model_metadata.get('priority_r2_score', 'N/A')}")
            print(f"   Completion model R²: {model_metadata.get('completion_r2_score', 'N/A')}")
            print(f"   Training date: {model_metadata.get('training_date', 'Unknown')}")
            print(f"   Features: {len(feature_columns)}")
            
            return True
            
        else:
            print(f"📊 Trained model file not found: {model_path}")
            print("🔄 Using algorithmic ADHD AI only")
            return False
            
    except Exception as e:
        print(f"❌ Error loading trained models: {e}")
        print("🔄 Falling back to algorithmic ADHD AI")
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

class PredictResponse(BaseModel):
    priorityScore: float
    completionLikelihood: float
    reasoning: Optional[Dict[str, Any]] = None
    predictionSource: str
    confidence: Optional[str] = None

@app.get("/")
def root():
    return {
        "message": "NeuroFlow Enhanced ADHD ML Service v2.0 🧠🤖",
        "status": "healthy",
        "models_loaded": models_loaded,
        "version": "2.0.0",
        "timestamp": datetime.now().isoformat(),
        "prediction_methods": [
            "Trained Random Forest Models" if models_loaded else None,
            "Algorithmic ADHD AI (research-based)",
            "Hybrid predictions with confidence scoring"
        ]
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "NeuroFlow Enhanced ML Service",
        "models_loaded": models_loaded,
        "features_available": len(feature_columns) if feature_columns else 0,
        "ml_libraries": ML_LIBRARIES_AVAILABLE
    }

@app.get("/model-info")
def get_model_info():
    """Get information about loaded models"""
    if not models_loaded:
        return {
            "error": "No trained models loaded", 
            "using": "algorithmic_adhd_ai",
            "algorithms_available": True
        }
    
    return {
        "model_metadata": model_metadata,
        "feature_count": len(feature_columns),
        "feature_columns": feature_columns[:15] if feature_columns else [],  # First 15 features
        "model_types": list(trained_models.keys()) if trained_models else [],
        "status": "loaded and ready",
        "fallback": "algorithmic_adhd_ai"
    }

@app.post("/predict", response_model=PredictResponse)
def predict_task_priority(request: PredictRequest):
    """
    Predict task priority and completion likelihood
    Uses trained ML models if available, falls back to enhanced algorithmic AI
    """
    
    task = request.task
    user_state = request.userState or UserStateData()
    
    try:
        if models_loaded and trained_models:
            # Use trained ML models
            return predict_with_trained_models(task, user_state)
        else:
            # Use enhanced algorithmic AI
            return predict_with_enhanced_algorithmic_ai(task, user_state)
            
    except Exception as e:
        print(f"⚠️ All ML prediction methods failed: {e}")
        # Last resort - safe defaults
        return PredictResponse(
            priorityScore=0.5,
            completionLikelihood=0.5,
            reasoning={"error": "All prediction methods failed", "using": "safe_defaults"},
            predictionSource="safe_defaults",
            confidence="low"
        )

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
            priorityScore=float(priority_score),
            completionLikelihood=float(completion_likelihood),
            reasoning=reasoning,
            predictionSource="trained_ml_models",
            confidence="high"
        )
        
    except Exception as e:
        print(f"❌ Trained model prediction failed: {e}")
        # Fallback to algorithmic AI
        return predict_with_enhanced_algorithmic_ai(task, user_state)

def predict_with_enhanced_algorithmic_ai(task: TaskData, user_state: UserStateData) -> PredictResponse:
    """Enhanced algorithmic ADHD AI (your original improved version)"""
    
    try:
        priority_score, completion_likelihood = calculate_adhd_priority_enhanced(task, user_state)
        
        reasoning = generate_algorithmic_reasoning(task, user_state, priority_score, completion_likelihood)
        
        return PredictResponse(
            priorityScore=priority_score,
            completionLikelihood=completion_likelihood,
            reasoning=reasoning,
            predictionSource="enhanced_algorithmic_ai",
            confidence="high"  # Your algorithmic AI is very good!
        )
        
    except Exception as e:
        print(f"❌ Enhanced algorithmic AI failed: {e}")
        # Use basic algorithmic AI as final fallback
        return predict_with_basic_algorithmic_ai(task, user_state)

def predict_with_basic_algorithmic_ai(task: TaskData, user_state: UserStateData) -> PredictResponse:
    """Basic algorithmic AI (simple fallback)"""
    
    try:
        # Simple priority calculation
        importance = task.importance or 0.5
        urgency = task.urgency or 0.5
        energy_bonus = 0.1 if user_state.medicationTaken else 0
        
        priority_score = min(1.0, importance * 0.6 + urgency * 0.4 + energy_bonus)
        completion_likelihood = min(1.0, (user_state.energy or 0.5) * 0.5 + (user_state.mood or 0.5) * 0.5)
        
        reasoning = {
            "method": "basic_algorithmic_ai",
            "note": "Using simple calculation due to system issues",
            "priority_explanation": f"Based on importance ({importance}) and urgency ({urgency})",
            "completion_explanation": f"Based on energy ({user_state.energy or 0.5}) and mood ({user_state.mood or 0.5})"
        }
        
        return PredictResponse(
            priorityScore=priority_score,
            completionLikelihood=completion_likelihood,
            reasoning=reasoning,
            predictionSource="basic_algorithmic_ai",
            confidence="medium"
        )
        
    except Exception as e:
        print(f"❌ Basic algorithmic AI failed: {e}")
        # Absolute last resort
        return PredictResponse(
            priorityScore=0.5,
            completionLikelihood=0.5,
            reasoning={"error": "All methods failed", "using": "defaults"},
            predictionSource="emergency_defaults",
            confidence="low"
        )

def prepare_feature_vector_for_trained_model(task: TaskData, user_state: UserStateData) -> List[float]:
    """Convert task and user state to feature vector for trained model"""
    
    # This must match exactly the features used during training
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
    
    # Energy mapping
    energy_map = {"low": 0.2, "medium": 0.5, "high": 0.8}
    required_energy = energy_map.get(task.energyRequired, 0.5)
    context_difficulty = task.contextSwitchingDifficulty or 0.5
    
    # Calculate hours until due
    hours_until_due = 24  # default 1 day
    if task.dueDate:
        try:
            due_date = datetime.fromisoformat(task.dueDate.replace('Z', '+00:00'))
            hours_until_due = max(0.1, (due_date - datetime.now()).total_seconds() / 3600)
        except:
            pass
    
    # Derived features (must match training data exactly)
    energy_match = 1.0 - abs(energy - required_energy)
    
    # Time productivity mapping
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
    
    # Encoded categorical features (must match training)
    adhd_type_encoded = 2  # assume combined
    
    # Task type mapping (must match training exactly)
    task_type_map = {
        'email': 0, 'coding': 1, 'meetings': 2, 'admin': 3, 'creative': 4,
        'learning': 5, 'health': 6, 'exercise': 7, 'social': 8, 'work': 1
    }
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
    
    # Create feature vector - ORDER MUST MATCH TRAINING EXACTLY
    features = [
        mood, energy, focus, medication_taken, distractions,
        sleep_quality, stress_level, hour_of_day, day_of_week, is_weekend,
        duration_min, importance, urgency, required_energy, context_difficulty, hours_until_due,
        energy_match, time_productivity, duration_factor, time_urgency, context_penalty,
        adhd_type_encoded, task_type_encoded,
        focus_energy_interaction, medication_focus_boost, stress_distraction_load,
        urgency_importance_product, sleep_mood_interaction,
        is_morning, is_afternoon, is_evening, is_short_task, is_long_task, is_urgent
    ]
    
    return features

def calculate_adhd_priority_enhanced(task: TaskData, user_state: UserStateData) -> tuple:
    """
    Your enhanced ADHD-focused priority calculation
    """
    
    # 1. Enhanced time urgency calculation
    time_urgency = 0.3  # default baseline
    if task.dueDate:
        try:
            due_date = datetime.fromisoformat(task.dueDate.replace('Z', '+00:00'))
            hours_until_due = (due_date - datetime.now()).total_seconds() / 3600
            
            # ADHD-specific exponential scaling
            if hours_until_due <= 0:
                time_urgency = 1.0      # OVERDUE
            elif hours_until_due <= 1:
                time_urgency = 0.95     # Due very soon
            elif hours_until_due <= 4:
                time_urgency = 0.85     # Due today
            elif hours_until_due <= 24:
                time_urgency = 0.65     # Due tomorrow
            elif hours_until_due <= 72:
                time_urgency = 0.45     # Due this week
            else:
                time_urgency = max(0.1, 1 - (hours_until_due / (24 * 14)))  # 2-week scale
        except:
            pass
    
    # 2. Enhanced energy-task matching
    energy_map = {"low": 0.2, "medium": 0.5, "high": 0.8}
    required_energy = energy_map.get(task.energyRequired, 0.5)
    current_energy = user_state.energy
    
    # Perfect match gets 1.0, complete mismatch gets 0.0
    energy_distance = abs(current_energy - required_energy)
    energy_match = max(0.0, 1.0 - (energy_distance * 1.5))
    
    # 3. Enhanced duration factor
    duration_factor = 1.0
    if task.estimatedDurationMin:
        if task.estimatedDurationMin <= 5:
            duration_factor = 1.3      # Micro-tasks get big boost
        elif task.estimatedDurationMin <= 15:
            duration_factor = 1.2      # Quick tasks favored
        elif task.estimatedDurationMin <= 25:
            duration_factor = 1.0      # Pomodoro-sized ideal
        elif task.estimatedDurationMin <= 60:
            duration_factor = 0.8      # Longer tasks penalized
        elif task.estimatedDurationMin <= 120:
            duration_factor = 0.6      # Long tasks heavily penalized
        else:
            duration_factor = 0.3      # Very long tasks often avoided
    
    # 4. ADHD-specific factors
    medication_boost = 0.2 if user_state.medicationTaken else 0
    mood_factor = user_state.mood
    mood_boost = (mood_factor - 0.5) * 0.3  # Can be negative if mood is bad
    stress_level = user_state.stressLevel
    stress_penalty = stress_level * 0.15
    focus_bonus = (user_state.focus - 0.5) * 0.15
    
    # 5. Context switching penalty
    context_penalty = task.contextSwitchingDifficulty * 0.15
    if user_state.distractions > 5:
        context_penalty *= 1.5  # Higher penalty when already distracted
    
    # FINAL PRIORITY CALCULATION
    priority_score = (
        task.importance * 0.25 +           # Base importance
        task.urgency * 0.15 +              # User-defined urgency
        time_urgency * 0.25 +              # AI-calculated time urgency
        energy_match * 0.2 +               # Energy alignment bonus
        medication_boost +                 # ADHD medication bonus
        mood_boost +                       # Mood adjustment (can be negative)
        focus_bonus                        # Current focus state bonus
    ) * duration_factor - stress_penalty - context_penalty
    
    # Ensure valid range
    priority_score = max(0.0, min(1.0, priority_score))
    
    # COMPLETION LIKELIHOOD (how likely is success?)
    completion_likelihood = (
        energy_match * 0.3 +                         # Energy alignment is key
        user_state.focus * 0.25 +                    # Current focus ability
        mood_factor * 0.2 +                          # Mood affects success
        (1 - stress_level) * 0.15 +                  # Lower stress = higher success
        (duration_factor - 0.3) * 0.1 +             # Duration preference factor
        (0.1 if user_state.medicationTaken else 0)   # Medication helps completion
    )
    
    # Sleep quality affects completion likelihood
    completion_likelihood += (user_state.sleepQuality - 0.5) * 0.1
    
    completion_likelihood = max(0.0, min(1.0, completion_likelihood))
    
    return priority_score, completion_likelihood

def generate_trained_model_reasoning(task: TaskData, user_state: UserStateData, 
                                   priority_score: float, completion_likelihood: float) -> dict:
    """Generate reasoning for trained model predictions"""
    
    reasoning = {
        "method": "trained_random_forest_models",
        "model_info": {
            "training_date": model_metadata.get("training_date", "unknown"),
            "priority_r2": round(model_metadata.get("priority_r2_score", 0), 3),
            "completion_r2": round(model_metadata.get("completion_r2_score", 0), 3),
            "features_used": len(feature_columns) if feature_columns else 0
        },
        "priority_explanation": generate_priority_explanation(priority_score),
        "completion_explanation": generate_completion_explanation(completion_likelihood),
        "adhd_recommendations": generate_adhd_recommendations(task, user_state, priority_score, completion_likelihood)
    }
    
    return reasoning

def generate_algorithmic_reasoning(task: TaskData, user_state: UserStateData,
                                 priority_score: float, completion_likelihood: float) -> dict:
    """Generate reasoning for enhanced algorithmic AI predictions"""
    
    reasoning = {
        "method": "enhanced_algorithmic_adhd_ai",
        "note": "Using research-based ADHD algorithms with advanced features",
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
    current_energy = user_state.energy
    
    if abs(current_energy - required_energy) > 0.3:
        if current_energy < required_energy:
            recommendations.append("⚡ Energy too low for task - try easier tasks first")
        else:
            recommendations.append("🚀 High energy perfect for challenging tasks!")
    
    # Stress management
    if user_state.stressLevel > 0.7:
        recommendations.append("🧘 High stress detected - try 5-minute breathing exercise")
    
    # Distraction management
    if user_state.distractions > 6:
        recommendations.append("📵 Many distractions - find quieter environment")
    
    # Task duration
    if task.estimatedDurationMin > 60 and completion_likelihood < 0.5:
        recommendations.append("✂️ Long task with low success chance - break into chunks")
    
    # Focus optimization
    if user_state.focus > 0.8 and user_state.energy > 0.7:
        recommendations.append("🎯 Excellent focus state - perfect for complex work!")
    
    # Sleep impact
    if user_state.sleepQuality < 0.4:
        recommendations.append("😴 Poor sleep detected - consider lighter tasks today")
    
    return recommendations

@app.get("/metrics")
def get_metrics():
    return {
        "service": "NeuroFlow Enhanced ADHD ML",
        "status": "operational",
        "models_loaded": models_loaded,
        "algorithms": {
            "trained_ml_models": "active" if models_loaded else "unavailable",
            "enhanced_algorithmic_ai": "active",
            "basic_algorithmic_ai": "active",
            "energy_matching": "active", 
            "time_blindness_compensation": "active",
            "adhd_patterns": "active"
        },
        "timestamp": datetime.now().isoformat()
    }

if __name__ == "__main__":
    import uvicorn
    print("🧠 Starting NeuroFlow Enhanced ADHD ML Service...")
    print(f"🤖 Trained models loaded: {models_loaded}")
    print("🎯 Enhanced ADHD-specific task prioritization ready!")
    uvicorn.run(app, host="0.0.0.0", port=8001, reload=False)
