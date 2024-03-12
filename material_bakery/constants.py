from enum import Enum
from mathutils import Vector

MB_SHADER_NAME = "Bakery Principled"
MB_TEXTURE_TARGET_NAME = "Bakery Image Texture"
MB_OUTPUT_NAME = "Bakery Output"

MB_SHADER_TYPE = "ShaderNodeBsdfPrincipled"
MB_TEXTURE_TARGET_TYPE = "ShaderNodeTexImage"
MB_OUTPUT_TYPE = "ShaderNodeOutputMaterial"

MB_TEXTURE_THROWAWAY_NAME = "Unused Image"

MB_TEXTURE_DEFAULT_PREFIX = "bake_"

#Space between new nodes added to graph
NODE_MARGIN = Vector((70, 20))
#Default sizes of nodes used by bakery
# These are currently necessary for organization because newly
# generated nodes do not have their dimensions generated on creation.
# Note: these values do not take system UI scale into account.
# TODO: Values are based on interface sizes in Blender 3.6.
# Principled BSDF was considerably reworked in 4.0 and will require re-evaluation.
DIM_PRINCIPLED_DEFAULT = Vector((420.0, 1110.0))
DIM_IMAGE_TEXTURE_DEFAULT = Vector ((420.0, 340.0))
DIM_OUTPUT_DEFAULT = Vector((245.0, 206.0))

class ImageValues():
    def __init__(self, name="sample-diffuse.png", size=(512,512), color_space="sRGB", interpolation="Smart"):
        self.name = name
        self.size = size
        self.color_space = color_space
        self.interpolation = interpolation

MB_DEFAULT_IMAGE = ImageValues()
MB_DEFAULT_GRAYSCALE_IMAGE = ImageValues(color_space="Non-Color")

#Used as a target for materials that don't actually require baking.
#There seems to be no way to only bake one material on a target object, so the options are
#either to temporarily disconnect materials from the active object, or target a small, junk texture.
#Disconnecting materials is riskier because if something goes wrong they may not reconnect correctly.
#However, that would also bypass some issues with linked materials (which cannot be modified)
BAKERY_THROWAWAY_IMAGE = ImageValues(name="unused Image", size=(16,16))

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
        self.texture = texture if texture != "" else MB_TEXTURE_DEFAULT_PREFIX + self.name + ".png"
        self.enabled = enabled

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

