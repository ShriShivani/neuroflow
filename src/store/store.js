import { configureStore, createSlice } from '@reduxjs/toolkit';
import { persistStore, persistReducer } from 'redux-persist';
import storage from 'redux-persist/lib/storage';
import { combineReducers } from '@reduxjs/toolkit';
import routineReducer from './slices/RoutineSlice.js';
import userReducer from './slices/userSlice';
import gamificationReducer from './slices/gamificationSlice';
import memoryReducer from './slices/memorySlice';

// --- NeuroFlow App Slice ---
const initialAppState = {
  urgency: 0.25,
  timerActive: false,
  focusMode: false,
  soundPlaying: false,
  urgencyStep: 0.02,
  intervalMs: 1000,
  workDuration: 25 * 60,
  breakDuration: 5 * 60,
  isBreak: false,
  intervalCount: 0,
};

const appSlice = createSlice({
  name: 'app',
  initialState: initialAppState,
  reducers: {
    setUrgency(state, action) {
      state.urgency = action.payload;
    },
    setTimerActive(state, action) {
      state.timerActive = action.payload;
    },
    setFocusMode(state, action) {
      state.focusMode = action.payload;
    },
    setSoundPlaying(state, action) {
      state.soundPlaying = action.payload;
    },
    setUrgencyStep(state, action) {
      state.urgencyStep = action.payload;
    },
    setIntervalMs(state, action) {
      state.intervalMs = action.payload;
    },
    setWorkDuration(state, action) {
      state.workDuration = action.payload;
    },
    setBreakDuration(state, action) {
      state.breakDuration = action.payload;
    },
    setIsBreak(state, action) {
      state.isBreak = action.payload;
    },
    setIntervalCount(state, action) {
      state.intervalCount = action.payload;
    },
  },
});

export const {
  setUrgency,
  setTimerActive,
  setFocusMode,
  setSoundPlaying,
  setUrgencyStep,
  setIntervalMs,
  setWorkDuration,
  setBreakDuration,
  setIsBreak,
  setIntervalCount,
} = appSlice.actions;

// Combine all reducers, including routine and NeuroFlow app
const rootReducer = combineReducers({
  user: userReducer,
  gamification: gamificationReducer,
  memory: memoryReducer,
  routine: routineReducer,
  app: appSlice.reducer, // <-- Add NeuroFlow slice here
});

// Persist configuration, including routine and app
const persistConfig = {
  key: 'neuroflow-root',
  storage,
  whitelist: ['user', 'gamification', 'memory', 'routine', 'app'],
};

// Create persisted reducer
const persistedReducer = persistReducer(persistConfig, rootReducer);

// Configure store
const store = configureStore({
  reducer: persistedReducer,
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({
      serializableCheck: {
        ignoredActions: ['persist/PERSIST', 'persist/REHYDRATE'],
      },
    }),
});

export const persistor = persistStore(store);
export default store;
