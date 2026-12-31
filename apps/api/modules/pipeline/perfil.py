"""Regra do grupo: so moda masculina e perfume masculino.

A busca da Shopee e frouxa: "perfume masculino" traz perfume feminino e "camisa
masculina" traz barbeador. Por isso o produto so passa quando o TITULO:
  1. diz que e de homem (masculino, homem, men...), ou e fivela, bone ou
     cinto de estilo cowboy, que quase nunca trazem "masculino" no titulo;
  2. e roupa, calcado, acessorio de vestir ou perfume;
  3. nao cita mulher, crianca nem outro assunto.
Na duvida, fica de fora. Comparacao por palavra inteira, sem acento.
"""
import re
import unicodedata

from modules.pipeline.imitacao import parece_imitacao

MASCULINO = {"masculino", "masculina", "masculinos", "masculinas", "masc", "homem", "homens",
             "men", "mens", "man", "male", "homme", "uomo", "him"}

# Personagens com "homem"/"man" no nome nao dizem para quem e a roupa.
PERSONAGENS = re.compile(r"\b(homem (aranha|de ferro|formiga)|(spider|iron|super|bat|ant) man)\b")

FEMININO = {"feminino", "feminina", "femininos", "femininas", "fem", "mulher", "mulheres", "women",
            "womens", "woman", "femme", "menina", "meninas", "gestante", "vestido", "vestidos", "saia",
            "saias", "cropped", "calcinha", "calcinhas", "sutia", "sutias", "biquini", "her",
            "cowgirl", "cowgirls", "gypsy", "boiadeira", "peoa"}

INFANTIL = {"infantil", "infantis", "infanto", "juvenil", "crianca", "criancas", "kids", "bebe", "bebes",
            "baby", "menino", "meninos", "filho", "filhos", "brinquedo", "boneco", "pet", "cachorro"}

ROUPAS = {"camiseta", "camisetas", "camisa", "camisas", "polo", "polos", "regata", "regatas", "blusa",
          "blusas", "blusao", "calca", "calcas", "jeans", "bermuda", "bermudas", "short", "shorts", "sunga",
          "sungas", "jaqueta", "jaquetas", "casaco", "casacos", "moletom", "moletons", "sueter", "cardigan",
          "blazer", "terno", "ternos", "colete", "cortavento", "agasalho", "conjunto", "conjuntos", "pijama",
          "pijamas", "roupao", "cueca", "cuecas", "meia", "meias", "segundapele", "gravata", "gravatas"}
CALCADOS = {"tenis", "sapatenis", "sapato", "sapatos", "chinelo", "chinelos", "sandalia", "bota", "botas",
            "botina", "botinas", "coturno", "mocassim", "papete", "slide"}
ACESSORIOS = {"correntinha", "gargantilha", "relogio", "relogios", "smartwatch", "carteira", "carteiras", "cinto", "cintos", "bone",
              "bones", "chapeu", "chapeus", "fivela", "fivelas", "oculos", "corrente", "correntes", "colar", "pulseira", "pulseiras", "anel", "aneis", "pingente", "bracelete",
              "braceletes", "escapulario", "brinco", "brincos", "aliancas",
              "alianca", "bolsa", "pochete", "mochila", "necessaire", "suspensorio"}
PERFUMES = {"perfume", "perfumes", "colonia", "colonias", "parfum", "toilette", "edp", "edt", "fragrancia",
            "fragrancias"}
PRODUTOS = ROUPAS | CALCADOS | ACESSORIOS | PERFUMES

COWBOY = {"cowboy", "country", "western", "texano", "texana", "texanos", "texanas", "rodeio", "peao",
          "boiadeiro", "boiadeiros", "sertanejo", "vaqueiro"}
# Chapeu NAO entra aqui: sem "masculino" no titulo vinha muito chapeu feminino
# (reclamacao do dono em 24/12/2026).
COWBOY_SEM_GENERO = {"fivela", "fivelas", "bone", "bones", "cinto", "cintos"}
# chapeu de festa e presilha de cabelo nao sao moda cowboy
COWBOY_FORA = {"chapeu", "chapeus", "gypsy", "strass", "floral", "flores", "castela", "lauana", "rosa", "pink", "festa", "festas", "aniversario", "cabelo", "carnaval", "junina", "junino", "eva", "sapato"}

OUTROS_ASSUNTOS = {
    "fantasia", "fantasias",
    # casa e guarda-roupa
    "organizador", "organizadora", "cabide", "cabides", "sapateira", "suporte", "expositor", "prateleira",
    "difusor", "aromatizador", "ambiente", "amaciante", "sabao", "lava",
    # pecas e consertos
    "palmilha", "palmilhas", "cadarco", "cadarcos", "molde", "graxa", "pelicula",
    # cuidados pessoais que nao sao perfume
    "barba", "barbeador", "aparador", "depilador", "shampoo", "capilar", "suplemento",
    # adulto
    "peniano", "sexual", "erotico", "erotica", "sexy", "lubrificante", "vibrador", "afrodisiaco",
    "feromonio", "feromonios",
    # carro
    "carro", "automotivo", "automotiva", "veicular", "capacete",
    # Natal: mesma regra do Bolso Feliz
    "natal", "natalino", "natalina", "natalinos", "natalinas", "noel",
}


# Expressoes que so fazem sentido juntas: "porta cartao" e carteira, mas "porta
# relogio" e organizador; "corta vento" e jaqueta, mas "corta cabelo" nao.
GUARDA = re.compile(r"\bporta (relogios?|perfumes?|oculos|joias?|bones?|gravatas?|sapatos?|tenis|meias?)\b")
JUNTAR = ((re.compile(r"\bcorta ?vento\b"), "cortavento"), (re.compile(r"\bsegunda pele\b"), "segundapele"))


# Nenhum body splash (pedido do dono em 24/12/2026), nem em kit, nem com erro de
# escrita: "body splash", "bodysplash", "body splach", "splash corporal", "body mist".
BODY_SPLASH = re.compile(r"e?spl[ae](sh|ch|s|x)\b|\bbod[yi] ?(spash|mist)")


# Camisa social de botao fora do grupo (pedido do dono em 25/12/2026). Ficam a
# polo, o trico, o canelado, a gola padre, os conjuntos de verao e a country.
CAMISA = {"camisa", "camisas", "blusa", "blusas"}
ESPORTE_FINO = {"polo", "polos", "trico", "tricot", "canelada", "canelado", "caneladas", "padre", "camiseta",
                "camisetas", "conjunto", "conjuntos"}
MALHA = {"segundapele", "uv", "termica", "termico", "dry", "fit", "moletom", "frio", "flanela"}


def _camisa_social(palavras: set, nome: str) -> bool:
    if not palavras & CAMISA or palavras & COWBOY:
        return False
    if "camisa social" in nome or "camisas social" in nome or "camisas sociais" in nome:
        return True
    longa = "manga longa" in nome or "manga comprida" in nome
    if longa and palavras & {"social", "botao", "botoes", "slim"} and not palavras & {"polo", "polos", "trico", "tricot"}:
        return True
    if longa and "social" in palavras and palavras & {"calca", "calcas"}:
        return True  # kit de calca e camisa sociais, mesmo chamado de "polo"
    if palavras & ESPORTE_FINO:
        return False
    return "social" in palavras or (longa and not palavras & MALHA)


# Unissex so nos dois estilos que o dono mandou (25/12/2026): tenis casual de
# camurca e bone NY. No resto, "feminino" no titulo continua barrando.
FEMININO_NO_TITULO = re.compile(r"\bfeminin[oa]s?\b")


TENIS_FORA = {"bota", "botina", "mocassim", "adventure", "trilha", "tesla", "slip"}


def _tenis_do_estilo(palavras: set) -> bool:
    if palavras & TENIS_FORA:
        return False
    return "tenis" in palavras and ("camurca" in palavras or {"casual", "moderno", "elegante"} <= palavras)


def _bone_ny(palavras: set, nome: str) -> bool:
    return bool(palavras & {"bone", "bones"}) and ("ny" in palavras or "new york" in nome)


def _unissex_aceito(palavras: set, nome: str) -> bool:
    if not palavras & MASCULINO or palavras & {"rosa", "pink", "strass"}:
        return False
    if _tenis_do_estilo(palavras):
        # so "masculino e feminino" juntos: "masculino camurca feminino" e
        # "feminino ... masculino" trazem foto de mulher usando
        return bool(re.search(r"\bmasculino (e )?feminino\b", nome)) and not re.search(r"\btenis feminin", nome)
    return _bone_ny(palavras, nome)


# Camiseta comprida no corpo (long line) fora do grupo (pedido do dono em
# 25/12/2026). Manga longa e outra coisa e nao entra aqui.
LONG_LINE = re.compile(r"\blong ?lines?\b|(?<!gola )\balongad[ao]s?\b|\b(barra|camiseta) (ar)?redonda(da)?\b|\bswag\b")


# Moletom com tema de moto e corrida (Honda, Monster, grau) fora do grupo
# (pedido do dono em 25/12/2026). Os outros moletons continuam.
MOLETOM = {"moletom", "moletons", "moleton", "blusa", "blusas", "casaco", "casacos", "canguru"}
TEMA_MOTO = {"moto", "motos", "grau", "motoqueiro", "motociclista", "motogp", "motocross", "racing", "wheeling",
             "osascorte", "244", "honda", "yamaha", "suzuki", "kawasaki", "ducati", "triumph", "triump", "bmw",
             "monster", "f1"}


# Camiseta de rua com desenho grande (anjo, caveira, dragao, urso, anime) fora do
# grupo (pedido do dono em 25/12/2026). Estampa pequena, de frase ou cidade, e a
# country continuam.
COM_DESENHO = {"camiseta", "camisetas", "camisa", "camisas", "blusa", "blusas", "moletom", "regata"}
DESENHO = {"anjo", "anjos", "angel", "angels", "arcanjo", "blessed", "caveira", "caveiras", "skull", "dragao",
           "dragon", "urso", "ursos", "bear", "anime", "goku", "naruto", "gotica", "gotico", "thug", "graffiti",
           "leao", "touro", "aguia"}
ESTAMPA_DISCRETA = {"ny", "york", "paris", "boston", "california", "milano", "minimalista"}


def _estampa_de_rua(palavras: set) -> bool:
    if not palavras & COM_DESENHO or palavras & COWBOY:
        return False
    if palavras & DESENHO:
        return True
    return "streetwear" in palavras and any(p.startswith("estampa") for p in palavras) \
        and not palavras & ESTAMPA_DISCRETA


# Camiseta com personagem ou desenho animado fora do grupo (pedido do dono em
# 31/12/2026; o exemplo foi um pato). As outras estampas pequenas continuam.
PERSONAGEM = {"pato", "patos", "patolino", "donald", "mickey", "minnie", "pateta", "disney", "looney", "tunes",
              "pernalonga", "frajola", "piupiu", "taz", "snoopy", "garfield", "simpsons", "simpson", "homer", "bart",
              "stitch", "sonic", "pokemon", "pikachu", "minions", "shrek", "scooby", "popeye", "mcqueen", "marvel",
              "vingadores", "batman", "superman", "spiderman", "hulk", "deadpool", "venom", "coringa", "cartoon",
              "desenho", "desenhos", "personagem", "personagens"}
HEROI = re.compile(r"\b(homem aranha|homem de ferro|(spider|iron|super|bat) man|bob esponja|tio patinhas|pantera cor de rosa)\b")


def _personagem(palavras: set, nome: str) -> bool:
    return bool(palavras & ROUPAS) and (bool(palavras & PERSONAGEM) or bool(HEROI.search(nome)))


# Blusa de frio, casaco, moletom e jaqueta so lisos (pedido do dono em 31/12/2026).
# A jaqueta que ele recusou tinha emblemas e o titulo nao avisava, entao so passa
# quando o titulo diz que e lisa. "Blusa" sozinha nao conta: aparece em camiseta.
FRIO = {"jaqueta", "jaquetas", "casaco", "casacos", "sueter", "sueteres", "cardigan", "cortavento", "agasalho",
        "agasalhos", "blusao", "bomber", "canguru", "puffer", "parka"}
FRIO_FRASE = re.compile(r"\b(blusas? de frio|corta vento)\b")
MOLETOM_TECIDO = {"moletom", "moletons", "moleton"}
LISO = {"liso", "lisa", "lisos", "lisas", "basico", "basica", "basicos", "basicas"}
LISO_FRASE = re.compile(r"\b(sem estampas?|cor(es)? solidas?)\b")
NAO_LISO = {"xadrez", "listrado", "listrada", "listras", "camuflado", "camuflada", "militar", "bordado", "bordada",
            "patch", "patches", "college", "varsity"}


def _frio_estampado(palavras: set, nome: str) -> bool:
    frio = bool(palavras & FRIO) or bool(FRIO_FRASE.search(nome))
    if palavras & MOLETOM_TECIDO:
        # calca, bermuda ou conjunto com camiseta: moletom ali e o tecido da parte de baixo
        embaixo = palavras & (CALCA | BERMUDA)
        em_cima = palavras & {"blusa", "blusas", "capuz", "conjunto", "conjuntos"}
        frio = frio or not embaixo or bool(em_cima) and not palavras & {"camiseta", "camisetas"}
    if not frio or nome.find("manga curta") >= 0:
        return False
    sem_estampa = LISO_FRASE.sub(" ", nome)
    if palavras & (NAO_LISO | DESENHO) or any(p.startswith("estampa") for p in sem_estampa.split()):
        return True
    return not palavras & LISO and sem_estampa == nome


# Calca estampada fora do grupo (pedido do dono em 26/12/2026). Muita calca de
# moletom estampada nao avisa no titulo, entao a de moletom so passa quando o
# titulo indica que e lisa ou de treino. Conjunto com camiseta segue outra regra.
CALCA = {"calca", "calcas"}
CALCA_MOLETOM = {"moletom", "moleton", "moletinho", "flanelada", "flanelado"}
SEM_ESTAMPA = {"lisa", "lisas", "liso", "lisos", "basica", "basicas", "slim", "dry"}


def _calca_estampada(palavras: set, nome: str) -> bool:
    if not palavras & CALCA or palavras & COWBOY or "sem estampa" in nome:
        return False
    estampada = bool(palavras & DESENHO) or any(p.startswith("estampa") for p in palavras)
    if palavras & PARTE_DE_CIMA:
        return estampada and bool(palavras & CALCA_MOLETOM)
    if estampada:
        return True
    return bool(palavras & CALCA_MOLETOM) and not palavras & SEM_ESTAMPA


# Camiseta country estampada (TXR, Texas, rodeio) fora do grupo (pedido do dono em
# 27/12/2026). Quase nenhuma avisa da estampa no titulo, entao a parte de cima
# country so passa quando o titulo mostra que e outro modelo.
TEMA_COUNTRY = COWBOY | {"texas", "txr", "agro", "barretos", "cautry"}
COUNTRY_SEM_ESTAMPA = {"xadrez", "polo", "social", "bordada", "bordado", "uv", "termica", "lisa", "lisas"}


def _camiseta_country(palavras: set, nome: str) -> bool:
    if not palavras & (CAMISA | {"camiseta", "camisetas", "regata"}) or not palavras & TEMA_COUNTRY:
        return False
    if any(p.startswith("estampa") for p in palavras):
        return "sem estampa" not in nome
    return not palavras & COUNTRY_SEM_ESTAMPA


# Nenhum anel de dedo, de qualquer material (pedido do dono em 27/12/2026).
ANEL = {"anel", "aneis", "alianca", "aliancas", "dedeira", "dedeiras"}


# Bermuda larga de rua (baggy, balao, jorts) fora do grupo (pedido do dono em
# 25/12/2026). As outras bermudas continuam.
BERMUDA = {"bermuda", "bermudas", "bermudao", "short", "shorts"}
JORTS = {"jort", "jorts", "jortz"}
BAGGY = {"baggy", "balao", "y2k"}
LARGA = {"oversize", "oversized", "larga", "largo", "folgada", "folgado", "bermudao"}
PARTE_DE_CIMA = {"camiseta", "camisetas", "camisa", "camisas", "conjunto", "conjuntos", "regata"}


def _bermuda_larga(palavras: set) -> bool:
    if palavras & JORTS:
        return True
    if not palavras & BERMUDA:
        return False
    # num conjunto, "oversized" costuma ser a camiseta
    return bool(palavras & BAGGY) or bool(palavras & LARGA) and not palavras & PARTE_DE_CIMA


def _normalizar(nome) -> str:
    t = unicodedata.normalize("NFKD", str(nome or ""))
    t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    return " ".join(re.findall(r"[a-z0-9]+", t))


# Cada nicho so manda o que e dele (pedido do dono em 25/12/2026): joia so de
# prata ou de ouro, e roupa sem cueca, meia nem pijama. Prata e ouro no mesmo
# titulo conta como prata.
JOIAS = {"correntinha", "gargantilha", "corrente", "correntes", "colar", "pulseira", "pulseiras", "anel", "aneis", "pingente", "bracelete",
         "braceletes", "escapulario", "brinco", "brincos", "alianca", "aliancas"}
PRATA = {"prata", "prateado", "prateada", "prata925", "925", "silver"}
OURO = {"ouro", "dourado", "dourada", "dourados", "douradas", "18k", "gold"}
ROUPA_FORA = {"cueca", "cuecas", "meia", "meias", "pijama", "pijamas", "roupao"}


# Corrente e pulseira so finas, de preferencia com pingente (pedido do dono em
# 28/12/2026; o exemplo de 4mm que ele aprovou e o limite). Aco inox costuma ser
# grosso e nao avisar, entao so passa quando o titulo diz que e fina.
CORRENTES = {"corrente", "correntes", "correntinha", "colar", "cordao", "gargantilha", "pulseira", "pulseiras",
             "bracelete", "braceletes"}
FINAS = {"fina", "finas", "fino", "finos", "fininha", "fininho", "correntinha", "veneziana", "piastrini", "piastrine",
         "palito", "tijolinho", "cartier", "bolinha"}
GROSSAS = {"grossa", "grossas", "grosso", "grossos", "larga", "largo", "3x1", "3por1", "baiano", "baiana", "mista",
           "lacraia", "cuban", "cubana"}
COM_PINGENTE = {"pingente", "pingentes", "crucifixo", "cruz", "terco", "escapulario"}
ACO = {"aco", "inox", "inoxidavel", "inoxi"}
ESPESSURA = re.compile(r"(\d+(?:[.,]\d+)?) ?mm\b", re.I)
ESPESSURA_MAX = 4.0


def _corrente_fina(p: dict) -> bool:
    titulo = str(p.get("productName") or "")
    nome = _normalizar(titulo)
    palavras = set(nome.split())
    if not palavras & CORRENTES:
        return True
    medidas = [float(m.replace(",", ".")) for m in ESPESSURA.findall(titulo)]
    if palavras & GROSSAS or any(m > ESPESSURA_MAX for m in medidas) or re.search(r"\b[5-9]m\b", nome):
        return False
    # em aco, elo 1x1 e 4mm ja ficam grossos na foto
    if palavras & ACO and (any(m > 3 for m in medidas) or re.search(r"\b1 ?x? ?1\b", nome)):
        return False
    if re.search(r"\bkit \d\d\b", nome):  # atacado, com varias espessuras
        return False
    if medidas or palavras & FINAS:
        return True
    return bool(palavras & COM_PINGENTE) and not palavras & ACO


def serve_ao_nicho(p: dict, nicho: str) -> bool:
    """O titulo combina com o nicho da vez? Nicho sem regra propria aceita tudo."""
    nome = _normalizar(p.get("productName"))
    palavras = set(nome.split())
    if nicho == "masc_bones":
        return _bone_ny(palavras, nome) and not palavras & (ROUPAS | COWBOY)
    if nicho in ("masc_prata", "masc_ouro"):
        if not palavras & ACESSORIOS or palavras & (ROUPAS | CALCADOS | PERFUMES | COWBOY):
            return False
        if not _corrente_fina(p):
            return False
        prata = bool(palavras & PRATA)
        return prata if nicho == "masc_prata" else bool(palavras & OURO) and not prata
    if nicho == "masc_camisas":
        return bool(palavras & ROUPAS) and not palavras & (ROUPA_FORA | COWBOY | PERFUMES | {"relogio", "relogios"})
    if nicho == "masc_perfumes":
        return bool(palavras & PERFUMES)
    if nicho == "masc_sapatos":
        return _tenis_do_estilo(palavras) and not palavras & COWBOY
    if nicho == "masc_country":
        return bool(palavras & COWBOY) and bool(palavras & (CAMISA | {"camiseta", "camisetas"}))
    if nicho == "masc_cowboy":
        return bool(palavras & COWBOY) and not palavras & (PERFUMES | JOIAS)
    if nicho == "masc_acessorios":
        return bool(palavras & ACESSORIOS) and not _bone_ny(palavras, nome) and not palavras & (JOIAS | ROUPAS | CALCADOS | PERFUMES | COWBOY)
    return True


def no_perfil(p: dict) -> bool:
    original = _normalizar(p.get("productName"))
    if _personagem(set(original.split()), original) or _frio_estampado(set(original.split()), original):
        return False
    nome = PERSONAGENS.sub(" ", _normalizar(p.get("productName")))
    if BODY_SPLASH.search(nome):
        return False
    if _unissex_aceito(set(nome.split()), nome):
        nome = FEMININO_NO_TITULO.sub(" ", nome)
    if GUARDA.search(nome) or "feminin" in nome:  # pega tambem "feminina3"
        return False
    for padrao, junto in JUNTAR:
        nome = padrao.sub(junto, nome)
    palavras = set(nome.split())
    if palavras & (FEMININO | INFANTIL | OUTROS_ASSUNTOS):
        return False
    if _camisa_social(palavras, nome) or _bermuda_larga(palavras) or LONG_LINE.search(nome) \
            or _estampa_de_rua(palavras) or _calca_estampada(palavras, nome):
        return False
    if palavras & ANEL or _camiseta_country(palavras, nome):
        return False
    if palavras & MOLETOM and palavras & TEMA_MOTO:
        return False
    if palavras & PERFUMES and parece_imitacao(nome, p.get("price")):
        return False
    if palavras & COWBOY and palavras & COWBOY_SEM_GENERO and not palavras & COWBOY_FORA:
        return True
    return bool(palavras & MASCULINO) and bool(palavras & PRODUTOS)
