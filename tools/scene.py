"""Writing scene files: colours, transforms, shapes, scripts and text."""

import json
import math

FONT = "fonts/ChakraPetch-Bold.ttf"


def linear(c):
    """Colours here are written as a paint program shows them; the engine blends in linear light."""
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def colour(rgb, a=1.0):
    return [round(linear(c), 4) for c in rgb[:3]] + [rgb[3] if len(rgb) == 4 else a]


def shade(rgb, k, a=None):
    """A colour made lighter (k > 1) or darker (k < 1), optionally see-through."""
    out = tuple(min(1.0, c * k) for c in rgb[:3])
    return out if a is None else (*out, a)


def quat_z(angle):
    return [0.0, 0.0, round(math.sin(angle / 2), 6), round(math.cos(angle / 2), 6)]


def transform(x, y, z=0.0, sx=1.0, sy=1.0, angle=0.0):
    return {"position": [round(x, 4), round(y, 4), z], "rotation": quat_z(angle),
            "scale": [round(sx, 4), round(sy, 4), 1.0]}


def shape(kind, fill, stroke=(0, 0, 0, 0), width=0.0, layer=0, **extra):
    data = {"kind": kind, "fill": colour(fill), "stroke": colour(stroke),
            "stroke_width": width, "layer": layer}
    data.update(extra)
    return {"sindri.shape": data}


def script(source, name, **properties):
    data = {"source": source, "script": name}
    if properties:
        data["properties"] = properties
    return {"sindri.script": data}


def text(content, size, rgba, layer=120, anchor="center"):
    return {"sindri.ui.text": {"text": content, "font": FONT, "font_size": size,
                               "line_height": round(size * 1.2, 4), "anchor": anchor,
                               "color": colour(rgba), "layer": layer, "line_align": "center",
                               "shadow": {"offset": [0.0, -0.004], "color": [0, 0, 0, 0.55],
                                          "softness": 0.004}}}


def ui_shape(rgba, layer=110, radius=0.25):
    return {"sindri.ui.shape": {"kind": "rect", "fill": colour(rgba), "layer": layer,
                                "corner_radius": radius, "anchor": "center"}}


class Scene:
    def __init__(self, name):
        self.name = name
        self.entities = []

    def add(self, id, name, tf=None, parent=None, tags=None, classes=None, **components):
        """An entity. `classes` are its Weave roles: `ui.weave` says how they look."""
        entity = {"id": id, "name": name}
        if tf:
            entity["transform_3d"] = tf
        comps = {}
        for value in components.values():
            comps.update(value)
        if tags:
            comps["sindri.tags"] = {"tags": tags}
        if classes:
            comps["weave.style"] = {"classes": list(classes)}
        entity["components"] = comps
        if parent:
            entity["parent"] = parent
        self.entities.append(entity)
        return id

    def button(self, id, name, x, y, w, h, label, size=0.06, fill=(1, 1, 1, 0.16),
               classes=(), parent=None, layer=110):
        """A button: its shape is what is pressed, and its label sits centred in
        it. The scene's values are a plain fallback; `ui.weave` styles both."""
        self.add(id, name, transform(x, y, 0, w, h), parent=parent,
                 classes=("button", *classes),
                 panel=ui_shape(fill, layer=layer, radius=0.4),
                 button={"sindri.ui.button": {"label": ""}},
                 layout={"sindri.ui.layout": {"direction": "row", "spacing": 0.0,
                                              "justify": "center", "align": "center"}})
        self.add(f"{id}-label", f"{name} Label", transform(0, 0, 0, w, h), parent=id,
                 classes=("button-label", *(f"{c}-label" for c in classes)),
                 label=text(label, size, (1, 1, 1, 0.9), layer=layer + 11))

    def write(self, path):
        doc = {"format_version": 10, "metadata": {"name": self.name}, "entities": self.entities}
        path.write_text(json.dumps(doc, indent=1) + "\n")


def particles(texture="textures/dot.png", playing=True, rate=10.0, max_alive=200, lifetime=1.0,
              lifetime_spread=0.2, speed=2.0, speed_spread=0.3, direction=90.0, spread=30.0,
              size=0.1, size_end=0.1, colors=((1, 1, 1, 1), (1, 1, 1, 0)), drag=0.0,
              per_distance=0.0, space="world", layer=0, glow=False, shape_kind="point",
              shape_size=(1.0, 1.0)):
    """A particle emitter (`sindri.particles`); colours are paint-program colours."""
    return {"sindri.particles": {
        "playing": playing, "texture": texture, "rate": rate, "max": max_alive,
        "lifetime": lifetime, "lifetime_spread": lifetime_spread, "speed": speed,
        "speed_spread": speed_spread, "direction": direction, "spread": spread,
        "shape": shape_kind, "offset": [0.0, 0.0], "shape_size": list(shape_size),
        "gravity": [0.0, 0.0], "drag": drag, "size": size, "size_end": size_end,
        "colors": [colour(c) for c in colors], "random_rotation": False, "spin": 0.0,
        "space": space, "layer": layer, "glow": glow, "per_distance": per_distance}}
