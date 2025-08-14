import Keycloak from 'keycloak-js';

const keycloak = new Keycloak({
  url: process.env.REACT_APP_AUTH_URL || 'http://localhost:8080',
  realm: process.env.REACT_APP_AUTH_REALM || 'newust',
  clientId: process.env.REACT_APP_AUTH_CLIENT_ID || 'newust-frontend',
});

export async function initKeycloak(): Promise<void> {
  await keycloak.init({ onLoad: 'login-required', checkLoginIframe: false });
  (window as any).__kc = keycloak;
  (window as any).__kc_token = keycloak.token;
  setInterval(async () => {
    const refreshed = await keycloak.updateToken(30);
    if (refreshed) {
      (window as any).__kc_token = keycloak.token;
    }
  }, 20000);
}

export function getToken(): string | undefined {
  return keycloak.token;
}

export default keycloak;


