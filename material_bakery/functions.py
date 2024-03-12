import bpy
import copy

from mathutils import Vector

from . import constants
from .constants import MB_SHADER_NAME, MB_TEXTURE_TARGET_NAME, MB_OUTPUT_NAME
from .constants import MB_SHADER_TYPE, MB_TEXTURE_TARGET_TYPE, MB_OUTPUT_TYPE
from .constants import MB_DEFAULT_IMAGE

from .constants import DIM_PRINCIPLED_DEFAULT, DIM_OUTPUT_DEFAULT, DIM_IMAGE_TEXTURE_DEFAULT, NODE_MARGIN

def principled_base() -> dict:
    return copy.deepcopy(constants.principled_channels)


def get_channels_for_principled(node):
    if node is not None and node.bl_idname == 'ShaderNodeBsdfPrincipled':
        channels = principled_base()
        
        for input_socket in node.inputs:
            if len(input_socket.links) > 0:
                channels[input_socket.name].connected = True    

#Return an image texture intended to hold useless bake data.
def get_throwaway_image(self, name="Unused Image"):
        img = bpy.data.images.get(name)
        
        if img is None:
            img = bpy.data.images.new(constants.BAKERY_THROWAWAY_IMAGE.name,
                                      width=constants.BAKERY_THROWAWAY_IMAGE.size[0],
                                      height=constants.BAKERY_THROWAWAY_IMAGE.size[1])
            
        return img

#If no image exists with the given name, create one.
def get_or_generate_image(name):
    img = bpy.data.images.get(name)
        
    if img is None:
        img = bpy.data.images.new(name, width=MB_DEFAULT_IMAGE.size[0], height=MB_DEFAULT_IMAGE.size[1])

    return img

#Remove all input links from a node.
#Return the number of links removed.
def unlink_node_inputs(node_tree, node):
    to_remove = []
    for link in node_tree.links:
        if link.to_node == node:
            to_remove.append(link)

    for link in to_remove:            
        node_tree.links.remove(link)
        
    return len(to_remove)

#Remove all output links from a node.
#Return the number of links removed.
def unlink_node_outputs(node_tree, node):
    to_remove = []
    for link in node_tree.links:
        if link.from_node == node:
            to_remove.append(link)

    for link in to_remove:            
        node.tree.remove(link)
        
    return len(to_remove)

#Given a node socket, return the first node connected to it,
#Or None, if no link exists.
def get_node_from_input(socket) -> bpy.types.ShaderNode | None:
    links = socket.links
        
    if len(links) > 0:
        return links[0].from_node
    
    return None

#Given a node or node socket, find a bump node connected to one of its inputs,
#Or None, if no bump node is found.
def get_linked_bump_node(source) -> bpy.types.ShaderNode | None:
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

#Get first link in source_socket, where link.to_socket == source_socket. If found, create a 
# new link between link.from_socket and target_socket.
# If no link is found, and the value types are compatible,
# copy the default value from source_socket to target_socket.
def duplicate_link_or_value(node_tree, source_socket, target_socket):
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

def get_active_material_output(mat):
    if mat is None:
        return None
    
    nodes = mat.node_tree.nodes
    
    for node in nodes:
        if node.bl_idname == MB_OUTPUT_TYPE and node.is_active_output:
            return node
            
    #If there is no active output, just try to get any output node.
    for node in nodes:
        if node.bl_idname == MB_OUTPUT_TYPE:
            return node

def get_temp_material():
    #Get the material if it exists.
    mat = bpy.data.materials.get("Bakery.Temp")
    
    #otherwise, generate it.
    if mat is None:    
        mat = bpy.data.materials.new(name="Bakery.Temp")
        mat.use_nodes = True
    
    #Generate and arrange nodes.
    nodes = mat.node_tree.nodes
    shader = nodes['Principled BSDF']
    
    #Ensure the material has a texture node, and that it is set correctly.
    tex_node = nodes.get(constants.MB_TEXTURE_THROWAWAY_NAME)
    if tex_node is None:
        tex_node = nodes.new(constants.MB_TEXTURE_TARGET_TYPE)
        tex_node.name = constants.MB_TEXTURE_THROWAWAY_NAME
        tex_node.label = constants.MB_TEXTURE_THROWAWAY_NAME
            
        img = get_throwaway_image(constants.BAKERY_THROWAWAY_IMAGE.name)
        tex_node.image = img
        
        ui_scale = bpy.context.preferences.system.ui_scale
        tex_node.location = shader.location + Vector((0, constants.DIM_IMAGE_TEXTURE_DEFAULT.y / ui_scale + constants.NODE_MARGIN.y))
        
    #Ensure this is the active node. If this is not the active texture, bakes will be unpredictable.
    #I *think* if there is no active node, the bake target will be the most recently selected texture.
    #But I'm not sure this is correct; I don't think that's possible, for example, if a file was just opened.
    tex_node.select = True
    nodes.active = tex_node
    
    return mat

def add_bakery_nodes(mat) -> bpy.types.ShaderNode:
    if mat is None:
        return None
    
    nodes = mat.node_tree.nodes
        
    active_output = get_active_material_output(mat)
            
    just_added = False

    #Add bakery principled node or use existing.
    shader = nodes.get(MB_SHADER_NAME)
    if shader is None:
        shader = nodes.new(MB_SHADER_TYPE)
        shader.name = MB_SHADER_NAME
        shader.label = MB_SHADER_NAME
        
        just_added = True
        
    #Add bakery output node or use existing.
    out = nodes.get(MB_OUTPUT_NAME)
    if out is None:
        out = nodes.new(MB_OUTPUT_TYPE) 
        out.name = MB_OUTPUT_NAME
        out.label = MB_OUTPUT_NAME
        
        just_added = True
            
    #Add bakery texture target node or use existing.
    tex = nodes.get(MB_TEXTURE_TARGET_NAME)
    if tex is None:
        tex = nodes.new(MB_TEXTURE_TARGET_TYPE)
        tex.name = MB_TEXTURE_TARGET_NAME
        tex.label = MB_TEXTURE_TARGET_NAME
        
        tex.image = get_or_generate_image(MB_DEFAULT_IMAGE.name)
        
        just_added = True
    
    out.is_active_output = True
            
    #Return without rearranging nodes if they already existed in this shader.
    if just_added != True:
        return shader

    ui_scale = bpy.context.preferences.system.ui_scale
    #Organize nodes
    if active_output is not None:
        out.location = active_output.location + Vector((0, DIM_PRINCIPLED_DEFAULT.y / ui_scale + NODE_MARGIN.y))
        
    shader.location = out.location - Vector((DIM_PRINCIPLED_DEFAULT.x / ui_scale + NODE_MARGIN.x, 0))
    tex.location = shader.location + Vector((0, DIM_IMAGE_TEXTURE_DEFAULT.y / ui_scale + NODE_MARGIN.y))
    #connect principled and output nodes
    mat.node_tree.links.new(out.inputs[0], shader.outputs[0])
        
    #Set output as active
    return shader
    
#Remove bakery nodes from mat.
#Set output_node as active output, if it is 
def remove_bakery_nodes(mat, output_node):
    if mat is None:
        return False
        
    nodes = mat.node_tree.nodes

    #Remove principled node
    shader = nodes.get(MB_SHADER_NAME)
    if shader is not None:
        nodes.remove(shader)
    #Remove output node
    out = nodes.get(MB_OUTPUT_NAME)
    if out is not None:
        nodes.remove(out)

    #Remove texture target node
    tex = nodes.get(MB_TEXTURE_TARGET_NAME)
    if tex is not None:
        nodes.remove(tex)
            
    #Mark as active
    if output_node is not None and output_node.name in nodes:
        output_node.is_active_output = True

    return True