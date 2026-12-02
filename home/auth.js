// A sessão é verificada pelo servidor; não guardamos senhas no navegador.
window.DevAcademy = (() => {
  const API_BASE = 'https://devacademysite.onrender.com';

  function buildUrl(path) {
    if (/^https?:\/\//i.test(path)) return path;
    return `${API_BASE}${path.startsWith('/') ? path : `/${path}`}`;
  }

  async function api(path, data) {
    const response = await fetch(buildUrl(path), data === undefined
      ? { credentials: 'include' }
      : {
          method: 'POST',
          credentials: 'include',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(data)
        });
    const result = await response.json().catch(() => {
      throw new Error('Não foi possível conectar ao servidor da DevAcademy. Tente novamente em instantes.');
    });
    if (!response.ok) throw new Error(result.error || 'Não foi possível concluir. Tente novamente.');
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
    document.querySelectorAll('[data-guest]').forEach(el => { el.hidden = !!user; });
    document.querySelectorAll('[data-member], [data-logout]').forEach(el => { el.hidden = !user; });
    return user;
  }).catch(error => {
    if (document.documentElement.hasAttribute('data-protected')) {
      document.body.replaceChildren();
      const p = document.createElement('p');
      p.textContent = error.message;
      document.body.append(p);
      document.body.style.visibility = 'visible';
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

  // Ao voltar pelo histórico, consulte novamente a sessão no servidor.
  window.addEventListener('pageshow', event => { if (event.persisted) location.reload(); });
  return { api, ready };
})();