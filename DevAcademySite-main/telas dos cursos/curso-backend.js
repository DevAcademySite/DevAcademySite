const moduleButtons = [...document.querySelectorAll('[data-module-select]')];
const moduleTitle = document.getElementById('pdf-title');
const modulePdf = document.getElementById('module-pdf');
const downloadLink = document.getElementById('pdf-download');
const previousButton = document.getElementById('pdf-previous');
const nextButton = document.getElementById('pdf-next');
const progressSummary = document.getElementById('course-progress-summary');
const progressBar = document.getElementById('course-progress-bar');
const pdfProgressStatus = document.getElementById('pdf-progress-status');
const quizProgressStatus = document.getElementById('quiz-progress-status');
const editorProgressStatus = document.getElementById('editor-progress-status');
const progressError = document.getElementById('course-progress-error');
const quizFrame = document.querySelector('#quiz iframe');
const editorFrame = document.querySelector('#editor-codigo iframe');

const modulesMeta = [
  { number: 1, title: 'Fundamentos de Banco de Dados', file: 'modulo-fundamentos-bd.pdf' },
  { number: 2, title: 'SQL: primeira consulta', file: 'modulo-sql.pdf' }
];

const emptyProgress = () => ({
  completed: 0,
  total: 4,
  percent: 0,
  modules: modulesMeta.map(item => ({ number: item.number, pdf_opened: false })),
  pdf_opened: false,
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
  progressError.textContent = message;
  progressError.hidden = false;
}

function readLocalProgress() {
  const saved = localStorage.getItem(localProgressKey()) || localStorage.getItem('devAcademyBackendCourseProgress');
  if (!saved) return emptyProgress();

  const parsed = JSON.parse(saved);
  const defaults = emptyProgress();
  return {
    ...defaults,
    ...parsed,
    modules: defaults.modules.map(item => ({
      ...item,
      pdf_opened: Array.isArray(parsed.modules)
        ? Boolean(parsed.modules.find(m => m.number === item.number)?.pdf_opened)
        : (item.number === 2 ? Boolean(parsed.pdf_opened) : false)
    }))
  };
}

function saveLocalProgress() {
  localStorage.setItem(localProgressKey(), JSON.stringify(courseProgress));
}

function renderCourseProgress() {
  const modules = Array.isArray(courseProgress.modules) ? courseProgress.modules : emptyProgress().modules;
  const pdfsOpened = modules.filter(item => item.pdf_opened).length;
  const quizDone = Boolean(courseProgress.quiz_completed);
  const editorDone = Boolean(courseProgress.editor_completed);
  const completed = pdfsOpened + Number(quizDone) + Number(editorDone);

  progressBar.max = modulesMeta.length + 2;
  progressBar.value = completed;
  progressSummary.textContent = `${completed} de ${modulesMeta.length + 2} atividades concluídas · ${pdfsOpened} de ${modulesMeta.length} PDFs abertos`;
  pdfProgressStatus.textContent = `${pdfsOpened} de ${modulesMeta.length} abertos`;
  quizProgressStatus.textContent = quizDone
    ? 'Concluído'
    : `${courseProgress.quiz_completed_count || 0} de ${courseProgress.quiz_total || 10} acertos`;
  editorProgressStatus.textContent = editorDone ? 'Concluído' : 'Não concluído';

  moduleButtons.forEach(button => {
    const number = Number(button.dataset.moduleSelect);
    const mod = modules.find(item => item.number === number);
    const status = button.querySelector('[data-module-progress-status]');
    if (status) status.textContent = mod?.pdf_opened ? 'PDF aberto' : 'PDF não aberto';
  });
}

async function refreshProgress() {
  if (currentUser && window.DevAcademy) {
    const result = await DevAcademy.api('/api/course-progress?track=backend');
    courseProgress = result.course_progress;
  } else {
    courseProgress = readLocalProgress();
  }
  renderCourseProgress();
}

async function recordPdfOpened(moduleNumber) {
  await progressReady;
  const modules = Array.isArray(courseProgress.modules) ? courseProgress.modules : emptyProgress().modules;
  if (modules.find(item => item.number === moduleNumber)?.pdf_opened) return;

  if (currentUser && window.DevAcademy) {
    const result = await DevAcademy.api('/api/course-progress', {
      track: 'backend',
      module: String(moduleNumber),
      phase: 'pdf_opened'
    });
    courseProgress = result.course_progress;
  } else {
    const mod = modules.find(item => item.number === moduleNumber);
    if (mod) mod.pdf_opened = true;
    courseProgress.modules = modules;
    courseProgress.pdf_opened = modules.some(item => item.pdf_opened);
    saveLocalProgress();
  }
  renderCourseProgress();
}

function selectModule(moduleNumber, moveFocus = false, scroll = true) {
  selectedModule = Math.min(Math.max(moduleNumber, 1), modulesMeta.length);
  const meta = modulesMeta[selectedModule - 1];
  const pdfParam = window.innerWidth <= 780 ? 'view=FitH' : 'zoom=100';

  moduleTitle.textContent = `Módulo ${selectedModule} · ${meta.title}`;
  modulePdf.src = `${meta.file}#${pdfParam}`;
  modulePdf.title = `Módulo ${selectedModule}: ${meta.title}`;
  downloadLink.href = meta.file;
  previousButton.disabled = selectedModule === 1;
  nextButton.disabled = selectedModule === modulesMeta.length;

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

previousButton.addEventListener('click', () => selectModule(selectedModule - 1, true));
nextButton.addEventListener('click', () => selectModule(selectedModule + 1, true));

window.addEventListener('message', async event => {
  if (event.origin !== location.origin ||
      (event.source !== quizFrame.contentWindow && event.source !== editorFrame.contentWindow) ||
      event.data?.type !== 'devacademy:course-progress') return;

  try {
    await progressReady;
    if (currentUser && window.DevAcademy) {
      await refreshProgress();
      return;
    }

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
    currentUser = null;
    courseProgress = readLocalProgress();
    renderCourseProgress();
  }
})();

selectModule(1, false, false);
