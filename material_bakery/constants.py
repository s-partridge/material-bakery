from enum import Enum
from mathutils import Vector
from collections import namedtuple

MB_SHADER_NAME = "Bakery Principled"
MB_TEXTURE_TARGET_NAME = "Bakery Image Texture"
MB_OUTPUT_NAME = "Bakery Output"

MB_SHADER_TYPE = "ShaderNodeBsdfPrincipled"
MB_TEXTURE_TARGET_TYPE = "ShaderNodeTexImage"
MB_OUTPUT_TYPE = "ShaderNodeOutputMaterial"

MB_TEXTURE_THROWAWAY_NAME = "Unused Image"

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
    def __init__(self, name="sample-diffuse.png", size=(512,512)):
        self.name = name
        self.size = size
    
MB_DEFAULT_IMAGE = ImageValues()
#Used as a target for materials that don't actually require baking.
#There seems to be no way to only bake one material on a target object, so the options are
#either to temporarily disconnect materials from the active object, or target a small, junk texture.
#Disconnecting materials is riskier because if something goes wrong they may not reconnect correctly.
#However, that would also bypass some issues with linked materials (which cannot be modified)
BAKERY_THROWAWAY_IMAGE = ImageValues(name="unused Image", size=(16,16))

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

MB_BakeChannel = namedtuple('MB_BakeChannel', ['name', 'type', 'texture', 'connected', 'enabled'])

#Channels for each socket in the Principled BSDF shader as of Blender 3.6.4,
#Plus an additional channel for bumpmapping.
principled_channels = {
    "Base Color" : MB_BakeChannel("Base Color", BakeType.RGB, "", False, False),
    "Subsurface" : MB_BakeChannel("Subsurface", BakeType.LINEAR_GRAYSCALE, "", False, False),
    #Subsurface radius uses separate channels for RGB, but they are measures of distance, not color intensity.
    "Subsurface Radius" : MB_BakeChannel("Subsurface Radius", BakeType.XYZ, "", False, False),
    "Subsurface Color" : MB_BakeChannel("Subsurface Color", BakeType.RGB, "", False, False),
    "Subsurface IOR" : MB_BakeChannel("Subsurface IOR", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Subsurface Anisotropy" : MB_BakeChannel("Subsurface Anisotropy", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Metallic" : MB_BakeChannel("Metallic", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Specular" : MB_BakeChannel("Specular", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Specular Tint" : MB_BakeChannel("Specular Tint", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Roughness" : MB_BakeChannel("Roughness", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Anisotropic" : MB_BakeChannel("Anisotropic", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Anisotropic Rotation" : MB_BakeChannel("Anisotropic Rotation", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Sheen" : MB_BakeChannel("Sheen", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Sheen Tint" : MB_BakeChannel("Sheen Tint", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Clearcoat" : MB_BakeChannel("Clearcoat", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Clearcoat Rougness" : MB_BakeChannel("Clearcoat Roughness", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "IOR" : MB_BakeChannel("IOR", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Transmission" : MB_BakeChannel("Transmission", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Transmission Roughness" : MB_BakeChannel("Transmission Roughness", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Emission" : MB_BakeChannel("Emission", BakeType.RGB, "", False, False),
    #Emission strength is probably not a good candidate for bakes. It's not bounded by 0.0-1.0 or 0-255.
    "Emission Strength" : MB_BakeChannel("Emission Strength", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Alpha" : MB_BakeChannel("Alpha", BakeType.LINEAR_GRAYSCALE, "", False, False),
    #Bump can optionally be used instead of normal, if normal socket is connected to a bump node.
    "Bump" : MB_BakeChannel("Bump", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Normal" : MB_BakeChannel("Normal", BakeType.NORMAL, "", False, False),
    "Clearcoat Normal" : MB_BakeChannel("Clearcoat Normal", BakeType.NORMAL, "", False, False),
    "Tangent" : MB_BakeChannel("Tangent", BakeType.XYZ, "", False, False),
    #I'm not actually sure what "weight" is? It shows up as an input socket, but is not visible in the UI.
    #Maybe its the value that's used to mute nodes.
    "Weight" : MB_BakeChannel("Weight", BakeType.LINEAR_GRAYSCALE, "", False, False),
}

