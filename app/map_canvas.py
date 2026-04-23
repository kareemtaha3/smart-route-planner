
from typing import Callable, Optional
import tkinter as tk
import tkintermapview


OSM_TILE = "https://tile.openstreetmap.org/{z}/{x}/{y}.png"


class MapCanvas:



    _COLOR_START  = "#00e676"
    _COLOR_END    = "#ff5252"
    _COLOR_PATH   = "#f6c90e"
    _COLOR_PATH2  = "#d4a900"

    def __init__(self, parent: tk.Widget, on_click: Callable[[float, float], None]) -> None:
        self._on_click = on_click
        self._start_marker = None
        self._end_marker   = None
        self._path_obj     = None

        self._build(parent)

    def _build(self, parent: tk.Widget) -> None:
        self._map = tkintermapview.TkinterMapView(
            parent,
            corner_radius=0,
        )
        self._map.pack(fill="both", expand=True)

        self._map.set_tile_server(OSM_TILE, max_zoom=19)

        self._map.set_position(26.8, 30.8)
        self._map.set_zoom(6)

        self._map.add_left_click_map_command(self._handle_click)

    def set_view(self, lat: float, lon: float, zoom: int = 14) -> None:
        self._map.set_position(lat, lon)
        self._map.set_zoom(zoom)

    def place_marker(self, lat: float, lon: float, kind: str) -> None:

        label = "A  Start" if kind == "start" else "B  End"
        color = self._COLOR_START if kind == "start" else self._COLOR_END

        if kind == "start":
            if self._start_marker:
                self._start_marker.delete()
            self._start_marker = self._map.set_marker(
                lat, lon,
                text=label,
                marker_color_circle=color,
                marker_color_outside=color,
                text_color="white",
                font="Arial 10 bold",
            )
        else:
            if self._end_marker:
                self._end_marker.delete()
            self._end_marker = self._map.set_marker(
                lat, lon,
                text=label,
                marker_color_circle=color,
                marker_color_outside=color,
                text_color="white",
                font="Arial 10 bold",
            )

    def draw_path(self, coords: list[tuple[float, float]]) -> None:

        self._clear_path()
        if len(coords) < 2:
            return
        self._path_obj = self._map.set_path(
            coords,
            color=self._COLOR_PATH,
            width=5,
        )

    def clear_all(self) -> None:
        self._clear_markers()
        self._clear_path()

    def _clear_path(self) -> None:
        if self._path_obj:
            try:
                self._path_obj.delete()
            except Exception:
                pass
            self._path_obj = None

    def _clear_markers(self) -> None:
        for m in [self._start_marker, self._end_marker]:
            if m:
                try:
                    m.delete()
                except Exception:
                    pass
        self._start_marker = None
        self._end_marker   = None

    def _handle_click(self, coords: tuple[float, float]) -> None:
        if coords:
            self._on_click(coords[0], coords[1])
