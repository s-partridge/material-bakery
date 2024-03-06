# Material Bakery Copyright 2024 Samuel Partridge (samuelpartridge@gmail.com)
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
from bpy.props import BoolProperty
from bpy.props import StringProperty
from bpy.props import PointerProperty
from enum import Enum

class BakeType(Enum):
    #For any channel that uses color values directly: Base color, subsurface color, and emission.
    RGB = 1
    #For noncolor data that uses three channels and which is not a normal map.
    #Subsurface Radius and Tangent
    #Can also be used to pack three non-color channels together.
    XYZ = 2
    #Normal and Clearcoat Normal
    NORMAL = 3
    #For everything else. Essentially, non-color single-value channels or bakes,
    #such as metallic, specular, bumpmaps, roughness, and clearcoat.
    LINEAR_GRAYSCALE = 4

BAKE_TYPE_DEFAULT = BakeType.LINEAR_GRAYSCALE

class BakeryContext():
    bakes = []
    texture_targets = []
    active_object = None
    active_material = None

class BakePreset(object):
    def __init__(self):
        self.name = ""
        self.channnel_type = BAKE_TYPE_DEFAULT
        self.texture = None

class BAKERY_OT_BakeMaterial(bpy.types.Operator):
    bl_idname = "bakery.bake_material"
    bl_label = "Bake multiple maps for a given material"
    
    def execute(self, context):
        print("Beginning bake")
        print("Bake complete")
        
        return {'FINISHED'}

classes = (BAKERY_OT_BakeMaterial,)

register, unregister = bpy.utils.register_classes_factory(classes)