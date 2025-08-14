import React from 'react';
import { AppBar, Toolbar, Typography, Container } from '@mui/material';

export default function App() {
  return (
    <>
      <AppBar position="static">
        <Toolbar>
          <Typography variant="h6">Admin</Typography>
        </Toolbar>
      </AppBar>
      <Container sx={{ mt: 3 }}>
        <Typography variant="h5">Users, Roles & Permissions</Typography>
      </Container>
    </>
  );
}


