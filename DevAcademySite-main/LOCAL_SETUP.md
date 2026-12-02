# Executar a DevAcademy localmente

O site roda localmente e usa o PostgreSQL do Supabase como banco. Não é
necessário instalar PostgreSQL nesta máquina. As tabelas de usuários, sessões e
progresso são criadas automaticamente quando o servidor inicia.

## 1. Configurar o Supabase

1. Crie um projeto no [Supabase](https://supabase.com/dashboard), ou abra um
   projeto existente.
2. No painel do projeto, abra **Connect** e copie a URI de conexão PostgreSQL.
   Use a senha do banco desse projeto. Se a conexão direta não estiver
   disponível na sua rede, selecione **Session pooler**.
3. Na pasta do projeto, copie o modelo e edite o arquivo local `.env`:

   ```powershell
   Copy-Item .env.example .env
   ```

4. Preencha `DATABASE_URL` no `.env` com a URI copiada. Se a senha tiver
   caracteres especiais, codifique-os para uso na URL. Não compartilhe nem
   publique essa URI; `.env` é ignorado pelo Git.

## 2. Iniciar o site

Instale as dependências e inicie o servidor:

```powershell
py -m pip install -r requirements.txt
py server.py
```

Mantenha o terminal aberto e acesse
`http://127.0.0.1:8001/dev.telas/dev.login/login.html`. As máquinas que usam a
mesma URI do Supabase compartilham os mesmos dados.

## Recuperação de senha por e-mail

O envio de códigos de recuperação requer configuração SMTP. Preencha as
variáveis `DEVACADEMY_SMTP_HOST`, `DEVACADEMY_SMTP_PORT`,
`DEVACADEMY_SMTP_USERNAME`, `DEVACADEMY_SMTP_PASSWORD` e
`DEVACADEMY_SMTP_FROM` no `.env`. Não use credenciais SMTP no frontend.

## Segurança e dados

- Nunca publique a URI `DATABASE_URL` nem as credenciais SMTP no JavaScript,
  HTML, Git ou mensagens.
- O arquivo `.env` é ignorado pelo Git; mantenha nele a URI privada do Supabase
  e as configurações SMTP locais.
