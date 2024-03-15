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
from enum import Enum
from mathutils import Vector

SHADER_NODE_NAME = "Bakery Principled"
IMAGE_TEXTURE_NODE_NAME = "Bakery Image Texture"
OUTPUT_NODE_NAME = "Bakery Output"

SHADER_NODE_TYPE = "ShaderNodeBsdfPrincipled"
IMAGE_TEXTURE_NODE_TYPE = "ShaderNodeTexImage"
OUTPUT_NODE_TYPE = "ShaderNodeOutputMaterial"

TEMP_TEXTURE_NAME = "Discard After Bake"

TEXTURE_PREFIX = "bake_"

#Space between new nodes added to graph
NODE_MARGIN = Vector((70, 20))
#Default sizes of nodes used by bakery
# These are currently necessary for organization because newly
# generated nodes do not have their dimensions generated on creation.
# Note: these values do not take system UI scale into account.
# TODO: Values are based on interface sizes in Blender 3.6.
# Principled BSDF was considerably reworked in 4.0 and will require re-evaluation.
PRINCIPLED_BASE_SIZE = Vector((420.0, 1110.0))
IMAGE_TEXTURE_BASE_SIZE = Vector ((420.0, 340.0))
OUTPUT_DEFAULT_SIZE = Vector((245.0, 206.0))

class ImageValues():
    def __init__(self, name="sample-diffuse.png", size=(512,512), color_space="sRGB", interpolation="Smart"):
        self.name = name
        self.size = size
        self.color_space = color_space
        self.interpolation = interpolation

IMAGE_TEMPLATE = ImageValues()
IMAGE_TEMPLATE_GRAYSCALE = ImageValues(color_space="Non-Color")

class BakeType(Enum):
    #For any channel that uses color values directly: Base color, subsurface color, and emission.
    RGB = 1
    #For everything that doesn't fit in another category.
    #Essentially, non-color single-value channels or bakes,
    #such as metallic, specular, bumpmaps, roughness, and clearcoat.
    LINEAR_GRAYSCALE = 2
    #Normal and Clearcoat Normal
    NORMAL = 3
    #For noncolor data that uses three channels and which is not a normal map.
    #Subsurface Radius and Tangent
    ONE_CHANNEL_XYZ = 4
    #For packing three linear grayscale bakes into a single texture.
    THREE_CHANNEL_X = 5
    THREE_CHANNEL_Y = 6
    THREE_CHANNEL_Z = 7

BAKE_TYPE_DEFAULT = BakeType.LINEAR_GRAYSCALE

class BakeChannel():
    def __init__(self, channel_name:str, source_socket="",
                 bake_type:BakeType=BakeType.LINEAR_GRAYSCALE, texture:str="",
                 enabled:bool=False):
        
        self.channel_name = channel_name
        self.name = self.channel_name
        self.source_socket = self.name if source_socket == "" else source_socket

        #This has nothing to do with baking, of course, but low-resolution textures tend to look
        #blocky if they don't use some interpolation other than linear.
        #I find smart interpolation tends to produce the best results, but YMMV. There will always be artifacts.
        self.interpolation = 'Smart'

        if bake_type == BakeType.RGB:
            self.target_socket = "Base Color"
            self.blender_bake_type = "DIFFUSE"
            self.color_space = "sRGB"
        elif bake_type == BakeType.LINEAR_GRAYSCALE:
            self.target_socket = "Roughness"
            self.blender_bake_type = "ROUGHNESS"
            self.color_space = "Non-Color"
        elif bake_type == BakeType.NORMAL:
            self.target_socket = "Normal"
            self.blender_bake_type = "NORMAL"
            self.color_space = "Non-Color"
        #This may not work. I don't think diffuse bakes are meant for linear values,
        #So I may need to come up with a different approach for these.
        elif bake_type == BakeType.ONE_CHANNEL_XYZ:
            self.target_socket = "Base Color"
            self.blender_bake_type = "DIFFUSE"
            self.color_space = "sRGB"
        elif bake_type in [BakeType.THREE_CHANNEL_X, BakeType.THREE_CHANNEL_Y, BakeType.THREE_CHANNEL_Z]:
            self.target_socket = "Roughness"
            self.blender_bake_type = "ROUGHNESS"
            self.color_space = "Non-Color"
        else:
            self.target_socket = "Roughness"
            self.blender_bake_type = "ROUGHNESS"
            self.color_space = "Non-Color"
        
        self.bake_type = bake_type
        self.texture = texture if texture != "" else TEXTURE_PREFIX + self.name + ".png"
        self.enabled = enabled


#Check python version. Available channels depend on this.
if bpy.app.version < (4, 0, 0):
    #Channels for each socket in the Principled BSDF shader as of Blender 3.6.4,
    #Plus an additional channel for bumpmapping.
    principled_channels = {
        "Base Color" : BakeChannel("Base Color", bake_type=BakeType.RGB),
        "Subsurface" : BakeChannel("Subsurface", bake_type=BakeType.LINEAR_GRAYSCALE),
        #Subsurface radius uses separate channels for RGB, but they are measures of distance, not color intensity.
        "Subsurface Radius" : BakeChannel("Subsurface Radius", bake_type=BakeType.ONE_CHANNEL_XYZ),
        "Subsurface Color" : BakeChannel("Subsurface Color", bake_type=BakeType.RGB),
        "Subsurface IOR" : BakeChannel("Subsurface IOR", bake_type=BakeType.LINEAR_GRAYSCALE),
        "Subsurface Anisotropy" : BakeChannel("Subsurface Anisotropy", bake_type=BakeType.LINEAR_GRAYSCALE),
        "Metallic" : BakeChannel("Metallic", bake_type=BakeType.LINEAR_GRAYSCALE),
        "Specular" : BakeChannel("Specular", bake_type=BakeType.LINEAR_GRAYSCALE),
        "Specular Tint" : BakeChannel("Specular Tint", bake_type=BakeType.LINEAR_GRAYSCALE),
        "Roughness" : BakeChannel("Roughness", bake_type=BakeType.LINEAR_GRAYSCALE),
        "Anisotropic" : BakeChannel("Anisotropic", bake_type=BakeType.LINEAR_GRAYSCALE),
        "Anisotropic Rotation" : BakeChannel("Anisotropic Rotation", bake_type=BakeType.LINEAR_GRAYSCALE),
        "Sheen" : BakeChannel("Sheen", bake_type=BakeType.LINEAR_GRAYSCALE),
        "Sheen Tint" : BakeChannel("Sheen Tint", bake_type=BakeType.LINEAR_GRAYSCALE),
        "Clearcoat" : BakeChannel("Clearcoat", bake_type=BakeType.LINEAR_GRAYSCALE),
        "Clearcoat Rougness" : BakeChannel("Clearcoat Roughness", bake_type=BakeType.LINEAR_GRAYSCALE),
        "IOR" : BakeChannel("IOR", bake_type=BakeType.LINEAR_GRAYSCALE),
        "Transmission" : BakeChannel("Transmission", bake_type=BakeType.LINEAR_GRAYSCALE),
        "Transmission Roughness" : BakeChannel("Transmission Roughness", bake_type=BakeType.LINEAR_GRAYSCALE),
        "Emission" : BakeChannel("Emission", bake_type=BakeType.RGB),
        #Emission strength is probably not a good candidate for bakes. It's not bounded by 0.0-1.0 or 0-255.
        "Emission Strength" : BakeChannel("Emission Strength", bake_type=BakeType.LINEAR_GRAYSCALE),
        "Alpha" : BakeChannel("Alpha", bake_type=BakeType.LINEAR_GRAYSCALE),
        #Bump can optionally be used instead of normal, if normal socket is connected to a bump node.
        "Bump" : BakeChannel("Bump", source_socket="Height", bake_type=BakeType.LINEAR_GRAYSCALE),
        "Normal" : BakeChannel("Normal", bake_type=BakeType.NORMAL),
        "Clearcoat Normal" : BakeChannel("Clearcoat Normal", bake_type=BakeType.NORMAL),
        "Tangent" : BakeChannel("Tangent", bake_type=BakeType.ONE_CHANNEL_XYZ),
        #I'm not actually sure what "weight" is? It shows up as an input socket, but is not visible in the UI.
        #Maybe its the value that's used to mute nodes.
        "Weight" : BakeChannel("Weight", bake_type=BakeType.LINEAR_GRAYSCALE),
    }

else:
    #Channels for Blender 4.0+
    principled_channels = {
        "Base Color" : BakeChannel("Base Color", bake_type=BakeType.RGB),
        "Metallic" : BakeChannel("Metallic", bake_type=BakeType.LINEAR_GRAYSCALE),
        "Roughness" : BakeChannel("Roughness", bake_type=BakeType.LINEAR_GRAYSCALE),
        "IOR" : BakeChannel("IOR", bake_type=BakeType.LINEAR_GRAYSCALE),
        "Alpha" : BakeChannel("Alpha", bake_type=BakeType.LINEAR_GRAYSCALE),
        #Bump can optionally be used instead of normal, if normal socket is connected to a bump node.
        "Bump" : BakeChannel("Bump", source_socket="Height", bake_type=BakeType.LINEAR_GRAYSCALE),
        "Normal" : BakeChannel("Normal", bake_type=BakeType.NORMAL),
        #I'm not actually sure what "weight" is? It shows up as an input socket, but is not visible in the UI.
        #Maybe its the value that's used to mute nodes.
        "Weight" : BakeChannel("Weight", bake_type=BakeType.LINEAR_GRAYSCALE),
        
        #Subsurface Weight appears to have replaced Subsurface in 4.0, but it seems recommended 
        #to largely be used as a binary switch to turn subsurface completely on or off.
        #Actual control of subsurface values is done with Subsurface Scale.
        "Subsurface Weight" : BakeChannel("Subsurface Weight", bake_type=BakeType.LINEAR_GRAYSCALE),
        #Subsurface radius uses separate channels for RGB, but they are measures of distance, not color intensity.
        "Subsurface Radius" : BakeChannel("Subsurface Radius", bake_type=BakeType.ONE_CHANNEL_XYZ),
        
        #IMPORTANT:
        #This channel is gone in 4.0; apparently it was blended internally with base color in past versions.
        #Old materials ported to 4.0 place a mix node connected to base color, mixing old base and subsurface
        #colors together separately. I may add support for building separate bakes of mixed colors later.
        #"Subsurface Color" : BakeChannel("Subsurface Color", bake_type=BakeType.RGB),

        #IMPORTANT: Old materials ported to 4.0 link nodes previously connected to Subsurface to this socket.
        "Subsurface Scale" : BakeChannel("Subsurface Scale", bake_type=BakeType.LINEAR_GRAYSCALE),
        "Subsurface IOR" : BakeChannel("Subsurface IOR", bake_type=BakeType.LINEAR_GRAYSCALE),
        "Subsurface Anisotropy" : BakeChannel("Subsurface Anisotropy", bake_type=BakeType.LINEAR_GRAYSCALE),
        
        #Renamed from Specular in 4.0. Old materials connect specular inputs to this socket.
        "Specular IOR Level" : BakeChannel("Specular IOR Level", bake_type=BakeType.LINEAR_GRAYSCALE),
        #IMPORTANT: Specular Tint is now an RGB value.
        "Specular Tint" : BakeChannel("Specular Tint", bake_type=BakeType.RGB),
        "Anisotropic" : BakeChannel("Anisotropic", bake_type=BakeType.LINEAR_GRAYSCALE),
        "Anisotropic Rotation" : BakeChannel("Anisotropic Rotation", bake_type=BakeType.LINEAR_GRAYSCALE),
        "Tangent" : BakeChannel("Tangent", bake_type=BakeType.ONE_CHANNEL_XYZ),
        
        #Renamed from Transmission in 4.0.
        "Transmission Weight" : BakeChannel("Transmission Weight", bake_type=BakeType.LINEAR_GRAYSCALE),
        
        #Clearcoat is now just Coat in 4.0, probably because it can be colored now.
        "Coat Weight" : BakeChannel("Coat Weight", bake_type=BakeType.LINEAR_GRAYSCALE),
        "Coat IOR" : BakeChannel("Coat IOR", bake_type=BakeType.LINEAR_GRAYSCALE),
        "Coat Tint" : BakeChannel("Coat Tint", bake_type=BakeType.RGB),
        "Coat Normal" : BakeChannel("Coat Normal", bake_type=BakeType.NORMAL),
        
        #Renamed from Sheen in 4.0.
        "Sheen Weight" : BakeChannel("Sheen Weight", bake_type=BakeType.LINEAR_GRAYSCALE),
        "Sheen Roughness" : BakeChannel("Sheen", bake_type=BakeType.LINEAR_GRAYSCALE),
        "Sheen Tint" : BakeChannel("Sheen Tint", bake_type=BakeType.RGB),
        
        #Renamed from Emission in 4.0.
        "Emission Color" : BakeChannel("Emission", bake_type=BakeType.RGB),
        #Emission strength is probably not a good candidate for bakes. It's not bounded by 0.0-1.0 or 0-255.
        "Emission Strength" : BakeChannel("Emission Strength", bake_type=BakeType.LINEAR_GRAYSCALE),
    }