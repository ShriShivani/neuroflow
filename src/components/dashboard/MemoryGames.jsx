import React, { useState } from 'react';
import { 
  Box, 
  Paper, 
  Typography, 
  Button, 
  Chip,
  Grid 
} from '@mui/material';

export default function MemoryGames() {
  const [score, setScore] = useState(0);
  const [level, setLevel] = useState(1);

  const startGame = () => {
    alert('Memory game starting soon!');
  };

  return (
    <Paper sx={{ p: 3, borderRadius: 2, mb: 4 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h6" sx={{ fontWeight: 600 }}>
          🧩 Memory Games
        </Typography>
        <Box sx={{ display: 'flex', gap: 2 }}>
          <Chip label={`Score: ${score}`} color="primary" />
          <Chip label={`Level: ${level}`} color="secondary" />
        </Box>
      </Box>

      <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
        Challenge your brain with memory exercises designed for ADHD minds.
      </Typography>

      <Grid container spacing={2}>
        <Grid item xs={12} sm={6} md={4}>
          <Button 
            variant="outlined" 
            fullWidth 
            onClick={startGame}
            sx={{ py: 2, borderRadius: 2 }}
          >
            🎨 Color Memory
          </Button>
        </Grid>
        <Grid item xs={12} sm={6} md={4}>
          <Button 
            variant="outlined" 
            fullWidth 
            onClick={startGame}
            sx={{ py: 2, borderRadius: 2 }}
          >
            🔢 Number Sequence
          </Button>
        </Grid>
        <Grid item xs={12} sm={6} md={4}>
          <Button 
            variant="outlined" 
            fullWidth 
            onClick={startGame}
            sx={{ py: 2, borderRadius: 2 }}
          >
            📍 Pattern Match
          </Button>
        </Grid>
      </Grid>

      <Box sx={{ mt: 3, p: 2, bgcolor: 'info.lighter', borderRadius: 2 }}>
        <Typography variant="body2" color="info.dark">
          💡 <strong>Tip:</strong> Short, frequent practice sessions work best for ADHD brains!
        </Typography>
      </Box>
    </Paper>
  );
}
