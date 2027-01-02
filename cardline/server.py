"""Servidor local: página da coleção/pipelines, upload de vídeos e execução das pipelines em fila.

Cada pipeline roda num processo próprio (`cardline run <id>`), um por vez; o progresso vai para o
banco e a página acompanha por polling. Se o servidor cair, os runs em andamento ficam
'interrupted' e podem ser retomados de onde pararam.
"""

from __future__ import annotations

import asyncio
import contextlib
import functools
import hashlib
import html
import json
import math
import re
import sys
import threading
import secrets
import sqlite3
import time
import urllib.parse
import uuid
from collections import deque
from contextlib import asynccontextmanager
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Literal

from http.cookies import SimpleCookie

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse, Response, StreamingResponse
from starlette.concurrency import run_in_threadpool
from fastapi.staticfiles import StaticFiles
from fastapi.exception_handlers import http_exception_handler
from starlette.exceptions import HTTPException as StarletteHTTPException
from pydantic import BaseModel, Field

from . import accounts, auth, db, dbhealth, follows, games, google, notify, push
from . import ideas as ideas_mod
from . import botsflag, observation, petchat, petmetrics, petreferral
from . import pet as pet_mod
from . import petcall as petcall_mod
from . import petdefense as pet_defense_mod
from . import petintent as pet_intent_mod
from . import petlair as pet_lair_mod
from . import petnoite as pet_noite_mod
from . import pettrios as pet_trios_mod
from . import petqueen as pet_queen_mod
from . import petreunion as pet_reunion_mod
from . import petagenda as pet_agenda_mod
from . import petscrap as pet_scrap_mod
from . import petrupture, petrupture_live, petsessions
from . import petlive as pet_live_mod
from . import petchest as pet_chest_mod
from . import petleague as pet_league_mod
from . import petopenapi
from . import petmanual
from . import petshowcase
from . import petlegacy
from .config import Settings


WEB = Path(__file__).parent / "web"
# a luta ao vivo por SSE (`/api/pet/ao-vivo`): quanto uma conexão dura (o navegador volta sozinho), o comentário que a
# mantém viva no Cloudflare (que corta em 100 s parada), de quanto em quanto tempo ela olha a versão e o lugar
LIVE_STREAM, LIVE_BEAT, LIVE_TICK, LIVE_PLACE = 600.0, 25.0, .5, 15.0
ASSETS = ("app.css", "campo.css", "landing.css", "messages.js", "i18n.js", "landing.js", "app.js", "petbones.js", "petfaces.js", "petmoves.js", "petmodels.js", "petrares.js", "petwhole.js", "petrig.js",
          "petcares.js", "petbundles.js", "petpacks.js", "petscenery.js", "petsquare.js", "petintent.js", "petnatal.js", "petstalls.js", "petmap.js", "petrooms.js", "petmonsters.js", "petmagic.js",
          "petitems.js", "petranch.js", "petcourier.js", "petchiefs.js")  # os arquivos da página, que ganham a versão no endereço
ICONS = ("/favicon.ico", "/favicon-32.png", "/favicon-64.png", "/icon-180.png", "/icon-192.png", "/icon-512.png",
         "/icon-maskable-192.png", "/icon-maskable-512.png", "/badge-96.png")


@functools.lru_cache(maxsize=32)
def _asset_version(name: str, mtime_ns: int) -> str:
    return hashlib.md5((WEB / name).read_bytes()).hexdigest()[:10]


def asset_version(name: str) -> str:
    """A versão de um arquivo da página (o começo do md5), recalculada só quando o arquivo muda."""
    return _asset_version(name, (WEB / name).stat().st_mtime_ns)


def page_html(path: Path) -> str:
    """O HTML da página com a versão do app.css e do app.js no endereço (`/app.css?v=…`). O Cloudflare manda o
    navegador guardar CSS e JS por horas, mesmo com `no-cache`: sem a versão, o celular juntava a página nova com o
    CSS velho. Com ela, cada publicação é um endereço novo, e o endereço com a versão fica guardado (`CacheRules`)."""
    text = path.read_text()
    for name in ASSETS:
        text = re.sub(rf'(href|src)="/?{re.escape(name)}"', rf'\1="/{name}?v={asset_version(name)}"', text)
    for name in ICONS:  # o ícone da aba também: o Cloudflare guarda cada um por um dia, e a marca nova demorava a aparecer
        text = text.replace(f'href="{name}"', f'href="{name}?v={asset_version(name[1:])}"')
    return text


class IdeaBody(BaseModel):
    text: str = ""


class IdeaVote(BaseModel):
    up: bool  # gostei (true) ou não gostei (false); votar de novo no mesmo tira o voto


class IdeaDecision(BaseModel):
    status: str  # aberta | analise | fazer | feita | nao (ideas.STATUS)
    reply: str = ""


class ClaimBody(BaseModel):
    secret: str = Field(min_length=43, max_length=43)


class ViewLinkBody(BaseModel):
    expires_at: str | None = None  # até quando o link vale (ISO 8601 com fuso); sem ela, 1 hora


class ViewLink(BaseModel):
    view_url: str
    expires_at: str


class LoginBody(BaseModel):
    id: str  # o pedido de entrada (o código mostrado na página)


class ProfileBody(BaseModel):
    handle: str | None = None  # o endereço: aidlepets.com/@handle
    name: str | None = None  # o nome que aparece no perfil
    ranked: bool | None = None  # aparecer entre os primeiros na página de entrada


class PetChatBody(BaseModel):
    text: str = Field(max_length=petchat.MAX_TEXT)


class PetChatItem(BaseModel):
    id: int
    name: str
    kind: str
    part: str
    level: int
    refine: int
    stars: int | None = None
    rarity: str
    rarity_label: str
    shape: int
    colors: list[str]
    element: str | None = None
    relic: str | None = None
    unique: dict | None = None
    effect: dict | None = None
    set: dict | None = None
    bonus: list[dict]
    rating: int


class PetChatMention(BaseModel):
    tag: str
    label: str
    kind: Literal["Bichinho", "Lugar", "Chefão", "Item"]
    pet_id: int | None = None
    sprite: dict | None = None
    place: str | None = None
    text: str | None = None
    item_id: int | None = None
    item: PetChatItem | None = None


class PetChatSpeaker(BaseModel):
    id: int
    name: str
    sprite: dict | None = Field(default=None, description="O retrato. Pelo token, só com `sprite=1`.")


class PetChatMessage(BaseModel):
    id: int
    author: str | None = Field(default=None, description="Nome do bichinho no momento do envio.")
    speaker: PetChatSpeaker | None = Field(default=None, description="Identidade e retrato do bichinho no momento do envio.")
    mine: bool = Field(description="A conta autenticada escreveu a mensagem.")
    text: str
    at: float = Field(description="Horário do envio em segundos Unix.")
    can_delete: bool
    mentions: dict[str, PetChatMention]
    to_me: bool = Field(description="Outra conta mencionou um bichinho seu (`@bicho-ID`).")


class PetChatHistory(BaseModel):
    messages: list[PetChatMessage]
    last_id: int = Field(description="Guarde e mande em `after` na próxima leitura.")
    more: bool = Field(description="Havia mais mensagens que o `limit`: as mais antigas ficaram de fora.")
    unread: int | None = Field(default=None, description="Com `read_id`: mensagens de outras contas ainda visíveis depois dele.")
    removed: list[int] | None = Field(default=None, description="Com `after`: as mensagens já lidas que foram apagadas.")


class PetChatSuggestions(BaseModel):
    mentions: list[PetChatMention]


class PetChatSent(BaseModel):
    sent: bool
    id: int


class PetChangelogEntry(BaseModel):
    date: date
    changes: list[str]


class PetBody(BaseModel):
    name: str
    run_id: int | None = None  # a pipeline que vira o monstrinho (as cartas, quem escolhe é o cardline); vazio: o ovo do rancho


class PetPick(BaseModel):
    pet_id: int  # o monstrinho da reserva


class PetSwap(PetPick):
    cost: int | None = None  # o preço da troca que a pessoa viu (`swap_cost`); com preço, a troca só sai se bater


class PetEggOpen(BaseModel):
    egg_id: int  # o ovo guardado (`pet_eggs`)
    name: str | None = None  # o nome do bichinho que nasce (sem ele, o sugerido)


class PetEggName(BaseModel):
    pet_id: int  # o que nasceu na reserva
    name: str


class PetFuse(BaseModel):
    a: int  # os dois do salão (ou da reserva) que viram um ovo
    b: int
    name: str


class PetPatch(BaseModel):
    name: str


class PetMoment(BaseModel):
    choice: str  # a resposta ao Momento Formador aberto (as chaves vêm em `pet.moments.open.choices`)
    pet: int | None = None  # outro bichinho vivo da conta (sem ele, o ativo)


class PetTeach(BaseModel):
    fight: str  # a luta (`pet.mind_day.teach.fights[].id`)
    move: int  # a jogada (`moves[].i`)
    verdict: str  # elogio ou bronca
    pet: int | None = None  # outro bichinho vivo da conta (sem ele, o ativo)


class PetOath(BaseModel):
    oath: str  # o Juramento (as chaves vêm em `pet.moments.oath.choices`)
    pet: int | None = None  # outro bichinho vivo da conta (sem ele, o ativo)


class PetGift(BaseModel):
    item: str  # a comida da sacola que vai de presente


class AccessTokenBody(BaseModel):
    name: str
    scope: str = "bichinho"
    days: int = 90
    agent: str | None = None  # quem joga com ele (auth.AGENTS), "oculto" ou nada


class TokenAgentBody(BaseModel):
    agent: str | None = None


class PetChest(BaseModel):
    place: str  # o lugar dos baús a abrir
    chest_id: int | None = None  # o atalho do relatório abre apenas o próprio baú


class PetScrapRule(BaseModel):  # o que não vem fica como está na regra da conta
    rarities: list[str] | None = Field(default=None, max_length=3)  # comum, incomum e raro
    level: int | str | None = None  # equipado, rancho, qualquer ou um número (abaixo dele)
    keep: int | None = None  # quantas das melhores de cada tipo ficam
    by_set: bool | None = None  # conta as melhores em cada conjunto
    kinds: list[str] | None = Field(default=None, max_length=6)  # os tipos de peça
    auto: bool | None = None  # o desmanche automático
    save: bool = False  # sem ele, só a prévia


class PetRuptureHold(BaseModel):
    place: str  # a frente que pode segurar a última leva


class PetRuptureLineup(BaseModel):
    order: list[str] = Field(default_factory=list, max_length=7)  # as frentes, da primeira à última; vazia tira a escalação


class PetPost(BaseModel):
    pet: int | None = None  # sem ele, o bichinho de quem entrou
    slot: int


class PetIntentComplete(BaseModel):
    round: float


class PetMilestone(BaseModel):
    place: str
    level: int


class PetEventLineup(BaseModel):
    event: str = Field(max_length=128)
    on: bool = True


class PetReunionLineup(BaseModel):
    on: bool = True  # true escala o ativo na Reunião dos Filhos; false tira a escalação


class PetTrioTeam(BaseModel):
    spawns: list[str] | None = Field(default=None, max_length=3)
    slots: list[int | str | None] = Field(default_factory=list, max_length=3)  # cada vaga: o número do bichinho, a build do robô ou null; a lista vazia tira a inscrição


class PetTrioOrder(BaseModel):
    spawns: list[str] | None = Field(default=None, max_length=3)  # o ponto de partida de cada vaga (`pettrios.SPAWNS`)
    order: list[int] = Field(default_factory=list, max_length=3)  # dos três duelos de antes de 01/01/2027: quem ainda manda não quebra, e não muda nada


class PetFocus(BaseModel):
    focus: str  # auto, escudo, cura ou golpe


class PetLair(BaseModel):
    place: str  # o lugar do chefão (o seu precisa estar lá)
    tier: int  # o grau, até o limite de salto acima do melhor
    use_cake: bool = False  # permite usar Bolos de festa para cobrir as raras que faltarem
    only_new: bool = False  # a guarda do #86: recusa sem gastar se o grau já foi vencido


class PetCall(BaseModel):
    pets: list[int]  # os bichinhos dos amigos marcados
    ver: str | None = None  # a marca da prévia que a pessoa viu
    understood: bool = False  # o "entendi": eles quase não ajudam
    defense: bool = False  # usa o Berrante de reforço no muro da defesa
    ranch: bool = False  # usa o Berrante do rancho: `pets` são os moradores da conta


class PetAct(BaseModel):
    action: str  # comer | carinho | bronca | brincar | descansar | acordar | ir | comprar | treinar (sem o mini jogo)
    #              | vestir | tirar | forjar | desmontar (o equipamento)
    arg: str | None = None  # o tipo: a comida, o carinho, a bronca, a brincadeira, o lugar, o que comprar, a força, o item


class PetTrain(BaseModel):
    stat: str  # a força a treinar
    solo: bool = False  # sem o mini jogo: a nota sai do foco dele


class PetSpar(BaseModel):
    mode: str  # o que validar com o treinador: "ataque" ou "defesa"


class PetTrainEnd(BaseModel):
    token: str  # o que o começo do treino devolveu
    score: float  # a nota do mini jogo, de 0 a 1


class AccountDeleteBody(BaseModel):
    confirm: str  # o endereço do perfil, digitado para confirmar


class BotsBody(BaseModel):
    pausado: bool


class BossSessionBody(BaseModel):
    kind: str  # evento | reuniao | rainha | arena | ruptura | hora
    place: str = "praca"
    starts_at: str | None = None  # ISO 8601 com o fuso; vazio: agora
    minutes: float | None = None  # a duração; vazio: a de sempre do tipo
    queen: bool = False  # na Reunião, chama a Rainha depois dos três
    power: float = 1.0  # a potência só desta sessão: a vida e o golpe do chefão


class PushBody(BaseModel):  # a inscrição do navegador (PushSubscription.toJSON())
    endpoint: str
    keys: dict[str, str] = {}


def session_cookie(header: str | None, name: str = auth.COOKIE) -> str | None:
    if not header:
        return None
    jar = SimpleCookie()
    try:
        jar.load(header)
    except Exception:  # noqa: BLE001 - cookie malformado de outro site: sem sessão
        return None
    return jar[name].value if name in jar else None


# o que um perfil público mostra para quem não entrou: a página, a coleção, os selados, as estatísticas e as pipelines
PUBLIC_READ = re.compile(r"/api/(meta|collection|runs|runs/\d+|sealed|history|activity|pet|sets|lists|lists/\d+/browse|cards/[\w.-]+/prices)")


class AuthGate:
    """Toda a API, menos /api/auth, exige uma sessão. O cabeçalho X-Cardline-Owner mostra os dados de quem
    compartilhou com o usuário, e aí só leitura: qualquer ação é recusada.

    Com `Authorization: Bearer`, quem entra é um token de acesso (`with_token`): vale mais que o cookie, e fora do
    escopo dele a resposta é 403, inclusive no /api/auth."""

    def __init__(self, app, settings: Settings):
        self.app, self.settings = app, settings

    def _lookup(self, fn, *args):
        # A renovação da sessão pode esperar pelo escritor. Nunca pare o loop dos avisos ao vivo.
        with contextlib.closing(db.connect(self.settings.db_path)) as con:
            return fn(con, *args)

    async def __call__(self, scope, receive, send):
        path = scope.get("path", "")
        if scope["type"] != "http" or not path.startswith("/api/"):
            return await self.app(scope, receive, send)
        headers = {k.decode("latin-1").lower(): v.decode("latin-1") for k, v in scope["headers"]}
        if headers.get("authorization", "")[:7].lower() == "bearer ":  # um token de acesso: antes de tudo, até do /api/auth
            return await self.with_token(scope, receive, send, path, headers)
        if path.startswith(("/api/auth/", "/api/profiles/")) or path == petshowcase.PATH:  # a vitrine da página de entrada
            return await self.app(scope, receive, send)
        user = await run_in_threadpool(self._lookup, auth.request_user, self.settings, session_cookie(headers.get("cookie")))
        view = headers.get("x-cardline-owner", "")
        if user is None and (cookie := session_cookie(headers.get("cookie"), auth.VIEW_COOKIE)):
            looker = await run_in_threadpool(self._lookup, auth.view_link, cookie)
            if looker and view in ("", str(looker.user.id)):  # o perfil de outra pessoa segue a regra de quem não entrou
                return await self.looking(scope, receive, send, path, looker)
        if user is None:  # sem entrar: só ver um perfil público, e só o que a página dele usa
            if not (view.isdigit() and scope["method"] in ("GET", "HEAD") and PUBLIC_READ.fullmatch(path)
                    and await run_in_threadpool(self._lookup, auth.is_public, int(view))):
                return await JSONResponse({"detail": "Entre com a sua conta do Google."}, 401)(scope, receive, send)
            user = auth.ANONYMOUS
        if user.id and (identify := scope.get("observer_identify")):
            identify(user.id, "session")
        owner = user.id
        if view.isdigit() and int(view) != user.id:
            if scope["method"] not in ("GET", "HEAD"):
                return await JSONResponse({"detail": "Você está vendo a coleção de outra pessoa: só visualização."},
                                          403)(scope, receive, send)
            if not await run_in_threadpool(self._lookup, auth.can_see, self.settings, user, int(view)):
                return await JSONResponse({"detail": "Essa coleção não foi compartilhada com você."}, 403)(scope, receive, send)
            owner = int(view)
        token = auth.CURRENT.set(auth.Viewer(user, owner))
        try:
            await self.play(scope, receive, send, user.id)
        finally:
            auth.CURRENT.reset(token)

    async def play(self, scope, receive, send, uid):
        """Só escritas de jogo aceitas contam. Ler a tela, conversar e gerar links não são jogadas."""
        path = scope["path"]
        if (scope["method"] not in ("POST", "PATCH", "PUT", "DELETE") or path == "/api/pet/view-link"
                or not (path == "/api/pet" or path.startswith("/api/pet/"))):
            return await self.app(scope, receive, send)

        async def track(message):
            if message["type"] == "http.response.start" and 200 <= message["status"] < 300:
                # Uma falha de medição não pode fazer o cliente repetir uma compra já concluída.
                with contextlib.suppress(sqlite3.Error):
                    await run_in_threadpool(self._lookup, petshowcase.record_action, uid, time.time())
            await send(message)

        await self.app(scope, receive, track)

    async def looking(self, scope, receive, send, path: str, looker: auth.Viewer):
        """Um link de consulta: só ler, e só o que o escopo do bichinho já deixa ler."""
        if scope["method"] not in ("GET", "HEAD"):
            return await JSONResponse({"detail": "Este é um link de consulta: dá para ver, não para agir."},
                                      403)(scope, receive, send)
        if path != "/api/meta" and not auth.token_allows("bichinho", path):
            return await JSONResponse({"detail": "O link de consulta não alcança esta parte."}, 403)(scope, receive, send)
        token = auth.CURRENT.set(looker)
        try:
            await self.app(scope, receive, send)
        finally:
            auth.CURRENT.reset(token)

    async def with_token(self, scope, receive, send, path: str, headers: dict):
        """Um programa agindo pela pessoa: só nas rotas do escopo do token, e só na conta dela."""
        found = await run_in_threadpool(self._lookup, auth.token_viewer, headers["authorization"][7:].strip())
        if found is None:
            return await JSONResponse({"detail": "Token inválido, vencido ou revogado. Crie outro no Perfil."},
                                      401)(scope, receive, send)
        user, scope_name = found.user, found.scope
        if identify := scope.get("observer_identify"):
            identify(user.id, "token")
        if not auth.token_allows(scope_name, path):
            return await JSONResponse({"detail": f"Este token é do escopo {scope_name} e não alcança {path}."},
                                      403)(scope, receive, send)
        view = headers.get("x-cardline-owner", "")
        if view and view != str(user.id):
            return await JSONResponse({"detail": "Um token age só na conta de quem o criou."}, 403)(scope, receive, send)
        if agent := headers.get(auth.AGENT_HEADER.lower()):
            try:
                await run_in_threadpool(self._lookup, auth.declare_agent, headers["authorization"][7:].strip(), agent)
            except ValueError as e:
                return await JSONResponse({"detail": str(e)}, 400)(scope, receive, send)
        token = auth.CURRENT.set(found)
        acting = auth.API_ACTION.set(scope["method"] not in ("GET", "HEAD"))
        try:
            await self.play(scope, receive, send, user.id)
        finally:
            auth.API_ACTION.reset(acting)
            auth.CURRENT.reset(token)


class CacheRules:
    """Cache-Control de cada resposta, para o navegador e para quem está na frente (o Cloudflare guarda vídeos e
    imagens por padrão): os arquivos com dono nunca ficam num cache compartilhado, a API não fica em cache nenhum e
    a página revalida a cada abertura, então uma atualização aparece na hora.

    O CSS e o JS pedidos com a versão atual (`/app.js?v=…`, de `page_html`) nunca mudam naquele endereço: ficam
    guardados por um ano, no Cloudflare e no celular. No plano grátis, o Cloudflare às vezes atende o Brasil pelos EUA
    ou pela Europa, e revalidar cada arquivo era uma ida e volta até o PC de casa a cada abertura."""

    def __init__(self, app):
        self.app = app

    @staticmethod
    def rule(path: str, query: str = "") -> str | None:
        name = path.lstrip("/")
        if name in ASSETS and urllib.parse.parse_qs(query).get("v") == [asset_version(name)]:
            return "public, max-age=31536000, immutable"  # uma versão velha ou inventada não fica guardada
        if path.startswith(("/brand/", "/landing/", "/fontes/")) or path in ICONS:
            return "public, max-age=86400"  # a marca, os ícones, as fontes e o cenário da entrada mudam muito raramente: um dia de atraso serve
        if path.startswith("/api/") or path in ("/retomar", "/olhar"):
            return "no-store"
        if path == "/":
            return "private, no-cache"  # a raiz leva quem entrou para o endereço dele: nunca num cache compartilhado
        if path.startswith(("/runs/", "/logos/")):
            return "private, no-cache"
        if path.startswith(("/media/", "/guardados/")):
            return "private, max-age=604800"  # a mídia de um exemplar não muda (outra foto é outro arquivo)"
        if path.startswith(("/img/", "/set-icons/", "/vozes/", "/fotos/", "/lacrados/", "/musicas/")):
            return None  # catálogo público e fotos de perfil (o nome muda a cada foto): o cache comum serve
        return "no-cache"  # a página: index.html, app.js, app.css

    async def __call__(self, scope, receive, send):
        rule = self.rule(scope.get("path", ""), scope.get("query_string", b"").decode("latin-1")) if scope["type"] == "http" else None
        if rule is None:
            return await self.app(scope, receive, send)

        async def send_with_rule(message):
            if message["type"] == "http.response.start":
                headers = [(k, v) for k, v in message.get("headers", []) if k.lower() != b"cache-control"]
                message = {**message, "headers": [*headers, (b"cache-control", rule.encode())]}
            await send(message)

        await self.app(scope, receive, send_with_rule)


class CanonicalHost:
    """Quem chega pelo Cloudflare vai sempre para https e para o endereço público (`public_url`; sem ele, o domínio
    sem "www."): a sessão fica num endereço só, e um domínio antigo ou digitado errado leva para o certo. O acesso
    direto, pela rede de casa, não muda."""

    def __init__(self, app, settings: Settings | None = None):
        self.app = app
        public = settings.public_url if settings else ""
        self.canonical = urllib.parse.urlparse(public).hostname if public else None
        # o aidlepets também atende as rotas do bichinho que chegam pelo endereço do cardline (a regra do túnel): elas ficam
        # onde chegaram, porque os bots não seguem o redirecionamento
        self.pets_any_host = bool(settings) and settings.site == "aidlepets"

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        headers = {k.decode("latin-1").lower(): v.decode("latin-1") for k, v in scope["headers"]}
        visitor, host = headers.get("cf-visitor", ""), headers.get("host", "")
        insecure = '"http"' in visitor.replace(" ", "")
        target_host = self.canonical or host.removeprefix("www.")
        if self.pets_any_host and not insecure and PET_ROUTES.fullmatch(scope.get("path", "")):
            target_host = host
        if visitor and (insecure or host != target_host):
            query = scope.get("query_string", b"").decode("latin-1")
            target = f"https://{target_host}{scope.get('path', '/')}{'?' + query if query else ''}"
            return await RedirectResponse(target, 308)(scope, receive, send)
        await self.app(scope, receive, send)


# as rotas do bichinho: as que o túnel do Cloudflare manda para o aidlepets quando chegam pelo endereço do cardline (os bots
# jogam por lá). São as do escopo `bichinho` dos tokens (`auth.TOKEN_SCOPES`), menos os avisos do sino, que são das duas
# páginas. A regra do túnel (`deploy/cloudflared.yml`) usa a mesma expressão
PET_ROUTES = re.compile(r"/api/(pet(/.*)?|pet-chat(/.*)?|ideas(/.*)?|bots/estado)")


class _NoPush:
    """O envio dos avisos no ensaio da virada: o aviso fica no sino, e nada vai para o celular."""

    def wake(self) -> None:
        return None


def create_app(settings: Settings) -> FastAPI:
    pet_mod.ART_DIR = settings.images_dir  # a cor da arte das cartas de origem dos bichinhos
    # o ensaio da virada (`cardline serve --ensaio`, numa cópia do banco): sem a agenda e sem mandar avisos para os celulares,
    # porque a cópia leva as inscrições de verdade e as rodadas contariam duas vezes
    push_job = _NoPush() if settings.rehearsal else push.PushJob(settings)
    trial = observation.Trial(settings.data_dir)

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        petsessions.refresh(con())  # as sessões de chefão do painel (a agenda dos chefões as lê da memória)
        stop = threading.Event()
        if not settings.rehearsal:  # no ensaio da virada, sem a agenda
            threading.Thread(target=agenda, args=(stop,), name="aidlepets-agenda", daemon=True).start()
        done = asyncio.Event()
        if not settings.rehearsal:
            trial.start()
        task = asyncio.create_task(trial.drain(done))
        try:
            yield
        finally:
            stop.set()
            done.set()
            await task

    # sem o /openapi.json e o /docs automáticos: eles mostravam a todos as rotas do administrador; o contrato das
    # automações é o recortado, em /api/pet/openapi (petopenapi)
    app = FastAPI(title="aidlepets", lifespan=lifespan, openapi_url=None, docs_url=None, redoc_url=None)
    app.add_middleware(AuthGate, settings=settings)
    app.add_middleware(observation.Observe, trial=trial)
    app.add_middleware(CacheRules)  # por fora: vale também para as recusas do porteiro
    app.add_middleware(CanonicalHost, settings=settings)

    def con():
        return db.connect(settings.db_path)

    # --- quem está usando: o porteiro (AuthGate) diz quem é e de quem são os dados mostrados ---

    def viewer() -> auth.Viewer:
        v = auth.CURRENT.get()
        if v is None:
            raise HTTPException(401, "Entre com a sua conta do Google.")
        return v

    def me() -> int:
        """Quem usa a página: é em nome dele que tudo é criado e alterado."""
        return viewer().user.id

    def owner() -> int:
        """De quem são os dados mostrados: os dele, ou os de quem compartilhou (só leitura)."""
        return viewer().owner

    def require_admin(what: str = "mexe no catálogo de sets") -> None:
        if not auth.is_admin(con(), settings, viewer().user):
            raise HTTPException(403, f"Só o administrador {what}.")

    # --- API -----------------------------------------------------------------------------------

    @app.get("/api/meta")
    def meta():
        """O que a página precisa saber do site: qual é (o aidlepets) e os jogos de cartas de onde os bichinhos nascem."""
        return {
            "site": "aidlepets", "pets_url": "",
            "games": [{"key": g.key, "name": g.name, "short": g.short} for g in games.GAMES.values()],
        }

    def person(c, user_id: int) -> dict:
        u = auth.get_user(c, user_id)  # o nome e o endereço, nunca o e-mail
        return {"id": user_id, "handle": u.handle, "name": u.name, "picture": u.picture} if u else {"id": user_id}

    def share_list(c, owner_id: int) -> list[dict]:
        """Com quem você compartilha: o e-mail digitado, ou a conta da negociação (o nome e o endereço)."""
        return [{"user": person(c, x["user"])} if "user" in x else x for x in auth.shares(c, owner_id)]

    @app.get("/api/push")
    def push_info():
        """A chave pública do cardline (para o navegador se inscrever) e quantos aparelhos recebem os avisos."""
        return {"key": push.public_key(settings), "devices": push.devices(con(), me())}

    @app.post("/api/push")
    def push_subscribe(body: PushBody, request: Request):
        """Este aparelho passa a receber os avisos com o cardline fechado (Web Push)."""
        if not body.keys.get("p256dh") or not body.keys.get("auth"):
            raise HTTPException(400, "Inscrição de push sem as chaves do aparelho.")
        try:
            push.subscribe(con(), me(), body.endpoint, body.keys["p256dh"], body.keys["auth"], request.headers.get("user-agent"))
        except ValueError as e:
            raise HTTPException(400, str(e)) from e
        return {"devices": push.devices(con(), me())}

    @app.post("/api/push/remove")
    def push_unsubscribe(body: PushBody):
        push.unsubscribe(con(), me(), body.endpoint)
        return {"devices": push.devices(con(), me())}

    @app.post("/api/push/test")
    def push_test():
        """Um aviso de teste para os aparelhos da conta."""
        user = viewer().user
        if settings.rehearsal:
            raise HTTPException(409, "No ensaio da virada, os avisos não vão para o celular.")
        sent = push.send_test(settings, con(), user.id, user.handle)
        if not sent:
            raise HTTPException(502, "O aviso de teste não saiu: desative e ative de novo as notificações neste aparelho.")
        return {"sent": sent}

    @app.get("/api/notifications")
    def notifications_list():
        """Os avisos de quem entrou (pipeline que terminou, mudança numa negociação) e quantos não foram lidos."""
        c = con()
        return {"unread": notify.unread(c, me()), "items": notify.of(c, me())}

    @app.post("/api/notifications/read")
    def notifications_read():
        notify.mark_read(con(), me())
        return {"unread": 0}

    # --- o Início: seguir, o feed e os rankings ---

    # --- o bichinho (pet.py) ---

    def pet_call(fn, *args):
        """As regras do bichinho falam por exceção: o que falta fazer (400), o que não existe para quem pede (404) e o
        limite do dia (429). A rota vira a origem do que o bichinho ganha e gasta (`petmetrics.source`) e o uso do dia."""
        mod = fn.__module__.rsplit(".", 1)[-1]
        name = fn.__name__.lstrip("_") if mod == "pet" else f"{mod.removeprefix('pet')}.{fn.__name__.lstrip('_')}"  # "act", "defense.view"
        if name == "act" and len(args) > 2 and isinstance(args[2], str):
            name = f"act:{args[2]}"  # o cuidado, a compra, a ida: a ação que a página mandou
        petmetrics.set_source(name)
        who = args[1] if len(args) > 1 else None
        uid = who if isinstance(who, int) else getattr(who, "id", None)
        if uid:
            petmetrics.visit(uid, name)
        try:
            try:
                return fn(*args)
            except Exception:
                # Uma ação pode gravar antes do bloco que salva a ficha. O traceback retém a conexão.
                if args and isinstance(args[0], sqlite3.Connection) and args[0].in_transaction:
                    args[0].rollback()
                raise
        except ValueError as e:
            raise HTTPException(400, str(e)) from e
        except LookupError as e:
            raise HTTPException(404, str(e)) from e
        except pet_mod.Limit as e:
            raise HTTPException(429, str(e)) from e

    @app.get("/api/pet")
    def pet_view():
        """O bichinho da conta mostrada. Na do próprio dono, a leitura passa para ele as pipelines que terminaram."""
        who = viewer().user
        petmetrics.set_source("ver")
        if who.id:
            petmetrics.visit(who.id, "ver")
        screen = pet_mod.view(con(), owner(), who)
        if expires := viewer().token_expires_at:
            remaining = expires - datetime.now(timezone.utc)
            screen["token_expiry"] = {"expires_at": expires.isoformat(), "guest": who.guest,
                                      "days_left": max(0, math.ceil(remaining / timedelta(days=1)))}
        return screen

    @app.get(petopenapi.PATH)
    def pet_openapi():
        """O contrato das automações do bichinho (OpenAPI 3.1): as rotas que o token do escopo alcança, o que cada uma
        faz e quando usar, o catálogo das ações e os números do boletim."""
        return petopenapi.spec(app)

    @app.get(petmanual.PATH)
    def pet_manual(formato: str = "json"):
        """O manual do jogador do bichinho, por seção (o texto em Markdown e em HTML, e o que um programa precisa saber).
        Com `formato=md`, o manual inteiro em Markdown. A página mostra em Mais → Manual."""
        if formato == "md":
            return Response(petmanual.markdown(), media_type="text/markdown; charset=utf-8")
        if formato != "json":
            raise HTTPException(400, "Use formato=json ou formato=md.")
        return petmanual.data()

    @app.post("/api/pet", status_code=201)
    def pet_hatch(body: PetBody):
        """O gacha: o aidlepets escolhe as cartas da pipeline e elas viram um monstrinho (com um ativo, ele vai para a
        reserva). Devolve a tela e, em `result`, o que saiu (as cartas, a raridade, as estrelas, o brilho e o desenho da
        revelação)."""
        c = con()
        result = pet_call(pet_mod.derive, c, me(), body.run_id, None, body.name)
        return pet_mod.view(c, me(), viewer().user) | {"result": result}

    @app.post("/api/pet/eggs/open", status_code=201)
    def pet_egg_open(body: PetEggOpen):
        """A chocadeira do rancho: abre um ovo guardado. Devolve a tela e, em `result`, o que nasceu (como o gacha da
        pipeline: a raridade, as estrelas, o brilho e o desenho da revelação) e de onde o ovo veio."""
        c = con()
        result = pet_call(pet_mod.open_egg, c, me(), body.egg_id, body.name)
        return pet_mod.view(c, me(), viewer().user) | {"result": result}

    @app.post("/api/pet/eggs/name")
    def pet_egg_name(body: PetEggName):
        """O nome do bichinho que acabou de nascer na reserva (a chocadeira e a fusão: o nome vem depois da revelação)."""
        c = con()
        pet_call(pet_mod.rename_reserve, c, me(), body.pet_id, body.name)
        return pet_mod.view(c, me(), viewer().user)

    @app.post("/api/pet/swap")
    def pet_swap(body: PetSwap):
        """Troca de lugar: o monstrinho vira o ativo, e o ativo fica no lugar dele (a reserva, a vaga do rancho ou a Arena).
        A primeira troca de cada um no dia é grátis; depois, `cost` precisa ser o `swap_cost` da hora (409 se mudou)."""
        c = con()
        try:
            done = pet_call(pet_mod.swap, c, me(), body.pet_id, None, body.cost)
        except pet_mod.PriceChanged as e:
            raise HTTPException(409, str(e)) from e
        return pet_mod.view(c, me(), viewer().user) | {"swap": done}

    @app.post("/api/pet/release")
    def pet_release(body: PetPick):
        """A despedida de um monstrinho da reserva (ou do rancho): ele vai para o salão e deixa cristais pelo que viveu."""
        c = con()
        crystals = pet_call(pet_mod.release, c, me(), body.pet_id)
        return pet_mod.view(c, me(), viewer().user) | {"result": {"crystals": crystals}}

    @app.post("/api/pet/fuse", status_code=201)
    def pet_fuse(body: PetFuse):
        """A fusão: dois do salão (ou da reserva) viram um ovo, por fragmentos de chefões."""
        c = con()
        res = pet_call(petlegacy.fuse, c, me(), body.a, body.b, body.name)
        return pet_mod.view(c, me(), viewer().user) | {"result": res}

    @app.patch("/api/pet")
    def pet_rename(body: PetPatch):
        c = con()
        pet_call(pet_mod.rename, c, me(), body.name)
        return pet_mod.view(c, me(), viewer().user)

    @app.post("/api/pet/act")
    def pet_act(body: PetAct):
        """Um cuidado (comer, carinho, bronca, brincar, descansar, acordar), uma ida a um lugar ou uma compra na loja.
        Devolve a tela de novo, com o que aconteceu em `result`."""
        with contextlib.closing(con()) as c:
            result = pet_call(pet_mod.act, c, me(), body.action, body.arg)
            return pet_mod.view(c, me(), viewer().user) | {"result": result}

    @app.post("/api/pet/train")
    def pet_train(body: PetTrain):
        """Manda treinar. Se ele obedece, `result.game` traz o mini jogo, que a página joga e termina em
        `/api/pet/train/finish`; se teima, acabou."""
        c = con()
        result = pet_call(pet_mod.train, c, me(), body.stat, body.solo)
        return pet_mod.view(c, me(), viewer().user) | {"result": result}

    @app.post("/api/pet/spar")
    def pet_spar(body: PetSpar):
        """Validar o ataque ou a defesa com o treinador do campo: a rodada é simulada na hora (não gasta nem rende nada)
        e volta em `result`, com a reprise e a medida de segundo em segundo."""
        c = con()
        result = pet_call(pet_mod.spar, c, me(), body.mode)
        return pet_mod.view(c, me(), viewer().user) | {"result": result}

    @app.post("/api/pet/train/finish")
    def pet_train_finish(body: PetTrainEnd):
        """O fim do mini jogo: a nota decide o quanto a força sobe e o que a rede dele aprende."""
        c = con()
        result = pet_call(pet_mod.train_finish, c, me(), body.token, body.score)
        return pet_mod.view(c, me(), viewer().user) | {"result": result}

    @app.post("/api/pet/retire")
    def pet_retire():
        """A despedida do ativo: ele vai para o salão e deixa os cristais, a linhagem e a herança para o próximo."""
        c = con()
        pet_call(pet_mod.retire, c, me())
        return pet_mod.view(c, me(), viewer().user)

    @app.get(petshowcase.PATH)
    def pet_showcase():
        """A vitrine pública mostra o bichinho, sem identificar a pessoa."""
        return petshowcase.view(con(), str(settings.db_path))

    @app.get("/api/pet/indicacao")
    def pet_referral():
        """A indicação da conta de quem entrou: o link (para pessoas e para agentes), os presentes de cada passo, quantas contas
        vieram pelo link e os presentes esperando. Abrir é a ação `presente_indicacao`."""
        if viewer().readonly:
            raise HTTPException(403, "A indicação é de cada conta: entre na sua.")
        return petreferral.summary(con(), me(), settings.public_url or "https://aidlepets.com")

    @app.get("/api/pet/defense")
    def pet_defense(reprise: str | None = Query(None, max_length=40, pattern=r"^chefao:-?\d+$")):
        """A defesa de onde o bichinho de quem entrou está: o nível, o time, o que rendeu e a rodada de agora. Com `reprise`
        (a luta do chamado, `chefao:<slot>`), a luta dele do começo se ele caiu antes de a página pedir."""
        return pet_call(pet_defense_mod.view, con(), viewer().user, time.time(), reprise)

    @app.get("/api/pet/changelog", response_model=list[PetChangelogEntry])
    def pet_changelog():
        """As notas de publicação de Mais → Changelog, da mais recente à mais antiga."""
        return json.loads((WEB / "bichinho-changelog.json").read_text(encoding="utf-8"))

    @app.get("/api/pet-chat", response_model=PetChatHistory, response_model_exclude_none=True)
    def pet_chat(after: int | None = Query(None, ge=0, lt=2**63), before: int | None = Query(None, ge=1, lt=2**63),
                 limit: int | None = Query(None, ge=1, le=petchat.HISTORY), sprite: bool | None = None,
                 read_id: int | None = Query(None, ge=0, lt=2**63)):
        """O histórico recente do chat geral, lido com a sessão ou o token. O token lê pouco e sem os retratos."""
        v = viewer()
        token = v.scope is not None
        with contextlib.closing(con()) as c:
            admin = not token and auth.is_admin(c, settings, v.user)
            return petchat.recent(c, v.user.id, admin, after=after, before=before, read_id=read_id,
                                  limit=limit or (petchat.TOKEN_HISTORY if token else petchat.HISTORY),
                                  sprites=not token if sprite is None else sprite)

    @app.get("/api/pet-chat/mentions", response_model=PetChatSuggestions, response_model_exclude_none=True)
    def pet_chat_mentions(q: str = ""):
        """Sugere bichinhos, lugares, chefões ou peças da conta pelo prefixo da menção."""
        if not q or q[0] not in "@#!%" or len(q) > 60:
            return {"mentions": []}
        with contextlib.closing(con()) as c:
            return {"mentions": petchat.suggest(c, q, me())}

    @app.get("/api/pet-chat/{message_id}/items/{item_id}", response_model=PetChatItem, response_model_exclude_none=True)
    def pet_chat_item(message_id: int, item_id: int):
        """A ficha atual de uma peça que ainda está disponível na mensagem que a compartilhou."""
        try:
            with contextlib.closing(con()) as c:
                return petchat.shared_item(c, message_id, item_id)
        except LookupError as e:
            raise HTTPException(404, str(e)) from e

    @app.post("/api/pet-chat", status_code=201, response_model=PetChatSent)
    def pet_chat_send(body: PetChatBody):
        """Publica uma mensagem no chat geral em nome de quem entrou."""
        try:
            with contextlib.closing(con()) as c:
                message_id = petchat.send(c, me(), body.text)
        except ValueError as e:
            raise HTTPException(400, str(e)) from e
        except PermissionError as e:
            raise HTTPException(429, str(e)) from e
        return {"sent": True, "id": message_id}

    @app.delete("/api/pet-chat/{message_id}")
    def pet_chat_remove(message_id: int) -> dict[str, bool]:
        """Apaga a mensagem de quem escreveu ou pela moderação."""
        v = viewer()
        try:
            with contextlib.closing(con()) as c:
                admin = v.scope is None and auth.is_admin(c, settings, v.user)
                petchat.remove(c, message_id, v.user.id, admin)
        except LookupError as e:
            raise HTTPException(404, str(e)) from e
        except PermissionError as e:
            raise HTTPException(403, str(e)) from e
        return {"deleted": True}

    @app.get("/api/pet/ao-vivo")
    async def pet_live_stream(request: Request, lugar: str | None = None):
        """A luta ao vivo do lugar onde o bichinho de quem entrou está, por SSE (`text/event-stream`): um evento `luta` a cada
        mudança (uma ação ao vivo, uma rodada que fechou, a mudança de lugar), com a versão, e a página busca a defesa de
        novo (`GET /api/pet/defense`). Um evento `cena` quando outro bichinho do lugar cuidou, treinou, vestiu ou aprendeu
        um talento: a página busca o bichinho de novo (`GET /api/pet`) e toca a animação dele (`scene.others[].shown`). Com `lugar=arena`, a Arena (o ciclo de agora, onde pode lutar um morador): a página
        busca o ciclo de novo (`GET /api/pet/battles/{id}`). Fecha sozinho depois de `LIVE_STREAM` segundos (o navegador volta
        sozinho) e manda um comentário a cada `LIVE_BEAT`: o Cloudflare corta a conexão parada em 100 s."""
        uid = me()

        def where() -> str | None:
            if lugar == pet_mod.ARENA:
                return lugar
            with contextlib.closing(con()) as c:
                with c:
                    petrupture_live.advance(c, time.time())
                petrupture.drive(c, time.time())
                r = pet_mod.active(c, uid)
                return r["place"] if r else None

        def settle(place: str) -> None:
            c = con()
            try:
                pet_live_mod.settle(c, place, time.time())
            finally:
                c.close()

        async def events():
            start = beat = looked = time.monotonic()
            place, last, seen, rupture = await run_in_threadpool(where), None, None, None
            yield "retry: 3000\n\n"
            while time.monotonic() - start < LIVE_STREAM:
                if await request.is_disconnected():
                    return
                now_m = time.monotonic()
                if now_m - looked > LIVE_PLACE:  # ele pode ter mudado de lugar
                    place, looked = await run_in_threadpool(where), now_m
                if pet_live_mod.due(place, time.time()):  # o chefão caiu agora: a rodada fecha na queda, e a versão sobe
                    await run_in_threadpool(settle, place)
                ver = (place, pet_live_mod.version(place) if place else 0)
                scene = (place, pet_mod.scene_version(place))  # alguém do lugar cuidou, treinou ou vestiu: a cena mostra a animação
                if ver != last:
                    last, beat = ver, now_m
                    yield f"event: luta\ndata: {json.dumps({'place': place, 'ver': ver[1]})}\n\n"
                rupture_ver = pet_live_mod.version(petrupture.KIND)
                if rupture != rupture_ver and lugar != pet_mod.ARENA:
                    rupture, beat = rupture_ver, now_m
                    yield f"event: ruptura\ndata: {rupture}\n\n"
                if scene != seen and lugar != pet_mod.ARENA:
                    seen, beat = scene, now_m
                    yield f"event: cena\ndata: {json.dumps({'place': place, 'ver': scene[1]})}\n\n"
                elif now_m - beat > LIVE_BEAT:
                    beat = now_m
                    yield ": ping\n\n"
                await asyncio.sleep(LIVE_TICK)

        return StreamingResponse(events(), media_type="text/event-stream", headers={"X-Accel-Buffering": "no"})

    @app.post("/api/pet/defense/post")
    def pet_defense_post(body: PetPost):
        """Arruma o time na defesa de onde o bichinho de quem entrou está: leva `pet` (sem ele, o próprio) para o posto
        `slot`, e quem estava lá troca de lugar com ele. Só nos lugares com posto (o caminho e o Forte). Devolve a defesa
        de novo, com o time arrumado, e o que mudou em `result`."""
        c, now = con(), time.time()
        result = pet_call(pet_defense_mod.set_post, c, me(), body.pet, body.slot, now)
        return pet_call(pet_defense_mod.view, c, viewer().user, now) | {"result": result}

    @app.post("/api/pet/defense/intent")
    def pet_defense_intent(body: PetIntentComplete):
        """Conclui a interação que a defesa sorteou para este intervalo da Praça."""
        return {"result": pet_call(pet_intent_mod.complete, con(), viewer().user, body.round, time.time())}

    @app.post("/api/pet/defense/claim")
    def pet_defense_claim(body: PetMilestone):
        """Resgata a peça lendária de um nível vencido na defesa da conta."""
        return pet_call(pet_defense_mod.claim_milestone, con(), me(), body.place, body.level, time.time())

    @app.post("/api/pet/chests/open")
    def pet_chest_open(body: PetChest):
        """Abre os baús do lugar (o caixote da defesa e as arcas dos chefões): devolve o que cada um tinha. O prêmio já
        estava no bolso; abrir só mostra e tira o baú do chão."""
        return {"chests": pet_chest_mod.open_place(con(), me(), body.place, time.time(), body.chest_id)}

    @app.get("/api/pet/lair")
    def pet_lair():
        """O covil dos chefões: a mecânica da semana e, de cada chefão, o grau aberto, os vencidos, os chamados, o chefão no campo e a relíquia."""
        c = con()
        found = pet_mod._living(c, me(), time.time())
        return pet_call(pet_lair_mod.view, c, me(), found[1]["place"] if found else "", time.time())

    @app.post("/api/pet/eventos/escalar")
    def pet_event_lineup(body: PetEventLineup):
        """Reserva ou cancela a ida do ativo à luta escolhida na agenda."""
        c, now = con(), time.time()
        message = pet_call(pet_agenda_mod.lineup, c, me(), body.event, body.on, now)
        return {"message": message, "agenda": pet_agenda_mod.view(c, now, viewer().user)}

    @app.get("/api/pet/eventos/passados")
    def pet_events_past():
        """O que acabou nos últimos sete dias, com o placar de cada luta, a parte e o prêmio da conta. Só leitura."""
        return pet_agenda_mod.past_items(con(), time.time(), viewer().user)

    @app.get("/api/pet/eventos")
    def pet_events_agenda():
        """A agenda dos eventos, a mesma para todo mundo (com a sessão ou o token): o que está acontecendo agora (o chefão de
        evento, a Trombeta, a Reunião dos Filhos, a Noite da Arena e os chefões chamados no covil, com a vida e quem chamou) e o
        que vem nos próximos sete dias, com o lugar de cada um. As sessões do painel do administrador vêm com `experimental` e a
        potência."""
        c, now, who = con(), time.time(), viewer().user
        with c:
            petrupture_live.advance(c, now)
        petrupture.drive(c, now)
        petrupture.settle_ready(c, now, who.id)
        return pet_agenda_mod.view(c, now, who)

    @app.post("/api/pet/ruptura/segurar")
    def pet_rupture_hold(body: PetRuptureHold):
        """Vota para adiar em 100 s a última leva da frente."""
        c, now, uid = con(), time.time(), me()
        with c:
            message = pet_call(petrupture_live.hold, c, uid, body.place, now)
        return {"message": message, "rupture": petrupture.view(c, uid, now)}

    @app.post("/api/pet/ruptura/escalar")
    def pet_rupture_lineup(body: PetRuptureLineup):
        """Salva a ordem das frentes para o ativo da conta (a lista vazia tira a escalação)."""
        c, now, uid = con(), time.time(), me()
        with c:
            petrupture_live.advance(c, now)
            message = pet_call(petrupture.lineup, c, uid, body.order, now)
        return {"message": message, "rupture": petrupture.view(c, uid, now)}

    @app.post("/api/pet/lair")
    def pet_lair_fight(body: PetLair):
        """Chama o chefão do lugar onde o seu está, no grau escolhido: ele chega no campo e fica uma hora; devolve a tela de novo."""
        c = con()
        result = pet_call(pet_lair_mod.summon, c, viewer().user, body.place, body.tier, time.time(), body.use_cake, body.only_new)
        return pet_mod.view(c, me(), viewer().user) | {"result": result}

    @app.post("/api/pet/reuniao/foco")
    def pet_reunion_focus(body: PetFocus):
        """Escolhe em quem os bichinhos da conta batem na Reunião dos Filhos (a de agora ou a próxima); devolve a tela de novo."""
        c = con()
        pet_mod.view(c, me(), viewer().user)  # a luta anda até agora antes da troca: o alvo novo vale só daqui em diante
        pet_call(pet_reunion_mod.set_focus, c, me(), body.focus, time.time())
        return pet_mod.view(c, me(), viewer().user)

    @app.post("/api/pet/reuniao/escalar")
    def pet_reunion_lineup(body: PetReunionLineup):
        """Escala o ativo na Reunião dos Filhos anunciada ou na de agora (`on: true`), ou tira a escalação (`on: false`): na hora
        do começo, ele vai sozinho para o lugar dela. Devolve a tela de novo, com o `result`."""
        c = con()
        text = pet_call(pet_reunion_mod.lineup, c, me(), body.on, time.time())
        return pet_mod.view(c, me(), viewer().user) | {"result": {"text": text, "pose": "happy"}}

    @app.post("/api/pet/reuniao/comando")
    def pet_reunion_command(body: PetFocus):
        c = con()
        result = pet_call(pet_live_mod.set_command, c, me(), body.focus, time.time())
        return pet_mod.view(c, me(), viewer().user) | {"result": result}

    @app.post("/api/pet/reuniao/oferenda")
    def pet_reunion_offering():
        """Oferece as doze relíquias de chefão com todas as estrelas à Reunião dos Filhos de agora (ou à próxima, com o selo
        no mapa): só com a oferenda a Rainha das Doze desce depois dos três. Uma por Reunião (a primeira vale); as relíquias
        só vão se ela cair. Devolve a tela de novo, com o `result`."""
        c = con()
        result = pet_call(pet_reunion_mod.offer, c, viewer().user, time.time())
        return pet_mod.view(c, me(), viewer().user) | {"result": result}

    @app.get("/api/pet/gear")
    def pet_gear():
        """O baú de equipamentos de quem entrou (vestir, forjar e desmontar vão pelo `/api/pet/act`)."""
        return pet_call(pet_mod.chest, con(), me())

    @app.post("/api/pet/gear/regra")
    def pet_scrap_rule(body: PetScrapRule):
        """A regra do desmanche do baú, a mesma do seletor em massa e do automático: a prévia ou, com `save`, a gravação."""
        return pet_call(pet_scrap_mod.change, con(), me(), body.model_dump(exclude={"save"}), body.save)

    @app.get("/api/pet/talentos/valor")
    def pet_talent_values():
        """O valor de verdade de cada talento do bichinho ativo de quem entrou: os números da Ficha sem os graus dele e com eles
        (`now`) e com o próximo grau (`next`), depois das faixas e da potência da arena. O texto do talento diz o que ele promete;
        isto diz o que muda na luta. Só leitura."""
        return pet_call(pet_mod.talent_values, con(), me())

    @app.get("/api/pet/comportamento")
    def pet_behavior(pet: int | None = None):
        """O comportamento do bichinho ativo de quem entrou (ou, com `pet`, de outro da conta): o que pesa nas decisões em cada
        lugar, a sonda da rede (o gêmeo neutro, a natureza e o agora), as decisões de luta e o ensino dos últimos dias. Só
        leitura."""
        return pet_call(pet_mod.behavior, con(), me(), pet)

    @app.post("/api/pet/momento")
    def pet_moment(body: PetMoment):
        """Responde ao Momento Formador aberto: vale uma vez e não tem volta. A resposta move os eixos de Quem ele é e deixa
        uma Marca. Sem resposta em três dias, ele decide sozinho. Devolve a tela de novo, com o que ficou em `result`."""
        c = con()
        result = pet_call(pet_mod.moment, c, me(), body.choice, body.pet)
        return pet_mod.view(c, me(), viewer().user) | {"result": result}

    @app.post("/api/pet/ensinar")
    def pet_teach(body: PetTeach):
        """O ensino pela reprise: o elogio ou a bronca numa jogada de uma luta das últimas 48 horas (até 3 por dia, uma vez
        por jogada, e cada vez menos na mesma situação). Entra no rascunho do dia e firma quando ele dorme. Devolve a tela
        de novo, com o que ficou em `result`."""
        c = con()
        result = pet_call(pet_mod.teach, c, me(), body.fight, body.move, body.verdict, body.pet)
        return pet_mod.view(c, me(), viewer().user) | {"result": result}

    @app.post("/api/pet/juramento")
    def pet_oath(body: PetOath):
        """O Juramento do adulto: uma vez e sem volta. Muda o que ele valoriza e, com isso, o jeito dele na luta e fora dela.
        Devolve a tela de novo, com o que ficou em `result`."""
        c = con()
        result = pet_call(pet_mod.oath, c, me(), body.oath, body.pet)
        return pet_mod.view(c, me(), viewer().user) | {"result": result}

    @app.post("/api/pet/view-link", status_code=201, response_model=ViewLink)
    def pet_view_link(body: ViewLinkBody | None = None):
        """Um link que abre a página desta conta só para ver, sem agir, e vence sozinho. Para quem precisa olhar a cena."""
        v = viewer()
        if v.token_id is None:
            raise HTTPException(403, "O link de consulta se pede com o token de acesso.")
        try:
            with contextlib.closing(con()) as c:
                secret, expires = auth.new_view_link(c, v.user.id, v.token_id, v.token_expires_at,
                                                     (body or ViewLinkBody()).expires_at)
        except ValueError as e:
            raise HTTPException(400, str(e)) from e
        base = (settings.public_url or "https://aidlepets.com").rstrip("/")
        return {"view_url": f"{base}/olhar#{secret}", "expires_at": expires.isoformat()}

    @app.get("/api/pet/looks")
    def pet_looks():
        """A vitrine do visual do bichinho de quem entrou (comprar, usar e tirar vão pelo `/api/pet/act`, com `estilo`)."""
        return pet_call(pet_mod.wardrobe, con(), me())

    @app.get("/api/pet/chamado")
    def pet_call_preview(pets: str | None = None, defense: bool = False, ranch: bool = False):
        """A prévia do chamado de amigos no chefão do evento (só leitura, de quem entrou): quem viria, o que cada um larga, quanto
        ajuda e se o time derruba o chefão. `pets` são os amigos marcados, separados por vírgula (sem ele, os melhores). Com
        `ranch`, a do Berrante do rancho: os moradores da conta no lugar dos amigos."""
        try:
            picks = [int(x) for x in pets.split(",") if x.strip()] if pets is not None else None
        except ValueError:
            raise HTTPException(400, "Os amigos marcados vêm pelo número do bichinho.") from None
        fn = petcall_mod.reinforce_preview if defense else petcall_mod.ranch_preview if ranch else petcall_mod.preview
        return pet_call(fn, con(), me(), None, picks)

    @app.post("/api/pet/chamado")
    def pet_call_go(body: PetCall):
        """Toca o Berrante: chama os amigos marcados, tudo ou nada. Se o que a pessoa viu mudou, responde 409 com a prévia nova e
        não gasta nada."""
        c = con()
        try:
            if body.defense:
                result = pet_call(petcall_mod.reinforce, c, me(), body.pets, body.ver)
            elif body.ranch:
                result = pet_call(petcall_mod.ranch_call, c, me(), body.pets, body.ver, body.understood)
            else:
                result = pet_call(petcall_mod.call, c, me(), body.pets, body.ver, body.understood)
        except petcall_mod.Stale as e:
            raise HTTPException(409, {"message": str(e), "preview": e.preview}) from e
        push_job.wake()  # o aviso dos amigos chamados vai para o celular deles
        return pet_mod.view(c, me(), viewer().user) | {"result": result}

    @app.get("/api/pet/feira")
    def pet_market():
        """A feira de quem entrou: as barracas, o que cada uma vende e o estoque do dia do ferreiro (comprar vai pelo
        `/api/pet/act`, com `comprar`, `estilo` ou `ferreiro`, e só com o bichinho lá)."""
        return pet_call(pet_mod.market, con(), me())

    def who_writes() -> auth.User:
        """A caixa de sugestões é para quem tem conta: quem só olha não manda nem vota."""
        who = viewer().user
        if not who.id:
            raise HTTPException(401, "Entre com a sua conta do Google para mandar sugestões.")
        return who

    @app.get("/api/ideas")
    def ideas_list(order: str = "votos"):
        """A caixa de sugestões do rancho: as ideias de todas as contas, com o voto de quem entrou. O token do escopo
        `bichinho` lê a caixa para não repetir uma ideia que já está lá."""
        c, who = con(), who_writes()
        return ideas_mod.view(c, who, auth.is_admin(c, settings, who), order)

    @app.post("/api/ideas", status_code=201)
    def ideas_send(body: IdeaBody):
        """Manda uma sugestão para a caixa (10 a 400 caracteres, até 5 por dia por conta); devolve a caixa de novo.
        Também é a porta dos agentes de IA, pelo token do escopo `bichinho`."""
        c, who = con(), who_writes()
        pet_call(ideas_mod.create, c, who, body.text)
        return ideas_mod.view(c, who, auth.is_admin(c, settings, who))

    @app.post("/api/ideas/{idea_id}/vote")
    def ideas_vote(idea_id: int, body: IdeaVote):
        c, who = con(), who_writes()
        pet_call(ideas_mod.vote, c, who, idea_id, body.up)
        return ideas_mod.view(c, who, auth.is_admin(c, settings, who))

    @app.patch("/api/ideas/{idea_id}")
    def ideas_decide(idea_id: int, body: IdeaDecision):
        """A decisão da equipe (status e resposta): só o administrador. Quem mandou recebe um aviso."""
        c, who = con(), who_writes()
        require_admin("decide as sugestões")
        pet_call(ideas_mod.decide, c, who, idea_id, body.status, body.reply)
        return ideas_mod.view(c, who, True)

    @app.delete("/api/ideas/{idea_id}")
    def ideas_delete(idea_id: int):
        c, who = con(), who_writes()
        pet_call(ideas_mod.delete, c, who, idea_id, auth.is_admin(c, settings, who))
        return ideas_mod.view(c, who, auth.is_admin(c, settings, who))

    @app.get("/api/pet/ranch")
    def pet_ranch():
        """Os bichinhos das contas que quem entrou pode ver."""
        c, who = con(), viewer().user
        return {"pets": pet_mod.ranch(c, who), "league": pet_league_mod.view(c, who, time.time()) if who.id else None}

    @app.post("/api/pet/{pet_id}/cheer")
    def pet_cheer(pet_id: int):
        pet_call(pet_mod.cheer, con(), viewer().user, pet_id)
        push_job.wake()
        return {"ok": True}

    @app.post("/api/pet/{pet_id}/battle", status_code=201)
    def pet_battle(pet_id: int):
        """Desafia o bichinho de outra conta: a luta é simulada na hora e fica guardada para a reprise."""
        c = con()
        battle_id = pet_call(pet_mod.battle, c, viewer().user, pet_id)
        push_job.wake()
        return pet_mod.battle_json(c, battle_id, viewer().user)

    @app.get("/api/pet/arena/noite")
    def pet_arena_night():
        """O resultado da última Noite da Arena que acabou: o painel de cada conta (o dano dado, o levado, o curado, os
        poderes, os combos, as quedas) e os rankings de quem causou mais dano, quem levou mais e quem curou mais."""
        return pet_call(pet_noite_mod.report, con(), me(), time.time())

    @app.get("/api/pet/trios")
    def pet_trios(last: bool = False):
        """O Torneio dos Trios inteiro: a inscrição (quem pode ir e os quatro robôs), o seu time, o próximo confronto (os três do
        outro time, sem onde cada um começa), os confrontos que já saíram, com a reprise, e a tabela. Só leitura."""
        return pet_call(pet_trios_mod.view, con(), me(), time.time(), last)

    @app.post("/api/pet/trios/time")
    def pet_trios_team(body: PetTrioTeam):
        """Inscreve ou troca o time do Torneio dos Trios, até quinta às 19h30 (a lista vazia tira a inscrição)."""
        c, now = con(), time.time()
        with c:
            message = pet_call(pet_trios_mod.enroll, c, me(), body.slots, now, body.spawns)
        return {"message": message, "trios": pet_trios_mod.view(c, me(), now)}

    @app.post("/api/pet/trios/ordem")
    def pet_trios_order(body: PetTrioOrder):
        """Onde cada um dos três começa na próxima rodada do Torneio dos Trios, até a hora dela."""
        c, now = con(), time.time()
        with c:
            message = pet_call(pet_trios_mod.set_spawns, c, me(), body.spawns, now)
        return {"message": message, "trios": pet_trios_mod.view(c, me(), now)}

    @app.get("/api/pet/reuniao/rainha")
    def pet_queen_result():
        """O desfecho da última Rainha das Doze (uma semana): a colocação, o que cada conta fez e ganhou, a relíquia e o ovo."""
        return pet_call(pet_queen_mod.report, con(), me(), time.time())

    @app.get("/api/pet/battles/{battle_id}")
    def pet_battle_view(battle_id: int):
        return pet_call(pet_mod.battle_json, con(), battle_id, viewer().user)

    @app.post("/api/pet/{pet_id}/play")
    def pet_play(pet_id: int):
        """Brincar junto com o bichinho de outra conta (no mesmo lugar, uma vez por dia em cada par)."""
        c = con()
        result = pet_call(pet_mod.play_with, c, viewer().user, pet_id)
        push_job.wake()
        return pet_call(pet_mod.glance, c, viewer().user, pet_id) | {"result": result}

    @app.post("/api/pet/{pet_id}/gift")
    def pet_gift(pet_id: int, body: PetGift):
        """Dar uma comida da sua sacola para o bichinho de outra conta (um presente por dia em cada um)."""
        c = con()
        result = pet_call(pet_mod.gift, c, viewer().user, pet_id, body.item)
        push_job.wake()
        return pet_call(pet_mod.glance, c, viewer().user, pet_id) | {"result": result}

    @app.get("/api/pet/{pet_id}")
    def pet_glance(pet_id: int):
        """O bichinho de outra conta, tocado na cena: o que dá para ver dele e o que o seu pode fazer com ele."""
        return pet_call(pet_mod.glance, con(), viewer().user, pet_id)

    @app.get("/api/bots/estado")
    def bots_state():
        """O sinal das contas de teste: o script delas lê aqui se deve jogar. Qualquer conta logada ou token do escopo
        bichinho lê; só o `pausado`, nada mais."""
        return {"pausado": botsflag.paused(settings.data_dir)}

    @app.put("/api/admin/bots")
    def admin_bots_set(body: BotsBody):
        """O administrador pausa (`true`) ou retoma (`false`) as contas de teste."""
        require_admin("pausa os bots de teste")
        return {"pausado": botsflag.set_paused(settings.data_dir, body.pausado)}

    # as sessões manuais de chefão (petsessions): o chefão de evento, a Reunião dos Filhos e a Rainha das Doze, na hora ou
    # numa hora marcada, com a potência só daquela sessão. Para os testes e a calibragem; não entram no contrato do bichinho
    @app.get("/api/admin/chefoes")
    def admin_boss_sessions():
        require_admin("chama os chefões")
        return petsessions.view(con(), time.time())

    @app.post("/api/admin/chefoes", status_code=201)
    def admin_boss_session_new(body: BossSessionBody):
        require_admin("chama os chefões")
        start = None
        if body.starts_at:
            try:
                when = datetime.fromisoformat(body.starts_at)
            except ValueError:
                raise HTTPException(400, "O horário veio num formato que não dá para ler: escolha de novo no campo.") from None
            if when.tzinfo is None:
                when = when.replace(tzinfo=timezone(timedelta(hours=pet_reunion_mod.TZ)))  # sem o fuso: o horário de Brasília
            start = when.timestamp()
        c, now = con(), time.time()
        try:
            made = petsessions.create(c, me(), body.kind, body.place, start, body.minutes, body.power, now, body.queen)
        except petsessions.Invalid as e:
            raise HTTPException(400, str(e)) from e
        pet_live_mod.bump(made["place"])
        return petsessions.view(c, now)

    @app.delete("/api/admin/chefoes/{session_id}")
    def admin_boss_session_stop(session_id: int):
        require_admin("chama os chefões")
        c, now = con(), time.time()
        try:
            petsessions.stop(c, session_id, now)
        except petsessions.Invalid as e:
            raise HTTPException(400, str(e)) from e
        except LookupError as e:
            raise HTTPException(404, str(e)) from e
        r = c.execute("SELECT place FROM pet_sessions WHERE id = ?", (session_id,)).fetchone()
        pet_live_mod.bump(r["place"])
        return petsessions.view(c, now)

    # os modelos do vídeo em chroma key (as mãos de um vídeo feito com IA, com as cartas verdes num fundo liso): os do
    # realista e os de desenho (o estilo desenho); o administrador envia, dá nome, deixa só para ele e apaga

    @app.put("/api/profile/photo")
    async def photo_upload(request: Request):
        """A foto do perfil, enviada no cardline (a página manda já recortada); vale mais que a do Google."""
        data = await request.body()
        if len(data) > 8 * 1024 * 1024:
            raise HTTPException(413, "Imagem grande demais (máximo 8 MB).")
        try:
            url = auth.set_photo(con(), settings, me(), data)
        except ValueError as e:
            raise HTTPException(400, str(e)) from e
        return {"picture": url, "photo": True}

    @app.delete("/api/profile/photo")
    def photo_remove():
        """Tira a foto enviada: volta a da conta do Google (ou a inicial do nome)."""
        auth.clear_photo(con(), settings, me())
        return {"picture": auth.get_user(con(), me()).picture, "photo": False}

    def agenda(stop: threading.Event) -> None:
        """A cada 10 min, passa pelos bichinhos: enterra quem morreu e avisa o dono da fome, da doença e da velhice. A
        cada 30 s sai a rodada da arena, se estiver na hora (`pet.ROUND_EVERY`), e andam a Grande Ruptura e a Reunião."""
        turn = 0
        while True:
            try:
                if turn % 10 == 0:
                    dbhealth.snapshot(settings.db_path)
                c, when = con(), time.time()
                petrupture.reserve(c, when)
                with c:
                    petrupture_live.advance(c, when)
                petrupture.drive(c, when)  # a escalação: quem vai sozinho para a próxima frente
                pet_agenda_mod.drive(c, when)
                pet_reunion_mod.drive(c, when)  # e o escalado da Reunião dos Filhos, quando ela começa
                if petrupture.settle_ready(c, when):
                    push_job.wake()
                if pet_trios_mod.advance(c, when):  # o Torneio dos Trios: a inscrição, a foto dos times e as rodadas
                    push_job.wake()
                if turn % 20 == 0 and pet_mod.sweep(c):
                    push_job.wake()
                elif turn % 20:
                    pet_mod.arena_round(con())
            except Exception as e:  # noqa: BLE001 - o laço não pode parar
                dbhealth.failure("agenda", e)
                print(f"agenda: {e}", file=sys.stderr, flush=True)
            turn += 1
            if stop.wait(30):
                return

    # --- contas: entrar com o Google, sair, compartilhar -----------------------------------------

    logins: dict[str, dict] = {}  # entradas esperando o código ser digitado em google.com/device
    web_logins: dict[str, dict] = {}  # entradas pelo botão, esperando a volta do Google (state → verificador PKCE)
    STATE_COOKIE = "cardline_entrada"

    def user_json(u: auth.User) -> dict:
        return {"id": u.id, "email": "" if u.guest else u.email, "name": u.name, "picture": u.picture, "photo": u.photo, "handle": u.handle}

    def https(request: Request) -> bool:
        return request.headers.get("x-forwarded-proto", request.url.scheme) == "https"

    def web_ready(request: Request) -> bool:
        """O botão comum do Google: precisa do cliente web e da página aberta no endereço público, por https (o
        Google só volta para endereços cadastrados, e o IP da rede de casa não pode ser um deles)."""
        host = (request.headers.get("host") or "").split(":")[0]
        public = urllib.parse.urlparse(settings.public_url).hostname if settings.public_url else None
        return auth.web_client(settings) is not None and host == public and https(request)

    def guest_id(request: Request):
        user = auth.session_user(con(), request.cookies.get(auth.COOKIE))
        return user.id if user and user.guest else None

    def welcome(info: dict, request: Request, expected_guest: int | None) -> tuple[auth.User, str]:
        """Confere se a conta pode entrar e abre a sessão: o usuário e o token do cookie."""
        c = con()
        if not auth.allowed(c, settings, info["email"]):
            raise PermissionError(f"A conta {info['email']} não tem acesso a este aidlepets. Peça para quem cuida dele "
                                  "compartilhar a coleção com você.")
        current = auth.session_user(c, request.cookies.get(auth.COOKIE))
        if (current.id if current and current.guest else None) != expected_guest:
            raise PermissionError("A sessão mudou. Volte ao navegador onde começou e tente de novo.")
        is_new = auth.by_email(c, info["email"]) is None
        if expected_guest:
            user = auth.bind_guest(c, current, info, request.cookies[auth.COOKIE])
        else:
            user = auth.upsert_user(c, info["email"], info["name"], info["picture"])
        if is_new:  # a indicação: a visitante que vincula, ou o Google novo que veio pelo link (já entra vinculado)
            with c:
                if not expected_guest:
                    petreferral.attach(c, user.id, request.cookies.get(petreferral.COOKIE), "google")
                petreferral.linked(c, user.id)
        if is_new:  # conta nova: o administrador fica sabendo
            boss = auth.admin(c, settings, create=False)
            if boss is not None:
                notify.new_account(c, boss.id, user.id)
                push_job.wake()
            follows.follow_official(c, settings, user)
        auth.adopt(c, settings)  # sem administrador definido, o primeiro a entrar fica com os dados de antes
        return user, auth.new_session(c, user.id)

    def with_session(resp, token: str, request: Request, days: int = auth.SESSION_DAYS):
        resp.set_cookie(auth.COOKIE, token, max_age=days * 86400, path="/", httponly=True,
                        samesite="lax", secure=https(request))
        if petreferral.COOKIE in request.cookies:  # a conta já nasceu: o código do link não serve mais neste navegador
            resp.delete_cookie(petreferral.COOKIE, path="/")
        return resp

    def refer(c, user_id: int, code: str | None, via: str) -> None:
        """A conta nova que veio pelo link de indicação (o código inválido não atrapalha a entrada)."""
        if code:
            with c:
                petreferral.attach(c, user_id, code, via)

    def guests_open(c):
        # Sem admin configurado, o primeiro login Google precisa vir antes de qualquer visitante.
        return "*" in settings.allowed_emails and bool(settings.admin_email or auth.admin(c, settings, create=False))

    # A criação é aberta e grava no banco. Limite por processo sem guardar IP nem identificar aparelhos.
    guest_starts = deque()
    guest_lock = threading.Lock()

    def check_guest_start(request: Request, c):
        if not guests_open(c) or request.headers.get("x-aidlepets-guest") != "1":
            raise HTTPException(403, "Abra a página de entrada para jogar.")
        if auth.session_user(c, request.cookies.get(auth.COOKIE)):
            raise HTTPException(409, "Você já entrou. Recarregue a página.")
        with guest_lock:
            now = time.monotonic()
            while guest_starts and guest_starts[0] <= now - 60:
                guest_starts.popleft()
            if len(guest_starts) >= 60:
                raise HTTPException(429, "Muitas contas temporárias agora. Tente de novo em um minuto.")
            guest_starts.append(now)

    @app.post("/api/auth/guest")
    def auth_guest(request: Request):
        c = con()
        check_guest_start(request, c)
        user = auth.new_guest(c)
        refer(c, user.id, request.cookies.get(petreferral.COOKIE), "visitante")
        days = auth.GUEST_SESSION_DAYS
        return with_session(JSONResponse({"ok": True}), auth.new_session(c, user.id, days), request, days)

    @app.post("/api/auth/agent", status_code=201)
    def agent_start(request: Request, indicacao: str | None = Query(None, max_length=20)):
        """Primeira sessão por IA, sem cookie. O link é entregue uma vez e fica separado do token. Com `?indicacao=CÓDIGO`
        (o link de indicação que a pessoa mandou), a conta nasce indicada."""
        c = con()
        check_guest_start(request, c)
        code = indicacao or request.cookies.get(petreferral.COOKIE)
        result = with_claim_url(auth.start_agent(c, (lambda c2, uid: petreferral.attach(c2, uid, code, "agente")) if code else None))
        resp = JSONResponse(result, status_code=201)
        if petreferral.COOKIE in request.cookies:
            resp.delete_cookie(petreferral.COOKIE, path="/")
        return resp

    @app.get("/api/auth/indicacao/{code}")
    def referral_preview(code: str):
        """O link de indicação para a página de entrada: de quem é (o nome e o endereço, nunca o e-mail) e o que cada lado
        ganha. Aberto, como a entrada."""
        c = con()
        uid = petreferral.owner_of(c, code)
        who = auth.get_user(c, uid) if uid else None
        if who is None:
            raise HTTPException(404, "Esse link de indicação não existe.")
        return {"code": petreferral.clean(code), "name": who.name, "handle": who.handle, "rewards": petreferral.rewards(),
                "labels": petreferral.labels()}

    @app.post("/api/auth/claim-link", status_code=201)
    def guest_delivery(request: Request):
        if request.headers.get("x-aidlepets-claim") != "1":
            raise HTTPException(403, "Gere o link pelo aviso da conta temporária.")
        result = auth.guest_claim_link(con(), request.cookies.get(auth.COOKIE, ""))
        if not result:
            raise HTTPException(403, "Abra o rancho como visitante para gerar um link.")
        return with_claim_url(result)

    def with_claim_url(result):
        base = (settings.public_url or "https://aidlepets.com").rstrip("/")
        result["claim_url"] = f"{base}/retomar#{result.pop('claim_secret')}"
        return result

    @app.get("/retomar")
    def claim_page():
        # O fragmento não chega ao servidor nem aos logs de acesso. A prévia não assume o rancho.
        return HTMLResponse(page_html(WEB / "index.html"), headers={
            "Referrer-Policy": "no-referrer", "X-Frame-Options": "DENY", "X-Robots-Tag": "noindex"})

    @app.post("/api/auth/claim")
    def claim_link(body: ClaimBody, request: Request):
        if request.headers.get("x-aidlepets-claim") != "1":
            raise HTTPException(403, "Abra o link privado e confirme a entrega.")
        c = con()
        if auth.session_user(c, request.cookies.get(auth.COOKIE)):
            raise HTTPException(409, "Já existe uma conta aberta. Abra o link em outro perfil do navegador para preservar este jogo.")
        token = auth.redeem_claim_link(c, body.secret)
        if not token:
            raise HTTPException(410, "O link venceu ou já foi usado. Se você já assumiu o rancho, volte ao navegador usado na entrega.")
        return with_session(JSONResponse({"ok": True}), token, request, auth.GUEST_SESSION_DAYS)

    @app.get("/olhar")
    def view_page():
        # O fragmento não chega ao servidor nem aos logs de acesso, como no /retomar.
        return HTMLResponse(page_html(WEB / "index.html"), headers={
            "Referrer-Policy": "no-referrer", "X-Frame-Options": "DENY", "X-Robots-Tag": "noindex"})

    @app.post("/api/auth/view")
    def view_open(body: ClaimBody, request: Request):
        """Troca o segredo do link pelo cookie de consulta. O link serve de novo até vencer."""
        if request.headers.get("x-aidlepets-view") != "1":
            raise HTTPException(403, "Abra o link de consulta inteiro no navegador.")
        c = con()
        if auth.session_user(c, request.cookies.get(auth.COOKIE)):
            raise HTTPException(409, "Já existe uma conta aberta neste navegador. Abra o link em outro perfil.")
        looker = auth.view_link(c, body.secret)
        if not looker:
            raise HTTPException(410, "O link de consulta venceu ou foi trocado. Peça um novo.")
        resp = JSONResponse({"ok": True, "path": f"/@{looker.user.handle}#/inicio/bichinho"})
        resp.set_cookie(auth.VIEW_COOKIE, body.secret, path="/", httponly=True, samesite="lax", secure=https(request),
                        max_age=max(1, int((looker.look_until - datetime.now().astimezone()).total_seconds())))
        return resp

    def look_viewer(c, request: Request) -> auth.Viewer | None:
        return auth.view_link(c, session_cookie(request.headers.get("cookie"), auth.VIEW_COOKIE))

    @app.get("/api/auth/me")
    def auth_me(request: Request):
        """Quem está logado (ou ninguém: a página mostra a entrada), com quem ele compartilhou e quem compartilhou
        com ele."""
        c = con()
        user = auth.request_user(c, settings, session_cookie(request.headers.get("cookie")))
        if user is None and (looker := look_viewer(c, request)):  # consulta: nada de e-mail, compartilhamento nem admin
            u = looker.user
            return {"user": {**user_json(u), "email": "", "public": u.public, "ranked": auth.is_ranked(c, u.id),
                             **follows.counts(c, u.id)},
                    "view": {"expires_at": looker.look_until.isoformat()}, "admin": False,
                    "prefs": auth.prefs(c, u.id), "my_shares": [], "shared_with_me": []}
        if user is None:
            public = settings.public_url if settings.public_url and auth.web_client(settings) else None
            return {"user": None, "guests": guests_open(c), "google": google.client(settings) is not None, "web": web_ready(request),
                    **({"public": public} if public and not web_ready(request) else {})}
        guest = {"guest": True,
                 "web": web_ready(request), "google": google.client(settings) is not None} if user.guest else {}
        return {**guest, "user": {**user_json(user), "public": user.public, "ranked": auth.is_ranked(c, user.id), **follows.counts(c, user.id)},
                "admin": auth.is_admin(c, settings, user),
                "prefs": auth.prefs(c, user.id),
                "my_shares": share_list(c, user.id),
                "shared_with_me": [person(c, u.id) for u in auth.shared_with(c, user)]}

    @app.post("/api/auth/start")
    def auth_start(request: Request):
        """Pede o código ao Google: a página mostra o código para digitar em google.com/device."""
        try:
            info = auth.start_login(settings)
        except LookupError as e:
            raise HTTPException(409, str(e)) from e
        except (RuntimeError, OSError) as e:
            raise HTTPException(502, str(e)) from e
        now = time.time()
        for key in [k for k, v in logins.items() if v["expires_at"] < now]:
            logins.pop(key)
        if len(logins) >= 50:  # a entrada é aberta: um teto para ninguém encher a memória (e o Google) de pedidos
            raise HTTPException(429, "Muitas entradas esperando o código. Tente de novo em alguns minutos.")
        login_id = uuid.uuid4().hex
        logins[login_id] = {"guest": guest_id(request), "device_code": info["device_code"], "interval": float(info.get("interval", 5)), "next": 0.0,
                            "expires_at": now + float(info.get("expires_in", 1800))}
        return {"id": login_id, "user_code": info["user_code"],
                "verification_url": info.get("verification_url") or info.get("verification_uri"),
                "expires_at": logins[login_id]["expires_at"], "interval": logins[login_id]["interval"]}

    @app.post("/api/auth/poll")
    def auth_poll(body: LoginBody, request: Request):
        """A página pergunta se o código já foi digitado; quando foi, abre a sessão (cookie de 30 dias)."""
        pending = logins.get(body.id)
        if pending is None or pending["expires_at"] < time.time():
            logins.pop(body.id, None)
            raise HTTPException(410, "O código expirou. Peça outro.")
        if time.time() < pending["next"]:  # o Google pede um intervalo entre as consultas
            return {"status": "pending"}
        pending["next"] = time.time() + pending["interval"]
        try:
            info = auth.poll_login(settings, pending["device_code"])
        except PermissionError as e:
            logins.pop(body.id, None)
            raise HTTPException(403, str(e)) from e
        except TimeoutError as e:
            logins.pop(body.id, None)
            raise HTTPException(410, str(e)) from e
        except (RuntimeError, OSError) as e:
            raise HTTPException(502, str(e)) from e
        if info is None:
            return {"status": "pending"}
        logins.pop(body.id, None)
        try:
            user, token = welcome(info, request, pending["guest"])
        except PermissionError as e:
            raise HTTPException(403, str(e)) from e
        return with_session(JSONResponse({"status": "done", "user": user_json(user)}), token, request)

    @app.get("/api/auth/google")
    def auth_google(request: Request):
        """O botão "Fazer login com o Google": vai para a escolha da conta no Google, que volta para o callback."""
        if not web_ready(request):
            raise HTTPException(404, "O botão do Google só funciona no endereço público (https); aqui, entre pelo código.")
        now = time.time()
        for key in [k for k, v in web_logins.items() if v["at"] < now - 600]:
            web_logins.pop(key)
        if len(web_logins) >= 200:
            raise HTTPException(429, "Muitas entradas em andamento. Tente de novo em alguns minutos.")
        state, verifier = secrets.token_urlsafe(24), secrets.token_urlsafe(48)
        web_logins[state] = {"verifier": verifier, "at": now, "guest": guest_id(request)}
        resp = RedirectResponse(auth.web_login_url(settings, state, verifier), 303)
        # o mesmo navegador que saiu tem de voltar: o state também fica num cookie (contra entrada forjada)
        resp.set_cookie(STATE_COOKIE, state, max_age=600, path="/api/auth/google", httponly=True, samesite="lax",
                        secure=True)
        return resp

    @app.get("/api/auth/google/callback")
    def auth_google_back(request: Request, state: str = "", code: str = "", error: str = ""):
        """A volta do Google: troca o código pela conta, abre a sessão e leva para a página."""
        def back(problem: str | None = None, done: bool = True):
            resp = RedirectResponse("/" + ("?" + urllib.parse.urlencode({"login_erro": problem}) if problem else ""), 303)
            if done:  # um retorno que não é deste navegador não atrapalha a entrada que está em andamento nele
                resp.delete_cookie(STATE_COOKIE, path="/api/auth/google")
            return resp

        if not state or request.cookies.get(STATE_COOKIE) != state:
            return back("A entrada começou em outra aba ou outro navegador. Tente de novo.", done=False)
        pending = web_logins.pop(state, None)
        if pending is None or pending["at"] < time.time() - 600:
            return back("A entrada expirou. Tente de novo.")
        if error:
            return back("O Google não autorizou a entrada." + (
                " Se o app do Google Cloud estiver em teste, a sua conta precisa estar na lista de usuários de teste."
                if error == "access_denied" else f" ({error})"))
        try:
            info = auth.finish_web_login(settings, code, pending["verifier"])
        except (RuntimeError, OSError) as e:
            return back(str(e))
        try:
            _, token = welcome(info, request, pending["guest"])
        except PermissionError as e:
            return back(str(e))
        return with_session(back(), token, request)

    @app.post("/api/auth/logout")
    def auth_logout(request: Request):
        auth.end_session(con(), session_cookie(request.headers.get("cookie")))
        resp = JSONResponse({"ok": True})
        resp.delete_cookie(auth.COOKIE, path="/")
        return resp

    @app.get("/api/profiles/{handle}")
    def profile(handle: str, request: Request):
        """O perfil público de @nome, sem e-mail."""
        c = con()
        owner = auth.by_handle(c, handle)
        if owner is None:
            raise HTTPException(404, "Esse perfil não existe.")
        user = auth.request_user(c, settings, session_cookie(request.headers.get("cookie")))
        if user is None and (looker := look_viewer(c, request)):
            user = looker.user
        can = auth.can_see(c, settings, user or auth.ANONYMOUS, owner.id)
        out = {"handle": owner.handle, "public": owner.public, "can_view": can, "own": bool(user and user.id == owner.id),
               "logged_in": user is not None,
               # seguir: o seu pedido (ok, pending ou nada) e se a pessoa segue você; os números só de quem você vê
               "follow": follows.status(c, user.id, owner.id) if user else None,
               "follows_me": bool(user and follows.status(c, owner.id, user.id) == "ok")}
        if can:
            out.update(id=owner.id, name=owner.name, picture=owner.picture, **follows.counts(c, owner.id))
        return out

    @app.patch("/api/profile")
    def profile_edit(body: ProfileBody):
        """Edita o perfil e a participação na página de entrada."""
        try:
            auth.set_profile(con(), me(), body.handle, name=body.name, ranked=body.ranked)
        except ValueError as e:
            raise HTTPException(400, str(e)) from e
        petshowcase.forget(str(settings.db_path))  # quem saiu da página de entrada sai na hora
        u = auth.get_user(con(), me())
        return {"handle": u.handle, "public": u.public, "name": u.name, "ranked": auth.is_ranked(con(), u.id)}

    @app.delete("/api/account")
    def account_delete(body: AccountDeleteBody):
        """Exclui a conta de quem está usando e tudo o que é dela (o menu da foto). Confirma com o endereço do perfil."""
        user = viewer().user
        if body.confirm.strip().lower().lstrip("@") != (user.handle or "").lower():
            raise HTTPException(400, "Digite o endereço do seu perfil para confirmar.")
        try:
            accounts.delete(settings, con(), user.id)
        except PermissionError as e:
            raise HTTPException(403, str(e)) from e
        except RuntimeError as e:
            raise HTTPException(409, str(e)) from e
        petshowcase.forget(str(settings.db_path))
        resp = JSONResponse({"ok": True})
        resp.delete_cookie(auth.COOKIE, path="/")
        return resp

    def page_only() -> int:
        """As rotas que só a página usa (os tokens): um token nunca cria, vê nem revoga outro."""
        v = viewer()
        if v.scope is not None:
            raise HTTPException(403, "Os tokens se gerenciam só pela página, no Perfil.")
        return v.user.id

    @app.get("/api/tokens")
    def tokens_list():
        """Os tokens de acesso de quem entrou (o nome, o escopo, a validade e o último uso; o valor nunca)."""
        return {"tokens": auth.tokens(con(), page_only()), "scopes": list(auth.TOKEN_SCOPES),
                "days": [auth.GUEST_TOKEN_DAYS] if viewer().user.guest else list(auth.TOKEN_DAYS),
                "agents": auth.AGENTS}

    @app.post("/api/tokens", status_code=201)
    def token_create(body: AccessTokenBody):
        """Cria um token. O valor vem só nesta resposta: o banco guarda a impressão digital dele (sha256)."""
        try:
            token, meta = auth.new_token(con(), page_only(), body.name, body.scope, body.days, body.agent)
        except ValueError as e:
            raise HTTPException(400, str(e)) from e
        return {"token": token, **meta}

    @app.patch("/api/tokens/{token_id}")
    def token_agent(token_id: int, body: TokenAgentBody):
        """Diz quem joga com o token, para o ícone na página de entrada, ou esconde."""
        try:
            found = auth.set_token_agent(con(), page_only(), token_id, body.agent)
        except ValueError as e:
            raise HTTPException(400, str(e)) from e
        if not found:
            raise HTTPException(404, "Token não encontrado.")
        petshowcase.forget(str(settings.db_path))  # quem escondeu sai da entrada na hora
        return {"tokens": auth.tokens(con(), viewer().user.id)}

    @app.delete("/api/tokens/{token_id}")
    def token_revoke(token_id: int):
        """Revoga: o token para de valer na hora."""
        if not auth.revoke_token(con(), page_only(), token_id):
            raise HTTPException(404, "Token não encontrado.")
        petshowcase.forget(str(settings.db_path))
        return {"tokens": auth.tokens(con(), viewer().user.id)}

    # --- arquivos ------------------------------------------------------------------------------

    def file_user(request: Request) -> auth.User | None:
        """Arquivos (vídeos, recortes, logos) ficam fora da API: a sessão é conferida aqui."""
        return auth.request_user(con(), settings, session_cookie(request.headers.get("cookie")))

    @app.get("/fotos/{user_id}/{name}")
    def photo_file(user_id: int, name: str):
        """A foto do perfil: aberta como a do Google, porque aparece no perfil público e nas negociações. O nome vem do
        conteúdo (não dá para adivinhar), então o arquivo não muda e fica em cache."""
        path = auth.photo_file(settings, user_id, name)
        if path is None:
            raise HTTPException(404, "Foto não encontrada.")
        return FileResponse(path, media_type="image/webp", headers={"Cache-Control": "public, max-age=31536000, immutable"})

    @app.api_route("/", methods=["GET", "HEAD"])
    def home(request: Request):
        """A página de quem entrou é o endereço dele (aidlepets.com/@nome): a raiz leva para lá, e o navegador leva
        junto o resto do endereço (#/pipelines). Sem entrar, a raiz é a página de entrada."""
        user = file_user(request)
        if user is not None and user.handle:
            query = request.url.query
            return RedirectResponse(f"/@{user.handle}" + (f"?{query}" if query else ""), 302)
        code = petreferral.clean(request.query_params.get(petreferral.PARAM))
        if code and petreferral.owner_of(con(), code) is None:
            code = None
        guide = f"/agente.md?{petreferral.PARAM}={code}" if code else "/agente.md"
        resp = HTMLResponse(index_html(), headers={"Cache-Control": "private, no-cache",
                                                   "Link": f'<{guide}>; rel="help"; type="text/markdown", '
                                                           '</llms.txt>; rel="alternate"; type="text/plain"'})
        if code:  # o link de indicação: o código fica até a conta nascer neste navegador (visitante, agente ou Google)
            resp.set_cookie(petreferral.COOKIE, code, max_age=petreferral.COOKIE_DAYS * 86400, path="/", httponly=True,
                            samesite="lax", secure=https(request))
        return resp

    @app.exception_handler(StarletteHTTPException)
    async def not_found(request: Request, exc: StarletteHTTPException):
        """O endereço que não existe: quem pede uma página (o navegador) recebe a página "não encontrada" com o 404; a API,
        os arquivos e o resto continuam com a resposta de antes (JSON)."""
        if (exc.status_code == 404 and request.method == "GET" and not request.url.path.startswith("/api/")
                and "text/html" in request.headers.get("accept", "")):
            return HTMLResponse(page_html(WEB / "naoencontrada.html"), status_code=404, headers={"Cache-Control": "no-cache"})
        return await http_exception_handler(request, exc)

    @app.get("/llms.txt")
    def agent_index():
        base = (settings.public_url or "https://aidlepets.com").rstrip("/")
        return Response(f"# AIdlePets\n\nGuia completo: {base}/agente.md\n\n" + petshowcase.guide(base),
                        media_type="text/plain")

    @app.get(petshowcase.GUIDE_PATH)
    def agent_guide(indicacao: str | None = Query(None, max_length=20)):
        """O guia que a pessoa manda para o agente de IA dela, aberto a todos (o contrato e o manual pedem o token). Com o
        código de indicação, o guia já diz como começar indicado."""
        code = petreferral.clean(indicacao)
        if code and petreferral.owner_of(con(), code) is None:
            code = None
        return Response(petshowcase.guide(settings.public_url or "https://aidlepets.com", code),
                        media_type="text/markdown; charset=utf-8")

    @app.get("/privacidade")
    def privacy_page():
        """A política de privacidade, aberta a todos (o Google e a Meta pedem o endereço dela)."""
        return HTMLResponse(page_html(WEB / "privacidade.html"), headers={"Cache-Control": "no-cache"})

    @app.get("/@{handle}")
    def profile_page(handle: str):
        """O endereço do perfil abre a mesma página, já dizendo de quem é (o "@" pode chegar como %40, e a página não
        pode confundir o perfil de alguém com a coleção de quem abriu)."""
        return HTMLResponse(index_html(handle.strip().lstrip("@")), headers={"Cache-Control": "no-cache"})

    def index_html(profile: str = "") -> str:
        """A página, com o perfil do endereço (`data-profile`) e o site (`data-site`)."""
        page, attrs = page_html(WEB / "index.html"), ""
        if profile:
            attrs += f' data-profile="{html.escape(profile, quote=True)}"'
        else:  # a raiz é só de quem não entrou: a entrada já vem à mostra, sem esperar o app.js
            page = page.replace('id="login" hidden', 'id="login"', 1)
        attrs += ' data-site="aidlepets"'
        return page.replace("<body>", f"<body{attrs}>", 1)

    @app.api_route("/manifest.json", methods=["GET", "HEAD"], include_in_schema=False)
    def web_manifest():
        """O que o celular lê para instalar o app, com a versão no endereço de cada ícone: sem ela, o Cloudflare entregava por
        um dia o ícone antigo, e o app novo era instalado com a marca velha."""
        d = json.loads((WEB / "manifest.json").read_text())
        for icon in d["icons"]:
            icon["src"] += f"?v={asset_version(icon['src'].lstrip('/'))}"
        return JSONResponse(d, media_type="application/manifest+json", headers={"Cache-Control": "no-cache"})

    app.mount("/", StaticFiles(directory=WEB, html=True), name="web")
    return app


def serve(settings: Settings, host: str, port: int) -> None:
    import uvicorn

    print(f"aidlepets em http://{'localhost' if host in ('127.0.0.1', '0.0.0.0') else host}:{port}")
    uvicorn.run(create_app(settings), host=host, port=port, log_level="warning")
