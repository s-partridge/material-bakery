# Material Bakery Copyright 2024 Samuel Partridge

"""
Core utility functions for the Material Bakery addon.

This module provides functions for node tree traversal, material manipulation,
channel configuration, and the creation/management of temporary materials and
nodes needed for the baking process. It serves as the functional foundation
that bridges between UI settings and actual Blender operations.

Channel Configuration Functions:
- principled_base(): Get deep copy of channel definitions
- get_channels_for_principled(): Analyze node connections
- get_bake_state(): Read UI settings into channel configuration

Image Management Functions:
- get_throwaway_image(): Create/retrieve temporary images
- get_or_generate_image(): Create/retrieve output textures

Node Tree Manipulation Functions:
- unlink_node_inputs(): Remove incoming links
- unlink_node_outputs(): Remove outgoing links  
- duplicate_link_or_value(): Copy connections or values

Node Discovery and Traversal Functions:
- get_node_from_input(): Get connected node from socket
- get_linked_bump_node(): Find bump nodes in network
- find_node_in_tree(): Complex node tree traversal
- find_first_shader_node(): Simplified shader traversal

Output Node Management Functions:
- get_active_material_output(): Find active material output
- get_active_output(): Find active output in any tree

Material Management Functions:
- get_temp_material(): Create/configure temporary baking material
- add_bakery_nodes(): Set up bakery node network
- remove_bakery_nodes(): Clean up bakery nodes
"""

import bpy
import copy

from mathutils import Vector

from . import constants
from .constants import SHADER_NODE_NAME, IMAGE_TEXTURE_NODE_NAME, OUTPUT_NODE_NAME
from .constants import SHADER_NODE_TYPE, IMAGE_TEXTURE_NODE_TYPE, OUTPUT_NODE_TYPE
from .constants import GROUP_OUTPUT_NODE_TYPE, IMAGE_TEMPLATE
from .constants import PRINCIPLED_BASE_SIZE, OUTPUT_DEFAULT_SIZE, IMAGE_TEXTURE_BASE_SIZE, NODE_MARGIN

def principled_base() -> dict:
    """
    Get a deep copy of the principled channels configuration.
    
    Returns an independent copy of the channel definitions from constants
    that can be modified without affecting the original configuration.
    This ensures each call gets a fresh copy for customization.
    
    :returns: Deep copy of principled channels dictionary
    :rtype: dict
    """
    return copy.deepcopy(constants.principled_channels)


def get_channels_for_principled(node: bpy.types.ShaderNode) -> dict | None:
    """
    Analyze a Principled BSDF node to determine which channels have active connections.
    
    Gets the base channel configuration and sets the 'connected' flag on channels
    that have active input links. This is useful for determining which channels
    are available for baking based on the current material setup.
    
    :param node: Principled BSDF node to analyze
    :type node: bpy.types.ShaderNode
    :returns: Channel dictionary with connection flags set, or None if invalid
    :rtype: dict | None
    """
    if node is not None and node.bl_idname == 'ShaderNodeBsdfPrincipled':
        channels = principled_base()
        
        for input_socket in node.inputs:
            if len(input_socket.links) > 0:
                channels[input_socket.name].connected = True
        return channels

    return None

def get_throwaway_image(name: str = constants.TEMP_TEXTURE_NAME) -> bpy.types.Image:
    """
    Create or retrieve a small temporary image for baking targets.
    
    Returns an existing image if found in Blender data, otherwise creates
    a new 16x16 image. Used for temporary baking operations where the actual
    content doesn't matter.
    
    :param name: Name for the temporary image. Defaults to TEMP_TEXTURE_NAME.
    :type name: str
    :returns: Temporary image object
    :rtype: bpy.types.Image
    """
    img = bpy.data.images.get(name)
    
    if img is None:
        img = bpy.data.images.new(name, 16, 16)
        
    return img


def get_or_generate_image(name: str) -> bpy.types.Image:
    """
    Create or retrieve images using the default template size.
    
    Returns an existing image if found, otherwise creates a new image with
    IMAGE_TEMPLATE dimensions (512x512 default). Used for actual output textures
    that will contain the baked data.
    
    :param name: Name for the output image
    :type name: str
    :returns: Output image object
    :rtype: bpy.types.Image
    """
    img = bpy.data.images.get(name)
        
    if img is None:
        img = bpy.data.images.new(name, width=IMAGE_TEMPLATE.size[0], height=IMAGE_TEMPLATE.size[1])

    return img

def unlink_node_inputs(node_tree: bpy.types.NodeTree, node: bpy.types.ShaderNode) -> int:
    """
    Remove all incoming links to a specified node.
    
    Collects all links targeting the node and removes them from the node tree.
    Useful for clearing a node's inputs before setting up new connections.
    
    :param node_tree: Node tree containing the links
    :type node_tree: bpy.types.NodeTree
    :param node: Target node whose inputs should be unlinked
    :type node: bpy.types.ShaderNode
    :returns: Number of links removed
    :rtype: int
    """
    to_remove = []
    for link in node_tree.links:
        if link.to_node == node:
            to_remove.append(link)

    for link in to_remove:            
        node_tree.links.remove(link)
        
    return len(to_remove)


def unlink_node_outputs(node_tree: bpy.types.NodeTree, node: bpy.types.ShaderNode) -> int:
    """
    Remove all outgoing links from a specified node.
    
    Collects all links originating from the node and removes them from the node tree.
    Useful for disconnecting a node before removal or reconfiguration.
    
    :param node_tree: Node tree containing the links
    :type node_tree: bpy.types.NodeTree
    :param node: Source node whose outputs should be unlinked
    :type node: bpy.types.ShaderNode
    :returns: Number of links removed
    :rtype: int
    """
    to_remove = []
    for link in node_tree.links:
        if link.from_node == node:
            to_remove.append(link)

    for link in to_remove:            
        node_tree.links.remove(link)
        
    return len(to_remove)

def get_node_from_input(socket: bpy.types.NodeSocket) -> bpy.types.ShaderNode | None:
    """
    Get the node connected to an input socket.
    
    Simple utility function that returns the source node of the first link
    connected to the specified input socket.
    
    :param socket: Input socket to check for connections
    :type socket: bpy.types.NodeSocket
    :returns: Connected source node, or None if no connections
    :rtype: bpy.types.ShaderNode | None
    """
    links = socket.links
        
    if len(links) > 0:
        return links[0].from_node
    
    return None


def get_linked_bump_node(source: bpy.types.ShaderNode | bpy.types.NodeSocket) -> bpy.types.ShaderNode | None:
    """
    Recursively search for bump nodes in the material network.
    
    Accepts either a ShaderNode or NodeSocket as input and traverses input
    connections looking for bump nodes. Supports recursive traversal through
    connected nodes to find bump nodes deeper in the network.
    
    :param source: Starting node or socket for traversal
    :type source: bpy.types.ShaderNode | bpy.types.NodeSocket
    :returns: First bump node found, or None if none found
    :rtype: bpy.types.ShaderNode | None
    :raises TypeError: If source is neither ShaderNode nor NodeSocket
    """
    if hasattr(source, "inputs"):
        inputs = source.inputs
    elif hasattr(source, "links"):
        inputs = [source]    
    else:
        raise TypeError("TypeError: functions.get_linked_bump_node: Expected ShaderNode or NodeSocket, got: " + str(source))
    
    for socket in inputs:
        links = socket.links
        
        for link in links:
            next_node = link.from_node
            
            if next_node.bl_idname == "ShaderNodeBump":
                return next_node
            else:
                return get_linked_bump_node(next_node)
        
    return None

def find_node_in_tree(tree, start_node, target_types, socket_name=None):
    """
    Generic node traversal function.
    
    Args:
        tree: Node tree to search in
        start_node: Node to start traversal from  
        target_types: List of bl_idname strings to search for
        socket_name: Specific input socket name to follow (if None, checks all inputs)
    
    Returns: 
        (target_node, socket_name) if target found
        (input_node, socket_name) if traversal hits group input  
        (None, None) if nothing found
    """
    # Don't do anything if there is no start node
    if start_node is None:
        return None, None
    
    # Determine which inputs to check
    if socket_name is not None:
        if socket_name not in start_node.inputs:
            print("Found no input socket with name: " + socket_name)
            return None, None
        inputs_to_check = [(socket_name, start_node.inputs[socket_name])]
    else:
        inputs_to_check = [(input_socket.name, input_socket) for input_socket in start_node.inputs]
    
    # Check each input socket
    for current_socket_name, input_socket in inputs_to_check:
        for link in input_socket.links:
            next_node = link.from_node
            
            # Check if this is what we're looking for
            if next_node.bl_idname in target_types:
                print(f"Found target node {next_node.bl_idname}")
                return next_node, current_socket_name
            
            # Check if we hit a group input boundary
            if next_node.bl_idname == "NodeGroupInput":
                return next_node, current_socket_name
            
            # Handle Mix/Add shaders
            if next_node.bl_idname in ["ShaderNodeMixShader", "ShaderNodeAddShader"]:
                print(f"Warning: Found {next_node.bl_idname}, traversing first shader input")
                first_shader_input = next_node.inputs[0]
                if len(first_shader_input.links) == 0:
                    continue
                    
                result_node, result_socket = find_node_in_tree(tree, first_shader_input.links[0].from_node, target_types)
                if result_node is not None:
                    print(f"Found target node {result_node.bl_idname}")  
                    return result_node, result_socket
                continue
            
            # Handle node groups
            if next_node.bl_idname == "ShaderNodeGroup":
                group_tree = next_node.node_tree
                if group_tree is None:
                    continue
                    
                # Find the group output node and traverse from there
                group_output = get_active_output(group_tree)
                if group_output is None:
                    continue
                    
                # Follow the specific socket path we came in through
                result_node, result_socket = find_node_in_tree(group_tree, group_output, target_types, current_socket_name)
                if result_node is None:
                    continue
                
                # If we found the target inside the group, return it
                if result_node.bl_idname in target_types:
                    print(f"Found target node {result_node.bl_idname}")  
                    return result_node, result_socket
                
                # If we hit a group input, continue searching externally from this group node
                if result_node.bl_idname == "NodeGroupInput":
                    continued_node, continued_socket = find_node_in_tree(tree, next_node, target_types, result_socket)
                    if continued_node is not None:
                        print(f"Found target node {continued_node.bl_idname}")  
                        return continued_node, continued_socket
                continue
            
            # Regular node, recurse normally
            result_node, result_socket = find_node_in_tree(tree, next_node, target_types)
            if result_node is not None:
                return result_node, result_socket
    
    return None, None


def get_bake_state(context):
    """
    Read current scene bake settings and return configured channel dict.
    Channels will have enabled flags and texture names set based on 
    active UI properties.
    """
    channels = principled_base()
    prefix = context.scene.bake_prefix
    
    # Base Color
    channels["Base Color"].enabled = context.scene.bake_diffuse
    channels["Base Color"].texture = prefix + "unified_base_color.png"
    
    if bpy.app.version < (4, 0, 0):
        # Subsurface
        channels["Subsurface"].enabled = context.scene.bake_subsurface
        channels["Subsurface"].texture = prefix + "unified_subsurface.png"
        # Subsurface Color
        channels["Subsurface Color"].enabled = context.scene.bake_subsurface_color
        channels["Subsurface Color"].texture = prefix + "unified_subsurface_color.png" 
        # Specular
        channels["Specular"].enabled = context.scene.bake_specular
        channels["Specular"].texture = prefix + "unified_specular.png"
    else:
        # Subsurface Scale (4.0+)
        channels["Subsurface Scale"].enabled = context.scene.bake_subsurface
        channels["Subsurface Scale"].texture = prefix + "unified_subsurface.png"
        # Specular IOR Level (4.0+)
        channels["Specular IOR Level"].enabled = context.scene.bake_specular
        channels["Specular IOR Level"].texture = prefix + "unified_specular.png"
    
    # Bump
    channels["Bump"].enabled = context.scene.bake_bump
    channels["Bump"].texture = prefix + "unified_bump.png"
    
    # TODO: Expand to support all defined channels, not just these few
    
    return channels

def duplicate_link_or_value(node_tree: bpy.types.NodeTree, source_socket: bpy.types.NodeSocket, target_socket: bpy.types.NodeSocket) -> bool:
    """
    Copy either a link connection or default value from source to target socket.
    
    If the source socket has active links, creates a new link from the same source
    to the target socket. If no links exist, copies the default value instead.
    Handles type incompatibility gracefully with error messages.
    
    :param node_tree: Node tree to create new links in
    :type node_tree: bpy.types.NodeTree
    :param source_socket: Socket to copy from
    :type source_socket: bpy.types.NodeSocket
    :param target_socket: Socket to copy to
    :type target_socket: bpy.types.NodeSocket
    :returns: True if operation succeeded, False if type mismatch occurred
    :rtype: bool
    """
    links = source_socket.links
    
    if len(links) > 0:
        link = links[0]
        node_tree.links.new(link.from_socket, target_socket)
        return True
    
    success = False
    try:
        target_socket.default_value = source_socket.default_value
        success = True
        
    except TypeError as e:
        print("functions.duplicate_link_or_value(): No link found on source_socket, and target_socket is of incompatible type.")
        print(e)
        
    return success

def find_first_shader_node(start_node, target_types=["ShaderNodeBsdfPrincipled"]):
    """
    Traverse shader network from start_node to find first node of target_types.
    """
    if start_node is None:
        return None
    
    # Examine all connected nodes
    for input_socket in start_node.inputs:
        for link in input_socket.links:
            next_node = link.from_node
            
            # Check if this next node is what we're looking for
            if next_node.bl_idname in target_types:
                return next_node
            
            # Handle special cases before deciding whether to recurse
            elif next_node.bl_idname in ["ShaderNodeMixShader", "ShaderNodeAddShader"]:
                print(f"Warning: Found {next_node.bl_idname}, traversing first shader input")
                # Recurse into the first shader input of the mix/add node
                first_shader_input = next_node.inputs[0]
                if len(first_shader_input.links) > 0:
                    result = find_first_shader_node(first_shader_input.links[0].from_node, target_types)
                    if result is not None:
                        return result
            
            elif next_node.bl_idname == "ShaderNodeGroup":
                raise NotImplementedError(f"Node groups not yet supported: {next_node.name}")
            
            else:
                # For other node types, recurse normally
                result = find_first_shader_node(next_node, target_types)
                if result is not None:
                    return result
    
    return None

def get_active_material_output(mat: bpy.types.Material) -> bpy.types.ShaderNode | None:
    """
    Find the active material output node for a material.
    
    First tries to find an active output node, then falls back to any material
    output node if none are marked as active. Returns None if no output nodes
    are found in the material.
    
    :param mat: Material to search for output nodes
    :type mat: bpy.types.Material
    :returns: Active or first available material output node
    :rtype: bpy.types.ShaderNode | None
    """
    if mat is None:
        return None
    
    nodes = mat.node_tree.nodes
    
    for node in nodes:
        if node.bl_idname == OUTPUT_NODE_TYPE and node.is_active_output:
            return node
            
    #If there is no active output, just try to get any output node.
    for node in nodes:
        if node.bl_idname == OUTPUT_NODE_TYPE:
            return node


def get_active_output(node_tree: bpy.types.NodeTree) -> bpy.types.ShaderNode | None:
    """
    Find the active output node in any node tree (material or group).
    
    Looks for both material output and group output nodes, prioritizing
    active outputs over inactive ones. Falls back to any output node if
    no active outputs are found.
    
    :param node_tree: Node tree to search for output nodes
    :type node_tree: bpy.types.NodeTree
    :returns: Active or first available output node
    :rtype: bpy.types.ShaderNode | None
    """  
    if node_tree is None:
        return None
    
    nodes = node_tree.nodes
    
    # Look for active outputs (material or group)
    for node in nodes:
        if node.bl_idname in [OUTPUT_NODE_TYPE, GROUP_OUTPUT_NODE_TYPE] and node.is_active_output:
            return node
    
    # If no active output, get any output
    for node in nodes:
        if node.bl_idname in [OUTPUT_NODE_TYPE, GROUP_OUTPUT_NODE_TYPE]:
            return node
    
    return None


def get_temp_material() -> bpy.types.Material:
    """
    Create or retrieve the temporary baking material with proper node setup.
    
    Gets or creates the "Bakery.Temp" material and ensures it has the proper
    node tree configuration. Sets up a principled shader, texture node, and
    ensures the texture node is active for baking operations.
    
    :returns: Configured temporary material
    :rtype: bpy.types.Material
    """
    # Get the material if it exists.
    mat = bpy.data.materials.get("Bakery.Temp")
    
    # otherwise, generate it.
    if mat is None:    
        mat = bpy.data.materials.new(name="Bakery.Temp")
        mat.use_nodes = True
    
    # Generate and arrange nodes.
    nodes = mat.node_tree.nodes
    output_node = get_active_output(mat.node_tree)
    shader, _ = find_node_in_tree(mat.node_tree, output_node, ["ShaderNodeBsdfPrincipled"])
    
    # Ensure the material has a texture node, and that it is set correctly.
    tex_node = nodes.get(constants.TEMP_TEXTURE_NAME)
    if tex_node is None:
        tex_node = nodes.new(constants.IMAGE_TEXTURE_NODE_TYPE)
        tex_node.name = constants.TEMP_TEXTURE_NAME
        tex_node.label = constants.TEMP_TEXTURE_NAME
            
        img = get_throwaway_image(constants.TEMP_TEXTURE_NAME)
        tex_node.image = img
        
        ui_scale = bpy.context.preferences.system.ui_scale
        tex_node.location = shader.location + Vector((0, constants.IMAGE_TEXTURE_BASE_SIZE.y / ui_scale + constants.NODE_MARGIN.y))
        
    # Ensure this is the active node. If this is not the active texture, bakes will be unpredictable.
    # I *think* if there is no active node, the bake target will be the most recently selected texture.
    # But I'm not sure this is correct; I don't think that's possible, for example, if a file was just opened.
    tex_node.select = True
    nodes.active = tex_node
    
    return mat

def add_bakery_nodes(mat: bpy.types.Material) -> bpy.types.ShaderNode:
    """
    Set up the bakery node network in a material.
    
    Creates or retrieves bakery-specific nodes (shader, output, texture) and
    arranges them in a proper spatial layout. Only rearranges nodes if new
    ones were added. Always sets the bakery output as active.
    
    Node Creation Process:
    1. Creates "Bakery Principled" BSDF shader
    2. Creates "Bakery Output" material output  
    3. Creates "Bakery Image Texture" with default image
    4. Positions nodes using UI scale considerations
    5. Connects shader to output automatically
    
    :param mat: Material to add bakery nodes to
    :type mat: bpy.types.Material
    :returns: The bakery principled shader node
    :rtype: bpy.types.ShaderNode
    """
    if mat is None:
        return None
    
    nodes = mat.node_tree.nodes
    
    active_output = get_active_output(mat.node_tree)
            
    just_added = False

    # Add bakery principled node or use existing.
    shader = nodes.get(SHADER_NODE_NAME)
    if shader is None:
        shader = nodes.new(SHADER_NODE_TYPE)
        shader.name = SHADER_NODE_NAME
        shader.label = SHADER_NODE_NAME
        
        just_added = True
        
    # Add bakery output node or use existing.
    out = nodes.get(OUTPUT_NODE_NAME)
    if out is None:
        out = nodes.new(OUTPUT_NODE_TYPE) 
        out.name = OUTPUT_NODE_NAME
        out.label = OUTPUT_NODE_NAME
        
        just_added = True
            
    # Add bakery texture target node or use existing.
    tex = nodes.get(IMAGE_TEXTURE_NODE_NAME)
    if tex is None:
        tex = nodes.new(IMAGE_TEXTURE_NODE_TYPE)
        tex.name = IMAGE_TEXTURE_NODE_NAME
        tex.label = IMAGE_TEXTURE_NODE_NAME
        
        tex.image = get_or_generate_image(IMAGE_TEMPLATE.name)
        
        just_added = True
    
    out.is_active_output = True
            
    # Return without rearranging nodes if they already existed in this shader.
    if just_added != True:
        return shader

    ui_scale = bpy.context.preferences.system.ui_scale
    # Organize nodes
    if active_output is not None:
        out.location = active_output.location + Vector((0, PRINCIPLED_BASE_SIZE.y / ui_scale + NODE_MARGIN.y))
        
    shader.location = out.location - Vector((PRINCIPLED_BASE_SIZE.x / ui_scale + NODE_MARGIN.x, 0))
    tex.location = shader.location + Vector((0, IMAGE_TEXTURE_BASE_SIZE.y / ui_scale + NODE_MARGIN.y))
    # connect principled and output nodes
    mat.node_tree.links.new(out.inputs[0], shader.outputs[0])
        
    # Set output as active
    return shader


def remove_bakery_nodes(mat: bpy.types.Material, output_node: bpy.types.ShaderNode) -> bool:
    """
    Clean up bakery-specific nodes from a material.
    
    Removes all bakery nodes (shader, output, texture) by name and restores
    the original output node as active. Handles None material gracefully.
    
    :param mat: Material to remove bakery nodes from
    :type mat: bpy.types.Material
    :param output_node: Original output node to restore as active
    :type output_node: bpy.types.ShaderNode
    :returns: True if cleanup succeeded, False if material was None
    :rtype: bool
    """
    if mat is None:
        return False
        
    nodes = mat.node_tree.nodes

    # Remove principled node
    shader = nodes.get(SHADER_NODE_NAME)
    if shader is not None:
        nodes.remove(shader)
    # Remove output node
    out = nodes.get(OUTPUT_NODE_NAME)
    if out is not None:
        nodes.remove(out)

    # Remove texture target node
    tex = nodes.get(IMAGE_TEXTURE_NODE_NAME)
    if tex is not None:
        nodes.remove(tex)
            
    # Mark as active
    if output_node is not None and output_node.name in nodes:
        output_node.is_active_output = True

    return True