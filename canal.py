"""=====================================================================
  CONFIGURAÇÃO DO SEU CANAL  —  é SÓ ESTE ARQUIVO que você precisa mudar
=====================================================================
Edite os textos entre aspas. Não apague as aspas nem as vírgulas.
O exemplo abaixo é um canal de "Histórias de Superação" em português.
Troque tudo pelo tema do seu canal (pode ser em espanhol ou inglês também).
"""

# ---------- 1. O CANAL ----------
NOME = "Histórias que Inspiram"          # nome do canal (aparece na capa do vídeo)
IDIOMA = "pt"                            # "pt" = português, "es" = espanhol, "en" = inglês
CATEGORIA_YOUTUBE = "22"                 # 22 = Pessoas e blogs | 27 = Educação | 24 = Entretenimento | 10 = Música

# Horários de Brasília em que os vídeos vão ao ar. Para postar menos, apague uma linha.
HORARIOS = {
    "manha": "08:00",
    "tarde": "13:00",
    "noite": "20:00",
}

# ---------- 2. OS ASSUNTOS ----------
# Cada linha: ("título base do vídeo", "assunto para a IA escrever").
# O robô sorteia um assunto por vídeo e evita repetir os últimos 14.
TEMAS = [
    ("O Homem que Nunca Desistiu", "alguém que recomeçou do zero depois de perder tudo"),
    ("A Professora que Mudou uma Vida", "uma professora que acreditou num aluno que ninguém acreditava"),
    ("O Pedido do Avô", "a última lição de um avô para o neto"),
    ("A Corrida Mais Importante", "um atleta que ajudou o adversário a terminar a prova"),
    ("O Emprego que Veio do Nada", "uma gentileza com um desconhecido que virou uma oportunidade"),
    ("A Carta Esquecida", "uma carta antiga que reaproximou uma família"),
    ("O Menino da Bicicleta", "um menino que trabalhou um ano para dar um presente à mãe"),
    ("A Vizinha Solitária", "jovens que transformaram a vida de uma idosa sozinha"),
    ("O Médico do Interior", "um médico que atendia de graça numa cidade pequena"),
    ("A Segunda Chance", "alguém que errou muito e conseguiu reconstruir a vida"),
]

# ---------- 3. COMO A IA ESCREVE CADA VÍDEO ----------
PALAVRAS = (150, 180)    # tamanho do texto falado (150–180 palavras ≈ 60–70 segundos)

ROTEIRO = """Você escreve roteiros curtos para o canal "Histórias que Inspiram" (Shorts, Reels e TikTok).
Conte uma história curta, emocionante e positiva, como um narrador.
- Comece com uma frase forte que prenda nos primeiros 3 segundos (uma pergunta, um fato curioso ou um momento de virada).
- Varie o começo a cada vídeo.
- Conte a história com começo, meio e fim, frases curtas, com pausas (use reticências ...).
- Termine com uma reflexão curta.
- Final: peça para curtir, compartilhar com alguém que precisa ouvir isso e SEGUIR O CANAL para mais histórias.
- Histórias inventadas devem soar como parábolas (não diga que são notícias reais nem invente nomes de pessoas famosas).
- Nada de violência, medo ou palavrão. Sem emojis no texto falado."""

# ---------- 4. AS IMAGENS (criadas por IA) ----------
# Estilo de todas as imagens (escreva em inglês — a IA de imagens entende melhor).
ESTILO_IMAGEM = ("cinematic realistic painting, soft warm light, emotional and hopeful mood, rich detail, natural correct hands "
                 "and faces, vertical 9:16 composition, no text, no letters, no watermark")
# O que as cenas devem mostrar (em inglês).
GUIA_CENAS = ("Illustrate the story scene by scene: the people, places and key moments it describes. "
              "Scene 1 is a strong, beautiful image of the main character (it becomes the thumbnail).")
# Personagem fixo que aparece em todos os vídeos (opcional). Deixe "" se não tiver.
PERSONAGEM = ""

# ---------- 5. VOZ E MÚSICA ----------
VOZ = "Algieba"          # vozes do Gemini: Algieba, Charon, Orus, Puck (masculinas) | Kore, Aoede, Leda, Sulafat (femininas)
VOZ_LENTA = True         # True = voz mais calma e grave | False = voz natural
MUSICA = True            # música de fundo original e suave (criada pelo robô, sem direitos autorais)

# ---------- 6. TEXTOS QUE APARECEM NO VÍDEO E NA DESCRIÇÃO ----------
TEXTO_FINAL = "Siga o canal\\Npara mais histórias"     # aparece no fim do vídeo (\\N = quebra de linha)
CHAMADA = ("👍 Curta e compartilhe com quem precisa ouvir isso.\n"
           "🔔 Siga e inscreva-se para receber uma história nova todos os dias.")
HASHTAGS_FIXAS = "#histórias #superação #motivação"
TAGS = ["histórias", "histórias de superação", "motivação", "reflexão", "histórias que inspiram"]
EMOJI = "✨"             # vai no título do vídeo

# ---------- 7. RESPOSTAS AUTOMÁTICAS AOS COMENTÁRIOS ----------
RESPONDER_COMENTARIOS = True
RESPOSTAS_POR_DIA = 60   # cada resposta gasta parte da cota grátis do YouTube; 60 por dia é seguro
JEITO_DE_RESPONDER = """Você responde comentários do canal "Histórias que Inspiram" no YouTube, como a equipe do canal.
- Responda ao que a pessoa escreveu, com carinho e simplicidade, em 1 ou 2 frases curtas (máx. 220 caracteres).
- Pode usar 1 emoji.
- Não prometa nada, sem links, não peça inscrição.
- Varie o começo das respostas."""
