"""Standalone GUI for creating Breakout Forge stage definitions."""

from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path
import re
import shutil
import subprocess
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk

from PIL import Image, ImageTk


IMAGE_TYPES = (("画像ファイル", "*.png *.jpg *.jpeg *.webp"), ("すべてのファイル", "*.*"))


class StageEditor(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Breakout Forge Stage Editor")
        self.geometry("1000x680")
        self.minsize(820, 580)
        self.layers: list[dict[str, object]] = []
        self.current_file: Path | None = None
        self.loaded_stage_raw: dict[str, object] | None = None
        self.dirty = False
        self.loading = False
        self.preview_image: ImageTk.PhotoImage | None = None

        self.stage_id = tk.StringVar(value="my_stage")
        self.stage_name = tk.StringVar(value="My Stage")
        self.stage_number = tk.StringVar(value="1")
        self.stage_type = tk.StringVar(value="標準ブロック")
        self.columns = tk.StringVar(value="20")
        self.rows = tk.StringVar(value="15")
        self.ball_speed = tk.StringVar()
        self.block_hp = tk.StringVar(value="1")
        self.score = tk.StringVar(value="100")
        self.load_mode = tk.StringVar(value="keep_background")
        for variable in (
            self.stage_id, self.stage_name, self.stage_number, self.stage_type, self.columns, self.rows,
            self.ball_speed, self.block_hp, self.score, self.load_mode,
        ):
            variable.trace_add("write", self._mark_dirty)
        self.columns.trace_add("write", lambda *_args: self._draw_preview())
        self.rows.trace_add("write", lambda *_args: self._draw_preview())

        self._build_ui()
        self._refresh_mode()
        self._draw_preview()
        self.bind("<Control-s>", lambda _event: self.save())

    def _mark_dirty(self, *_args: object) -> None:
        if self.loading:
            return
        self.dirty = True
        if hasattr(self, "status"):
            self.status.set("未保存の変更があります")

    def _build_ui(self) -> None:
        toolbar = ttk.Frame(self, padding=(12, 10))
        toolbar.pack(fill="x")
        ttk.Button(toolbar, text="新規", command=self.new_stage).pack(side="left")
        ttk.Button(toolbar, text="ステージフォルダを開く…", command=self.open_stage).pack(side="left", padx=6)
        ttk.Button(toolbar, text="別名で保存…", command=self.save_as).pack(side="left")
        ttk.Button(toolbar, text="保存", command=self.save).pack(side="left", padx=6)
        ttk.Button(toolbar, text="保存してゲームで試す", command=self.play_stage).pack(side="left")
        ttk.Label(toolbar, text="Ctrl+S で保存", foreground="#666666").pack(side="right")

        body = ttk.Panedwindow(self, orient="horizontal")
        body.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        left = ttk.Frame(body, padding=10)
        right = ttk.Frame(body, padding=10)
        body.add(left, weight=3)
        body.add(right, weight=2)

        basic = ttk.LabelFrame(left, text="ステージ", padding=10)
        basic.pack(fill="x")
        self._entry_row(basic, "ステージID", self.stage_id, 0)
        self._entry_row(basic, "表示名", self.stage_name, 1)
        self._entry_row(basic, "何ステージ目", self.stage_number, 2)
        ttk.Label(basic, text="種類").grid(row=3, column=0, sticky="w", pady=4)
        type_box = ttk.Combobox(
            basic, textvariable=self.stage_type, state="readonly",
            values=("標準ブロック", "画像ステージ"), width=16,
        )
        type_box.grid(row=3, column=1, sticky="w", pady=4)
        type_box.bind("<<ComboboxSelected>>", lambda _event: self._refresh_mode())

        options = ttk.LabelFrame(left, text="ゲーム設定", padding=10)
        options.pack(fill="x", pady=(10, 0))
        self._entry_row(options, "分割 列数", self.columns, 0)
        self._entry_row(options, "分割 行数", self.rows, 1)
        self._entry_row(options, "ボール速度（空欄なら既定値）", self.ball_speed, 2)
        self._entry_row(options, "ブロック耐久値", self.block_hp, 3)
        self._entry_row(options, "破壊時の得点", self.score, 4)
        ttk.Label(options, text="画像背景").grid(row=5, column=0, sticky="w", pady=4)
        ttk.Combobox(
            options, textvariable=self.load_mode, state="readonly",
            values=("keep_background", "remove_background"), width=20,
        ).grid(row=5, column=1, sticky="w", pady=4)
        ttk.Label(
            options, text="画像ステージでは列数・行数がタイル分割数になります。",
            foreground="#666666", wraplength=350,
        ).grid(row=6, column=0, columnspan=2, sticky="w", pady=(6, 0))

        self.layer_frame = ttk.LabelFrame(left, text="画像レイヤー（下から上の順）", padding=8)
        self.layer_frame.pack(fill="both", expand=True, pady=(10, 0))
        self.layer_list = tk.Listbox(self.layer_frame, height=6, exportselection=False)
        self.layer_list.pack(fill="both", expand=True)
        self.layer_list.bind("<<ListboxSelect>>", lambda _event: self._draw_preview())
        layer_buttons = ttk.Frame(self.layer_frame)
        layer_buttons.pack(fill="x", pady=(7, 0))
        self.add_image_button = ttk.Button(layer_buttons, text="画像を追加…", command=self.add_images)
        self.add_image_button.pack(side="left")
        ttk.Button(layer_buttons, text="削除", command=self.remove_layer).pack(side="left", padx=4)
        ttk.Button(layer_buttons, text="耐久値…", command=self.set_layer_hp).pack(side="left")
        ttk.Button(layer_buttons, text="↑", width=3, command=lambda: self.move_layer(-1)).pack(side="right")
        ttk.Button(layer_buttons, text="↓", width=3, command=lambda: self.move_layer(1)).pack(side="right", padx=4)

        preview_box = ttk.LabelFrame(right, text="プレビュー", padding=8)
        preview_box.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(preview_box, background="#101218", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda _event: self._draw_preview())
        ttk.Label(
            right, text="画像は追加順に重なります。↑↓でレイヤーの順番を変更できます。",
            wraplength=320, foreground="#555555",
        ).pack(fill="x", pady=(8, 0))
        self.status = tk.StringVar(value="新しいステージを作成中")
        ttk.Label(self, textvariable=self.status, anchor="w", padding=(12, 5)).pack(fill="x")

    @staticmethod
    def _entry_row(parent: ttk.Widget, label: str, variable: tk.StringVar, row: int) -> None:
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", pady=4, padx=(0, 10))
        ttk.Entry(parent, textvariable=variable, width=24).grid(row=row, column=1, sticky="ew", pady=4)
        parent.columnconfigure(1, weight=1)

    def _refresh_mode(self) -> None:
        is_image = self.stage_type.get() == "画像ステージ"
        state = "normal" if is_image else "disabled"
        for child in self.layer_frame.winfo_children():
            self._set_children_state(child, state)
        self.add_image_button.configure(state="normal")
        self._draw_preview()

    @classmethod
    def _set_children_state(cls, widget: tk.Widget, state: str) -> None:
        try:
            widget.configure(state=state)
        except tk.TclError:
            pass
        for child in widget.winfo_children():
            cls._set_children_state(child, state)

    def new_stage(self) -> None:
        if self.dirty and not messagebox.askyesno("新規ステージ", "未保存の変更を破棄して新規作成しますか？", parent=self):
            return
        self.loading = True
        self.current_file = None
        self.loaded_stage_raw = None
        self.layers.clear()
        self.stage_id.set("my_stage")
        self.stage_name.set("My Stage")
        self.stage_number.set("1")
        self.stage_type.set("標準ブロック")
        self.columns.set("20")
        self.rows.set("15")
        self.ball_speed.set("")
        self.block_hp.set("1")
        self.score.set("100")
        self.load_mode.set("keep_background")
        self._refresh_layer_list()
        self._refresh_mode()
        self.loading = False
        self.dirty = False
        self.status.set("新しいステージを作成中")

    def add_images(self) -> None:
        paths = filedialog.askopenfilenames(parent=self, title="ステージ画像を選択", filetypes=IMAGE_TYPES)
        if not paths:
            return
        added = False
        for value in paths:
            path = Path(value)
            try:
                with Image.open(path) as image:
                    image.verify()
            except Exception as exc:
                messagebox.showerror("画像を開けません", f"{path.name}\n{exc}", parent=self)
                continue
            layer_id = re.sub(r"[^A-Za-z0-9_-]+", "_", path.stem).strip("_") or "layer"
            base_id = layer_id
            suffix = 2
            existing_ids = {str(layer["id"]) for layer in self.layers}
            while layer_id in existing_ids:
                layer_id = f"{base_id}_{suffix}"
                suffix += 1
            image_name = path.name
            existing_names = {str(layer["image_name"]).casefold() for layer in self.layers}
            base_name, extension = path.stem, path.suffix
            suffix = 2
            while image_name.casefold() in existing_names:
                image_name = f"{base_name}_{suffix}{extension}"
                suffix += 1
            self.layers.append({"id": layer_id, "source": path, "image_name": image_name, "hp": 1})
            added = True
        if not added:
            return
        self.stage_type.set("画像ステージ")
        self._refresh_layer_list()
        self._refresh_mode()
        self._mark_dirty()

    def _refresh_layer_list(self, selected: int | None = None) -> None:
        if not hasattr(self, "layer_list"):
            return
        self.layer_list.delete(0, "end")
        for index, layer in enumerate(self.layers):
            source = Path(layer["source"])
            self.layer_list.insert("end", f"{index + 1}. {source.name}  (HP {layer['hp']})")
        if selected is not None and self.layers:
            selected = max(0, min(selected, len(self.layers) - 1))
            self.layer_list.selection_set(selected)
            self.layer_list.activate(selected)
        self._draw_preview()

    def _selected_layer_index(self) -> int | None:
        selection = self.layer_list.curselection()
        return int(selection[0]) if selection else None

    def remove_layer(self) -> None:
        index = self._selected_layer_index()
        if index is None:
            return
        self.layers.pop(index)
        if not self.layers:
            self.stage_type.set("標準ブロック")
        self._refresh_layer_list(index)
        self._refresh_mode()
        self._mark_dirty()

    def set_layer_hp(self) -> None:
        index = self._selected_layer_index()
        if index is None:
            messagebox.showinfo("レイヤーを選択", "耐久値を変えるレイヤーを選択してください。", parent=self)
            return
        value = simpledialog.askinteger(
            "レイヤー耐久値", "壊すのに必要なヒット数:", parent=self,
            initialvalue=int(self.layers[index]["hp"]), minvalue=1,
        )
        if value is not None:
            self.layers[index]["hp"] = value
            self._refresh_layer_list(index)
            self._mark_dirty()

    def move_layer(self, offset: int) -> None:
        index = self._selected_layer_index()
        target = index + offset if index is not None else -1
        if index is None or not 0 <= target < len(self.layers):
            return
        self.layers[index], self.layers[target] = self.layers[target], self.layers[index]
        self._refresh_layer_list(target)
        self._mark_dirty()

    def _draw_preview(self) -> None:
        if not hasattr(self, "canvas"):
            return
        self.canvas.delete("all")
        width = max(self.canvas.winfo_width(), 100)
        height = max(self.canvas.winfo_height(), 100)
        margin = 18
        grid_w = width - margin * 2
        grid_h = height - margin * 2
        if grid_w < 10 or grid_h < 10:
            return
        cols = self._safe_dimension(self.columns.get(), 20)
        rows = self._safe_dimension(self.rows.get(), 15)
        if self.stage_type.get() == "画像ステージ" and self.layers:
            try:
                target_size = (max(1, int(grid_w)), max(1, int(grid_h)))
                composite = Image.new("RGBA", target_size, (16, 18, 24, 255))
                for layer in self.layers:
                    with Image.open(Path(layer["source"])) as source:
                        image = source.convert("RGBA").resize(target_size, Image.Resampling.LANCZOS)
                    composite.alpha_composite(image)
                self.preview_image = ImageTk.PhotoImage(composite)
                x, y = margin, margin
                self.canvas.create_image(x, y, image=self.preview_image, anchor="nw")
                grid_w, grid_h = self.preview_image.width(), self.preview_image.height()
                margin_x, margin_y = x, y
            except Exception:
                margin_x = margin_y = margin
        else:
            margin_x, margin_y = margin, margin
            cell_w, cell_h = grid_w / cols, grid_h / rows
            for row in range(rows):
                for col in range(cols):
                    x1, y1 = margin_x + col * cell_w, margin_y + row * cell_h
                    self.canvas.create_rectangle(x1, y1, x1 + cell_w, y1 + cell_h,
                                                 fill="#6eaae6", outline="#101218", width=1)
        if self.stage_type.get() == "画像ステージ" and self.layers:
            for col in range(cols + 1):
                x = margin_x + col * grid_w / cols
                self.canvas.create_line(x, margin_y, x, margin_y + grid_h, fill="#ffffff", stipple="gray50")
            for row in range(rows + 1):
                y = margin_y + row * grid_h / rows
                self.canvas.create_line(margin_x, y, margin_x + grid_w, y, fill="#ffffff", stipple="gray50")
        if self.stage_type.get() == "画像ステージ" and not self.layers:
            self.canvas.create_text(width / 2, height / 2, text="画像を追加してください", fill="white")

    @staticmethod
    def _safe_dimension(raw: str, fallback: int) -> int:
        try:
            return max(1, min(100, int(raw)))
        except ValueError:
            return fallback

    def _build_stage(self) -> dict[str, object]:
        stage_id = self.stage_id.get().strip()
        if not re.fullmatch(r"[A-Za-z0-9_-]+", stage_id):
            raise ValueError("ステージIDは半角英数字、ハイフン、アンダースコアで入力してください。")
        name = self.stage_name.get().strip()
        if not name:
            raise ValueError("表示名を入力してください。")
        stage_number = self._positive_int(self.stage_number.get(), "ステージ番号")
        columns = self._positive_int(self.columns.get(), "列数")
        rows = self._positive_int(self.rows.get(), "行数")
        if columns > 100 or rows > 100:
            raise ValueError("列数と行数は100以下にしてください。")

        stage = deepcopy(self.loaded_stage_raw) if self.loaded_stage_raw is not None else {}
        settings = stage.get("settings", {})
        if not isinstance(settings, dict):
            settings = {}
        settings = deepcopy(settings)
        gameplay = settings.get("gameplay", {})
        if not isinstance(gameplay, dict):
            gameplay = {}
        gameplay = deepcopy(gameplay)
        if self.ball_speed.get().strip():
            try:
                speed = float(self.ball_speed.get())
            except ValueError as exc:
                raise ValueError("ボール速度は0より大きい数を入力してください。") from exc
            if speed <= 0:
                raise ValueError("ボール速度は0より大きい数を入力してください。")
            gameplay["ball_speed"] = speed
        if gameplay:
            settings["gameplay"] = gameplay
        stage.update({"format_version": 1, "id": stage_id, "name": name, "stage_number": stage_number})
        if self.stage_type.get() == "標準ブロック":
            hp = self._positive_int(self.block_hp.get(), "ブロック耐久値")
            score = self._non_negative_int(self.score.get(), "破壊時の得点")
            stage_size = settings.get("stage_size", {})
            stage_size = deepcopy(stage_size) if isinstance(stage_size, dict) else {}
            stage_size.update({"columns": columns, "rows": rows})
            settings["stage_size"] = stage_size
            standard = settings.get("standard_stage", {})
            standard = deepcopy(standard) if isinstance(standard, dict) else {}
            standard.update({"block_hp": hp, "score_per_layer": score})
            settings["standard_stage"] = standard
        else:
            if not self.layers:
                raise ValueError("画像ステージには画像レイヤーを1つ以上追加してください。")
            image_settings = settings.get("break_image", {})
            image_settings = deepcopy(image_settings) if isinstance(image_settings, dict) else {}
            split = image_settings.get("split", {})
            split = deepcopy(split) if isinstance(split, dict) else {}
            split.update({"columns": columns, "rows": rows})
            image_settings.update({"split": split, "load_mode": self.load_mode.get()})
            settings["break_image"] = image_settings
            prior_layers = stage.get("layers", [])
            prior_by_id = {
                str(item.get("id")): item
                for item in prior_layers
                if isinstance(item, dict)
            } if isinstance(prior_layers, list) else {}
            updated_layers = []
            for layer in self.layers:
                item = deepcopy(prior_by_id.get(str(layer["id"]), {}))
                item.update({
                    "id": str(layer["id"]),
                    "image": str(layer["image_name"]),
                    "hp": int(layer["hp"]),
                })
                item.setdefault("collidable", True)
                item.setdefault("destructible", True)
                item.setdefault("visible", True)
                updated_layers.append(item)
            stage["layers"] = updated_layers
        stage["settings"] = settings
        return stage

    @staticmethod
    def _positive_int(raw: str, label: str) -> int:
        try:
            value = int(raw)
        except ValueError as exc:
            raise ValueError(f"{label}は1以上の整数で入力してください。") from exc
        if value < 1:
            raise ValueError(f"{label}は1以上の整数で入力してください。")
        return value

    @staticmethod
    def _non_negative_int(raw: str, label: str) -> int:
        try:
            value = int(raw)
        except ValueError as exc:
            raise ValueError(f"{label}は0以上の整数で入力してください。") from exc
        if value < 0:
            raise ValueError(f"{label}は0以上の整数で入力してください。")
        return value

    def open_stage(self) -> None:
        selected = filedialog.askdirectory(
            parent=self, title="既存のステージフォルダを選択",
        )
        if not selected:
            return
        if self.dirty and not messagebox.askyesno(
            "ステージを開く", "未保存の変更を破棄して別のステージを開きますか？", parent=self
        ):
            return
        self.loading = True
        path = Path(selected) / "stage.json"
        try:
            raw = json.loads(path.read_text(encoding="utf-8-sig"))
            self._load_stage(path, raw)
        except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError, AttributeError) as exc:
            messagebox.showerror("ステージを開けません", str(exc), parent=self)
        finally:
            self.loading = False

    def _load_stage(self, path: Path, raw: dict[str, object]) -> None:
        if raw.get("format_version") != 1:
            raise ValueError("対応しているステージ形式は format_version 1 です。")
        self.stage_id.set(str(raw["id"]))
        self.stage_name.set(str(raw["name"]))
        self.stage_number.set(str(raw.get("stage_number", 1)))
        self.loaded_stage_raw = deepcopy(raw)
        settings = raw.get("settings", {})
        if not isinstance(settings, dict):
            raise ValueError("settings は JSON オブジェクトではありません。")
        gameplay = settings.get("gameplay", {})
        self.ball_speed.set(str(gameplay.get("ball_speed", "")) if isinstance(gameplay, dict) else "")
        layers = raw.get("layers", [])
        self.layers.clear()
        if layers:
            self.stage_type.set("画像ステージ")
            image_settings = settings.get("break_image", {})
            split = image_settings.get("split", {}) if isinstance(image_settings, dict) else {}
            self.columns.set(str(split.get("columns", 20)))
            self.rows.set(str(split.get("rows", 15)))
            if isinstance(image_settings, dict):
                self.load_mode.set(str(image_settings.get("load_mode", "keep_background")))
            for item in layers:
                image_name = Path(str(item["image"]))
                image_path = (path.parent / image_name).resolve()
                try:
                    image_path.relative_to(path.parent.resolve())
                except ValueError as exc:
                    raise ValueError("ステージフォルダ外の画像を参照しています。") from exc
                if not image_path.is_file():
                    raise FileNotFoundError(f"画像が見つかりません: {image_path}")
                self.layers.append({
                    "id": str(item.get("id", image_path.stem)),
                    "source": image_path,
                    "image_name": str(item["image"]),
                    "hp": int(item.get("hp", 1)),
                })
        else:
            self.stage_type.set("標準ブロック")
            grid = settings.get("stage_size", {})
            standard = settings.get("standard_stage", {})
            self.columns.set(str(grid.get("columns", 20)))
            self.rows.set(str(grid.get("rows", 15)))
            self.block_hp.set(str(standard.get("block_hp", 1)))
            self.score.set(str(standard.get("score_per_layer", 100)))
        self.current_file = path
        self._refresh_layer_list()
        self._refresh_mode()
        self.dirty = False
        self.status.set(str(path))

    def save(self) -> None:
        if self.current_file is None:
            self.save_as()
            return
        try:
            stage = self._build_stage()
            self._write_stage(self.current_file.parent, stage)
        except (OSError, ValueError) as exc:
            messagebox.showerror("保存できません", str(exc), parent=self)
            return
        self.dirty = False
        self.status.set(f"保存しました: {self.current_file}")
        messagebox.showinfo("保存完了", f"ステージを保存しました。\n{self.current_file}", parent=self)

    def play_stage(self) -> None:
        self.save()
        if self.current_file is None or self.dirty:
            return
        executable = self.current_file.parent.parent.parent / "BreakoutForge.exe"
        if not executable.is_file():
            selected = filedialog.askopenfilename(
                parent=self,
                title="BreakoutForge.exe を選択",
                filetypes=(("Breakout Forge", "BreakoutForge.exe"), ("実行ファイル", "*.exe")),
            )
            if not selected:
                return
            executable = Path(selected)
        try:
            subprocess.Popen(
                [str(executable), "--stage", str(self.stage_id.get().strip())],
                cwd=executable.parent,
            )
        except OSError as exc:
            messagebox.showerror("ゲームを起動できません", str(exc), parent=self)
            return
        messagebox.showinfo(
            "ゲームを起動しました",
            "保存したステージでゲームを起動しました。\n起動中のゲームがあれば閉じてください。",
            parent=self,
        )

    def save_as(self) -> None:
        try:
            stage = self._build_stage()
        except ValueError as exc:
            messagebox.showerror("入力を確認してください", str(exc), parent=self)
            return
        parent = filedialog.askdirectory(parent=self, title="ゲームの stages フォルダを選択")
        if not parent:
            return
        stage_dir = Path(parent) / str(stage["id"])
        stage_file = stage_dir / "stage.json"
        if stage_file.exists() and not messagebox.askyesno(
            "上書き確認", f"既存のステージを上書きしますか？\n{stage_file}", parent=self
        ):
            return
        try:
            self._write_stage(stage_dir, stage)
        except (OSError, ValueError) as exc:
            messagebox.showerror("保存できません", str(exc), parent=self)
            return
        self.current_file = stage_file
        self.dirty = False
        self.status.set(f"保存しました: {stage_file}")
        messagebox.showinfo("保存完了", f"ステージを保存しました。\n{stage_file}", parent=self)

    def _write_stage(self, stage_dir: Path, stage: dict[str, object]) -> None:
        stage_dir.mkdir(parents=True, exist_ok=True)
        if self.stage_type.get() == "画像ステージ":
            for layer in self.layers:
                source = Path(layer["source"])
                target = stage_dir / str(layer["image_name"])
                target.parent.mkdir(parents=True, exist_ok=True)
                if source.resolve() != target.resolve():
                    shutil.copy2(source, target)
        stage_file = stage_dir / "stage.json"
        stage_file.write_text(json.dumps(stage, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    StageEditor().mainloop()
