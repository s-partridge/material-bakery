# Material Bakery Copyright 2024 Samuel Partridge (samuelpartridge@gmail.com)
#
# Blender Add-on Template Contributor(s): Aaron Powell (aaron@lunadigital.tv)
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful, but
# WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTIBILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU
# General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program. If not, see <http://www.gnu.org/licenses/>.

import bpy
from bpy.types import Scene
from bpy.props import BoolProperty

# from bpy.props import CollectionProperty
# from bpy.props import EnumProperty
# from bpy.props import FloatProperty
# from bpy.props import IntProperty
# from bpy.props import PointerProperty
from bpy.props import StringProperty
# from bpy.props import PropertyGroup

#
# Add additional functions or classes here
#

# This is where you assign any variables you need in your script. Note that they
# won't always be assigned to the Scene object but it's a good place to start.
def register():
    Scene.bake_diffuse = BoolProperty(default=True)
    Scene.bake_subsurface = BoolProperty(default=True)
    Scene.bake_subsurface_color = BoolProperty(default=True)
    Scene.bake_specular = BoolProperty(default=True)
    Scene.bake_bump = BoolProperty(default=True)
    Scene.bake_normal = BoolProperty(default=False)
    Scene.bake_prefix = StringProperty(default="")
    
def unregister():
    del Scene.bake_diffuse
    del Scene.bake_subsurface
    del Scene.bake_subsurface_color
    del Scene.bake_specular
    del Scene.bake_bump
    del Scene.bake_normal
    del Scene.bake_prefix