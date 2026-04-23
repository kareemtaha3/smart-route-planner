

import heapq
import math
from typing import Optional


def dijkstra(
    graph,
    source: int,
    target: int,
    weight: str = "length",
) -> tuple[float, list[int]]:


    dist: dict[int, float] = {source: 0.0}

    prev: dict[int, Optional[int]] = {source: None}

    heap: list[tuple[float, int]] = [(0.0, source)]

    visited: set[int] = set()

    while heap:
        current_dist, current_node = heapq.heappop(heap)

        if current_node in visited:
            continue
        visited.add(current_node)

        if current_node == target:
            break

        for neighbour, edge_data_dict in graph[current_node].items():
            if neighbour in visited:
                continue
            edge_weight = _min_edge_weight(edge_data_dict, weight)
            if edge_weight is None:
                continue

            new_dist = current_dist + edge_weight
            if new_dist < dist.get(neighbour, math.inf):
                dist[neighbour] = new_dist
                prev[neighbour] = current_node
                heapq.heappush(heap, (new_dist, neighbour))

    if target not in dist:
        raise ValueError(
            f"No path found between node {source} and node {target}."
        )

    path: list[int] = []
    node: Optional[int] = target
    while node is not None:
        path.append(node)
        node = prev[node]
    path.reverse()

    return dist[target], path


def _min_edge_weight(edge_data_dict: dict, weight: str) -> Optional[float]:
    best: Optional[float] = None
    for attrs in edge_data_dict.values():
        w = attrs.get(weight)
        if w is None:
            continue
        try:
            w = float(w)
        except (TypeError, ValueError):
            continue
        if best is None or w < best:
            best = w
    return best
