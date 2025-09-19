# Material Bakery Copyright 2024 Samuel Partridge

# TODO: Add module docstring describing purpose, key components, and entry points

import bpy
from bpy.types import Scene
from bpy.props import BoolProperty, StringProperty

# from bpy.props import CollectionProperty
# from bpy.props import EnumProperty
# from bpy.props import FloatProperty
# from bpy.props import IntProperty
# from bpy.props import PointerProperty
# from bpy.props import PropertyGroup

def register() -> None:
    # TODO: Add function docstring describing what this function does
    Scene.bake_diffuse = BoolProperty(default=True)
    Scene.bake_subsurface = BoolProperty(default=True)
    Scene.bake_subsurface_color = BoolProperty(default=True)
    Scene.bake_specular = BoolProperty(default=True)
    Scene.bake_bump = BoolProperty(default=True)
    Scene.bake_normal = BoolProperty(default=False)
    Scene.bake_prefix = StringProperty(default="")


def unregister() -> None:
    # TODO: Add function docstring describing what this function does
    del Scene.bake_diffuse
    del Scene.bake_subsurface
    del Scene.bake_subsurface_color
    del Scene.bake_specular
    del Scene.bake_bump
    del Scene.bake_normal
    del Scene.bake_prefix