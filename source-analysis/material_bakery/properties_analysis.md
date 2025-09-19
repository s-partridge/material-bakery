# properties.py Analysis

## Overview
The `properties.py` file defines custom properties that extend Blender's Scene object to store Material Bakery add-on settings. This module follows Blender's property system patterns, providing persistent storage for user preferences and baking configuration that survives across Blender sessions.

## File Structure

### Imports and Dependencies
- **bpy**: Core Blender Python API
- **bpy.types.Scene**: Blender's Scene object type for property attachment
- **bpy.props**: Blender's property types (BoolProperty, StringProperty)

### Commented Imports (Lines 9-14)
Additional property types are imported but commented out, suggesting planned future expansion:
- CollectionProperty, EnumProperty, FloatProperty, IntProperty, PointerProperty, PropertyGroup

## Key Functionality

### 1. Property Registration (register function)
Adds six custom properties to Blender's Scene object:

#### Boolean Properties (Material Types)
- **bake_diffuse** (line 18): Controls diffuse map baking (default: True)
- **bake_subsurface** (line 19): Controls subsurface scattering map baking (default: True)
- **bake_subsurface_color** (line 20): Controls subsurface color map baking (default: True)
- **bake_specular** (line 21): Controls specular map baking (default: True)
- **bake_bump** (line 22): Controls bump map baking (default: True)
- **bake_normal** (line 23): Controls normal map baking (default: False)

#### String Properties (Configuration)
- **bake_prefix** (line 24): File naming prefix for baked textures (default: "")

### 2. Property Cleanup (unregister function)
Removes all custom properties from the Scene object during add-on deactivation, ensuring clean uninstallation.

## Data Flow Patterns

### Property Storage Architecture
```
Blender Scene Object
├── bake_diffuse (bool)
├── bake_subsurface (bool)
├── bake_subsurface_color (bool)
├── bake_specular (bool)
├── bake_bump (bool)
├── bake_normal (bool)
└── bake_prefix (string)
```

### Lifecycle Management
```
Add-on Enable → register() → Properties attached to Scene
Add-on Disable → unregister() → Properties removed from Scene
```

## Architectural Patterns

### 1. Extension Pattern
Extends Blender's Scene object with custom properties, following Blender's recommended approach for add-on data storage.

### 2. Configuration Pattern
Provides a centralized configuration system where user preferences are stored persistently and globally accessible through the Scene object.

### 3. Registry Pattern
Implements proper registration/deregistration for clean add-on lifecycle management.

## Property Analysis

### Default Value Strategy
- **Most baking types enabled by default**: Reflects common use cases where users typically want multiple material components baked
- **Normal mapping disabled by default**: Suggests normal maps are specialty feature or computationally expensive
- **Empty prefix by default**: Allows flexible file naming without forcing a naming convention

### Property Organization
Properties are logically grouped into:
1. **Material Component Toggles**: Six boolean properties controlling which material aspects to bake
2. **File Management**: String property for output file naming

## Dependencies and Relationships

### External Dependencies
- **bpy.types.Scene**: Core dependency for property attachment
- **bpy.props**: Property type definitions

### Internal Relationships
This module provides foundational data storage that other modules depend on:
- **operators.py**: Likely reads these properties to determine baking behavior
- **ui.py**: Likely displays these properties in interface controls
- **bake.py**: Likely uses these properties to control baking operations

## Code Quality Observations

### Missing Documentation
- Module docstring missing (TODO comment present)
- Function docstrings missing for both register() and unregister() functions

### Design Decisions
- **Scene-level storage**: Properties stored on Scene rather than custom PropertyGroup, making them globally accessible
- **Simple property types**: Uses basic BoolProperty and StringProperty, keeping complexity low
- **Clear naming convention**: All properties prefixed with "bake_" for namespace clarity

### Future Expansion Preparation
Commented imports suggest planned features:
- CollectionProperty: Possibly for lists of objects or materials to bake
- EnumProperty: Possibly for format selections or quality settings
- FloatProperty/IntProperty: Possibly for resolution or quality numerical settings
- PropertyGroup: Possibly for organizing related properties into groups

## Integration Points

### With Blender Core
- Integrates directly with Blender's property system
- Properties automatically saved with .blend files
- Properties accessible through bpy.context.scene

### With Add-on Components
- Provides data layer for UI components to bind to
- Supplies configuration for baking operations
- Enables operator behavior customization

## Data Persistence
Properties are automatically saved with Blender scenes, ensuring user preferences persist across:
- Blender session restarts
- File save/load operations
- Add-on disable/re-enable cycles (when scene is saved)

This design provides robust, persistent configuration storage following Blender's established patterns for add-on data management.