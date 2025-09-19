# Functions Module Analysis

## Overview
The `functions.py` module provides the core utility functions for the Material Bakery addon. It handles node tree traversal, material manipulation, channel configuration, and the creation/management of temporary materials and nodes needed for the baking process.

## Module Structure

### Dependencies
- `bpy`: Blender Python API for accessing scene data and node operations
- `copy`: For deep copying channel configurations
- `mathutils.Vector`: For coordinate calculations and node positioning
- Local imports from `constants` module for configuration data

## Function Categories

### Channel Configuration Functions

#### `principled_base() -> dict`
Returns a deep copy of the principled channels configuration from constants. This ensures each call gets an independent copy that can be modified without affecting the original configuration.

#### `get_channels_for_principled(node) -> dict | None`
Analyzes a Principled BSDF node to determine which input sockets have active connections.
- Validates that the node is indeed a Principled BSDF
- Gets base channel configuration
- Sets `connected` flag on channels that have active input links
- Returns None if node is invalid or not a Principled BSDF

#### `get_bake_state(context) -> dict`
Reads UI settings from the scene context to configure which channels should be baked.
- Gets base channel configuration from `principled_base()`
- Reads prefix from scene properties
- Sets enabled flags based on UI checkboxes (`bake_diffuse`, `bake_subsurface`, etc.)
- Assigns texture filenames with the specified prefix
- Handles version differences between Blender 3.x and 4.x+ channel names

**Version-Specific Channel Mapping:**
- Pre-4.0: Subsurface, Subsurface Color, Specular
- 4.0+: Subsurface Scale, Specular IOR Level

### Image Management Functions

#### `get_throwaway_image(self, name: str) -> bpy.types.Image`
Creates or retrieves a small temporary image for baking targets.
- Returns existing image if found in Blender data
- Creates new 16x16 image if not found
- Used for temporary baking operations

#### `get_or_generate_image(name: str) -> bpy.types.Image`
Creates or retrieves images using the default template size.
- Returns existing image if found
- Creates new image with `IMAGE_TEMPLATE` dimensions (512x512 default)
- Used for actual output textures

### Node Tree Manipulation Functions

#### `unlink_node_inputs(node_tree, node) -> int`
Removes all incoming links to a specified node.
- Collects all links targeting the node
- Removes them from the node tree
- Returns count of removed links

#### `unlink_node_outputs(node_tree, node) -> int`
Removes all outgoing links from a specified node.
- Collects all links originating from the node
- Removes them from the node tree
- Returns count of removed links

#### `duplicate_link_or_value(node_tree, source_socket, target_socket) -> bool`
Copies either a link connection or default value from source to target socket.
- If source has links: creates new link from same source to target
- If no links: copies the default value
- Handles type incompatibility gracefully with error messages
- Returns success status

### Node Discovery and Traversal Functions

#### `get_node_from_input(socket) -> bpy.types.ShaderNode | None`
Simple utility to get the node connected to an input socket.
- Returns the source node of the first link
- Returns None if no connections

#### `get_linked_bump_node(source) -> bpy.types.ShaderNode | None`
Recursively searches for bump nodes in the material network.
- Accepts either ShaderNode or NodeSocket as input
- Traverses input connections looking for bump nodes
- Raises TypeError for invalid input types
- Supports recursive traversal through connected nodes

#### `find_node_in_tree(tree, start_node, target_types, socket_name=None) -> tuple`
**Most complex traversal function** - performs sophisticated node tree analysis.

**Parameters:**
- `tree`: Node tree to search in
- `start_node`: Starting point for traversal
- `target_types`: List of node type identifiers to find
- `socket_name`: Optional specific socket to follow

**Return Values:**
- `(target_node, socket_name)`: When target found
- `(input_node, socket_name)`: When hitting group input boundary
- `(None, None)`: When nothing found

**Traversal Logic:**
1. **Socket Selection**: Checks specific socket or all inputs
2. **Target Detection**: Identifies nodes matching target types
3. **Boundary Handling**: Stops at group input nodes
4. **Special Node Handling**:
   - Mix/Add Shaders: Traverses first shader input with warnings
   - Node Groups: Recursively searches inside groups via group output
   - Regular Nodes: Normal recursive traversal

**Group Traversal Strategy:**
- Finds group output node inside the group
- Follows the same socket path that led into the group
- Handles group input boundaries by continuing search externally

#### `find_first_shader_node(start_node, target_types=["ShaderNodeBsdfPrincipled"]) -> bpy.types.ShaderNode | None`
Simplified shader network traversal focused on finding shader nodes.
- Default target is Principled BSDF
- Handles Mix/Add shaders by following first input
- Raises NotImplementedError for node groups
- More straightforward than `find_node_in_tree` but less powerful

### Output Node Management Functions

#### `get_active_material_output(mat) -> bpy.types.ShaderNode | None`
Finds the active material output node for a material.
- First tries to find active output node
- Falls back to any material output node if none active
- Returns None if no outputs found

#### `get_active_output(node_tree) -> bpy.types.ShaderNode | None`
Generic output node finder for any node tree (material or group).
- Looks for both material outputs and group outputs
- Prioritizes active outputs
- Falls back to any output node

### Material Management Functions

#### `get_temp_material() -> bpy.types.Material`
**Complex material setup function** that creates or retrieves the temporary baking material.

**Material Creation:**
- Gets or creates "Bakery.Temp" material
- Ensures node tree is enabled

**Node Setup:**
- Finds or verifies principled shader existence
- Creates/configures temporary texture node
- Sets proper positioning with UI scale consideration
- Ensures texture node is active (critical for baking)

**Positioning Logic:**
```python
ui_scale = bpy.context.preferences.system.ui_scale
tex_node.location = shader.location + Vector((0, IMAGE_TEXTURE_BASE_SIZE.y / ui_scale + NODE_MARGIN.y))
```

#### `add_bakery_nodes(mat) -> bpy.types.ShaderNode`
**Core node creation function** that sets up the bakery node network.

**Node Creation Process:**
1. **Shader Node**: Creates "Bakery Principled" BSDF
2. **Output Node**: Creates "Bakery Output" material output
3. **Texture Node**: Creates "Bakery Image Texture" with default image

**Layout Algorithm:**
- Uses UI scale for proper sizing
- Positions nodes relative to existing active output
- Creates spatial arrangement: Output ← Shader ← (Texture above)
- Connects shader to output automatically

**Conditional Logic:**
- Only rearranges nodes if new ones were added
- Preserves existing node positions if nodes already exist
- Always sets the bakery output as active

#### `remove_bakery_nodes(mat, output_node) -> bool`
Cleanup function that removes all bakery-specific nodes.
- Removes shader, output, and texture nodes by name
- Restores the original output node as active
- Returns success status
- Handles None material gracefully

## Data Flow Patterns

### Channel Configuration Flow
```
constants.principled_channels → principled_base() → get_channels_for_principled() → UI/Baking
                                                  → get_bake_state() → Baking Operations
```

### Node Creation Flow
```
User Action → add_bakery_nodes() → Node Creation → Positioning → Linking → Active Setup
```

### Traversal Flow
```
Start Node → find_node_in_tree() → Target Detection → Special Handling → Recursive Search → Result
```

## Design Patterns

### Deep Copy Protection
The `principled_base()` function uses `copy.deepcopy()` to prevent accidental modification of the master channel configuration.

### Graceful Degradation
Functions consistently handle None inputs and provide meaningful return values, making the system robust against partial failures.

### Version Adaptation
Multiple functions include Blender version checks to handle API changes and socket name differences between versions.

### UI Scale Awareness
Node positioning functions account for Blender's UI scaling factor, ensuring consistent layout across different display configurations.

### Two-Phase Operations
Many functions follow a pattern of:
1. Check if operation is needed
2. Perform operation only if necessary

This reduces unnecessary work and preserves existing state when possible.

## Error Handling Strategies

### Type Validation
Functions like `get_linked_bump_node()` include explicit type checking with detailed error messages.

### Exception Handling
The `duplicate_link_or_value()` function demonstrates graceful handling of type mismatches with informative error logging.

### Fallback Mechanisms
Output finding functions implement cascading fallback strategies (active → any → None).

## Architectural Integration

### Constants Dependency
Heavy reliance on the constants module for:
- Node names and types
- Size and positioning data
- Channel configurations

### Context Awareness
Functions like `get_bake_state()` bridge between UI state and operational configuration.

### Blender API Integration
Extensive use of Blender's node tree, material, and image APIs while maintaining abstraction for addon-specific operations.

## Performance Considerations

### Lazy Creation
Images and materials are created only when needed, not preemptively.

### Caching Strategies
Functions check for existing resources before creating new ones.

### Traversal Optimization
The node traversal functions include early termination conditions to avoid unnecessary recursion.

## Missing Documentation
The module contains numerous TODO comments indicating missing documentation:
- Module-level docstring
- Function docstrings for most functions
- Type hints for parameters and return values

These should be addressed to improve maintainability and developer understanding.

## Technical Debt

### Mixed Abstraction Levels
Some functions operate at high levels (material management) while others are low-level utilities (link manipulation).

### Version Complexity
The growing number of version-specific branches may benefit from a more structured version adaptation pattern.

### Error Reporting
While error handling exists, there's inconsistency in how errors are reported (print statements vs exceptions vs return values).