// src/services/mlApi.js
const ML_API_BASE = 'http://localhost:8001';

class MLApi {
  async checkHealth() {
    try {
      const response = await fetch(`${ML_API_BASE}/health`);
      if (!response.ok) throw new Error('Service unavailable');
      return await response.json();
    } catch (error) {
      console.warn('ML service offline:', error);
      return { status: 'offline', models_loaded: false };
    }
  }

  async predictTask(task, userState) {
    try {
      const response = await fetch(`${ML_API_BASE}/predict`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ task, userState })
      });

      if (!response.ok) throw new Error('Prediction failed');
      return await response.json();
    } catch (error) {
      console.error('Using fallback prediction:', error);
      return this.fallbackPrediction(task, userState);
    }
  }

  fallbackPrediction(task, userState) {
    const medBoost = userState.medicationTaken ? 0.15 : 0;
    const durFactor = task.estimatedDurationMin <= 30 ? 1.0 : 
                     task.estimatedDurationMin <= 60 ? 0.8 : 0.6;
    
    const priority = Math.min(1.0, (
      task.importance * 0.4 +
      task.urgency * 0.3 +
      userState.energy * 0.2 +
      medBoost
    ) * durFactor);
    
    const completion = Math.min(1.0, (
      userState.energy * 0.3 +
      userState.mood * 0.25 +
      userState.focus * 0.25 +
      (1 - userState.stressLevel) * 0.1 +
      medBoost
    ) * durFactor);
    
    return {
      priorityScore: priority,
      completionLikelihood: completion,
      predictionSource: 'algorithmic_fallback',
      reasoning: {
        adhd_recommendations: [
          medBoost > 0 ? '✅ Medication active' : '💊 Consider medication timing',
          priority > 0.7 ? '🔥 High priority task' : '📋 Medium priority'
        ]
      }
    };
  }
}

export default new MLApi();
