from enum import Enum
from mathutils import Vector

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
    def __init__(self, channel_name:str,
                 bake_type:BakeType, texture:str,
                 connected:bool, enabled:bool):
        
        self.channel_name = channel_name
        self.name = self.channel_name
        
        if bake_type == BakeType.RGB:
            self.target_channel_name = "Base Color"
            self.blender_bake_type = "DIFFUSE"
        elif bake_type == BakeType.LINEAR_GRAYSCALE:
            self.target_channel_name = "Roughness"
            self.blender_bake_type = "ROUGHNESS"
        elif bake_type == BakeType.NORMAL:
            self.target_channel_name = "Normal"
            self.blender_bake_type = "NORMAL"
        #This may not work. I don't think diffuse bakes are meant for linear values,
        #So I may need to come up with a different approach for these.
        elif bake_type == BakeType.ONE_CHANNEL_XYZ:
            self.target_channel_name = "Base Color"
            self.blender_bake_type = "DIFFUSE"
        elif bake_type in [BakeType.THREE_CHANNEL_X, BakeType.THREE_CHANNEL_Y, BakeType.THREE_CHANNEL_Z]:
            self.target_channel_name = "Roughness"
            self.blender_bake_type = "ROUGHNESS"
        else:
            self.target_channel_name = "Roughness"
            self.blender_bake_type = "ROUGHNESS"
        
        self.bake_type = bake_type
        self.texture = texture
        self.connected = connected
        self.enabled = enabled

#Channels for each socket in the Principled BSDF shader as of Blender 3.6.4,
#Plus an additional channel for bumpmapping.
principled_channels = {
    "Base Color" : BakeChannel("Base Color", BakeType.RGB, "", False, False),
    "Subsurface" : BakeChannel("Subsurface", BakeType.LINEAR_GRAYSCALE, "", False, False),
    #Subsurface radius uses separate channels for RGB, but they are measures of distance, not color intensity.
    "Subsurface Radius" : BakeChannel("Subsurface Radius", BakeType.ONE_CHANNEL_XYZ, "", False, False),
    "Subsurface Color" : BakeChannel("Subsurface Color", BakeType.RGB, "", False, False),
    "Subsurface IOR" : BakeChannel("Subsurface IOR", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Subsurface Anisotropy" : BakeChannel("Subsurface Anisotropy", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Metallic" : BakeChannel("Metallic", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Specular" : BakeChannel("Specular", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Specular Tint" : BakeChannel("Specular Tint", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Roughness" : BakeChannel("Roughness", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Anisotropic" : BakeChannel("Anisotropic", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Anisotropic Rotation" : BakeChannel("Anisotropic Rotation", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Sheen" : BakeChannel("Sheen", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Sheen Tint" : BakeChannel("Sheen Tint", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Clearcoat" : BakeChannel("Clearcoat", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Clearcoat Rougness" : BakeChannel("Clearcoat Roughness", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "IOR" : BakeChannel("IOR", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Transmission" : BakeChannel("Transmission", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Transmission Roughness" : BakeChannel("Transmission Roughness", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Emission" : BakeChannel("Emission", BakeType.RGB, "", False, False),
    #Emission strength is probably not a good candidate for bakes. It's not bounded by 0.0-1.0 or 0-255.
    "Emission Strength" : BakeChannel("Emission Strength", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Alpha" : BakeChannel("Alpha", BakeType.LINEAR_GRAYSCALE, "", False, False),
    #Bump can optionally be used instead of normal, if normal socket is connected to a bump node.
    "Bump" : BakeChannel("Bump", BakeType.LINEAR_GRAYSCALE, "", False, False),
    "Normal" : BakeChannel("Normal", BakeType.NORMAL, "", False, False),
    "Clearcoat Normal" : BakeChannel("Clearcoat Normal", BakeType.NORMAL, "", False, False),
    "Tangent" : BakeChannel("Tangent", BakeType.ONE_CHANNEL_XYZ, "", False, False),
    #I'm not actually sure what "weight" is? It shows up as an input socket, but is not visible in the UI.
    #Maybe its the value that's used to mute nodes.
    "Weight" : BakeChannel("Weight", BakeType.LINEAR_GRAYSCALE, "", False, False),
}

