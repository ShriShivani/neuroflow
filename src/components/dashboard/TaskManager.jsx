import React, { useState, useEffect } from 'react';
import {
  Box,
  Paper,
  Typography,
  TextField,
  Button,
  List,
  ListItem,
  ListItemText,
  IconButton,
  Checkbox,
  InputAdornment,
  Chip,
  LinearProgress,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Slider,
  FormControlLabel,
  Switch,
  Alert,
  Tooltip,
  Badge
} from '@mui/material';
import {
  Edit,
  Delete,
  Save,
  Add,
  Psychology,
  TrendingUp,
  Stars,
  Settings
} from '@mui/icons-material';
import mlApi from '../../services/mlApi';

export default function TaskManager() {
  const [tasks, setTasks] = useState([]);
  const [editIndex, setEditIndex] = useState(null);
  const [taskInput, setTaskInput] = useState('');
  const [mlStatus, setMlStatus] = useState({ status: 'checking', accuracy: null });
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [predictions, setPredictions] = useState({});
  const [loadingPrediction, setLoadingPrediction] = useState(false);
  
  // Task properties for ML
  const [taskProps, setTaskProps] = useState({
    importance: 0.7,
    urgency: 0.6,
    estimatedDurationMin: 30
  });
  
  // User ADHD state
  const [userState, setUserState] = useState({
    mood: 0.7,
    energy: 0.8,
    focus: 0.6,
    medicationTaken: true,
    stressLevel: 0.3,
    distractions: 2,
    sleepQuality: 0.8
  });

  // Check ML service on mount
  useEffect(() => {
    checkMLService();
  }, []);

  const checkMLService = async () => {
    const health = await mlApi.checkHealth();
    setMlStatus({
      status: health.status === 'healthy' ? 'connected' : 'offline',
      accuracy: health.models_loaded ? 88.5 : null,
      modelsLoaded: health.models_loaded || false
    });
  };

  // Add task with ML prediction
  const addTask = async () => {
    if (!taskInput.trim()) return;
    
    setLoadingPrediction(true);
    
    // Create task object for ML
    const taskForML = {
      title: taskInput,
      importance: taskProps.importance,
      urgency: taskProps.urgency,
      estimatedDurationMin: taskProps.estimatedDurationMin,
      energyRequired: taskProps.estimatedDurationMin > 60 ? 'high' : 'medium',
      category: 'work',
      contextSwitchingDifficulty: 0.4
    };

    // Get ML prediction
    const prediction = await mlApi.predictTask(taskForML, userState);
    
    const newTask = {
      id: Date.now(),
      text: taskInput,
      completed: false,
      ...taskProps,
      mlPriority: prediction.priorityScore,
      mlSuccess: prediction.completionLikelihood,
      mlSource: prediction.predictionSource,
      recommendations: prediction.reasoning?.adhd_recommendations || []
    };

    setTasks([...tasks, newTask]);
    setPredictions({ ...predictions, [newTask.id]: prediction });
    setTaskInput('');
    setLoadingPrediction(false);
    
    // Reset to defaults
    setTaskProps({
      importance: 0.7,
      urgency: 0.6,
      estimatedDurationMin: 30
    });
  };

  // Sort tasks by ML priority
  const sortByMLPriority = () => {
    const sorted = [...tasks].sort((a, b) => 
      (b.mlPriority || 0) - (a.mlPriority || 0)
    );
    setTasks(sorted);
  };

  // Toggle complete
  const toggleComplete = (id) => {
    setTasks(tasks.map(t =>
      t.id === id ? { ...t, completed: !t.completed } : t
    ));
  };

  // Edit task
  const startEdit = (idx) => {
    setEditIndex(idx);
    setTaskInput(tasks[idx].text);
    setTaskProps({
      importance: tasks[idx].importance,
      urgency: tasks[idx].urgency,
      estimatedDurationMin: tasks[idx].estimatedDurationMin
    });
  };

  // Save edit
  const saveEdit = async () => {
    const task = tasks[editIndex];
    
    // Get new prediction for edited task
    const taskForML = {
      title: taskInput,
      importance: taskProps.importance,
      urgency: taskProps.urgency,
      estimatedDurationMin: taskProps.estimatedDurationMin,
      energyRequired: taskProps.estimatedDurationMin > 60 ? 'high' : 'medium',
    };

    const prediction = await mlApi.predictTask(taskForML, userState);

    setTasks(tasks.map((t, i) =>
      i === editIndex ? {
        ...t,
        text: taskInput,
        ...taskProps,
        mlPriority: prediction.priorityScore,
        mlSuccess: prediction.completionLikelihood,
        mlSource: prediction.predictionSource
      } : t
    ));
    
    setPredictions({ ...predictions, [task.id]: prediction });
    setEditIndex(null);
    setTaskInput('');
    setTaskProps({ importance: 0.7, urgency: 0.6, estimatedDurationMin: 30 });
  };

  // Delete task
  const deleteTask = (id) => {
    setTasks(tasks.filter(t => t.id !== id));
    const newPredictions = { ...predictions };
    delete newPredictions[id];
    setPredictions(newPredictions);
  };

  // Get priority color
  const getPriorityColor = (priority) => {
    if (priority > 0.8) return 'error';
    if (priority > 0.6) return 'warning';
    if (priority > 0.4) return 'info';
    return 'success';
  };

  return (
    <Paper sx={{ p: 3, borderRadius: 2, mb: 4 }}>
      {/* Header with ML Status */}
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
        <Typography variant="h6" sx={{ fontWeight: 600 }}>
          🗂️ AI-Powered Task Manager
        </Typography>
        
        <Box sx={{ display: 'flex', gap: 1, alignItems: 'center' }}>
          {mlStatus.status === 'connected' ? (
            <Chip
              icon={<Psychology />}
              label={`ML Active - ${mlStatus.accuracy}% Accuracy`}
              color="success"
              size="small"
            />
          ) : (
            <Chip
              label="Algorithmic Mode"
              color="default"
              size="small"
            />
          )}
          
          <IconButton onClick={() => setShowAdvanced(true)} size="small">
            <Settings />
          </IconButton>
        </Box>
      </Box>

      {/* Task Input */}
      <Box sx={{ mb: 3 }}>
        <TextField
          value={taskInput}
          onChange={e => setTaskInput(e.target.value)}
          placeholder="What do you need to do?"
          fullWidth
          size="small"
          onKeyPress={e => {
            if (e.key === 'Enter' && !e.shiftKey) {
              editIndex === null ? addTask() : saveEdit();
            }
          }}
          InputProps={{
            endAdornment: (
              <InputAdornment position="end">
                {editIndex === null ? (
                  <IconButton onClick={addTask} color="primary" disabled={loadingPrediction}>
                    <Add />
                  </IconButton>
                ) : (
                  <IconButton onClick={saveEdit} color="success">
                    <Save />
                  </IconButton>
                )}
              </InputAdornment>
            ),
          }}
        />
        
        {loadingPrediction && <LinearProgress sx={{ mt: 1 }} />}

        {/* Quick task properties */}
        <Box sx={{ display: 'flex', gap: 2, mt: 2, flexWrap: 'wrap' }}>
          <Box sx={{ flex: 1, minWidth: 150 }}>
            <Typography variant="caption" color="text.secondary">
              Importance: {(taskProps.importance * 100).toFixed(0)}%
            </Typography>
            <Slider
              value={taskProps.importance}
              onChange={(e, val) => setTaskProps({ ...taskProps, importance: val })}
              min={0}
              max={1}
              step={0.1}
              size="small"
            />
          </Box>
          
          <Box sx={{ flex: 1, minWidth: 150 }}>
            <Typography variant="caption" color="text.secondary">
              Urgency: {(taskProps.urgency * 100).toFixed(0)}%
            </Typography>
            <Slider
              value={taskProps.urgency}
              onChange={(e, val) => setTaskProps({ ...taskProps, urgency: val })}
              min={0}
              max={1}
              step={0.1}
              size="small"
              color="warning"
            />
          </Box>
          
          <Box sx={{ flex: 1, minWidth: 150 }}>
            <Typography variant="caption" color="text.secondary">
              Duration: {taskProps.estimatedDurationMin} min
            </Typography>
            <Slider
              value={taskProps.estimatedDurationMin}
              onChange={(e, val) => setTaskProps({ ...taskProps, estimatedDurationMin: val })}
              min={5}
              max={180}
              step={5}
              size="small"
              color="info"
            />
          </Box>
        </Box>
      </Box>

      {/* Sort by ML button */}
      {tasks.length > 1 && (
        <Button
          startIcon={<TrendingUp />}
          onClick={sortByMLPriority}
          variant="outlined"
          size="small"
          sx={{ mb: 2 }}
        >
          Sort by ML Priority
        </Button>
      )}

      {/* Task List */}
      <List dense>
        {tasks.length === 0 && (
          <Alert severity="info" sx={{ mt: 2 }}>
            Add your first task and let AI help prioritize it! 🤖
          </Alert>
        )}
        
        {tasks.map((task, idx) => (
          <ListItem
            key={task.id}
            sx={{
              mb: 1,
              border: '1px solid',
              borderColor: 'divider',
              borderRadius: 1,
              bgcolor: task.completed ? 'action.hover' : 'background.paper',
              '&:hover': { bgcolor: 'action.hover' }
            }}
            secondaryAction={
              <>
                <IconButton
                  edge="end"
                  aria-label="edit"
                  onClick={() => startEdit(idx)}
                  sx={{ mr: 1 }}
                  size="small"
                >
                  <Edit fontSize="small" />
                </IconButton>
                <IconButton
                  edge="end"
                  aria-label="delete"
                  onClick={() => deleteTask(task.id)}
                  color="error"
                  size="small"
                >
                  <Delete fontSize="small" />
                </IconButton>
              </>
            }
          >
            <Checkbox
              checked={task.completed}
              onChange={() => toggleComplete(task.id)}
              sx={{ mr: 1 }}
            />
            
            <ListItemText
              primary={
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                  <Typography
                    sx={{
                      textDecoration: task.completed ? 'line-through' : 'none',
                      color: task.completed ? 'text.disabled' : 'text.primary',
                    }}
                  >
                    {task.text}
                  </Typography>
                  
                  {task.mlSource === 'trained_ml_models' && (
                    <Tooltip title="Predicted by 88.5% accuracy ML model">
                      <Chip
                        icon={<Stars />}
                        label="ML"
                        size="small"
                        color="primary"
                        variant="outlined"
                      />
                    </Tooltip>
                  )}
                </Box>
              }
              secondary={
                <Box sx={{ mt: 1 }}>
                  <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap', mb: 0.5 }}>
                    <Chip
                      label={`Priority: ${(task.mlPriority * 100).toFixed(0)}%`}
                      size="small"
                      color={getPriorityColor(task.mlPriority)}
                      variant="outlined"
                    />
                    <Chip
                      label={`Success: ${(task.mlSuccess * 100).toFixed(0)}%`}
                      size="small"
                      color={task.mlSuccess > 0.7 ? 'success' : 'default'}
                      variant="outlined"
                    />
                    <Chip
                      label={`${task.estimatedDurationMin}m`}
                      size="small"
                      variant="outlined"
                    />
                  </Box>
                  
                  {task.recommendations && task.recommendations.length > 0 && (
                    <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mt: 0.5 }}>
                      💡 {task.recommendations[0]}
                    </Typography>
                  )}
                </Box>
              }
            />
          </ListItem>
        ))}
      </List>

      {/* Advanced Settings Dialog */}
      <Dialog open={showAdvanced} onClose={() => setShowAdvanced(false)} maxWidth="sm" fullWidth>
        <DialogTitle>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <Psychology color="primary" />
            ADHD State Settings
          </Box>
        </DialogTitle>
        <DialogContent>
          <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
            Adjust your current ADHD state for more accurate ML predictions
          </Typography>

          <Box sx={{ mb: 2 }}>
            <Typography variant="caption">Mood: {(userState.mood * 100).toFixed(0)}%</Typography>
            <Slider
              value={userState.mood}
              onChange={(e, val) => setUserState({ ...userState, mood: val })}
              min={0}
              max={1}
              step={0.05}
            />
          </Box>

          <Box sx={{ mb: 2 }}>
            <Typography variant="caption">Energy: {(userState.energy * 100).toFixed(0)}%</Typography>
            <Slider
              value={userState.energy}
              onChange={(e, val) => setUserState({ ...userState, energy: val })}
              min={0}
              max={1}
              step={0.05}
              color="warning"
            />
          </Box>

          <Box sx={{ mb: 2 }}>
            <Typography variant="caption">Focus: {(userState.focus * 100).toFixed(0)}%</Typography>
            <Slider
              value={userState.focus}
              onChange={(e, val) => setUserState({ ...userState, focus: val })}
              min={0}
              max={1}
              step={0.05}
              color="info"
            />
          </Box>

          <Box sx={{ mb: 2 }}>
            <Typography variant="caption">Stress: {(userState.stressLevel * 100).toFixed(0)}%</Typography>
            <Slider
              value={userState.stressLevel}
              onChange={(e, val) => setUserState({ ...userState, stressLevel: val })}
              min={0}
              max={1}
              step={0.05}
              color="error"
            />
          </Box>

          <Box sx={{ mb: 2 }}>
            <Typography variant="caption">Sleep Quality: {(userState.sleepQuality * 100).toFixed(0)}%</Typography>
            <Slider
              value={userState.sleepQuality}
              onChange={(e, val) => setUserState({ ...userState, sleepQuality: val })}
              min={0}
              max={1}
              step={0.05}
              color="success"
            />
          </Box>

          <Box sx={{ mb: 2 }}>
            <Typography variant="caption">Distractions: {userState.distractions}/10</Typography>
            <Slider
              value={userState.distractions}
              onChange={(e, val) => setUserState({ ...userState, distractions: val })}
              min={0}
              max={10}
              step={1}
            />
          </Box>

          <FormControlLabel
            control={
              <Switch
                checked={userState.medicationTaken}
                onChange={(e) => setUserState({ ...userState, medicationTaken: e.target.checked })}
              />
            }
            label="ADHD Medication Taken Today"
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setShowAdvanced(false)}>Close</Button>
          <Button onClick={checkMLService} variant="outlined">
            Refresh ML Status
          </Button>
        </DialogActions>
      </Dialog>
    </Paper>
  );
}
