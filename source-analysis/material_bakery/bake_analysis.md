# Bake Module Analysis

## Overview
The `bake.py` module contains the core baking operator that orchestrates the entire material baking process. It implements the main workflow that prepares materials, configures baking setups, executes baking operations, and restores the original material state.

## Module Structure

### Dependencies
- `bpy`: Blender Python API for operators and scene access
- `bpy.props`: Property types for operator parameters
- `enum.Enum`: Enumeration support (imported but not directly used)
- Local modules: `constants`, `operators`, `functions`

## Core Operator

### BAKERY_OT_FixedBake Class
**Primary baking operator** implementing `bpy.types.Operator`

**Operator Registration:**
- `bl_idname`: "bakery.bake_fixed" - Blender operator identifier
- `bl_label`: "Bake several preset maps for only the active material" - UI display text

**Operator Properties:**
- `bake_all_materials`: BoolProperty controlling scope of baking operation
  - Default: False (only active material)
  - When True: includes all materials in the baking process

## Execute Function - Main Workflow

### Phase 1: Initial Setup and Configuration
```python
self.channels = functions.get_bake_state(context)
active = bpy.context.active_object
material_slots = active.material_slots
active_mat = active.active_material
temp_mat = functions.get_temp_material()
```

**Key Setup Steps:**
1. **Channel Configuration**: Retrieves enabled channels and settings from UI
2. **Object Context**: Identifies active object and its material configuration
3. **Temporary Material**: Creates/gets temporary material for non-active slots

### Phase 2: Material Preparation
**Critical preparation loop** that modifies materials for baking:

```python
original_materials = []
original_outputs = []
for slot in active.material_slots:
    original_materials.append(slot.material)
    # Store original output nodes
    output = functions.get_active_output(slot.material.node_tree)
    original_outputs.append(output)
    # Add bakery nodes to each material
    functions.add_bakery_nodes(slot.material)
    # Replace non-active materials with temp material (unless baking all)
    if slot.material != active_mat and not self.bake_all_materials:
        slot.material = temp_mat
```

**State Preservation Strategy:**
- Stores original materials in list for later restoration
- Stores original output nodes for proper restoration
- Adds bakery nodes to all materials (for baking infrastructure)

**Material Replacement Logic:**
- **Single Material Mode** (`bake_all_materials=False`): Replaces non-active materials with temp material
- **All Materials Mode** (`bake_all_materials=True`): Keeps all original materials

### Phase 3: Channel-by-Channel Baking
**Nested loop structure** for comprehensive baking:

#### Outer Loop: Channel Iteration
```python
for channel in self.channels.values():
    if channel.enabled != True:
        continue
```
Processes each enabled channel sequentially.

#### Inner Loop: Material Slot Processing
```python
for slot_index, slot in enumerate(material_slots):
    if slot.material == temp_mat:
        continue
```
Configures each material slot for the current channel.

#### Per-Material Configuration Process

**1. Output Node Validation:**
```python
output_node = original_outputs[slot_index]
if output_node is None:
    continue
```

**2. Source Shader Discovery:**
```python
mat_bsdf, _ = functions.find_node_in_tree(slot.material.node_tree, output_node, ["ShaderNodeBsdfPrincipled"])
```
- Traverses from output to find source Principled BSDF
- Validates it's not the bakery's own shader node

**3. Bakery Node Setup:**
```python
bake_bsdf = nodes.get(constants.SHADER_NODE_NAME)
tex_node = nodes.get(constants.IMAGE_TEXTURE_NODE_NAME)
tex_node.image = functions.get_or_generate_image(channel.texture)
tex_node.image.colorspace_settings.name = channel.color_space
```
- Gets bakery shader and texture nodes
- Creates/assigns appropriate texture with correct color space

**4. Link Configuration:**
```python
functions.unlink_node_inputs(slot.material.node_tree, bake_bsdf)
nodes.active = tex_node
```
- Clears previous bakery shader connections
- Sets texture node as active (required for baking)

**5. Source Socket Connection:**
Handles two distinct cases:

**Standard Channels:**
```python
source_node = mat_bsdf
source_socket = source_node.inputs[source_socket_name]
```

**Bump Channel (Special Case):**
```python
source_node, _ = functions.find_node_in_tree(slot.material.node_tree, mat_bsdf, ["ShaderNodeBump"], "Normal")
if source_node is None:
    bake_bsdf.inputs[channel.target_socket].default_value = 0.5
    continue
```
- Searches for bump node connected to normal input
- Falls back to flat bump map (0.5 value) if no bump node found

**6. Data Transfer:**
```python
success = functions.duplicate_link_or_value(slot.material.node_tree,
                                          source_socket,
                                          bake_bsdf.inputs[channel.target_socket])
```
Copies either link connections or default values from source to bakery shader.

#### Baking Execution
```python
result = bpy.ops.object.bake(type=channel.blender_bake_type, pass_filter={"COLOR"}, use_clear=False)
```
**Blender Bake Operation:**
- `type`: Channel-specific bake type (DIFFUSE, ROUGHNESS, NORMAL, etc.)
- `pass_filter`: {"COLOR"} - only bakes color information
- `use_clear`: False - preserves existing texture content

### Phase 4: Restoration
**Critical cleanup phase** that restores original material state:

```python
for mat_pair in zip(material_slots, original_materials, original_outputs, strict=True):
    if self.bake_all_materials:
        functions.remove_bakery_nodes(mat_pair[1], mat_pair[2])
    elif mat_pair[0].material in [temp_mat, active_mat]:
        mat_pair[0].material = mat_pair[1]  # Restore original material
        functions.remove_bakery_nodes(mat_pair[1], mat_pair[2])
```

**Restoration Logic:**
- **All Materials Mode**: Removes bakery nodes from all materials
- **Single Material Mode**: 
  - Restores original materials to slots
  - Removes bakery nodes from materials that were processed

## Data Flow Architecture

### Information Flow
```
UI Settings → get_bake_state() → Channel Configuration
                                        ↓
Active Object → Material Slots → Bakery Node Addition
                                        ↓
Channel Loop → Material Loop → Node Discovery → Link Setup → Baking
                                        ↓
Restoration Loop → Node Cleanup → Material Restoration
```

### State Management Strategy

**Preservation Pattern:**
1. Store original state before modifications
2. Perform necessary modifications for baking
3. Execute baking operations
4. Restore original state from stored data

**Critical State Elements:**
- Original material assignments
- Original output node references
- Bakery node additions
- Active node settings

## Error Handling and Validation

### Graceful Degradation
The operator implements extensive validation with graceful skipping:

```python
if output_node is None:
    print(f"No active output found in material {slot.material.name}, skipping...")
    continue

if mat_bsdf is None:
    print(f"No Principled BSDF found in material {slot.material.name}, skipping...")
    continue

if mat_bsdf.name == constants.SHADER_NODE_NAME:
    print(f"Found bakery node instead of source shader in material {slot.material.name}, skipping...")
    continue
```

### Diagnostic Output
Extensive print statements provide operation tracking:
- Channel processing status
- Material discovery results
- Node validation outcomes
- Baking operation results

## Design Patterns

### Template Function Pattern
The operator heavily relies on functions module for complex operations, maintaining clean separation of concerns.

### State Machine Pattern
The four-phase execution (Setup → Preparation → Baking → Restoration) follows a clear state machine progression.

### Iterator Pattern
Nested loops with careful index tracking allow complex multi-dimensional processing.

### Rollback Pattern
The restoration phase implements a comprehensive rollback mechanism to ensure no permanent changes to the original scene.

## Performance Considerations

### Batch Processing
- Processes all enabled channels in a single operator call
- Minimizes material modifications through efficient reuse of bakery nodes

### Memory Management
- Uses temporary materials sparingly
- Reuses bakery nodes across channels
- Cleans up all temporary modifications

### Validation Efficiency
- Validates materials once during preparation
- Skips invalid materials early in inner loops

## Integration Points

### UI Integration
- Reads settings directly from scene properties
- Property `bake_all_materials` controls operator behavior

### Functions Module Integration
- Delegates complex node operations to utility functions
- Uses established patterns for node discovery and manipulation

### Constants Integration
- Uses named constants for node identification
- Relies on channel configuration from constants module

## Architectural Significance

### Central Orchestration
This operator serves as the primary coordinator for the entire baking workflow, demonstrating the importance of separation between coordination logic and implementation details.

### Flexible Scope Control
The `bake_all_materials` property allows the same operator to handle both single-material and multi-material workflows efficiently.

### Non-Destructive Operation
The comprehensive state preservation and restoration ensures that baking operations don't permanently modify the original scene setup.

## Missing Documentation
- Module-level docstring
- Class docstring for BAKERY_OT_FixedBake
- Function docstring for execute()
- Type hints for parameters and return values

## Technical Considerations

### Blender API Dependencies
The operator makes extensive use of Blender's baking API and requires proper object/material setup for successful operation.

### Node Tree Complexity
The ability to handle complex node networks (including bump nodes, mixed shaders, and nested groups) demonstrates sophisticated material analysis capabilities.

### Version Compatibility
The operator works with the version-aware channel definitions from constants, ensuring compatibility across Blender versions.