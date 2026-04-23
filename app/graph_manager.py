
import pickle
from pathlib import Path
from typing import Optional, Callable

import osmnx as ox
import numpy as np

from app.dijkstra import dijkstra

CACHE_DIR = Path(__file__).parent.parent / "cache"
CACHE_DIR.mkdir(exist_ok=True)

PLACES: dict[str, dict] = {
    "New Damietta": {
        "center": (31.4368, 31.6670),
        "radius_m": 4000,
        "zoom": 14,
    },
    "Damietta City": {
        "center": (31.4175, 31.8144),
        "radius_m": 3500,
        "zoom": 14,
    },
    "Cairo – Heliopolis": {
        "center": (30.0922, 31.3214),
        "radius_m": 4000,
        "zoom": 14,
    },
    "Cairo – Maadi": {
        "center": (29.9626, 31.2497),
        "radius_m": 4000,
        "zoom": 14,
    },
    "Alexandria – Smouha": {
        "center": (31.2070, 29.9348),
        "radius_m": 4000,
        "zoom": 14,
    },
}

ox.settings.log_console = False
ox.settings.use_cache = True


class GraphManager:

    def __init__(self) -> None:
        self._graph: Optional[nx.MultiDiGraph] = None
        self._place_name: Optional[str] = None
        self._node_ids: Optional[np.ndarray] = None   
        self._node_lats: Optional[np.ndarray] = None  
        self._node_lons: Optional[np.ndarray] = None 


    @property
    def graph(self):
        return self._graph

    @property
    def place_name(self) -> Optional[str]:
        return self._place_name

    @property
    def is_loaded(self) -> bool:
        return self._graph is not None

    def load_place(self, place_name: str, progress_cb: Optional[Callable] = None) -> None:
        if place_name not in PLACES:
            raise ValueError(f"Unknown place: {place_name!r}")

        def _p(msg: str) -> None:
            if progress_cb:
                progress_cb(msg)

        cache_file = CACHE_DIR / f"{_safe_name(place_name)}.pkl"

        if cache_file.exists():
            _p(f"Loading cached graph for {place_name}…")
            with open(cache_file, "rb") as f:
                self._graph = pickle.load(f)
        else:
            lat, lon = PLACES[place_name]["center"]
            radius = PLACES[place_name]["radius_m"]
            _p(f"Downloading road network for {place_name} from OpenStreetMap…")
            self._graph = ox.graph_from_point(
                (lat, lon),
                dist=radius,
                network_type="drive",
                simplify=True,
            )
            _p("Saving to cache…")
            with open(cache_file, "wb") as f:
                pickle.dump(self._graph, f)

        self._place_name = place_name
        self._build_spatial_index()
        _p(f"✓ {len(self._graph.nodes):,} nodes loaded for {place_name}")

    def _build_spatial_index(self) -> None:
        nodes = self._graph.nodes(data=True)
        ids, lats, lons = [], [], []
        for nid, data in nodes:
            ids.append(nid)
            lats.append(data["y"])
            lons.append(data["x"])
        self._node_ids  = np.array(ids,  dtype=np.int64)
        self._node_lats = np.array(lats, dtype=np.float64)
        self._node_lons = np.array(lons, dtype=np.float64)

    def get_nearest_node(self, lat: float, lon: float) -> int:
        if not self.is_loaded:
            raise RuntimeError("No graph loaded.")
        dlat = self._node_lats - lat
        dlon = self._node_lons - lon
        dist2 = dlat * dlat + dlon * dlon
        idx = int(np.argmin(dist2))
        return int(self._node_ids[idx])


    def find_shortest_path(
        self,
        src_lat: float, src_lon: float,
        dst_lat: float, dst_lon: float,
    ) -> tuple[float, list[int], list[tuple[float, float]]]:
        if not self.is_loaded:
            raise RuntimeError("No graph loaded.")

        src_node = self.get_nearest_node(src_lat, src_lon)
        dst_node = self.get_nearest_node(dst_lat, dst_lon)

        if src_node == dst_node:
            raise ValueError("Start and end are on the same road node — choose points further apart.")

        dist_m, node_path = dijkstra(self._graph, src_node, dst_node)

        coords = [
            (self._graph.nodes[n]["y"], self._graph.nodes[n]["x"])
            for n in node_path
        ]
        return dist_m / 1000.0, node_path, coords


    def get_place_info(self, place_name: Optional[str] = None) -> dict:
        name = place_name or self._place_name
        return PLACES.get(name, {"center": (31.4165, 31.8133), "zoom": 14})


def _safe_name(name: str) -> str:
    return name.replace(" – ", "_").replace(" ", "_").replace("/", "_")
