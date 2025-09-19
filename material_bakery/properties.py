# Material Bakery Copyright 2024 Samuel Partridge

"""
Custom properties that extend Blender's Scene object for Material Bakery configuration.

This module defines persistent storage for user preferences and baking configuration
that survives across Blender sessions. Properties are attached directly to the Scene
object, making them globally accessible and automatically saved with .blend files.
The properties control which material components are baked and file naming conventions.

Classes:
- None (module provides registration functions only)

Entry Point:
- register(): Attach custom properties to Blender's Scene object
- unregister(): Remove custom properties from Scene object for clean uninstallation
"""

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
    """
    Attach custom Material Bakery properties to Blender's Scene object.
    
    Creates seven persistent properties for baking configuration:
    - Six boolean properties controlling which material components to bake (diffuse,
      subsurface, subsurface_color, specular, bump, normal)
    - One string property for file naming prefix
    
    Properties are automatically saved with .blend files and accessible globally
    through bpy.context.scene.
    """
    Scene.bake_diffuse = BoolProperty(default=True)
    Scene.bake_subsurface = BoolProperty(default=True)
    Scene.bake_subsurface_color = BoolProperty(default=True)
    Scene.bake_specular = BoolProperty(default=True)
    Scene.bake_bump = BoolProperty(default=True)
    Scene.bake_normal = BoolProperty(default=False)
    Scene.bake_prefix = StringProperty(default="")


def unregister() -> None:
    """
    Remove all custom Material Bakery properties from Blender's Scene object.
    
    Cleanly removes all seven custom properties to ensure proper add-on uninstallation.
    This function is called automatically when the add-on is disabled, preventing
    property conflicts and ensuring a clean Blender environment.
    """
    del Scene.bake_diffuse
    del Scene.bake_subsurface
    del Scene.bake_subsurface_color
    del Scene.bake_specular
    del Scene.bake_bump
    del Scene.bake_normal
    del Scene.bake_prefix