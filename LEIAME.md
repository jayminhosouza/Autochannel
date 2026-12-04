# Robô de Canal Automático (grátis)

Este robô cria e posta **vídeos curtos sozinho, todos os dias**: YouTube Shorts, Instagram Reels e TikTok.
Ele roda no GitHub, de graça. Não precisa de computador ligado nem de celular.

**O que ele faz em cada vídeo:**
- **Roteiro:** uma IA grátis escreve o texto sobre o tema do seu canal.
- **Voz:** a IA do Google narra o texto.
- **Imagens:** são criadas por IA, com efeito 3D, e trocam junto com a fala.
- **Montagem:** música de fundo original, legendas e capa com título e data.
- **Postagem:** agenda no YouTube e, pelo Buffer, no Instagram e no TikTok.
- **Comentários:** responde os comentários do YouTube automaticamente.

Tempo para configurar: cerca de 1 hora, uma vez só.

---

## Passo 1 — Copiar o robô para o seu GitHub

1. Crie uma conta grátis em **github.com**, se ainda não tiver.
2. Abra a página deste robô e toque em **Use this template** → **Create a new repository**.
   Se esse botão não aparecer, use **Fork**.
3. Dê um nome ao repositório (exemplo: `meu-canal`), deixe como **Public** e confirme.
   Precisa ser público para o GitHub rodar o robô de graça.
4. No seu repositório novo, abra a aba **Actions** e, se aparecer um botão verde, toque para ativar os robôs.
   Depois toque em **Produção diária** e em **Respostas aos comentários**. Se aparecer *This workflow was disabled*, toque em **Enable workflow** nos dois.

## Passo 2 — Criar as chaves (todas grátis)

Cada chave vai virar uma "senha secreta" no GitHub (Passo 3). **Nunca cole uma chave dentro dos arquivos.**

| Nome do segredo | Onde conseguir |
|---|---|
| `GEMINI_KEY` | **aistudio.google.com/apikey** → *Create API key* |
| `GROQ_KEY` | **console.groq.com/keys** → *Create API Key* |
| `CF_ACCOUNT_ID` | **dash.cloudflare.com** (crie a conta) → abra *Workers AI* → o *Account ID* aparece na página |
| `CF_API_TOKEN` | Cloudflare → ícone do perfil → *My Profile* → *API Tokens* → *Create Token* → modelo **Workers AI** → *Create* |
| `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN` | veja o **Passo 2.1** |
| `BUFFER_KEY` | veja o **Passo 2.2** (opcional: só se quiser Instagram e TikTok) |
| `NTFY_TOPIC` | opcional: instale o app **ntfy** no celular, inscreva-se num nome difícil de adivinhar (exemplo: `meucanal-avisos-8392`) e use esse nome |

### Passo 2.1 — Chave do YouTube (a parte mais trabalhosa)

1. Entre em **console.cloud.google.com** com a conta Google do canal e crie um **projeto novo**.
2. No menu, abra **APIs e serviços → Biblioteca**, procure **YouTube Data API v3** e toque em **Ativar**.
3. Abra **APIs e serviços → Tela de permissão OAuth** (ou *Google Auth Platform*):
   - Tipo **Externo**, preencha o nome do app e o seu e-mail.
   - Em **Público-alvo**, toque em **Publicar app** (colocar em produção).
     **Importante:** se ficar em "teste", a chave para de funcionar depois de 7 dias.
4. Abra **Credenciais → Criar credenciais → ID do cliente OAuth**:
   - Tipo: **Aplicativo da Web**.
   - Em **URIs de redirecionamento autorizados**, adicione: `https://developers.google.com/oauthplayground`
   - Crie e copie o **ID do cliente** (`YT_CLIENT_ID`) e a **Chave secreta** (`YT_CLIENT_SECRET`).
5. Abra **developers.google.com/oauthplayground**:
   - Toque na engrenagem ⚙️ (canto de cima), marque **Use your own OAuth credentials** e cole o ID e a chave secreta.
   - No campo **Input your own scopes**, cole:
     `https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/youtube.upload`
   - Toque em **Authorize APIs** e escolha **o canal** do YouTube.
     Vai aparecer um aviso de "app não verificado": toque em *Avançado* → *Acessar* (o app é seu).
   - Toque em **Exchange authorization code for tokens** e copie o **Refresh token** (`YT_REFRESH_TOKEN`).
6. No YouTube Studio, verifique o canal por telefone (**youtube.com/verify**). Sem isso, o robô não consegue colocar a capa nos vídeos.

### Passo 2.2 — Buffer (Instagram e TikTok, opcional)

1. Crie uma conta grátis em **buffer.com** e conecte o Instagram (conta profissional) e o TikTok do canal.
2. Nas configurações do Buffer, procure **API**, crie uma chave e use como `BUFFER_KEY`.
   O robô descobre sozinho quais redes estão conectadas.

## Passo 3 — Guardar as chaves no GitHub

No seu repositório: **Settings → Secrets and variables → Actions → New repository secret**.
Crie um segredo para cada linha da tabela, com **exatamente** o nome indicado.

## Passo 4 — Escolher o tema do canal

No seu repositório, abra o arquivo **`canal.py`**, toque no lápis ✏️ e mude os textos:
nome do canal, idioma, horários, assuntos, jeito de escrever, estilo das imagens, voz, textos e hashtags.
Depois toque em **Commit changes**.

O exemplo que vem pronto é um canal de "Histórias de Superação". Funciona em português, espanhol (`"es"`) ou inglês (`"en"`).

## Passo 5 — Testar

1. Abra a aba **Actions** → **Produção diária** → **Run workflow**.
   No campo, escreva `teste` e toque em **Run workflow**.
2. Espere uns 15 minutos. Quando ficar verde ✅, abra a rodada e baixe o vídeo em **Artifacts → videos**.
   No modo teste nada é publicado.
3. Gostou? Pronto: a partir daí o robô faz tudo sozinho, todos os dias, nos horários do `canal.py`.
   Se quiser publicar hoje mesmo, rode de novo deixando o campo vazio.

---

## Bom saber

- **Custo:** zero. Os limites grátis dão para até 3 vídeos por dia por canal.
  Para vários canais, use contas separadas (Google, Cloudflare e Buffer) para cada um.
- **Quando falhar:** se um vídeo falhar (por exemplo, uma IA fora do ar), o robô tenta de novo na próxima rodada do mesmo dia.
  Ele nunca posta o mesmo horário duas vezes.
- **Conteúdo de IA:** os vídeos são marcados como "conteúdo criado por IA" no YouTube, no Instagram e no TikTok, como as plataformas exigem.
- **Monetização:** para ser aceito no Programa de Parcerias do YouTube, varie bem os assuntos e o jeito de escrever no `canal.py`.
  Canais que parecem repetitivos costumam ser recusados.
- **Comentários de risco:** se alguém escrever algo que indique risco à própria vida, o robô **não responde sozinho**.
  Ele avisa você no celular, pelo ntfy, para você responder pessoalmente.
- A fonte Lora (pasta `fontes`) é livre (SIL Open Font License).
