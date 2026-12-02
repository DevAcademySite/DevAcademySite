DevAcademy.ready.then(async user => {
  if (!user) return;

  const AVATARS = [
    {
      id: 'robo-azul',
      label: 'Robô Azul',
      type: 'image',
      src: '../telas%20dos%20cursos/Rob%C3%B4%20Azul%20Claro%20Edi%C3%A7%C3%A3o.png'
    },
    {
      id: 'mascote',
      label: 'Mascote',
      type: 'image',
      src: '../dev.telas/dev.img/mascote.png'
    },
    {
      id: 'codigo-web',
      label: 'Dev Web',
      type: 'symbol',
      theme: 'avatar-theme-web',
      symbol: '</>'
    },
    {
      id: 'banco-sql',
      label: 'Dev SQL',
      type: 'symbol',
      theme: 'avatar-theme-sql',
      symbol: 'SQL'
    },
    {
      id: 'terminal',
      label: 'Terminal',
      type: 'symbol',
      theme: 'avatar-theme-terminal',
      symbol: '>_ '
    },
    {
      id: 'foguete',
      label: 'Foguete',
      type: 'svg',
      theme: 'avatar-theme-rocket',
      path: 'M14 2c4 3 6 8 6 13l-3 3-3-1-3 1-3-3c0-5 2-10 6-13Zm0 7a2 2 0 1 0 0 4 2 2 0 0 0 0-4Zm-5 10-3 3v-4l3-1Zm10 0 3 3v-4l-3-1Z'
    }
  ];

  const ACHIEVEMENT_PATHS = {
    book: 'M4 5.5A2.5 2.5 0 0 1 6.5 3H20v16H6.5a2.5 2.5 0 0 0-2.5 2.5V5.5Zm0 13A2.5 2.5 0 0 1 6.5 16H20',
    code: 'm8 8-4 4 4 4m8-8 4 4-4 4m-3-10-2 12',
    html: 'M4 3h16l-1.5 15L12 21l-6.5-3L4 3Zm4 5h8m-7.5 4H15l-.4 3.5-2.6.8-2.6-.8',
    globe: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18Zm0 0c2.6 2.5 4 5.6 4 9s-1.4 6.5-4 9m0-18C9.4 5.5 8 8.6 8 12s1.4 6.5 4 9M3.5 9h17m-17 6h17',
    database: 'M12 4c-4.4 0-8 1.3-8 3v10c0 1.7 3.6 3 8 3s8-1.3 8-3V7c0-1.7-3.6-3-8-3Zm-8 5c0 1.7 3.6 3 8 3s8-1.3 8-3m-16 4c0 1.7 3.6 3 8 3s8-1.3 8-3',
    server: 'M4 5h16v5H4V5Zm0 9h16v5H4v-5Zm3-6.5h.01M7 16.5h.01',
    user: 'M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8Zm-7 8a7 7 0 0 1 14 0',
    trophy: 'M8 4h8v5a4 4 0 0 1-8 0V4Zm-4 1h4v3a3 3 0 0 1-4-3Zm16 0h-4v3a3 3 0 0 0 4-3Zm-8 8v4m-4 3h8'
  };

  const form = document.querySelector('#profile-form');
  const status = document.querySelector('#profile-status');
  const passwordForm = document.querySelector('#password-form');
  const passwordStatus = document.querySelector('#password-status');
  const avatarPicker = document.querySelector('#avatar-picker');
  const avatarPreview = document.querySelector('#profile-avatar-preview');
  const heroName = document.querySelector('#profile-hero-name');
  const heroEmail = document.querySelector('#profile-hero-email');
  const heroTrack = document.querySelector('#profile-hero-track');
  const heroLevel = document.querySelector('#profile-hero-level');
  const heroAchievements = document.querySelector('#profile-hero-achievements');
  const achievementsCounter = document.querySelector('#achievements-counter');
  const achievementsGrid = document.querySelector('#achievements-grid');

  const birthDate = form.elements.birth_date;
  const cpfInput = form.elements.cpf;
  const today = new Date();
  birthDate.max = [
    today.getFullYear(),
    String(today.getMonth() + 1).padStart(2, '0'),
    String(today.getDate()).padStart(2, '0')
  ].join('-');

  function setStatus(target, message, isError = false) {
    target.textContent = message;
    target.classList.toggle('error', isError);
  }

  function formatCpf(value) {
    const digits = String(value || '').replace(/\D/g, '').slice(0, 11);
    if (digits.length <= 3) return digits;
    if (digits.length <= 6) return `${digits.slice(0, 3)}.${digits.slice(3)}`;
    if (digits.length <= 9) return `${digits.slice(0, 3)}.${digits.slice(3, 6)}.${digits.slice(6)}`;
    return `${digits.slice(0, 3)}.${digits.slice(3, 6)}.${digits.slice(6, 9)}-${digits.slice(9)}`;
  }

  function isValidCpf(value) {
    const digits = String(value || '').replace(/\D/g, '');
    if (!digits) return true;
    if (digits.length !== 11 || new Set(digits).size === 1) return false;
    for (const limit of [9, 10]) {
      let sum = 0;
      for (let i = 0; i < limit; i++) {
        sum += Number(digits[i]) * (limit + 1 - i);
      }
      let check = (sum * 10) % 11;
      if (check === 10) check = 0;
      if (Number(digits[limit]) !== check) return false;
    }
    return true;
  }

  function createSvgIcon(pathData, viewBox = '0 0 24 24', className = 'avatar-svg') {
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('viewBox', viewBox);
    svg.setAttribute('fill', 'none');
    svg.setAttribute('stroke', 'currentColor');
    svg.setAttribute('stroke-width', '1.8');
    svg.setAttribute('stroke-linecap', 'round');
    svg.setAttribute('stroke-linejoin', 'round');
    svg.setAttribute('aria-hidden', 'true');
    if (className) svg.setAttribute('class', className);
    const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    path.setAttribute('d', pathData);
    svg.append(path);
    return svg;
  }

  function renderAvatarVisual(container, avatarId) {
    const option = AVATARS.find(item => item.id === avatarId) || AVATARS[0];
    container.classList.remove('avatar-theme-web', 'avatar-theme-sql', 'avatar-theme-terminal', 'avatar-theme-rocket');
    if (option.theme) container.classList.add(option.theme);

    if (option.type === 'image') {
      const img = document.createElement('img');
      img.src = option.src;
      img.alt = option.label;
      container.replaceChildren(img);
      return;
    }
    if (option.type === 'svg') {
      container.replaceChildren(createSvgIcon(option.path, '0 0 24 24', 'avatar-svg'));
      return;
    }
    const span = document.createElement('span');
    span.textContent = option.symbol;
    container.replaceChildren(span);
  }

  function buildAvatarPicker() {
    const items = AVATARS.map(avatar => {
      const wrapper = document.createElement('div');
      wrapper.className = 'avatar-option';

      const input = document.createElement('input');
      input.type = 'radio';
      input.name = 'avatar';
      input.id = `avatar-${avatar.id}`;
      input.value = avatar.id;
      input.addEventListener('change', () => renderAvatarVisual(avatarPreview, avatar.id));

      const label = document.createElement('label');
      label.setAttribute('for', input.id);

      const visual = document.createElement('span');
      visual.className = 'avatar-option-visual';
      renderAvatarVisual(visual, avatar.id);

      const name = document.createElement('span');
      name.textContent = avatar.label;

      label.append(visual, name);
      wrapper.append(input, label);
      return wrapper;
    });
    avatarPicker.replaceChildren(...items);
  }

  function renderHero(profile) {
    heroName.textContent = profile.name || user.name || 'Estudante';
    heroEmail.textContent = profile.email || user.email || '';
    heroTrack.textContent = profile.track || 'Trilha não definida';
    heroLevel.textContent = profile.experience_level || 'Nível não informado';
    renderAvatarVisual(avatarPreview, profile.avatar || 'robo-azul');

    if (profile.achievements) {
      const { unlocked_count: unlockedCount, total_count: totalCount } = profile.achievements;
      heroAchievements.textContent = `${unlockedCount} de ${totalCount} conquistas`;
      achievementsCounter.textContent = `${unlockedCount} de ${totalCount}`;
    }
  }

  function renderChecklistItem(label, value, done) {
    const li = document.createElement('li');
    if (done) li.className = 'done';
    const text = document.createElement('span');
    text.textContent = label;
    const statusText = document.createElement('strong');
    statusText.textContent = value;
    li.append(text, statusText);
    return li;
  }

  function renderProgress(progress) {
    if (!progress) return;
    const web = progress.web;
    const webCard = document.querySelector('[data-course-track="web"]');
    if (web && webCard) {
      const pdfsOpened = (web.modules || []).filter(m => m.pdf_opened).length;
      webCard.querySelector('[data-course-percent]').textContent = `${web.percent}%`;
      webCard.querySelector('progress').value = web.percent;
      webCard.querySelector('[data-course-summary]').textContent =
        `${web.completed} de ${web.total} atividades concluídas`;
      webCard.querySelector('[data-course-checklist]').replaceChildren(
        renderChecklistItem('PDFs abertos', `${pdfsOpened} de 6`, pdfsOpened === 6),
        renderChecklistItem('Prática no editor', web.editor_completed ? 'Concluída' : 'Pendente', web.editor_completed),
        renderChecklistItem('Quiz HTML', web.quiz_completed ? 'Concluído' : `${web.quiz_completed_count} de ${web.quiz_total}`, web.quiz_completed)
      );
    }

    const backend = progress.backend;
    const backendCard = document.querySelector('[data-course-track="backend"]');
    if (backend && backendCard) {
      const backendModules = backend.modules || [];
      const backendPdfs = backendModules.filter(m => m.pdf_opened).length;
      const backendPdfTotal = backendModules.length || 2;
      backendCard.querySelector('[data-course-percent]').textContent = `${backend.percent}%`;
      backendCard.querySelector('progress').value = backend.percent;
      backendCard.querySelector('[data-course-summary]').textContent =
        `${backend.completed} de ${backend.total} atividades concluídas`;
      backendCard.querySelector('[data-course-checklist]').replaceChildren(
        renderChecklistItem('PDFs abertos', `${backendPdfs} de ${backendPdfTotal}`, backendPdfs === backendPdfTotal),
        renderChecklistItem('Prática no editor', backend.editor_completed ? 'Concluída' : 'Pendente', backend.editor_completed),
        renderChecklistItem('Quiz SQL', backend.quiz_completed ? 'Concluído' : `${backend.quiz_completed_count} de ${backend.quiz_total}`, backend.quiz_completed)
      );
    }
  }

  function formatUnlockDate(timestamp) {
    if (!timestamp) return '';
    return new Date(timestamp * 1000).toLocaleDateString('pt-BR');
  }

  function renderAchievements(achievements) {
    if (!achievements || !Array.isArray(achievements.items)) return;
    const cards = achievements.items.map(item => {
      const card = document.createElement('article');
      card.className = item.unlocked ? 'achievement-card unlocked' : 'achievement-card';

      const iconBox = document.createElement('div');
      iconBox.className = 'achievement-icon';
      iconBox.append(createSvgIcon(ACHIEVEMENT_PATHS[item.icon] || ACHIEVEMENT_PATHS.trophy, '0 0 24 24', 'avatar-svg'));

      const body = document.createElement('div');
      body.className = 'achievement-body';

      const top = document.createElement('div');
      top.className = 'achievement-top';

      const title = document.createElement('h3');
      title.textContent = item.title;

      const badge = document.createElement('span');
      badge.className = 'achievement-badge';
      badge.textContent = item.unlocked ? 'Conquistada' : item.progress;

      const desc = document.createElement('p');
      desc.textContent = item.description;

      top.append(title, badge);
      body.append(top, desc);

      if (item.unlocked && item.unlocked_at) {
        const dateEl = document.createElement('p');
        dateEl.className = 'achievement-date';
        dateEl.textContent = `Desbloqueada em ${formatUnlockDate(item.unlocked_at)}`;
        body.append(dateEl);
      }

      card.append(iconBox, body);
      return card;
    });
    achievementsGrid.replaceChildren(...cards);
  }

  function applyProfileData(profile) {
    form.elements.name.value = profile.name || '';
    form.elements.email.value = profile.email || '';
    form.elements.track.value = profile.track || '';
    form.elements.experience_level.value = profile.experience_level || '';
    cpfInput.value = formatCpf(profile.cpf || '');
    birthDate.value = profile.birth_date || '';
    birthDate.disabled = Boolean(profile.birth_date);

    const selectedAvatar = profile.avatar || 'robo-azul';
    const radio = form.querySelector(`input[name="avatar"][value="${selectedAvatar}"]`) || form.querySelector('input[name="avatar"]');
    if (radio) radio.checked = true;

    renderHero(profile);
    renderProgress(profile.progress);
    renderAchievements(profile.achievements);
  }

  buildAvatarPicker();
  applyProfileData(user);

  cpfInput.addEventListener('input', () => {
    cpfInput.value = formatCpf(cpfInput.value);
  });

  try {
    const profile = await DevAcademy.api('/api/profile');
    applyProfileData(profile);
  } catch (error) {
    setStatus(status, error.message, true);
    birthDate.disabled = true;
  }

  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (!isValidCpf(cpfInput.value)) {
      setStatus(status, 'Informe um CPF válido com 11 dígitos.', true);
      cpfInput.focus();
      return;
    }

    const button = form.querySelector('button[type="submit"]');
    button.disabled = true;
    setStatus(status, '');
    try {
      const updated = await DevAcademy.api('/api/profile', Object.fromEntries(new FormData(form)));
      applyProfileData(updated);
      setStatus(status, 'Seus dados foram salvos.');
    } catch (error) {
      setStatus(status, error.message, true);
    } finally {
      button.disabled = false;
    }
  });

  passwordForm.addEventListener('submit', async event => {
    event.preventDefault();
    const currentPassword = passwordForm.elements.current_password.value;
    const newPassword = passwordForm.elements.new_password.value;
    const confirmPassword = passwordForm.elements.confirm_password.value;

    if (newPassword.length < 8) {
      setStatus(passwordStatus, 'A nova senha deve ter pelo menos 8 caracteres.', true);
      return;
    }
    if (newPassword !== confirmPassword) {
      setStatus(passwordStatus, 'A confirmação da nova senha não coincide.', true);
      return;
    }

    const button = passwordForm.querySelector('button[type="submit"]');
    button.disabled = true;
    setStatus(passwordStatus, '');
    try {
      const result = await DevAcademy.api('/api/change-password', {
        current_password: currentPassword,
        new_password: newPassword,
        confirm_password: confirmPassword
      });
      passwordForm.reset();
      setStatus(passwordStatus, result.message || 'Senha alterada com sucesso.');
    } catch (error) {
      setStatus(passwordStatus, error.message, true);
    } finally {
      button.disabled = false;
    }
  });
});
