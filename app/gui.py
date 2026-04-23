"""
Main Tkinter GUI — Smart Route PlannerDark-themed window with city selector, coordinate inputs, and embedded map canvas.
"""

import threading
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional

from app.graph_manager import GraphManager, PLACES
from app.map_canvas import MapCanvas

C_BG       = "#0d1117" 
C_SURFACE  = "#161b22"   
C_BORDER   = "#30363d"   
C_TEXT     = "#e6edf3"  
C_MUTED    = "#8b949e"   
C_ACCENT   = "#f6c90e"  
C_GREEN    = "#00e676"   
C_RED      = "#ff5252"   
C_BTN_BG   = "#21262d"   
C_BTN_HOV  = "#30363d"   
C_INPUT_BG = "#0d1117"  

FONT_TITLE  = ("Segoe UI", 15, "bold")
FONT_LABEL  = ("Segoe UI", 10)
FONT_SMALL  = ("Segoe UI", 9)
FONT_MONO   = ("Courier New", 9)
FONT_STATUS = ("Segoe UI", 10)


class SmartRoutePlannerApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Smart Route Planner — Egypt 🇪🇬")
        self.configure(bg=C_BG)
        self.geometry("1280x800")
        self.minsize(1000, 680)

        self._gm = GraphManager()
        self._click_state: int = 0      
        self._src: Optional[tuple] = None  
        self._dst: Optional[tuple] = None

        self._build_ui()
        self._style_ttk()


    def _build_ui(self) -> None:

        header = tk.Frame(self, bg=C_SURFACE, height=56)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="🗺  Smart Route Planner",
            font=FONT_TITLE,
            bg=C_SURFACE, fg=C_TEXT,
        ).pack(side="left", padx=20, pady=12)

        tk.Label(
            header,
            text="Powered by OpenStreetMap · Dijkstra's Algorithm",
            font=FONT_SMALL,
            bg=C_SURFACE, fg=C_MUTED,
        ).pack(side="left", padx=4, pady=12)


        body = tk.Frame(self, bg=C_BG)
        body.pack(fill="both", expand=True)


        left = tk.Frame(body, bg=C_SURFACE, width=290)
        left.pack(side="left", fill="y", padx=(10, 0), pady=10)
        left.pack_propagate(False)

        self._build_left_panel(left)


        map_frame = tk.Frame(body, bg=C_BG)
        map_frame.pack(side="left", fill="both", expand=True, padx=10, pady=10)

        self._canvas = MapCanvas(map_frame, on_click=self._on_map_click)

        self._status_var = tk.StringVar(value="Select a city and load the map to get started.")
        status_bar = tk.Frame(self, bg=C_SURFACE, height=30)
        status_bar.pack(fill="x", side="bottom")
        status_bar.pack_propagate(False)
        tk.Label(
            status_bar,
            textvariable=self._status_var,
            font=FONT_STATUS, bg=C_SURFACE, fg=C_MUTED,
            anchor="w",
        ).pack(side="left", padx=14, pady=5)

    def _build_left_panel(self, parent: tk.Frame) -> None:
        pad = {"padx": 14, "pady": 6}

        self._section_label(parent, "📍 City / District")

        self._city_var = tk.StringVar(value=list(PLACES.keys())[0])
        city_combo = ttk.Combobox(
            parent,
            textvariable=self._city_var,
            values=list(PLACES.keys()),
            state="readonly",
            font=FONT_LABEL,
        )
        city_combo.pack(fill="x", **pad)

        self._btn_load = self._make_button(
            parent, "  Load Map", self._load_map,
            accent=True,
        )
        self._btn_load.pack(fill="x", **pad)

        self._sep(parent)

        self._section_label(parent, "🟢 Start Point")
        tk.Label(
            parent, text="Click on the map  — or type coordinates below:",
            font=FONT_SMALL, bg=C_SURFACE, fg=C_MUTED, wraplength=240, justify="left",
        ).pack(fill="x", padx=14)

        self._src_lat_var = tk.StringVar()
        self._src_lon_var = tk.StringVar()
        self._coord_row(parent, "Latitude",  self._src_lat_var, "31.4175")
        self._coord_row(parent, "Longitude", self._src_lon_var, "31.8100")

        self._sep(parent)

        self._section_label(parent, "🔴 End Point")
        tk.Label(
            parent, text="Click on the map  — or type coordinates below:",
            font=FONT_SMALL, bg=C_SURFACE, fg=C_MUTED, wraplength=240, justify="left",
        ).pack(fill="x", padx=14)

        self._dst_lat_var = tk.StringVar()
        self._dst_lon_var = tk.StringVar()
        self._coord_row(parent, "Latitude",  self._dst_lat_var, "31.4220")
        self._coord_row(parent, "Longitude", self._dst_lon_var, "31.8200")

        self._sep(parent)


        self._make_button(
            parent, "  Set Markers from Fields", self._set_markers_from_fields
        ).pack(fill="x", **pad)

        self._btn_find = self._make_button(
            parent, "  Find Shortest Path", self._find_path,
            accent=True, state="disabled",
        )
        self._btn_find.pack(fill="x", **pad)

        self._make_button(
            parent, "  Reset", self._reset
        ).pack(fill="x", **pad)

        self._sep(parent)

        self._section_label(parent, "📊 Result")
        self._result_var = tk.StringVar(value="—")
        tk.Label(
            parent,
            textvariable=self._result_var,
            font=FONT_MONO, bg=C_SURFACE, fg=C_ACCENT,
            wraplength=250, justify="left",
        ).pack(fill="x", padx=14, pady=4)

        # Legend
        self._sep(parent)
        legend = tk.Frame(parent, bg=C_SURFACE)
        legend.pack(fill="x", padx=14, pady=4)
        for color, text in [(C_GREEN, "Start (A)"), (C_RED, "End (B)"), (C_ACCENT, "Shortest Path")]:
            row = tk.Frame(legend, bg=C_SURFACE)
            row.pack(anchor="w", pady=1)
            tk.Label(row, text="●", fg=color, bg=C_SURFACE, font=("Segoe UI", 12)).pack(side="left")
            tk.Label(row, text=f"  {text}", fg=C_MUTED, bg=C_SURFACE, font=FONT_SMALL).pack(side="left")



    def _section_label(self, parent, text: str) -> None:
        tk.Label(
            parent, text=text,
            font=("Segoe UI", 10, "bold"),
            bg=C_SURFACE, fg=C_TEXT,
            anchor="w",
        ).pack(fill="x", padx=14, pady=(10, 2))

    def _sep(self, parent) -> None:
        tk.Frame(parent, bg=C_BORDER, height=1).pack(fill="x", padx=14, pady=6)

    def _coord_row(self, parent, label: str, var: tk.StringVar, placeholder: str) -> None:
        row = tk.Frame(parent, bg=C_SURFACE)
        row.pack(fill="x", padx=14, pady=2)
        tk.Label(row, text=label, font=FONT_SMALL, bg=C_SURFACE, fg=C_MUTED, width=10, anchor="w").pack(side="left")
        entry = tk.Entry(
            row, textvariable=var,
            font=FONT_MONO, bg=C_INPUT_BG, fg=C_TEXT,
            insertbackground=C_TEXT,
            relief="flat", bd=4,
        )
        entry.pack(side="left", fill="x", expand=True)
        var.set(placeholder)

    def _make_button(
        self, parent, text: str, command,
        accent: bool = False, state: str = "normal",
    ) -> tk.Button:
        bg = C_ACCENT if accent else C_BTN_BG
        fg = "#0d1117" if accent else C_TEXT
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            font=("Segoe UI", 10, "bold") if accent else FONT_LABEL,
            bg=bg, fg=fg,
            activebackground=C_BTN_HOV, activeforeground=C_TEXT,
            relief="flat", bd=0,
            pady=7,
            cursor="hand2",
            state=state,
        )
        btn.bind("<Enter>", lambda e: btn.config(bg=C_BTN_HOV if not accent else "#d4a900"))
        btn.bind("<Leave>", lambda e: btn.config(bg=bg))
        return btn

    def _style_ttk(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "TCombobox",
            fieldbackground=C_INPUT_BG,
            background=C_BTN_BG,
            foreground=C_TEXT,
            selectbackground=C_ACCENT,
            selectforeground="#0d1117",
            bordercolor=C_BORDER,
            arrowcolor=C_TEXT,
        )

    def _set_status(self, msg: str) -> None:
        self._status_var.set(msg)
        self.update_idletasks()


    def _load_map(self) -> None:
        place = self._city_var.get()
        self._btn_load.config(state="disabled", text="  Loading…")
        self._btn_find.config(state="disabled")
        self._reset_state()

        def _worker():
            try:
                self._gm.load_place(place, progress_cb=self._set_status)
                self.after(0, self._on_graph_loaded)
            except Exception as exc:
                self.after(0, lambda: messagebox.showerror("Load Error", str(exc)))
                self.after(0, lambda: self._btn_load.config(state="normal", text="  Load Map"))

        threading.Thread(target=_worker, daemon=True).start()

    def _on_graph_loaded(self) -> None:
        self._btn_load.config(state="normal", text="  Load Map")
        info = self._gm.get_place_info()
        lat, lon = info["center"]
        zoom = info.get("zoom", 14)
        self._canvas.set_view(lat, lon, zoom)
        self._set_status(f"Map loaded: {self._city_var.get()}. Click the map to set Start (A) point.")

    def _on_map_click(self, lat: float, lon: float) -> None:
    
        if not self._gm.is_loaded:
            self._set_status("⚠  Load a map first.")
            return

        if self._click_state == 0 or self._click_state == 2:
            # Set start point
            self._click_state = 1
            self._src = (lat, lon)
            self._src_lat_var.set(f"{lat:.6f}")
            self._src_lon_var.set(f"{lon:.6f}")
            self._canvas.place_marker(lat, lon, "start")
            self._set_status(f"Start set: ({lat:.5f}, {lon:.5f}). Now click to set End (B) point.")
        else:
            # Set end point
            self._click_state = 2
            self._dst = (lat, lon)
            self._dst_lat_var.set(f"{lat:.6f}")
            self._dst_lon_var.set(f"{lon:.6f}")
            self._canvas.place_marker(lat, lon, "end")
            self._btn_find.config(state="normal")
            self._set_status(f"End set: ({lat:.5f}, {lon:.5f}). Click 'Find Shortest Path'.")

    def _set_markers_from_fields(self) -> None:
    
        if not self._gm.is_loaded:
            messagebox.showwarning("No Map", "Please load a map first.")
            return
        try:
            src_lat = float(self._src_lat_var.get())
            src_lon = float(self._src_lon_var.get())
            dst_lat = float(self._dst_lat_var.get())
            dst_lon = float(self._dst_lon_var.get())
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter valid decimal numbers for all coordinates.")
            return

        self._src = (src_lat, src_lon)
        self._dst = (dst_lat, dst_lon)
        self._click_state = 2

        self._canvas.place_marker(src_lat, src_lon, "start")
        self._canvas.place_marker(dst_lat, dst_lon, "end")
        self._btn_find.config(state="normal")
        self._set_status(f"Markers set from fields. Click 'Find Shortest Path'.")

    def _find_path(self) -> None:
        if not self._src or not self._dst:
            messagebox.showwarning("No Route", "Please set both start and end points first.")
            return

        self._btn_find.config(state="disabled", text="  Computing…")
        self._set_status("Running Dijkstra's algorithm…")

        src_lat, src_lon = self._src
        dst_lat, dst_lon = self._dst

        def _worker():
            try:
                dist_km, node_path, coords = self._gm.find_shortest_path(
                    src_lat, src_lon, dst_lat, dst_lon
                )
                self.after(0, lambda: self._on_path_found(dist_km, node_path, coords))
            except ValueError as exc:
                self.after(0, lambda: messagebox.showerror("No Path", str(exc)))
                self.after(0, lambda: self._btn_find.config(state="normal", text="  Find Shortest Path"))
            except Exception as exc:
                self.after(0, lambda: messagebox.showerror("Error", str(exc)))
                self.after(0, lambda: self._btn_find.config(state="normal", text="  Find Shortest Path"))

        threading.Thread(target=_worker, daemon=True).start()

    def _on_path_found(
        self,
        dist_km: float,
        node_path: list,
        coords: list,
    ) -> None:
        self._canvas.draw_path(coords)
        self._btn_find.config(state="normal", text="  Find Shortest Path")
        result = (
            f"Distance : {dist_km:.3f} km\n"
            f"Nodes    : {len(node_path)}\n"
            f"Segments : {len(node_path) - 1}"
        )
        self._result_var.set(result)
        self._set_status(
            f"✅ Shortest path found — {dist_km:.3f} km  |  {len(node_path)} nodes"
        )

    def _reset(self) -> None:
        self._reset_state()
        self._canvas.clear_all()
        self._result_var.set("—")
        self._set_status("Markers cleared. Click the map to set a new Start (A) point.")

    def _reset_state(self) -> None:
        self._click_state = 0
        self._src = None
        self._dst = None
        self._btn_find.config(state="disabled", text="  Find Shortest Path")
