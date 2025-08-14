import React from 'react';
import { AppBar, Toolbar, Typography, Container } from '@mui/material';

export default function App() {
  return (
    <>
      <AppBar position="static">
        <Toolbar>
          <Typography variant="h6">Operate External</Typography>
        </Toolbar>
      </AppBar>
      <Container sx={{ mt: 3 }}>
        <Typography variant="h5">External Candidates</Typography>
      </Container>
    </>
  );
}


