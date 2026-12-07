import random
import heapq
import sqlite3
import json

GRAPH: dict[str, tuple[str, ...]] = {} #{nodeName:(node, node, node)}
NODES: dict[str, tuple[float, float]] = {} #nodeName: (lon, lat)

def buildWay():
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
    EDGES: dict[str, list[str]] = {}

    with sqlite3.connect("main.db", timeout=5, isolation_level=None) as conn:
        rows = conn.execute("SELECT id, lon, lat FROM nodes").fetchall()
        for nid, lon, lat in rows:
            NODES[nid] = (lon, lat)
            EDGES[nid] = []

        rows = conn.execute("SELECT points FROM edges").fetchall()
        for row in rows:
            a, b = json.loads(row[0])
            EDGES[a].append(b)
            EDGES[b].append(a)

    GRAPH = {nodeID: tuple(pnts) for nodeID, pnts in EDGES.items()}
    #print(GRAPH)

makeGraph()
print(buildWay())