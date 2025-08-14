import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';
import { initKeycloak } from '../../shared/auth/keycloak';

async function bootstrap() {
  await initKeycloak();
  ReactDOM.createRoot(document.getElementById('root') as HTMLElement).render(
    <React.StrictMode>
      <App />
    </React.StrictMode>
  );
}

bootstrap();


