import { createAuth0Client } from '@auth0/auth0-spa-js';

let auth0Client = null;

const loggedOutView = document.getElementById('logged-out-view');
const loggedInView = document.getElementById('logged-in-view');
const loginBtn = document.getElementById('btn-login');
const logoutBtn = document.getElementById('btn-logout');
const tokenDisplay = document.getElementById('token-display');


async function configureClient() {
  auth0Client = await createAuth0Client({
    domain: import.meta.env.VITE_AUTH0_DOMAIN,
    clientId: import.meta.env.VITE_AUTH0_CLIENT_ID,
    authorizationParams: {
      redirect_uri: window.location.origin,
      audience: import.meta.env.VITE_AUTH0_AUDIENCE,
      scope: "openid profile email offline_access"
    },
    cacheLocation: 'memory',
    useRefreshTokens: true
  });
}

async function processLoginState() {
  const query = window.location.search;
  if (query.includes("code=") && query.includes("state=")) {
    await auth0Client.handleRedirectCallback();
    window.history.replaceState({}, document.title, "/");
  }
}
async function updateUI() {
  const isAuthenticated = await auth0Client.isAuthenticated();

  if (isAuthenticated) {
    loggedOutView.classList.add('hidden');
    loggedInView.classList.remove('hidden');

    const token = await auth0Client.getTokenSilently();
    tokenDisplay.innerText = token;
  } else {
    loggedOutView.classList.remove('hidden');
    loggedInView.classList.add('hidden');
  }
}

loginBtn.addEventListener('click', async () => {
  await auth0Client.loginWithRedirect();
});

logoutBtn.addEventListener('click', () => {
  auth0Client.logout({
    logoutParams: {
      returnTo: window.location.origin
    }
  });
});

window.onload = async () => {
  await configureClient();
  await processLoginState();
  await updateUI();
};




const callApiBtn = document.getElementById('btn-call-api');

callApiBtn.addEventListener('click', async () => {
  try {
    const token = await auth0Client.getTokenSilently();

    const response = await fetch('http://localhost:8000/api/private', {
      headers: {
        Authorization: `Bearer ${token}`
      }
    });

    const data = await response.json();

    if (response.ok) {
      alert("API Success!\n\n" + JSON.stringify(data, null, 2));
    } else {
      alert("API Error:\n\n" + JSON.stringify(data, null, 2));
    }
  } catch (e) {
    console.error(e);
    alert("Network request failed. Is the FastAPI server running?");
  }
});




const callAdminBtn = document.getElementById('btn-call-admin');

callAdminBtn.addEventListener('click', async () => {
  try {
    const token = await auth0Client.getTokenSilently();

    const response = await fetch('http://localhost:8000/api/admin', {
      headers: {
        Authorization: `Bearer ${token}`
      }
    });

    const data = await response.json();

    if (response.ok) {
      alert("ADMIN SUCCESS:\n\n" + data.message);
    } else {
      alert("ADMIN ERROR (HTTP " + response.status + "):\n\n" + data.detail);
    }
  } catch (e) {
    console.error(e);
    alert("Network request failed.");
  }
});