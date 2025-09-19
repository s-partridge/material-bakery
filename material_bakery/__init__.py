# Material Bakery Copyright 2024 Samuel Partridge

# TODO: Add module docstring describing purpose, key components, and entry points

bl_info = {
        "name": "Material Bakery",
        "description": "Automated baking of multiple maps on an object",
        "author": "Samuel Partridge",
        "version": (0, 1, 1),
        "blender": (3, 6, 4),
        "location": "Node Editor > Sidebar > Advanced Bake",
        "support": "COMMUNITY",
        "category": "Material"
        }

_needs_reload = "ui" in locals()

import bpy

from . import ui
from . import bake
from . import constants
from . import functions
from . import operators
from . import properties

if _needs_reload:
    import importlib
    
    importlib.reload(ui)
    importlib.reload(bake)
    importlib.reload(constants)
    importlib.reload(functions)
    importlib.reload(operators)
    importlib.reload(properties)


def register() -> None:
    # TODO: Add function docstring describing what this function does
    ui.register()
    bake.register()
    operators.register()
    properties.register()


def unregister() -> None:
    # TODO: Add function docstring describing what this function does
    ui.unregister()
    bake.unregister()
    operators.unregister()
    properties.unregister()

if __name__ == '__main__':
    register()
