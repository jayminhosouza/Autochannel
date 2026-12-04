"""Imagens ORIGINAIS de cada vídeo: a IA lê o roteiro e descreve as cenas; o Flux (Cloudflare Workers AI, cota grátis
diária) pinta cada cena em 9:16; o Gemini confere defeitos (mãos, rostos, texto) e as ruins são refeitas.
Precisa de CF_ACCOUNT_ID e CF_API_TOKEN. Estilo e guia das cenas vêm do canal.py."""
import base64, json, os, subprocess, time, urllib.request
from pathlib import Path
from comum import canal
from ia import gerar

MODELO = "@cf/black-forest-labs/flux-2-klein-4b"
LUZ = {"manha": "morning light", "tarde": "warm afternoon light", "noite": "evening or night light"}


def disponivel():
    return bool(os.environ.get("CF_ACCOUNT_ID") and os.environ.get("CF_API_TOKEN"))


def cenas(r, n=7):
    extra = (f"\n- When the fixed main character appears, write the word CHARACTER in the scene." if canal.PERSONAGEM else "")
    pedido = f"""This is a short vertical video for the channel "{canal.NOME}". Topic: {r['tema']}.
Script: {r['texto'][:1800]}
Describe {n} DIFFERENT image scenes that follow the script from start to end.
Guide: {canal.GUIA_CENAS}{extra}
- Calm and appropriate for all ages. No gore, no weapons, no crowds bigger than 6 people, no text or signs.
- Each scene: one concrete sentence in English (who, where, action, light).
- "inicio" = the first 3 to 5 words (copied EXACTLY, in the script's language) of the sentence where this scene should start.
  Scene 1 starts at the beginning. Spread them through the whole script, in order.
Return JSON: {{"cenas": [{{"cena": "...", "inicio": "..."}}]}}"""
    lista = json.loads(gerar(pedido, json_saida=True, max_tokens=2000)).get("cenas", [])
    out = []
    for c in lista:
        if isinstance(c, str) and c.strip():
            out.append({"cena": c, "inicio": ""})
        elif isinstance(c, dict) and c.get("cena"):
            out.append({"cena": c["cena"], "inicio": c.get("inicio", "")})
    return out[:n]


def pintar(desc, periodo, saida, semente=None):
    if canal.PERSONAGEM:
        desc = desc.replace("CHARACTER", canal.PERSONAGEM)
    prompt = f"{desc}. {LUZ.get(periodo, '')}. {canal.ESTILO_IMAGEM}"
    campos = ["-F", f"prompt={prompt[:2000]}", "-F", "width=768", "-F", "height=1344"]
    if semente is not None:
        campos += ["-F", f"seed={semente}"]
    url = f"https://api.cloudflare.com/client/v4/accounts/{os.environ['CF_ACCOUNT_ID']}/ai/run/{MODELO}"
    ultimo = ""
    for tent in range(3):
        out = subprocess.run(["curl", "-sS", "--max-time", "120", url, "-H", f"Authorization: Bearer {os.environ['CF_API_TOKEN']}",
                              *campos], capture_output=True, text=True).stdout
        try:
            d = json.loads(out)
            img = (d.get("result") or {}).get("image")
            if img:
                Path(saida).write_bytes(base64.b64decode(img)); return True
            ultimo = str(d.get("errors"))[:200]
        except Exception as e:
            ultimo = f"{e}: {out[:150]}"
        if "4006" in ultimo or "daily free allocation" in ultimo.lower():   # cota grátis do dia acabou
            break
        time.sleep(8)
    print("AVISO imagem falhou:", ultimo)
    return False


def conferir(arquivos):
    """Gemini aponta as imagens com defeito grave. Se o Gemini falhar, aceita todas."""
    k = os.environ.get("GEMINI_KEY")
    if not k or not arquivos:
        return []
    partes = [{"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(Path(a).read_bytes()).decode()}} for a in arquivos]
    partes.append({"text": f"You are checking {len(arquivos)} images (index 0..{len(arquivos) - 1}) for a video. "
                           "List ONLY the indexes of images with SEVERE, obvious problems: a clearly deformed face, extra arms or heads, "
                           "a badly mangled hand in the foreground, readable text or letters, or frightening/inappropriate content. "
                           'Small imperfections are fine. Return JSON only: {"ruins": [indexes]}'})
    corpo = {"contents": [{"role": "user", "parts": partes}],
             "generationConfig": {"temperature": 0.1, "responseMimeType": "application/json", "mediaResolution": "MEDIA_RESOLUTION_LOW"}}
    for m in ("gemini-flash-latest", "gemini-3-flash-preview", "gemini-flash-lite-latest"):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(
                f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={k}",
                json.dumps(corpo).encode(), {"Content-Type": "application/json"}), timeout=120))
            txt = "".join(p.get("text", "") for p in d["candidates"][0]["content"]["parts"])
            return [int(i) for i in json.loads(txt).get("ruins", []) if 0 <= int(i) < len(arquivos)]
        except Exception as e:
            print("conferência", m, "falhou:", str(e)[:120])
    return []


def criar(r, pasta, n=7):
    """Gera as imagens do vídeo. Devolve a lista de arquivos (a 1ª vira a capa) ou [] se não deu."""
    pasta = Path(pasta); pasta.mkdir(parents=True, exist_ok=True)
    try:
        lista = cenas(r, n)
    except Exception as e:
        print("AVISO cenas falharam:", e); return []
    arqs, descs, inis = [], [], []
    for i, c in enumerate(lista):
        a = pasta / f"cena{i}.jpg"
        if pintar(c["cena"], r["periodo"], a):
            arqs.append(a); descs.append(c["cena"]); inis.append(c["inicio"])
    if len(arqs) < 3:
        return []
    for ruim in sorted(conferir(arqs), reverse=True)[:3]:
        novo = pasta / f"cena{ruim}_b.jpg"
        if pintar(descs[ruim], r["periodo"], novo, semente=int(time.time()) % 100000) and not conferir([novo]):
            arqs[ruim] = novo
        else:
            arqs.pop(ruim); descs.pop(ruim); inis.pop(ruim)
    r["_inicios"] = inis
    print(f"imagens: {len(arqs)}")
    return [str(a) for a in arqs] if len(arqs) >= 3 else []
