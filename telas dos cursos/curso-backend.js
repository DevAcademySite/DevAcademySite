const moduleButtons = [...document.querySelectorAll('[data-module-select]')];
const moduleTitle = document.getElementById('pdf-title');
const modulePdf = document.getElementById('module-pdf');
const downloadLink = document.getElementById('pdf-download');
const previousButton = document.getElementById('pdf-previous');
const nextButton = document.getElementById('pdf-next');
const progressSummary = document.getElementById('course-progress-summary');
const progressBar = document.getElementById('course-progress-bar');
const quizProgressStatus = document.getElementById('quiz-progress-status');
const editorProgressStatus = document.getElementById('editor-progress-status');
const progressError = document.getElementById('course-progress-error');
const quizFrame = document.querySelector('#quiz iframe');
const editorFrame = document.querySelector('#editor-codigo iframe');

const modules = [
  {
    name: 'Fundamentos de Banco de Dados',
    file: 'Modulo_1_Banco_de_Dados_DevAcademy_Enxuto.pdf'
  },
  {
    name: 'Filtros e Ordenação',
    file: 'Modulo_2_Banco_de_Dados_DevAcademy_Enxuto.pdf'
  },
  {
    name: 'Modelagem e Restrições',
    file: 'Modulo_3_Banco_de_Dados_DevAcademy_Enxuto.pdf'
  },
  {
    name: 'Agregação e GROUP BY',
    file: 'Modulo_4_Banco_de_Dados_DevAcademy_Enxuto.pdf'
  },
  {
    name: 'Juntando Tabelas com JOIN',
    file: 'Modulo_5_Banco_de_Dados_DevAcademy_Enxuto.pdf'
  },
  {
    name: 'Segurança, Boas Práticas e Projeto',
    file: 'Modulo_6_Banco_de_Dados_DevAcademy_Enxuto.pdf'
  }
];

const emptyProgress = () => ({
  modules: modules.map((_, index) => ({ number: index + 1, pdf_opened: false })),
  quiz_completed: false,
  quiz_completed_count: 0,
  quiz_total: 10,
  editor_completed: false
});

let selectedModule = 1;
let currentUser = null;
let courseProgress = emptyProgress();
let progressReady = Promise.resolve();

function localProgressKey() {
  const identity = currentUser?.email ? encodeURIComponent(currentUser.email) : 'guest';
  return `devAcademyBackendCourseProgress:${identity}`;
}

function showProgressError(message) {
  if (!progressError) return;
  progressError.textContent = message;
  progressError.hidden = false;
}

function renderCourseProgress() {
  const pdfsOpened = courseProgress.modules.filter(module => module.pdf_opened).length;
  const quizDone = Number(courseProgress.quiz_completed);
  const editorDone = Number(courseProgress.editor_completed);
  const completed = pdfsOpened + quizDone + editorDone;

  if (progressBar) {
    progressBar.max = modules.length + 2;
    progressBar.value = completed;
  }

  if (progressSummary) {
    progressSummary.textContent = `${completed} de ${modules.length + 2} atividades concluídas · ${pdfsOpened} de ${modules.length} PDFs abertos`;
  }

  if (quizProgressStatus) {
    quizProgressStatus.textContent = courseProgress.quiz_completed
      ? 'Concluído'
      : `${courseProgress.quiz_completed_count || 0} de ${courseProgress.quiz_total || 10} acertos`;
  }

  if (editorProgressStatus) {
    editorProgressStatus.textContent = courseProgress.editor_completed ? 'Concluído' : 'Não concluído';
  }

  moduleButtons.forEach(button => {
    const module = courseProgress.modules.find(item => item.number === Number(button.dataset.moduleSelect));
    const status = button.querySelector('.module-progress-status');
    if (status) {
      status.textContent = module?.pdf_opened ? 'PDF aberto' : 'PDF não aberto';
    }
  });
}

function readLocalProgress() {
  const saved = localStorage.getItem(localProgressKey());
  if (!saved) return emptyProgress();

  try {
    const parsed = JSON.parse(saved);
    const defaults = emptyProgress();
    return {
      ...defaults,
      ...parsed,
      modules: defaults.modules.map(module => ({
        ...module,
        pdf_opened: Array.isArray(parsed.pdf_opened)
          ? parsed.pdf_opened.includes(module.number)
          : Boolean(parsed.modules?.find(item => item.number === module.number)?.pdf_opened)
      }))
    };
  } catch {
    return emptyProgress();
  }
}

function saveLocalProgress() {
  localStorage.setItem(localProgressKey(), JSON.stringify({
    modules: courseProgress.modules,
    pdf_opened: courseProgress.modules.filter(module => module.pdf_opened).map(module => module.number),
    quiz_completed: courseProgress.quiz_completed,
    quiz_completed_count: courseProgress.quiz_completed_count,
    quiz_total: courseProgress.quiz_total,
    editor_completed: courseProgress.editor_completed
  }));
}

async function refreshProgress() {
  courseProgress = readLocalProgress();
  renderCourseProgress();
}

async function recordPdfOpened(moduleNumber) {
  await progressReady;
  if (courseProgress.modules.find(module => module.number === moduleNumber)?.pdf_opened) return;

  const module = courseProgress.modules.find(item => item.number === moduleNumber);
  if (module) module.pdf_opened = true;
  saveLocalProgress();
  renderCourseProgress();
}

function selectModule(moduleNumber, moveFocus = false, scroll = true) {
  selectedModule = Math.min(Math.max(moduleNumber, 1), modules.length);
  const current = modules[selectedModule - 1];

  if (moduleTitle) {
    moduleTitle.textContent = `Módulo ${selectedModule} · ${current.name}`;
  }

  if (modulePdf) {
    modulePdf.src = `${current.file}#view=FitH`;
    modulePdf.title = `Módulo ${selectedModule}: ${current.name}`;
  }

  if (downloadLink) {
    downloadLink.href = current.file;
    downloadLink.setAttribute('download', current.file);
  }

  if (previousButton) previousButton.disabled = selectedModule === 1;
  if (nextButton) nextButton.disabled = selectedModule === modules.length;

  moduleButtons.forEach((button, index) => {
    const isSelected = index + 1 === selectedModule;
    button.setAttribute('aria-pressed', String(isSelected));
    if (isSelected) {
      if (scroll) button.scrollIntoView({ behavior: 'smooth', block: 'nearest', inline: 'nearest' });
      if (moveFocus) button.focus();
    }
  });

  recordPdfOpened(selectedModule).catch(error => showProgressError(error.message));
}

moduleButtons.forEach(button => {
  button.addEventListener('click', () => selectModule(Number(button.dataset.moduleSelect)));
});

if (previousButton) {
  previousButton.addEventListener('click', () => selectModule(selectedModule - 1, true));
}

if (nextButton) {
  nextButton.addEventListener('click', () => selectModule(selectedModule + 1, true));
}

window.addEventListener('message', async event => {
  if (event.origin !== location.origin ||
      (event.source !== quizFrame?.contentWindow && event.source !== editorFrame?.contentWindow) ||
      event.data?.type !== 'devacademy:course-progress') return;

  try {
    await progressReady;
    if (event.data.activity === 'quiz') {
      courseProgress.quiz_completed_count = event.data.completed;
      courseProgress.quiz_total = event.data.total;
      courseProgress.quiz_completed = event.data.completed === event.data.total;
    } else if (event.data.activity === 'editor') {
      courseProgress.editor_completed = event.data.completed === true;
    }
    saveLocalProgress();
    renderCourseProgress();
  } catch (error) {
    showProgressError(error.message);
  }
});

progressReady = (async () => {
  try {
    currentUser = window.DevAcademy ? await DevAcademy.ready : null;
    await refreshProgress();
  } catch (error) {
    showProgressError(error.message);
    courseProgress = readLocalProgress();
    renderCourseProgress();
  }
})();

selectModule(1, false, false);