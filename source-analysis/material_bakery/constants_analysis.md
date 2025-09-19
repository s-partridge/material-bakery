# Constants Module Analysis

## Overview
The `constants.py` module serves as a centralized configuration hub for the Material Bakery addon. It defines node naming conventions, type mappings, baking parameters, and comprehensive channel definitions that adapt to different Blender versions.

## Module Structure

### Dependencies
- `bpy`: Blender Python API for version checking
- `enum.Enum`: For creating structured enumeration types
- `mathutils.Vector`: For 2D coordinate and size calculations

## Core Constants

### Node Naming Conventions
```python
SHADER_NODE_NAME = "Bakery Principled"
IMAGE_TEXTURE_NODE_NAME = "Bakery Image Texture"
OUTPUT_NODE_NAME = "Bakery Output"
```
These constants provide consistent naming for nodes created by the bakery system, ensuring they can be identified and managed as a group.

### Node Type Mappings
```python
SHADER_NODE_TYPE = "ShaderNodeBsdfPrincipled"
IMAGE_TEXTURE_NODE_TYPE = "ShaderNodeTexImage"
OUTPUT_NODE_TYPE = "ShaderNodeOutputMaterial"
GROUP_OUTPUT_NODE_TYPE = "NodeGroupOutput"
```
Maps logical node purposes to Blender's internal node type identifiers.

### File and Texture Management
- `TEMP_TEXTURE_NAME = "Discard After Bake"`: Identifier for temporary textures
- `TEXTURE_PREFIX = "bake_"`: Default prefix for generated texture files

### Layout and Positioning
```python
NODE_MARGIN = Vector((70, 20))  # Spacing between nodes
PRINCIPLED_BASE_SIZE = Vector((420.0, 1110.0))  # Principled BSDF dimensions
IMAGE_TEXTURE_BASE_SIZE = Vector((420.0, 340.0))  # Image texture dimensions
OUTPUT_DEFAULT_SIZE = Vector((245.0, 206.0))  # Output node dimensions
```
These vectors define the spatial layout system for automatically positioning nodes in the material graph.

## Data Classes

### ImageValues Class
A configuration container for image creation parameters:
- `name`: Filename for the image (default: "sample-diffuse.png")
- `size`: Image dimensions as tuple (default: (512, 512))
- `color_space`: Color space setting (default: "sRGB")
- `interpolation`: Interpolation mode (default: "Smart")

**Template Instances:**
- `IMAGE_TEMPLATE`: Standard sRGB template
- `IMAGE_TEMPLATE_GRAYSCALE`: Non-color template for linear data

### BakeType Enumeration
Defines different categories of baking output types:

1. **RGB (1)**: Color channels (Base Color, Subsurface Color, Emission)
2. **LINEAR_GRAYSCALE (2)**: Single-value linear channels (Metallic, Roughness, etc.)
3. **NORMAL (3)**: Normal map data (Normal, Clearcoat Normal)
4. **ONE_CHANNEL_XYZ (4)**: Three-channel non-color data (Subsurface Radius, Tangent)
5. **THREE_CHANNEL_X/Y/Z (5-7)**: For packing multiple grayscale channels into single textures

### BakeChannel Class
The core configuration class for individual baking channels.

**Constructor Parameters:**
- `channel_name`: Display name for the channel
- `source_socket`: Input socket name (defaults to channel_name)
- `bake_type`: BakeType enum value determining output characteristics
- `texture`: Output filename (auto-generated if empty)
- `enabled`: Whether this channel should be baked

**Dynamic Property Assignment:**
The constructor uses the `bake_type` parameter to automatically configure:
- `target_socket`: Where the baked texture connects in the output material
- `blender_bake_type`: Blender's internal bake type identifier
- `color_space`: Color space for the generated texture
- `interpolation`: Texture sampling mode

## Version-Specific Channel Definitions

### Blender 3.6 and Earlier (`principled_channels`)
Comprehensive channel mapping for the pre-4.0 Principled BSDF with 26 channels including:
- Standard PBR channels (Base Color, Metallic, Roughness, Normal)
- Advanced subsurface properties (Subsurface, Subsurface Radius, Subsurface Color)
- Specialized features (Anisotropy, Clearcoat, Transmission, Sheen)
- Utility channels (Emission Strength, Alpha, Weight)

### Blender 4.0+ Channel Definitions
Adapted channel mapping reflecting the Principled BSDF redesign:
- **Removed channels**: Subsurface Color (integrated with Base Color)
- **Renamed channels**: 
  - Specular → Specular IOR Level
  - Transmission → Transmission Weight
  - Clearcoat → Coat Weight
  - Sheen → Sheen Weight
  - Emission → Emission Color
- **New channels**: Subsurface Weight, Subsurface Scale, Coat IOR, Coat Tint
- **Type changes**: Specular Tint and Sheen Tint became RGB instead of grayscale

## Design Patterns

### Version Compatibility Strategy
The module uses runtime version checking to provide appropriate channel definitions:
```python
if bpy.app.version < (4, 0, 0):
    # Legacy channel definitions
else:
    # Modern channel definitions
```
This ensures the addon works across Blender version boundaries without manual configuration.

### Configuration-Driven Architecture
Rather than hardcoding baking behavior, the system uses declarative configuration through `BakeChannel` objects. This allows:
- Easy addition of new channels
- Centralized modification of baking behavior
- Consistent treatment of similar channel types

### Type-Based Automation
The `BakeType` enumeration drives automatic configuration of multiple related properties, reducing the potential for configuration mismatches.

## Data Flow Integration

### Channel Definition → Runtime Behavior
The `principled_channels` dictionary serves as the master configuration that drives:
- UI generation (which channels to display)
- Baking operations (how to process each channel)
- Material generation (how to connect baked textures)

### Template-Based Image Creation
The `ImageValues` templates provide consistent defaults that can be customized per channel while maintaining sensible fallbacks.

## Architectural Significance

### Centralized Configuration
This module embodies the "single source of truth" principle for addon configuration, making it easy to:
- Add support for new Blender versions
- Modify baking behavior globally
- Maintain consistency across the addon

### Extensibility Framework
The class-based approach to channel definition makes it straightforward to:
- Add new channel types
- Implement custom baking behaviors
- Support different material types beyond Principled BSDF

## Missing Documentation
The module contains several TODO comments indicating areas needing attention:
- Module-level docstring
- Class docstrings for ImageValues and BakeChannel
- Function docstring for ImageValues.__init__()
- Note about Blender 4.0 UI scale considerations for node sizes

## Technical Notes

### Node Sizing Considerations
The hardcoded node sizes are based on Blender 3.6 measurements and don't account for UI scaling. This may require updates for different Blender versions or display configurations.

### Bake Type Mapping Strategy
The automatic mapping from `BakeType` to Blender bake types represents a key abstraction that simplifies the baking process while maintaining flexibility for different output requirements.