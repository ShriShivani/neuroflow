import React, { useState } from 'react';
import { 
  Box, 
  Grid, 
  Card, 
  CardContent, 
  Typography, 
  Avatar, 
  Button,
  Container,
  Fade,
  useTheme
} from '@mui/material';
import { useSelector, useDispatch } from 'react-redux';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { logout } from '../store/slices/userSlice';

// Feature Components
import AITaskPrioritizer from '../components/dashboard/AITaskPrioritizer';
import RewardsPanel from '../components/dashboard/RewardsPanel';
import StreakTracker from '../components/dashboard/StreakTracker';
import CognitiveClipboard from '../components/dashboard/CognitiveClipboard';
import TaskGuidance from '../components/dashboard/TaskGuidance';
import TaskManager from '../components/dashboard/TaskManager';
import PomodoroTimer from '../components/dashboard/PomodoroTimer';
import NeuroFlowTimeAwareness from '../components/dashboard/NeuroFlowTimeAwareness';
import RoutinePlanner from '../components/dashboard/RoutinePlanner';
import MemoryGames from '../components/dashboard/MemoryGames';

// Navigation Component
const NavigationBar = ({ activeTab, onTabChange, user, totalPoints, currentStreak, onLogout }) => {
  const tabs = [
    { id: 'home', label: 'Home', icon: '🏠' },
    { id: 'dashboard', label: 'Dashboard', icon: '📊' },
    { id: 'tasks', label: 'Tasks', icon: '✅' },
    { id: 'time', label: 'Time', icon: '⏰' },
    { id: 'rewards', label: 'Rewards', icon: '🏆' },
    { id: 'memory', label: 'Memory', icon: '🧠' },
    { id: 'balance', label: 'Balance', icon: '❤️' }
  ];

  return (
    <Box sx={{ 
      bgcolor: 'white', 
      boxShadow: '0 2px 20px rgba(0,0,0,0.05)',
      position: 'sticky',
      top: 0,
      zIndex: 1000
    }}>
      <Container maxWidth="xl">
        <Box sx={{ 
          display: 'flex', 
          alignItems: 'center', 
          justifyContent: 'space-between',
          py: 2
        }}>
          {/* Logo and Brand */}
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
            <Avatar sx={{ 
              bgcolor: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
              width: 48, 
              height: 48,
              fontSize: '24px'
            }}>
              🧠
            </Avatar>
            <Box>
              <Typography variant="h5" sx={{ 
                fontWeight: 800, 
                background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                WebkitBackgroundClip: 'text',
                WebkitTextFillColor: 'transparent'
              }}>
                NeuroFlow
              </Typography>
              <Typography variant="caption" color="text.secondary">
                Suite
              </Typography>
            </Box>
          </Box>

          {/* Navigation Tabs */}
          <Box sx={{ display: { xs: 'none', lg: 'flex' }, gap: 1 }}>
            {tabs.map((tab) => (
              <Button
                key={tab.id}
                onClick={() => onTabChange(tab.id)}
                startIcon={<span>{tab.icon}</span>}
                sx={{
                  minWidth: 120,
                  py: 1.5,
                  px: 3,
                  borderRadius: 3,
                  textTransform: 'none',
                  fontWeight: 600,
                  bgcolor: activeTab === tab.id ? 'rgba(102, 126, 234, 0.1)' : 'transparent',
                  color: activeTab === tab.id ? '#667eea' : '#64748b',
                  '&:hover': {
                    bgcolor: 'rgba(102, 126, 234, 0.05)'
                  }
                }}
              >
                {tab.label}
              </Button>
            ))}
          </Box>

          {/* User Info and Stats */}
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 3 }}>
            <Box sx={{ display: { xs: 'none', md: 'flex' }, gap: 3 }}>
              <Box sx={{ textAlign: 'center' }}>
                <Typography variant="h6" color="primary" sx={{ fontWeight: 700, mb: -0.5 }}>
                  {totalPoints}
                </Typography>
                <Typography variant="caption" color="text.secondary">
                  Points
                </Typography>
              </Box>
              <Box sx={{ textAlign: 'center' }}>
                <Typography variant="h6" color="warning.main" sx={{ fontWeight: 700, mb: -0.5 }}>
                  {currentStreak} 🔥
                </Typography>
                <Typography variant="caption" color="text.secondary">
                  Streak
                </Typography>
              </Box>
            </Box>
            
            <Avatar 
              src={user?.avatar} 
              sx={{ 
                bgcolor: 'primary.main', 
                width: 40, 
                height: 40,
                fontWeight: 600,
                cursor: 'pointer'
              }}
            >
              {user?.name?.[0]?.toUpperCase()}
            </Avatar>
            
            <Button 
              variant="outlined" 
              size="small" 
              onClick={onLogout}
              sx={{ borderRadius: 2 }}
            >
              Logout
            </Button>
          </Box>
        </Box>
      </Container>
    </Box>
  );
};

// Feature Card Component
const FeatureCard = ({ feature, onClick, delay = 0 }) => {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, delay }}
      whileHover={{ scale: 1.02 }}
      whileTap={{ scale: 0.98 }}
    >
      <Card 
        onClick={onClick}
        sx={{ 
          height: '100%',
          cursor: 'pointer',
          borderRadius: 3,
          boxShadow: '0 4px 20px rgba(0,0,0,0.08)',
          transition: 'all 0.3s ease',
          '&:hover': {
            boxShadow: '0 8px 30px rgba(102, 126, 234, 0.15)',
            transform: 'translateY(-2px)'
          }
        }}
      >
        <CardContent sx={{ p: 3 }}>
          <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
            <Avatar sx={{ 
              bgcolor: feature.color, 
              width: 48, 
              height: 48, 
              mr: 2,
              fontSize: '24px'
            }}>
              {feature.icon}
            </Avatar>
            <Box>
              <Typography variant="h6" sx={{ fontWeight: 700 }}>
                {feature.title}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                {feature.subtitle}
              </Typography>
            </Box>
          </Box>
          <Typography variant="body2" color="text.secondary" sx={{ lineHeight: 1.6 }}>
            {feature.description}
          </Typography>
        </CardContent>
      </Card>
    </motion.div>
  );
};

const Dashboard = () => {
  const user = useSelector((state) => state.user.user);
  const { totalPoints, currentStreak } = useSelector((state) => state.gamification);
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const theme = useTheme();

  const [activeTab, setActiveTab] = useState('home');
  const [currentView, setCurrentView] = useState(null);

  const handleLogout = () => {
    dispatch(logout());
    localStorage.removeItem('token');
    navigate('/login');
  };

  // Define features with their components
  const features = [
    {
      id: 'tasks',
      title: 'Task Manager',
      subtitle: 'Organize & Track',
      description: 'Add new tasks and track your progress with an intuitive task management system.',
      icon: '📝',
      color: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      component: <TaskManager />
    },
    {
      id: 'pomodoro',
      title: 'Focus Timer',
      subtitle: 'Time Management',
      description: 'Use the Pomodoro technique to maintain focus and boost productivity.',
      icon: '⏰',
      color: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
      component: <PomodoroTimer />
    },
    {
      id: 'memory',
      title: 'Memory Game',
      subtitle: 'Brain Training',
      description: 'Watch the sequence of colors, then repeat it. Each level adds one more color to remember.',
      icon: '🧠',
      color: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
      component: <div>Memory Game Component</div>
    },
    {
      id: 'neuroflow',
      title: 'Time Awareness',
      subtitle: 'Advanced Focus',
      description: 'Advanced time management with urgency tracking and focus modes.',
      icon: '🎯',
      color: 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)',
      component: <NeuroFlowTimeAwareness />
    },
    {
      id: 'rewards',
      title: 'Achievements',
      subtitle: 'Progress Tracking',
      description: 'Track your achievements and unlock badges as you complete tasks.',
      icon: '🏆',
      color: 'linear-gradient(135deg, #fa709a 0%, #fee140 100%)',
      component: <RewardsPanel />
    },
    {
      id: 'notes',
      title: 'Quick Notes',
      subtitle: 'Cognitive Support',
      description: 'Jot down quick thoughts and ideas before they slip away.',
      icon: '📋',
      color: 'linear-gradient(135deg, #a8edea 0%, #fed6e3 100%)',
      component: <CognitiveClipboard />
    },
    {
      id: 'guidance',
      title: 'Task Guidance',
      subtitle: 'Step-by-Step',
      description: 'Break down your work into manageable steps with guided assistance.',
      icon: '🗺️',
      color: 'linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%)',
      component: <TaskGuidance />
    },
    {
      id: 'streak',
      title: 'Streak Tracker',
      subtitle: 'Consistency',
      description: 'Maintain your daily streaks and build lasting productive habits.',
      icon: '🔥',
      color: 'linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%)',
      component: <StreakTracker />
    },
    {
      id: 'routine',
      title: 'Routine Planner',
      subtitle: 'Daily Structure',
      description: 'Plan and manage your daily routines for better time management.',
      icon: '📅',
      color: 'linear-gradient(135deg, #85e3ff 0%, #e3ffe6 100%)',
      component: <RoutinePlanner />
    },
    {
      id: 'ai-prioritizer',
      title: 'AI Prioritizer',
      subtitle: 'Smart Task Management',
      description: 'Add all your tasks and let AI prioritize them with step-by-step breakdown',
      icon: '🤖',
      color: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      component: <AITaskPrioritizer />
    },
    {
      id: 'memorygames',
      title: 'Memory Games',
      subtitle: 'Cognitive Training',
      description: 'Engage in various memory games to improve your recall and concentration.',
      icon: '🧩',
      color: 'linear-gradient(135deg, #ffbb33 0%, #ff6680 100%)',
      component: <MemoryGames />
    }
  ];

  const handleFeatureClick = (feature) => {
    setCurrentView(feature);
    setActiveTab(feature.id);
  };

  const handleTabChange = (tabId) => {
    if (tabId === 'home') {
      setCurrentView(null);
      setActiveTab('home');
    } else {
      const feature = features.find(f => f.id === tabId);
      if (feature) {
        setCurrentView(feature);
        setActiveTab(tabId);
      }
    }
  };

  // Render current view
  if (currentView) {
    return (
      <Box sx={{ display: 'flex', flexDirection: 'column', minHeight: '100vh', bgcolor: '#f8fafc' }}>
        <NavigationBar 
          activeTab={activeTab}
          onTabChange={handleTabChange}
          user={user}
          totalPoints={totalPoints}
          currentStreak={currentStreak}
          onLogout={handleLogout}
        />
        
        <Container maxWidth="lg" sx={{ py: 4, flexGrow: 1 }}>
          <Fade in={true}>
            <Box>
              {currentView.component}
            </Box>
          </Fade>
        </Container>
      </Box>
    );
  }

  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', minHeight: '100vh', bgcolor: '#f8fafc' }}>
      <NavigationBar 
        activeTab={activeTab}
        onTabChange={handleTabChange}
        user={user}
        totalPoints={totalPoints}
        currentStreak={currentStreak}
        onLogout={handleLogout}
      />

      <Container maxWidth="xl" sx={{ py: 4, flexGrow: 1 }}>
        {/* Hero Section */}
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
        >
          <Box sx={{ textAlign: 'center', mb: 6 }}>
            <Avatar sx={{ 
              width: 120, 
              height: 120, 
              mx: 'auto', 
              mb: 3,
              background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
              fontSize: '48px'
            }}>
              🧠
            </Avatar>
            
            <Typography variant="h2" sx={{ 
              fontWeight: 800, 
              mb: 2,
              background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
              WebkitBackgroundClip: 'text',
              WebkitTextFillColor: 'transparent'
            }}>
              NeuroFlow Suite
            </Typography>
            
            <Typography variant="h5" color="text.secondary" sx={{ mb: 3, maxWidth: 600, mx: 'auto' }}>
              Your AI-powered companion designed specifically for ADHD minds. Transform daily challenges into achievements with personalized support, gamification, and cognitive tools.
            </Typography>

            <Box sx={{ 
              display: 'flex', 
              alignItems: 'center', 
              justifyContent: 'center',
              gap: 2,
              mb: 4,
              p: 3,
              borderRadius: 3,
              background: 'linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%)',
              border: '1px solid rgba(102, 126, 234, 0.2)'
            }}>
              <Avatar sx={{ bgcolor: 'primary.main', width: 60, height: 60 }}>
                {user?.name?.[0]?.toUpperCase() || '👋'}
              </Avatar>
              <Box sx={{ textAlign: 'left' }}>
                <Typography variant="h6" sx={{ fontWeight: 700 }}>
                  Welcome Back, {user?.name}!
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Ready to make today productive and manageable?
                </Typography>
              </Box>
            </Box>
          </Box>
        </motion.div>

        {/* Features Grid */}
        <Grid container spacing={4}>
          {features.map((feature, index) => (
            <Grid item xs={12} sm={6} lg={3} key={feature.id}>
              <FeatureCard 
                feature={feature}
                onClick={() => handleFeatureClick(feature)}
                delay={index * 0.1}
              />
            </Grid>
          ))}
        </Grid>

        {/* Why NeuroFlow Section */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.8, delay: 0.5 }}
        >
          <Box sx={{ mt: 8 }}>
            <Card sx={{ 
              borderRadius: 3,
              background: 'linear-gradient(135deg, rgba(67, 233, 123, 0.1) 0%, rgba(56, 249, 215, 0.1) 100%)',
              border: '1px solid rgba(67, 233, 123, 0.2)'
            }}>
              <CardContent sx={{ p: 4 }}>
                <Typography variant="h4" sx={{ fontWeight: 700, mb: 3, color: '#059669' }}>
                  📈 Why NeuroFlow Suite?
                </Typography>
                <Grid container spacing={3}>
                  <Grid item xs={12} md={4}>
                    <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                      <Box sx={{ 
                        width: 40, 
                        height: 40, 
                        borderRadius: 2, 
                        bgcolor: 'success.main',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        mr: 2
                      }}>
                        ✅
                      </Box>
                      <Typography variant="h6" sx={{ fontWeight: 600 }}>
                        Reduce overwhelm with step-by-step guidance
                      </Typography>
                    </Box>
                  </Grid>
                  <Grid item xs={12} md={4}>
                    <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                      <Box sx={{ 
                        width: 40, 
                        height: 40, 
                        borderRadius: 2, 
                        bgcolor: 'success.main',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        mr: 2
                      }}>
                        ✅
                      </Box>
                      <Typography variant="h6" sx={{ fontWeight: 600 }}>
                        Build focus through gamification
                      </Typography>
                    </Box>
                  </Grid>
                  <Grid item xs={12} md={4}>
                    <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                      <Box sx={{ 
                        width: 40, 
                        height: 40, 
                        borderRadius: 2, 
                        bgcolor: 'success.main',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        mr: 2
                      }}>
                        ✅
                      </Box>
                      <Typography variant="h6" sx={{ fontWeight: 600 }}>
                        Support executive function skills
                      </Typography>
                    </Box>
                  </Grid>
                </Grid>
              </CardContent>
            </Card>
          </Box>
        </motion.div>
      </Container>
    </Box>
  );
};

export default Dashboard;
