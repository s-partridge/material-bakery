# Material Bakery Coding Style Guide

## Documentation Standards

### Docstring Format
#### Sphinx Documentation Style
All functions must use Sphinx-style docstrings with proper reST formatting. Use triple double quotes for all docstrings. Functions should have comprehensive documentation explaining purpose, parameters, return values, and behavior.

#### Docstring Structure and Content
Docstrings should follow this structure:
- Brief description (one line)
- Detailed description (if needed)
- Args section with parameter details
- Returns section with return value details
- Raises section for exceptions (if applicable)
- Example usage (for complex functions)

#### Parameter and Return Value Documentation
Parameters should be documented with name, type, and description. Return values should include type and description. Use proper Sphinx directives like `:param:`, `:type:`, `:returns:`, `:rtype:`, and `:raises:`.

### Inline Comments
#### Comment Placement and Density
Inline comments should be used extensively to explain complex logic, Blender API interactions, and business logic. Place comments above code blocks they describe, with blank line separation from previous code. Use end-of-line comments sparingly for brief clarifications.

#### Comment Content and Style
Comments should explain the 'why' rather than the 'what'. Focus on intent, business logic, and non-obvious technical decisions. Comments should be complete sentences with proper grammar and punctuation.

#### Code Explanation Standards
Complex algorithms, Blender node traversals, and material manipulation should be thoroughly documented. Each major step in multi-step processes should have explanatory comments. Business logic and domain-specific requirements should be clearly explained.

### Comment Grammar and Style
#### Sentence Structure and Tense
Use complete sentences for block comments. Use imperative mood for action-oriented comments ("Remove the temporary material"). Use present tense for state descriptions ("The material has a texture node").

#### Capitalization and Punctuation
Comments should start with capital letters and end with periods. Use proper punctuation throughout. Maintain consistent formatting across all comments.

#### Technical Terminology Usage
Use precise Blender terminology ("node tree", "material slot", "shader node"). Be consistent with terminology throughout the codebase. Define domain-specific terms when first introduced in a module.

## Code Organization

### Import Statement Organization
#### Standard Library Imports
Standard library imports should be listed first, each on separate lines. Common imports include `import copy`, `from enum import Enum`, and `from mathutils import Vector`.

#### Third-Party Imports
Blender imports should be grouped together: `import bpy` first, followed by `from bpy.types import` statements, then `from bpy.props import` statements. Each import should be on its own line.

#### Local Module Imports
Relative imports using dot notation should be grouped last. Import specific items when possible: `from .constants import SHADER_NODE_NAME, IMAGE_TEXTURE_NODE_NAME`. Group related imports on consecutive lines.

#### Import Formatting
Use absolute imports for external libraries, relative imports for local modules. Import specific items rather than entire modules when practical. Maintain alphabetical ordering within each group.

### Module Structure
#### File Organization Principles
Modules should start with copyright header, followed by imports, then constants, then classes, then functions, then registration code. Keep related functionality together within logical sections.

#### Module-Level Documentation
Every module should have a brief docstring describing its purpose. Copyright notices should follow the established format: "# Material Bakery Copyright 2024 Samuel Partridge".

#### Registration Functions
Blender registration should follow the established pattern using `bpy.utils.register_classes_factory(classes)` and creating `register` and `unregister` functions. Classes tuple should be defined at module end before registration.

### Function Organization
#### Function Ordering Within Modules
Utility functions should be defined before functions that use them. Public functions should come before private functions. Group related functions together with blank line separation between logical groups.

#### Function Grouping Strategies
Group functions by purpose: node manipulation functions, material management functions, image handling functions, etc. Use comments to delineate functional sections within modules.

#### Separation of Concerns
Each function should have a single, clearly defined responsibility. Separate Blender API interactions from business logic where possible. Extract complex operations into separate utility functions.

### Class Structure
#### Class Definition Organization
Blender operator classes should define `bl_idname`, `bl_label`, then properties, then methods. Follow the established pattern with proper indentation and spacing.

#### Method Ordering
Methods should be ordered: `__init__` (if present), then helper methods, then main execution methods (`execute`, `draw`, etc.). Private methods should be defined before public methods that use them.

#### Class Variables and Constants
Blender-specific class variables (`bl_idname`, `bl_label`, etc.) should be defined first. Property definitions should follow immediately after. Use consistent indentation and alignment.

## Naming Conventions

### Variable Naming
#### Local Variables
Use snake_case for local variables: `active_mat`, `material_slots`, `temp_mat`. Use descriptive names that clearly indicate purpose and type. Avoid abbreviations unless they are domain-standard.

#### Instance Variables
Use snake_case for instance variables and Blender properties. Property names should be descriptive: `bake_all_materials`, `output_node_name`. Boolean properties should use positive phrasing.

#### Global Variables
Avoid global variables. Use module-level constants defined in constants.py instead. If module-level variables are necessary, use UPPER_CASE naming.

### Function Naming
#### General Function Names
Use snake_case for function names: `get_or_generate_image`, `find_node_in_tree`, `duplicate_link_or_value`. Names should be descriptive and indicate the function's primary action or return value.

#### Blender API Function Names
Blender API functions should follow established conventions: `execute`, `draw`, `register`, `unregister`. Use standard Blender naming patterns for operator functions.

#### Private and Internal Functions
Internal functions should use descriptive names without leading underscores. The codebase does not currently use private function conventions, so maintain consistency with existing patterns.

### Class Naming
#### Blender Operator Classes
Use Blender's naming convention: `BAKERY_OT_ClassName` for operators, `BAKERY_PT_PanelName` for panels. The addon prefix should be consistent throughout.

#### Utility Classes
Utility classes should use PascalCase: `BakeChannel`, `ImageValues`. Names should clearly indicate the class's purpose and domain.

#### Data Container Classes
Data classes should use descriptive PascalCase names. Include type information in the name when it clarifies purpose: `BakeType` (enum), `ImageValues` (data container).

### Constant Naming
#### Module-Level Constants
Use UPPER_CASE with underscores: `SHADER_NODE_NAME`, `IMAGE_TEXTURE_NODE_NAME`, `OUTPUT_NODE_TYPE`. Constants should be defined in constants.py and imported where needed.

#### String Constants
String constants should be descriptive and indicate their usage context: `TEMP_TEXTURE_NAME`, `TEXTURE_PREFIX`. Use consistent naming patterns for related constants.

#### Numerical Constants
Numerical constants should have descriptive names: `PRINCIPLED_BASE_SIZE`, `NODE_MARGIN`. Use Vector objects for coordinate constants when appropriate.

### Module Naming
Use snake_case for module names: `functions.py`, `constants.py`, `operators.py`. Names should clearly indicate the module's primary purpose and contents.

## Formatting Standards

### Indentation and Spacing
#### Indentation Style
Use 4 spaces for indentation, no tabs. Maintain consistent indentation throughout the file. Nested structures should be clearly indented to show hierarchy.

#### Line Spacing Around Functions
Use single blank line between functions. No blank line after function definition before first statement. Use blank lines within functions to separate logical sections.

#### Line Spacing Around Classes
Use two blank lines before class definitions. Use single blank line between methods within classes. No blank line after class definition before first method or class variable.

#### Inline Spacing
Use single space around operators: `a = b + c`. Use single space after commas in function calls and parameter lists. No space inside parentheses or brackets.

### Line Length and Breaks
#### Maximum Line Length
Prefer lines under 120 characters. Break longer lines at logical points. Some lines may exceed this limit when breaking would significantly harm readability.

#### Line Breaking Strategies
Break long function calls after commas. Break long expressions after operators. Align continuation lines with the opening parenthesis or use consistent indentation.

#### Continuation Lines
Use parentheses for implicit line continuation. Indent continuation lines appropriately. Close parentheses should align with the start of the construct or be indented to match the opening line.

### Quote Usage
#### String Literal Quotes
Use double quotes for string literals by default: `"Bakery Principled"`, `"Configuring object for bake..."`. Single quotes may be used to avoid escaping double quotes within strings.

#### Docstring Quotes
Always use triple double quotes for docstrings: `"""Brief description..."""`. This applies to all function, class, and module docstrings.

#### Consistency Patterns
Maintain consistent quote usage throughout each file. When both quote types appear in a string, use the type that requires fewer escapes.

### Blank Line Usage
#### Function Separation
Use one blank line between function definitions. Use blank lines within functions to separate logical sections, especially before major algorithm steps or loops.

#### Class Separation
Use two blank lines before class definitions to clearly separate from previous content. Use one blank line between method definitions within classes.

#### Logical Section Separation
Use blank lines to separate import groups, separate major sections within functions, and separate logical blocks of related statements. Comments introducing sections should have blank lines before them.

## Python Language Features

### Type Annotations
#### Function Signatures
Use type hints sparingly and only where they significantly improve code clarity. Focus on complex return types and parameters that accept multiple types: `-> bpy.types.ShaderNode | None`.

#### Return Type Annotations
Annotate return types for functions that return Blender objects or complex data structures. Use union types for functions that may return None: `-> bpy.types.ShaderNode | None`.

#### Variable Annotations
Variable annotations are not commonly used in the codebase. Use them only for complex data structures or when the type is not obvious from context.

### Property Usage
#### Blender Property Definitions
Define Blender properties with descriptive names and descriptions. Use appropriate property types: `BoolProperty` for checkboxes, `StringProperty` for text input. Include default values and user-friendly descriptions.

#### Property Parameters
Property parameters should include `name` for UI display, `description` for tooltips, and `default` values. Use descriptive names that clearly indicate the property's purpose.

#### Property Registration
Register properties on Scene objects or as class attributes. Follow the established pattern of registration and cleanup in register/unregister functions.

### Exception Handling
#### Error Handling Patterns
Use try-except blocks for operations that may fail, particularly when copying values between node sockets. Print informative error messages that help with debugging.

#### Exception Types
Catch specific exception types when possible: `TypeError` for type mismatches, handle Blender API exceptions appropriately. Use general exception handling only when necessary.

#### Error Recovery
Provide graceful error recovery when possible. Log errors with context information. Continue processing other items when one item fails in batch operations.

### Blender API Integration
#### Context Usage
Access Blender context through function parameters when possible. Use `context.scene`, `context.active_object`, and `context.material` for accessing current state. Pass context as parameter rather than accessing `bpy.context` directly in utility functions.

#### Data Access Patterns
Use `.get()` method for safe access to Blender data: `bpy.data.materials.get(name)`. Check for None before accessing object properties. Use consistent patterns for accessing node trees and materials.

#### API Call Conventions
Follow Blender's naming conventions for API calls. Use appropriate return value checking for operations that may fail. Handle Blender operator return values appropriately: `{'FINISHED'}` for success, `{'CANCELLED'}` for failure.

## File Organization

### File Structure Standards
#### Module Entry Points
Modules should begin with copyright notice, imports, then constants or class definitions. Main functionality should be defined before registration code.

#### Function Definitions
Define utility functions before functions that use them. Group related functions together. Separate major functional areas with comments and blank lines.

#### Class Definitions
Place class definitions after imports and constants but before standalone functions. Define classes that are used by other classes first.

#### Registration Code
Registration code should be at the end of the module: classes tuple definition, then register/unregister functions created by `bpy.utils.register_classes_factory()`.

### Header and Copyright
#### Copyright Notice Format
All files must start with: `# Material Bakery Copyright 2024 Samuel Partridge`. Additional attribution may be included on subsequent lines when appropriate.

#### License Information
UI module includes full GPL license header. Other modules use minimal copyright notice. Include license information when derivative work or significant external contributions are present.

#### Author Attribution
Include original author information when code is adapted from external sources. Use consistent format for attribution comments.

### Import Grouping
#### Import Order
Group imports in this order: standard library, third-party (Blender), local modules. Within each group, maintain alphabetical ordering. Use blank lines between groups.

#### Import Spacing
Use single blank line between import groups. No blank lines between imports within the same group. Place import statements immediately after copyright notice.

#### Conditional Imports
Avoid conditional imports when possible. When necessary for version compatibility, document the reason and maintain consistent patterns across the codebase.

## Error Handling and Logging

### Print Statement Usage
#### Debug Output
Use print statements for development debugging and user feedback during operations. Include context information: `print("Active material: ", active_mat.name)`. Use descriptive messages that help identify the operation stage.

#### Status Messages
Provide clear status messages for long-running operations: `print("Beginning bake...")`, `print("Bake complete. Restoring object configuration...")`. Messages should inform users about current progress.

#### Error Messages
Error messages should be informative and include relevant context. Use the pattern: `print(f"No active output found in material {material_name}, skipping...")`. Include suggestions for resolution when appropriate.

### Error Reporting
#### Error Context
Provide sufficient context in error messages to help with debugging. Include object names, operation details, and state information. Use consistent error message formatting.

#### Error Recovery Strategies
Skip problematic items and continue processing when possible. Restore original state when operations fail. Provide clear indication of what succeeded and what failed.

#### User Feedback
Use print statements to keep users informed of operation progress. Indicate when operations are skipped and why. Provide clear success/failure indicators.

### Debug Information
#### Development Debugging
Include debug output that helps developers understand program flow. Print intermediate values for complex calculations. Use descriptive variable names in debug output.

#### Production Logging
Use print statements sparingly in production code. Focus on important state changes and error conditions. Remove or minimize verbose debug output before release.

#### Performance Information
Include timing information for long-running operations when helpful. Print progress indicators for batch operations. Provide feedback about operation scope and complexity.

## Blender-Specific Conventions

### Operator Classes
#### Operator Properties
Define operator properties as class attributes using Blender property types. Include descriptive names and defaults. Properties should be well-documented with appropriate descriptions.

#### Execute Functions
Execute functions should return `{'FINISHED'}` for success, `{'CANCELLED'}` for failure. Handle errors gracefully and provide user feedback. Use context parameter for accessing Blender data.

#### Operator Registration
Use the established pattern with classes tuple and `register_classes_factory()`. Ensure proper cleanup in unregister functions.

#### Operator Naming
Follow Blender convention: `ADDON_OT_OperationName`. Use descriptive operation names that clearly indicate the operator's purpose.

### Property Registration
#### Scene Properties
Register properties on Scene objects using direct assignment: `Scene.property_name = PropertyType()`. Use descriptive property names that indicate their purpose.

#### Property Cleanup
Always delete registered properties in unregister function: `del Scene.property_name`. Maintain consistency between register and unregister functions.

#### Property Types
Use appropriate Blender property types: `BoolProperty` for toggles, `StringProperty` for text, `EnumProperty` for selections. Include proper defaults and descriptions.

### UI Panel Structure
#### Panel Organization
Panels should have clear bl_label, bl_space_type, bl_region_type, and bl_category. Organize UI elements logically with proper spacing and grouping.

#### Layout Patterns
Use layout.row() for horizontal arrangements. Enable property split and disable property decorate for cleaner appearance: `layout.use_property_split = True`.

#### Property Display
Display properties using layout.prop() with appropriate context. Group related properties together. Use clear labels and maintain consistent visual hierarchy.

### Node Tree Management
#### Node Creation
Create nodes using `nodes.new(node_type)`. Set name and label properties for identification. Position nodes using location vectors with proper spacing.

#### Node Traversal
Use the established `find_node_in_tree()` pattern for traversing node networks. Handle node groups and special cases (Mix/Add shaders) appropriately. Check for None returns.

#### Link Management
Use `node_tree.links.new()` for creating links. Remove links using `node_tree.links.remove()`. Handle input/output socket connections carefully with proper error checking.

#### Material Integration
Access materials through context or object slots. Check for `use_nodes` before accessing node_tree. Handle material slots and active material changes properly.

## Code Quality Standards

### Function Length and Complexity
#### Function Size Guidelines
Functions should generally be under 50 lines. Complex functions like `execute()` methods may be longer but should be well-commented and organized with clear sections.

#### Complexity Management
Break complex operations into smaller, focused functions. Use helper functions for repeated operations. Comment complex algorithms thoroughly with step-by-step explanations.

#### Refactoring Indicators
Refactor when functions exceed 100 lines, when logic becomes deeply nested, or when functions handle multiple unrelated responsibilities. Extract common patterns into utility functions.

### Variable Scope
#### Local vs Global Variables
Minimize global state. Use module-level constants for configuration. Pass data through function parameters rather than using global variables.

#### Variable Lifetime
Define variables close to their first use. Use meaningful names that indicate scope and purpose. Clear temporary variables when no longer needed in long functions.

#### Scope Minimization
Limit variable scope to the smallest necessary context. Use list comprehensions and generator expressions when appropriate. Avoid variable reuse for different purposes.

### Magic Numbers and Constants
#### Constant Definition
Define meaningful constants for all magic numbers: `PRINCIPLED_BASE_SIZE`, `NODE_MARGIN`. Use descriptive names that explain the constant's purpose and context.

#### Magic Number Avoidance
Replace magic numbers with named constants. Document the meaning and derivation of numerical values. Use constants for repeated values even if they appear obvious.

#### Configuration Values
Centralize configuration in constants.py. Use data classes or structured objects for complex configuration. Make configuration values easily discoverable and modifiable.