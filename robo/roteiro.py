"""Roteiro de cada vídeo (IA grátis: Groq, com Gemini de reserva). Tudo vem do canal.py."""
import json, random
from comum import EST, canal, ler, salvar
from ia import gerar

LINGUA = {"pt": "português do Brasil", "es": "espanhol (latino-americano)", "en": "inglês (americano)"}
PERIODO = {"manha": "manhã", "tarde": "tarde", "noite": "noite"}


def escolher_tema():
    usados = ler(EST / "temas_usados.json", [])
    livres = [t for t in canal.TEMAS if t[0] not in usados[-14:]] or canal.TEMAS
    nome, tema = random.choice(livres)
    salvar(EST / "temas_usados.json", (usados + [nome])[-60:])
    return nome, tema


def criar(periodo="manha", tema=None):
    nome, tema = tema or escolher_tema()
    palavras = canal.PALAVRAS
    lingua = LINGUA.get(canal.IDIOMA, canal.IDIOMA)
    aberturas = ler(EST / "aberturas.json", [])
    sistema = canal.ROTEIRO + f"\n\nESCREVA TUDO EM {lingua.upper()}."
    pedido = f"""Título base: {nome}. Assunto: {tema}. O vídeo sai de {PERIODO.get(periodo, periodo)}.
Escreva o texto FALADO com {palavras[0]} a {palavras[1]} palavras.
NÃO repita nenhuma destas aberturas recentes: {json.dumps(aberturas[-10:], ensure_ascii=False)}
Responda só em JSON (todos os textos em {lingua}):
{{"titulo": "título chamativo de até 7 palavras, baseado em '{nome}'",
 "destaque": "texto curtíssimo para o topo da tela (até 5 palavras) — pode ser vazio",
 "frase_tela": "a ideia principal do vídeo em até 12 palavras (aparece escrita no começo)",
 "texto": "texto falado",
 "descricao": "2 linhas para a descrição do vídeo",
 "hashtags": ["5 a 7 hashtags sobre o assunto"]}}"""
    usadas = {" ".join(a.lower().split()[:5]) for a in aberturas[-10:]}
    r = {}
    for tentativa in range(4):
        r = json.loads(gerar(pedido, sistema=sistema, json_saida=True))
        txt = r.get("texto", "").lower()
        problemas = []
        if len(txt.split()) < palavras[0] - 15:
            problemas.append(f"escreva PELO MENOS {palavras[0]} palavras")
        if " ".join(txt.split()[:5]) in usadas:
            problemas.append("comece de um jeito NOVO")
        if not problemas:
            break
        pedido += "\nATENÇÃO, refaça: " + "; ".join(problemas) + "."
    salvar(EST / "aberturas.json", (aberturas + [" ".join(r.get("texto", "").split()[:12])])[-30:])
    r.update({"tema": tema, "nome_base": nome, "periodo": periodo})
    return r


if __name__ == "__main__":
    import sys
    print(json.dumps(criar(sys.argv[1] if len(sys.argv) > 1 else "manha"), ensure_ascii=False, indent=1))
