# Material Bakery Copyright 2024 Samuel Partridge

# TODO: Add module docstring describing purpose, key components, and entry points

import bpy
from bpy.props import BoolProperty, StringProperty, PointerProperty

from mathutils import Vector
from pprint import pprint

from . import constants
from . import functions
from .constants import SHADER_NODE_NAME, IMAGE_TEXTURE_NODE_NAME, OUTPUT_NODE_NAME
from .constants import SHADER_NODE_TYPE, IMAGE_TEXTURE_NODE_TYPE, OUTPUT_NODE_TYPE
from .constants import IMAGE_TEMPLATE
from .constants import NODE_MARGIN, PRINCIPLED_BASE_SIZE, IMAGE_TEXTURE_BASE_SIZE, OUTPUT_DEFAULT_SIZE


class BAKERY_OT_ToggleBakeryNodes(bpy.types.Operator):
    # TODO: Add class docstring describing purpose and functionality
    bl_idname = "bakery.toggle_nodes"
    bl_label = "Add bakery nodes"
    
    add_nodes: BoolProperty(name="add_nodes", default=True)
    output_node_name: StringProperty(name="output_node_name", default="")

    def get_image(self, name: str):
        # TODO: Add function docstring describing what this function does
        # TODO: Add type hints for return value
        img = bpy.data.images.get(name)
        
        if img is None:
            img = bpy.data.images.new(IMAGE_TEMPLATE.name, width=IMAGE_TEMPLATE.size[0], height=IMAGE_TEMPLATE.size[1])
            
        return img

    def get_active_output(self, nodes):
        """
        DEPRECATED: Use functions.get_active_output() instead.
        This method is kept for backward compatibility.
        """
        # TODO: Add type hints for parameters and return value
        for node in nodes:
            if node.bl_idname == OUTPUT_NODE_TYPE and node.is_active_output:
                return node
            
        # If there is no active output, just try to get any output node.
        for node in nodes:
            if node.bl_idname == OUTPUT_NODE_TYPE:
                return node
            
        return None

    def add(self, context) -> bool:
        # TODO: Add function docstring describing what this function does  
        # TODO: Add type hints for parameters
        mat = context.material
        if mat is None:
            return False
    
        nodes = mat.node_tree.nodes
        
        # Set original output name
        if self.output_node_name == "":
            active_output = functions.get_active_output(mat.node_tree)
        else:
            active_output = nodes.get(self.output_node_name)    

        if active_output is not None:
            self.output_node_name = active_output.name
        else:
            self.output_node_name = ""
            
        # Add bakery principled node or use existing.
        shader = nodes.get(SHADER_NODE_NAME)
        if shader is None:
            shader = nodes.new(SHADER_NODE_TYPE)
            shader.name = SHADER_NODE_NAME
            shader.label = SHADER_NODE_NAME
        
        # Add bakery output node or use existing.
        out = nodes.get(OUTPUT_NODE_NAME)
        if out is None:
            out = nodes.new(OUTPUT_NODE_TYPE) 
            out.name = OUTPUT_NODE_NAME
            out.label = OUTPUT_NODE_NAME
            
        # Add bakery texture target node or use existing.
        tex = nodes.get(IMAGE_TEXTURE_NODE_NAME)
        if tex is None:
            tex = nodes.new(IMAGE_TEXTURE_NODE_TYPE)
            tex.name = IMAGE_TEXTURE_NODE_NAME
            tex.label = IMAGE_TEXTURE_NODE_NAME
            
            img = self.get_image(IMAGE_TEMPLATE.name)
            tex.image = img
            
        out.is_active_output = True
            
        ui_scale = bpy.context.preferences.system.ui_scale
        # Organize nodes
        if active_output is not None:
            out.location = active_output.location + Vector((0, PRINCIPLED_BASE_SIZE.y / ui_scale + NODE_MARGIN.y))
        
        shader.location = out.location - Vector((PRINCIPLED_BASE_SIZE.x / ui_scale + NODE_MARGIN.x, 0))
        tex.location = shader.location + Vector((0, IMAGE_TEXTURE_BASE_SIZE.y / ui_scale + NODE_MARGIN.y))
        # connect principled and output nodes
        mat.node_tree.links.new(out.inputs[0], shader.outputs[0])
        
        # Set output as active
        return True
    
    def remove(self, context) -> bool:
        # TODO: Add function docstring describing what this function does
        # TODO: Add type hints for parameters
        mat = context.material
        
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

        # Get original output node
        output = None

        if self.output_node_name != "":
            output = nodes.get(self.output_node_name)
            
        # Mark as active
        if output is not None:
            output.is_active_output = True
            
        self.output_node_name = ""
            
        return True
    
    def execute(self, context):
        # TODO: Add function docstring describing what this function does
        # TODO: Add type hints for parameters and return value
        if self.add_nodes:
            success = self.add(context)
        else:
            success = self.remove(context)
        
        return {'FINISHED'} if success else {'CANCELLED'}


class BAKERY_OT_MaterialFromBake(bpy.types.Operator):
    # TODO: Add class docstring describing purpose and functionality
    bl_idname = "bakery.material_from_bake"
    bl_label = "Generate clean material from baked textures"
    
    # material_name: StringProperty(name="material_name", default="New Material")
    
    def execute(self, context):
        # TODO: Add function docstring describing what this function does
        # TODO: Add type hints for parameters and return value
        # Get the same channel configuration as the last bake
        channels = functions.get_bake_state(context)
        enabled_channels = [(name, ch) for name, ch in channels.items() if ch.enabled]
        
        # Create material with prefix-based name
        prefix = context.scene.bake_prefix
        mat_name = f"{prefix}Baked Material" if prefix else "Baked Material"
        mat = bpy.data.materials.new(name=mat_name)
        mat.use_nodes = True

        nodes = mat.node_tree.nodes

        # Get the shader using our new traversal function
        output_node = functions.get_active_output(mat.node_tree)
        principled, _ = functions.find_node_in_tree(mat.node_tree, output_node, ["ShaderNodeBsdfPrincipled"])


        if principled is None:
            print("No Principled BSDF found in new material")
            return {'CANCELLED'}

        # Calculate vertical layout
        ui_scale = bpy.context.preferences.system.ui_scale
        texture_height = constants.IMAGE_TEXTURE_BASE_SIZE.y / ui_scale
        spacing = texture_height + constants.NODE_MARGIN.y
        
        # Center the stack vertically next to the Principled BSDF
        total_height = len(enabled_channels) * spacing - constants.NODE_MARGIN.y
        start_y = principled.location.y + total_height / 2

        # For each enabled channel, create texture node and connect it
        for i, (channel_name, channel) in enumerate(enabled_channels):
            # Create texture node
            tex_node = nodes.new("ShaderNodeTexImage")
            tex_node.name = f"Baked {channel_name}"
            tex_node.label = f"Baked {channel_name}"
                
            # Load texture (or create blank if missing)
            tex_node.image = functions.get_or_generate_image(channel.texture)
            tex_node.image.colorspace_settings.name = channel.color_space
            tex_node.interpolation = channel.interpolation
        
            # Position node
            y_position = start_y - (i * spacing)
            x_offset = constants.IMAGE_TEXTURE_BASE_SIZE.x / ui_scale + constants.NODE_MARGIN.x
            tex_node.location = Vector((principled.location.x - x_offset, y_position))
            
            # Connect to Principled BSDF
            mat.node_tree.links.new(tex_node.outputs[0], principled.inputs[channel_name])
        
        return {'FINISHED'}


class BAKERY_OT_MaterialDebuggery(bpy.types.Operator):
    # TODO: Add class docstring describing purpose and functionality
    bl_idname = "bakery.material_debuggery"
    bl_label = "Print Stuff"
    
    query: bpy.props.StringProperty(name="query", default="CONTEXT")

    def execute(self, context):
        # TODO: Add function docstring describing what this function does
        # TODO: Add type hints for parameters and return value
        if self.query == "CONTEXT":
            pprint(dir(bpy.context))
        elif self.query == "ACTIVE_MAT":
            material = bpy.context.material
            if material is not None:
                print(material.name)
                pprint(material)
                pprint(dir(material))
            else:
                print("No active material")
                
        elif self.query == "ACTIVE_NODE":
            node = bpy.context.active_node
            if node is not None:
                pprint(node)
                print("node.name=", node.name, "; node.bl_idname=", node.bl_idname)
                print("Location: ", node.location)
                print("Dimensions: ", node.dimensions)
            else:
                print("No active node")
                
        elif self.query == "NODE_LINKS":
            node = bpy.context.active_node
            if node is not None:
                print(node.name)
                print("Input links:")
                for input_socket in node.inputs:
                    print(' ', input_socket.name, '<-')
                    for link in input_socket.links:
                        print('  ' , link.from_node.name, ':', link.from_socket.name)
                        
                print("Output links:")
                for output_socket in node.outputs:
                    print(' ', output_socket.name, '->')
                    for link in output_socket.links:
                        print('  ', link.to_node.name, ':', link.to_socket.name)
                        
            else:
                print("No active node")
        else:
            print("Invalid query")
            
        return {'FINISHED'}
    
classes = (
    BAKERY_OT_ToggleBakeryNodes,
    BAKERY_OT_MaterialDebuggery,
    BAKERY_OT_MaterialFromBake,
)

register, unregister = bpy.utils.register_classes_factory(classes)