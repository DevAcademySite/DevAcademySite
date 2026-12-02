window.DevAcademy = (() => {
  const isLocal = location.hostname === '127.0.0.1' || location.hostname === 'localhost';
  const API_BASE = isLocal ? '' : 'https://devacademysite.onrender.com';

  async function api(path, body) {
    const options = {
      method: body === undefined ? 'GET' : 'POST',
      credentials: 'include'
    };
    if (body !== undefined) {
      options.headers = { 'Content-Type': 'application/json' };
      options.body = JSON.stringify(body);
    }

    let response;
    try {
      response = await fetch(API_BASE + path, options);
    } catch (error) {
      throw new Error('Não foi possível conectar ao servidor. Aguarde alguns segundos e tente novamente.');
    }

    const result = await response.json().catch(() => {
      throw new Error('Resposta inválida do servidor.');
    });
    if (!response.ok) {
      throw new Error(result.error || 'Não foi possível concluir a solicitação.');
    }
    return result;
  }

  const ready = api('/api/session').then(({ user }) => {
    if (document.documentElement.hasAttribute('data-protected')) {
      if (!user) {
        const target = location.pathname.includes('profile') ? 'profile' : 'quiz';
        location.replace('../home/home.html?next=' + target + '#login');
        return null;
      }
      document.body.style.visibility = 'visible';
    }
    document.querySelectorAll('[data-guest]').forEach(el => el.hidden = !!user);
    document.querySelectorAll('[data-member], [data-logout]').forEach(el => el.hidden = !user);
    return user;
  }).catch(error => {
    if (document.documentElement.hasAttribute('data-protected')) {
      document.body.replaceChildren();
      const p = document.createElement('p');
      p.textContent = error.message;
      document.body.append(p);
    }
    return null;
  });

  document.querySelectorAll('[data-logout]').forEach(button => button.addEventListener('click', async () => {
    button.disabled = true;
    try {
      await api('/api/logout', {});
      location.replace('../home/home.html#login');
    } catch (error) {
      button.disabled = false;
      alert(error.message);
    }
  }));

  window.addEventListener('pageshow', event => {
    if (event.persisted) location.reload();
  });

  return { api, ready };
})();