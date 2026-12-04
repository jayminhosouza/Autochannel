"""Produção diária — 100% automática (GitHub Actions + IAs grátis), sem precisar do Claude nem de celular.
python3 robo/main.py         -> faz os vídeos do dia (horários do canal.py) e agenda no YouTube, Instagram e TikTok
python3 robo/main.py teste   -> faz 1 vídeo e NÃO publica (dá para baixar em Actions > a rodada > Artifacts)"""
import os, random, subprocess, sys, traceback, urllib.request, wave
from datetime import datetime, timedelta, timezone
from pathlib import Path
from comum import BRT, EST, RAIZ, canal, dur, ler, salvar
import imagens, render, roteiro, trilha, voz
from youtube import ja_agendado


def avisar(msg):
    topico = os.environ.get("NTFY_TOPIC")
    if topico:
        try:
            urllib.request.urlopen(urllib.request.Request(f"https://ntfy.sh/{topico}", msg.encode(),
                                                          {"Title": canal.NOME.encode("ascii", "ignore").decode() or "Robo"}), timeout=30)
        except Exception as e:
            print("ntfy falhou:", e)


def silencio(saida, segundos):
    with wave.open(str(saida), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(44100)
        w.writeframes(b"\0\0\0\0" * int(44100 * segundos))
    return saida


def hashtags(r):
    return " ".join(h if h.startswith("#") else "#" + h for h in r.get("hashtags", []))


def um_video(periodo, data, publicar=True):
    saida = RAIZ / "saida" / f"{data}_{periodo}"; saida.mkdir(parents=True, exist_ok=True)
    rnd = random.Random(f"{data}{periodo}")
    r = roteiro.criar(periodo)
    r["data"] = data
    salvar(saida / "roteiro.json", r)
    voz.falar(r["texto"], saida / "voz.wav")
    segundos = dur(saida / "voz.wav") + 6
    if canal.MUSICA:
        trilha.gerar(saida / "trilha.wav", segundos, semente=rnd.randint(0, 10 ** 6))
    else:
        silencio(saida / "trilha.wav", segundos)
    if not imagens.disponivel():
        raise RuntimeError("faltam as chaves CF_ACCOUNT_ID e CF_API_TOKEN (Cloudflare) para criar as imagens")
    figs = imagens.criar(r, saida / "imagens")
    if not figs:
        raise RuntimeError("não consegui criar as imagens hoje (cota grátis da Cloudflare?) — tento de novo na próxima rodada")
    video = render.montar(r, figs, saida / "voz.wav", saida / "trilha.wav", saida / "short.mp4", saida / "tmp")
    capa_img = render.capa(r, figs[0], saida / "capa.jpg")
    print(f"ok {periodo}: {r['titulo']} ({dur(video):.1f}s)")
    if not publicar:
        return r, None
    hh, mm = map(int, canal.HORARIOS[periodo].split(":"))
    quando = datetime.strptime(data, "%Y-%m-%d").replace(hour=hh, minute=mm, tzinfo=BRT)
    if quando < datetime.now(BRT) + timedelta(minutes=20):
        quando = datetime.now(BRT) + timedelta(minutes=25)
    titulo = f"{r['titulo']} {canal.EMOJI} {canal.HASHTAGS_FIXAS}"[:100]
    desc = f"{r.get('descricao', '')}\n\n{canal.CHAMADA}\n\n{hashtags(r)} {canal.HASHTAGS_FIXAS}"
    tags = list(canal.TAGS) + [r["tema"]]
    from youtube import enviar, capa
    vid = enviar(video, titulo, desc, tags, quando.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    try:
        capa(vid, capa_img)
    except Exception as e:
        print("AVISO capa não enviada (o canal precisa ser verificado por telefone no YouTube):", e)
    redes_ids = {}
    if os.environ.get("BUFFER_KEY"):
        try:
            import redes
            url = redes.hospedar(video, data, f"{periodo}.mp4")
            legenda = f"{r['titulo']} {canal.EMOJI}\n\n{r.get('descricao', '')}\n\n{canal.CHAMADA}\n\n{hashtags(r)} {canal.HASHTAGS_FIXAS}"
            redes_ids = redes.agendar(url, legenda, r["titulo"], quando.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z"))
        except Exception as e:
            print("AVISO Instagram/TikTok falhou (YouTube ok):", e)
    reg = ler(EST / "publicacoes.json", [])
    reg.append({"data": data, "periodo": periodo, "quando": quando.isoformat(), "video_id": vid, "titulo": titulo,
                "buffer": redes_ids, "tema": r["tema"], "duracao": round(dur(video), 1)})
    salvar(EST / "publicacoes.json", reg)
    # salva na hora, para outra rodada do robô ver que este horário já foi feito
    subprocess.run("git add estado && git -c user.name=robo -c user.email=robo@users.noreply.github.com commit -qm 'robô: registro' "
                   "&& git pull -q --rebase && git push -q", shell=True, cwd=RAIZ)
    return r, vid


def main():
    teste = len(sys.argv) > 1 and sys.argv[1] == "teste"
    data = datetime.now(BRT).strftime("%Y-%m-%d")
    periodos = list(canal.HORARIOS)
    feitos, erros = [], []
    for periodo in (periodos[-1:] if teste else periodos):
        if not teste:
            if [p for p in ler(EST / "publicacoes.json", []) if p["data"] == data and p["periodo"] == periodo]:
                print("já feito:", periodo); continue
            hh, mm = map(int, canal.HORARIOS[periodo].split(":"))
            alvo = datetime.strptime(data, "%Y-%m-%d").replace(hour=hh, minute=mm, tzinfo=BRT).astimezone(timezone.utc)
            try:
                existe = ja_agendado(alvo.strftime("%Y-%m-%dT%H:%M:%SZ"))
            except Exception as e:
                existe = None; print("AVISO não consegui conferir o YouTube:", e)
            if existe:
                print("já existe no YouTube para", periodo, ":", existe); continue
        try:
            r, vid = um_video(periodo, data, publicar=not teste)
            feitos.append(f"{canal.HORARIOS[periodo]} {r['titulo']}")
        except Exception:
            erros.append(periodo); traceback.print_exc()
    if not teste and os.environ.get("BUFFER_KEY"):
        try:
            import redes; redes.limpar_releases()
        except Exception as e:
            print("limpeza falhou:", e)
    if not teste and (feitos or erros):
        msg = ("Vídeos agendados hoje:\n" + "\n".join(feitos)) if feitos else "Nenhum vídeo agendado ainda hoje."
        if erros:
            msg += f"\n⚠️ Falhou: {', '.join(erros)} (o robô tenta de novo na próxima rodada)"
        avisar(msg)
    if erros and not feitos:
        sys.exit(1)


if __name__ == "__main__":
    main()
