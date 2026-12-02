const formCadastro = document.getElementById('form-criar-conta');
const mensagemCadastro = document.getElementById('mensagem-cadastro');
const senhaCadastro = formCadastro.elements.senha;
const confirmarSenhaCadastro = formCadastro.elements.confirmarSenha;

formCadastro.querySelectorAll('.password-toggle').forEach(botao => {
  const campoSenha = document.getElementById(botao.getAttribute('aria-controls'));
  botao.addEventListener('click', () => {
    const mostrar = campoSenha.type === 'password';
    campoSenha.type = mostrar ? 'text' : 'password';
    botao.setAttribute('aria-pressed', String(mostrar));
    botao.setAttribute('aria-label', mostrar ? 'Ocultar senha' : 'Mostrar senha');
  });
});

function validarConfirmacaoSenha() {
  confirmarSenhaCadastro.setCustomValidity(
    confirmarSenhaCadastro.value && confirmarSenhaCadastro.value !== senhaCadastro.value
      ? 'As senhas não coincidem.'
      : ''
  );
}

senhaCadastro.addEventListener('input', validarConfirmacaoSenha);
confirmarSenhaCadastro.addEventListener('input', validarConfirmacaoSenha);

formCadastro.addEventListener('submit', async event => {
  event.preventDefault();
  validarConfirmacaoSenha();
  if (!formCadastro.reportValidity()) return;

  const botao = formCadastro.querySelector('[type="submit"]');
  botao.disabled = true;
  mensagemCadastro.hidden = false;
  mensagemCadastro.textContent = 'Criando sua conta...';

  try {
    const {recovery} = await window.DevAcademy.api('/api/register', {
      email: formCadastro.elements.email.value,
      password: senhaCadastro.value,
      password_confirmation: confirmarSenhaCadastro.value
    });
    mensagemCadastro.textContent = 'Conta criada. Guarde este código de recuperação em um local seguro: ' + recovery;
    formCadastro.reset();
  } catch (error) {
    mensagemCadastro.textContent = error.message;
    botao.disabled = false;
  }
});
