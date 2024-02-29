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

class BakePreset(object):
    def __init__(self):
        self.name = ""
        self.channnel_type = BAKE_TYPE_DEFAULT
        self.texture = None