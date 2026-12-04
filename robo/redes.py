"""Instagram e TikTok pelo Buffer (plano grátis). O robô descobre sozinho quais redes estão conectadas na sua conta do
Buffer. O vídeo fica num "release" do GitHub (link público que o Buffer baixa) e é apagado depois de 4 dias."""
import json, os, subprocess, urllib.request
from datetime import datetime, timedelta
from comum import BRT

REPO = os.environ.get("GITHUB_REPOSITORY", "")
MUT = """mutation($input: CreatePostInput!) { createPost(input: $input) { __typename
  ... on PostActionSuccess { post { id } } ... on InvalidInputError { message } ... on UnexpectedError { message } } }"""


def gql(q, v=None):
    req = urllib.request.Request("https://api.buffer.com", json.dumps({"query": q, "variables": v or {}}).encode(),
                                 {"Authorization": "Bearer " + os.environ["BUFFER_KEY"], "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=120))


def canais():
    """{'instagram': id, 'tiktok': id} conforme o que estiver conectado no Buffer."""
    org = gql("{ account { organizations { id } } }")["data"]["account"]["organizations"][0]["id"]
    lista = gql("query($o: OrganizationId!) { channels(input: {organizationId: $o}) { id service } }", {"o": org})
    if "errors" in lista:   # alguns tipos de id não aceitam a variável tipada: tenta direto
        lista = gql('{ channels(input: {organizationId: "%s"}) { id service } }' % org)
    return {c["service"]: c["id"] for c in lista["data"]["channels"] if c["service"] in ("instagram", "tiktok")}


def hospedar(arquivo, data, nome):
    tag = f"pub-{data}"
    if subprocess.run(["gh", "release", "view", tag, "-R", REPO], capture_output=True).returncode != 0:
        subprocess.run(["gh", "release", "create", tag, "-R", REPO, "-t", f"Publicações {data}", "-n", "vídeos do dia (o robô apaga depois)"], check=True)
    alvo = arquivo.parent / nome
    if alvo != arquivo:
        alvo.write_bytes(arquivo.read_bytes())
    subprocess.run(["gh", "release", "upload", tag, str(alvo), "--clobber", "-R", REPO], check=True)
    return f"https://github.com/{REPO}/releases/download/{tag}/{nome}"


def limpar_releases(dias=4):
    out = subprocess.run(["gh", "release", "list", "-R", REPO, "--limit", "60", "--json", "tagName"], capture_output=True, text=True).stdout
    limite = (datetime.now(BRT) - timedelta(days=dias)).strftime("%Y-%m-%d")
    for r in json.loads(out or "[]"):
        tag = r["tagName"]
        if tag.startswith("pub-") and tag[4:] < limite:
            subprocess.run(["gh", "release", "delete", tag, "-R", REPO, "--yes", "--cleanup-tag"], capture_output=True)


def agendar(url, legenda, titulo_tt, quando_utc_iso):
    ids = {}
    for rede, cid in canais().items():
        meta = ({"instagram": {"type": "reel", "shouldShareToFeed": True, "isAiGenerated": True}} if rede == "instagram"
                else {"tiktok": {"title": titulo_tt[:90], "isAiGenerated": True}})
        inp = {"channelId": cid, "text": legenda, "assets": [{"video": {"url": url}}], "metadata": meta,
               "mode": "customScheduled", "dueAt": quando_utc_iso, "schedulingType": "automatic", "needsApproval": False}
        try:
            res = gql(MUT, {"input": inp})["data"]["createPost"]
            if res["__typename"] == "PostActionSuccess":
                ids[rede] = res["post"]["id"]
            else:
                print("Buffer recusou", rede, res)
        except Exception as e:
            print("Buffer falhou", rede, e)
    return ids
