"""RESPOSTAS AUTOMÁTICAS AOS COMENTÁRIOS DO YOUTUBE — o jeito de responder vem do canal.py.
- Responde só comentários sem resposta e que ainda não respondemos (estado/comentarios_respondidos.json).
- Sinal de risco à vida: NÃO responde sozinho — avisa você no celular (ntfy) com o link.
- Spam, ofensa ou propaganda: pula."""
import json, os, re, time, urllib.parse, urllib.request
from comum import EST, canal, ler, salvar
from ia import gerar
from youtube import token

RISCO = re.compile(r"me matar|tirar (a )?minha (pr[oó]pria )?vida|n[aã]o quero mais viver|quero morrer|suic[ií]d|acabar com (a )?minha vida|"
                   r"me cortar|automutila|sem vontade de viver|vou sumir de vez|quiero morir|matarme|quitarme la vida|no quiero vivir|"
                   r"kill myself|end my life|want to die|suicide|self.?harm", re.I)
LINGUA = {"pt": "português do Brasil", "es": "espanhol", "en": "inglês"}
SISTEMA = canal.JEITO_DE_RESPONDER + f"""
- Responda no idioma do comentário (o canal é em {LINGUA.get(canal.IDIOMA, canal.IDIOMA)}).
- O "nome de quem comentou" só use se for um nome de pessoa de verdade; nunca escreva @ nem apelidos com números.
- NUNCA dê conselho médico, financeiro ou jurídico.
- Se for spam, propaganda, ofensa, ou nada a ver com o canal: responda exatamente PULAR.
- Se houver qualquer sinal de que a pessoa pensa em tirar a própria vida ou se machucar: responda exatamente ALERTA."""


def api(url, dados=None):
    tok = token()
    req = urllib.request.Request(url, json.dumps(dados).encode() if dados else None,
                                 {"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=60))


def avisar(msg):
    topico = os.environ.get("NTFY_TOPIC")
    if topico:
        try:
            urllib.request.urlopen(urllib.request.Request(f"https://ntfy.sh/{topico}", msg.encode(), {"Title": "Comentario - atencao"}), timeout=30)
        except Exception as e:
            print("ntfy falhou:", e)


def pendentes(feitos, limite=300):
    canal = api("https://www.googleapis.com/youtube/v3/channels?part=id&mine=true")["items"][0]["id"]
    out, pagina = [], ""
    while len(out) < limite:
        r = api("https://www.googleapis.com/youtube/v3/commentThreads?part=snippet&maxResults=100&order=time"
                f"&allThreadsRelatedToChannelId={canal}" + (f"&pageToken={pagina}" if pagina else ""))
        for it in r.get("items", []):
            s = it["snippet"]; c = s["topLevelComment"]["snippet"]
            if s["totalReplyCount"] == 0 and it["id"] not in feitos and c.get("authorChannelId", {}).get("value") != canal:
                out.append({"id": it["id"], "video": s.get("videoId"), "autor": c.get("authorDisplayName", ""),
                            "texto": re.sub(r"<[^>]+>", " ", c.get("textOriginal") or c.get("textDisplay", "")).strip()})
        pagina = r.get("nextPageToken")
        if not pagina:
            break
    return out, canal


def titulos(ids):
    ids = [i for i in set(ids) if i]; nomes = {}
    for k in range(0, len(ids), 50):
        for v in api("https://www.googleapis.com/youtube/v3/videos?part=snippet&id=" + ",".join(ids[k:k + 50])).get("items", []):
            nomes[v["id"]] = v["snippet"]["title"].split(" #")[0]
    return nomes


POR_DIA = canal.RESPOSTAS_POR_DIA   # cada resposta gasta 50 da cota grátis de 10.000/dia (cada vídeo enviado gasta ~1.700)


def main(maximo=20):
    if not canal.RESPONDER_COMENTARIOS:
        print("respostas automáticas desligadas no canal.py"); return
    from datetime import datetime
    from comum import BRT
    feitos = ler(EST / "comentarios_respondidos.json", [])
    hoje = datetime.now(BRT).strftime("%Y-%m-%d")
    cont = ler(EST / "comentarios_cota.json", {})
    usados_hoje = cont.get(hoje, 0)
    if usados_hoje >= POR_DIA:
        print("limite de respostas de hoje atingido"); return
    lista, canal = pendentes(set(feitos))
    print("comentários sem resposta:", len(lista))
    lista = lista[:min(maximo, POR_DIA - usados_hoje)]   # mais novos primeiro; os antigos vão sendo respondidos aos poucos
    recentes = []
    nomes = titulos([c["video"] for c in lista])
    feitos_agora, alertas = 0, 0
    for c in lista:
        if not c["texto"]:
            feitos.append(c["id"]); continue
        if RISCO.search(c["texto"]):
            avisar(f"⚠️ Comentário que precisa de você (possível risco à vida), NÃO respondi sozinho:\n\"{c['texto'][:300]}\"\n"
                   f"https://www.youtube.com/watch?v={c['video']}&lc={c['id']}\nSugestão: acolher e indicar ajuda profissional (no Brasil, CVV: ligue 188, 24h, grátis).")
            feitos.append(c["id"]); alertas += 1; continue
        nome_bruto = c["autor"].lstrip("@")
        # só passa o nome se parecer nome de pessoa ("Maria Souza" -> "Maria"); apelido de usuário (ex.: brenoreliquia123) fica de fora
        autor = nome_bruto.split()[0] if (" " in nome_bruto and nome_bruto.split()[0].isalpha() and not c["autor"].startswith("@")) else "(sem nome)"
        pedido = (f"Vídeo: \"{nomes.get(c['video'], 'vídeo')}\"\nNome de quem comentou: {autor}\n"
                  f"Comentário: \"{c['texto'][:600]}\"\nNão comece igual a estas respostas recentes: {recentes[-4:]}\n"
                  "Escreva só a resposta.")
        try:
            resp = gerar(pedido, sistema=SISTEMA, max_tokens=300).strip().strip('"')
        except Exception as e:
            print("IA falhou:", e); break
        if resp.upper().startswith("ALERTA"):
            avisar(f"⚠️ Comentário delicado, não respondi sozinho:\n\"{c['texto'][:300]}\"\n"
                   f"https://www.youtube.com/watch?v={c['video']}&lc={c['id']}")
            feitos.append(c["id"]); alertas += 1; continue
        if resp.upper().startswith("PULAR") or len(resp) < 3:
            feitos.append(c["id"]); continue
        resp = re.sub(r"@\S+", "", re.sub(r"https?://\S+", "", resp)).replace("  ", " ").strip()[:400]
        try:
            api("https://www.googleapis.com/youtube/v3/comments?part=snippet", {"snippet": {"parentId": c["id"], "textOriginal": resp}})
            feitos.append(c["id"]); feitos_agora += 1; recentes.append(resp[:40])
            print(f"respondido: {c['texto'][:50]!r} -> {resp[:80]!r}")
        except Exception as e:
            print("YouTube recusou:", str(e)[:150])
        time.sleep(4)
    salvar(EST / "comentarios_respondidos.json", feitos[-5000:])
    cont[hoje] = usados_hoje + feitos_agora
    salvar(EST / "comentarios_cota.json", {k: v for k, v in cont.items() if k >= hoje})
    print(f"ok comentários: {feitos_agora} respondidos, {alertas} alertas")


if __name__ == "__main__":
    main()
