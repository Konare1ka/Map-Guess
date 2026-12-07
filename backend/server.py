import asyncio
import time
import logging
import contextlib
import secrets
import random
import sqlite3, json, heapq
from pathlib import Path
from dataclasses import dataclass, field

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI()

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
DB_PATH = "/app/backend/main.db"

COUNTDOWN = 60.0
MIN_PLAYERS = 2

GRAPH: dict[str, tuple[str, ...]] = {} #{nodeName:(node, node, node)}
NODES: dict[str, tuple[float, float]] = {} #nodeName: (lon, lat)

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.DEBUG)

@dataclass
class Player:
    token: str
    ws: WebSocket
    phase: "lobby" | "game"
    ready: bool
    coordinate: list = field(default_factory=list)

@dataclass
class Room:
    room_id: str
    players: list = field(default_factory=list)
    deadline: float = 0.0
    started: bool = False
    timer: asyncio.Task | None = None
    coordinates = list = field(default_factory=list)

ROOMS: dict[str, Room] = {}

#API-------------------------------------------------------

@app.get("/", include_in_schema=False)
def lobbyEP():
    return FileResponse(FRONTEND_DIR / "html" / "lobby.html")

@app.get("/game", include_in_schema=False)
def gameEP():
    return FileResponse(FRONTEND_DIR / "html" / "game.html")

@app.get("/game/map", include_in_schema=False)
def drawMapEP():
    makeGraph()
    way = buildWay()
    return way

@app.websocket("/ws/lobby")
async def wsLobby(ws: WebSocket):
    await ws.accept()
    player = Player(secrets.token_urlsafe(16), ws, "lobby", False)
    #добавить функцию ожидания первого сообщения от юзера в течении 5 секунд
    #если юзер присылает токен, то проверять кто он и надо ли ему в игру
    #если присылает запрос на токен, то генерировать токен
    room = None
    for i in ROOMS:
        if len(ROOMS[i].players) < 5 and ROOMS[i].started == False:
            room = ROOMS[i].room_id
            break

    if room is None:
        room = createRoom()
    
    ROOMS[room].players.append(player)
    await ws.send_json({"token": player.token})

    for p in list(ROOMS[room].players):
        with contextlib.suppress(Exception):
            await p.ws.send_json({"players": len(ROOMS[room].players)})

    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect as e:
        logger.warning("Cleint disconnected while connected to room")
    finally:
        r = ROOMS.get(room)
        if r is not None:
            with contextlib.suppress(ValueError):
                r.players.remove(player)

@app.websocket("/ws/game")
async def wsGame(ws: WebSocket):
    await ws.accept()
    token = None
    try:
        data = await ws.receive_json()
    except Exception:
        logger.warn("Invalid json while waiting token from client")
    else:
        token = data.get("token")

    if token is None:
        logger.error("Client doesn't sent token")
        with contextlib.suppress(Exception):
            ws.close(code=1008)

    player = None
    for r in ROOMS.values():
        for p in r.players:
            if p.token == token and p.phase == "game":
                player = p
                player.phase = "game"
                player.ws = ws
    
    if player is None:
        logger.warn("Player doesn't found in rooms, disconnect")
        with contextlib.suppress(Exception):
            ws.close(code=1008)

app.mount("/", StaticFiles(directory=FRONTEND_DIR), name="static")

#FUNCTIONS------------------------------------------------------------------

async def createRoom() -> str:
    room = Room(room_id=secrets.token_urlsafe(5), deadline=time.monotonic() + COUNTDOWN, started=False)
    room.timer = asyncio.create_task(roomTimer(room))
    ROOMS[room.room_id] = room
    return room.room_id

async def roomTimer(room: Room):
    try:
        delay = room.deadline - time.monotonic()
        if delay > 0:
            await asyncio.sleep(delay)
        
        if len(room.players) < MIN_PLAYERS:
            for p in list(room.players):
                with contextlib.suppress(Exception):
                    await p.ws.send_json({"state":"leave"})
                    await p.ws.close(code=1008)
            room.players.clear()
            ROOMS.pop(room.room_id, None)
            return
        
        room.started = True
        room.coordinates = await buildWay()
        for p in list(room.players):
            p.phase = "game"
            with contextlib.suppress(Exception):
                await p.ws.send_json({"state": "start"})
                
    except asyncio.CancelledError:
        logger.debug("Timer of room %s was cancelled", room.room_id)

async def buildWay():
    START_POINT = random.choice(["n1821", "n1787", "n1797", "n1070", "n860", "n1812", "n839", "n632"])
    FINAL_POINT = "n1816"
    NOISE: float = 10

    def weight(curVertex, neighbor):
        return 1.0 + random.random() * NOISE

    distances = {vertex: float("infinity") for vertex in GRAPH}
    distances[START_POINT] = 0
    queue = [(0, START_POINT)]
    prev: dict[str, str] = {START_POINT: None}

    while queue:
        curDistance, curVertex = heapq.heappop(queue)

        if curDistance > distances[curVertex]:
            continue

        if curVertex == FINAL_POINT:
            break

        for neighbor in GRAPH[curVertex]:
            distance = curDistance + weight(curVertex, neighbor)

            if distance < distances[neighbor]:
                distances[neighbor] = distance
                heapq.heappush(queue, (distance, neighbor))
                prev[neighbor] = curVertex
    
    path: list[str] = [FINAL_POINT]
    while prev[path[-1]] is not None:
        path.append(prev[path[-1]])
    path.reverse()

    return path

def makeGraph():
    global GRAPH, NODES
    EDGES: dict[str, list[str]] = []

    with sqlite3.connect(DB_PATH, timeout=5, isolation_level=None) as conn:
        rows = conn.execute("SELECT id, lon, lat FROM nodes").fetchall()
        for id, lon, lat in rows:
            NODES[id] = (lon, lat)
            EDGES[id] = []

        rows = conn.execute("SELECT points FROM edges").fetchall()
        for row in rows:
            a, b = json.loads(row[0])
            EDGES[a].append(b)
            EDGES[b].append(a)

    GRAPH = {nodeID: tuple(pnts) for nodeID, pnts in EDGES.items()}
    logger.debug("Graph and nodes parsed from database")