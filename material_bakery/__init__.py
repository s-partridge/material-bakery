# Material Bakery Copyright 2024 Samuel Partridge

"""
Entry point and module coordinator for the Material Bakery Blender add-on.

This module serves as the central orchestrator for all Material Bakery components,
providing the required bl_info metadata and coordinating the registration and
deregistration of all add-on modules. The add-on enables automated baking of
multiple material maps on objects through specialized node management.

Classes:
- None (module provides functions only)

Entry Point:
- register(): Initialize and register all add-on components
- unregister(): Clean up and deregister all add-on components
"""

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
    """
    Register all Material Bakery add-on components with Blender.
    
    Initializes and registers all add-on modules in the proper dependency order:
    ui, bake, operators, and properties. This function is called automatically
    when the add-on is enabled in Blender's preferences.
    """
    ui.register()
    bake.register()
    operators.register()
    properties.register()


def unregister() -> None:
    """
    Unregister all Material Bakery add-on components from Blender.
    
    Cleans up and deregisters all add-on modules to ensure proper cleanup
    when the add-on is disabled. This function is called automatically when
    the add-on is disabled in Blender's preferences.
    """
    ui.unregister()
    bake.unregister()
    operators.unregister()
    properties.unregister()

if __name__ == '__main__':
    register()
