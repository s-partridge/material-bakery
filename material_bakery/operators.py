# Material Bakery Copyright 2024 Samuel Partridge (samuelpartridge@gmail.com)
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful, but
# WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTIBILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU
# General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program. If not, see <http://www.gnu.org/licenses/>.

import bpy
from bpy.props import BoolProperty
from bpy.props import StringProperty
from bpy.props import PointerProperty

from mathutils import Vector

from pprint import pprint
from material_bakery import properties as p

BAKERY_SHADER_NAME = "Bakery Principled"
BAKERY_TEXTURE_TARGET_NAME = "Bakery Image Texture"
BAKERY_OUTPUT_NAME = "Bakery Output"

BAKERY_SHADER_TYPE = "ShaderNodeBsdfPrincipled"
BAKERY_TEXTURE_TARGET_TYPE = "ShaderNodeTexImage"
BAKERY_OUTPUT_TYPE = "ShaderNodeOutputMaterial"

class ImageValues():
    name = "sample-diffuse.png"
    size = (512, 512)
    
BAKERY_DEFAULT_IMAGE = ImageValues()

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

class BAKERY_OT_ToggleBakeryNodes(bpy.types.Operator):
    bl_idname = "bakery.toggle_nodes"
    bl_label = "Add bakery nodes"
    
    add_nodes: BoolProperty(name="add_nodes", default=True)
    output_node_name: StringProperty(name="output_node_name", default = "")

    def get_image(self, name):
        img = bpy.data.images.get(name)
        
        if img is None:
            img = bpy.data.images.new(BAKERY_DEFAULT_IMAGE.name, width=BAKERY_DEFAULT_IMAGE.size[0], height=BAKERY_DEFAULT_IMAGE.size[1])
            
        return img

    def get_active_output(self, nodes):
        for node in nodes:
            if node.bl_idname == BAKERY_OUTPUT_TYPE and node.is_active_output:
                return node
            
        #If there is no active output, just try to get any output node.
        for node in nodes:
            if node.bl_idname == BAKERY_OUTPUT_TYPE:
                return node
            
        return None

    def add(self, context):
        mat = context.material
        if mat is None:
            return False
    
        nodes = mat.node_tree.nodes
        
        #Set original output name
        if self.output_node_name == "":
            active_output = self.get_active_output(nodes)
        else:
            active_output = nodes.get(self.output_node_name)    

        if active_output is not None:
            self.output_node_name = active_output.name
        else:
            self.output_node_name = ""
            
        #Add bakery principled node or use existing.
        shader = nodes.get(BAKERY_SHADER_NAME)
        if shader is None:
            shader = nodes.new(BAKERY_SHADER_TYPE)
            shader.name = BAKERY_SHADER_NAME
            shader.label = BAKERY_SHADER_NAME
        
        #Add bakery output node or use existing.
        out = nodes.get(BAKERY_OUTPUT_NAME)
        if out is None:
            out = nodes.new(BAKERY_OUTPUT_TYPE) 
            out.name = BAKERY_OUTPUT_NAME
            out.label = BAKERY_OUTPUT_NAME
            
        #Add bakery texture target node or use existing.
        tex = nodes.get(BAKERY_TEXTURE_TARGET_NAME)
        if tex is None:
            tex = nodes.new(BAKERY_TEXTURE_TARGET_TYPE)
            tex.name = BAKERY_TEXTURE_TARGET_NAME
            tex.label = BAKERY_TEXTURE_TARGET_NAME
            
            img = self.get_image(BAKERY_DEFAULT_IMAGE.name)
            tex.image = img
            
        out.is_active_output = True
            
        ui_scale = bpy.context.preferences.system.ui_scale
        #Organize nodes
        if active_output is not None:
            out.location = active_output.location + Vector((0, DIM_PRINCIPLED_DEFAULT.y / ui_scale + NODE_MARGIN.y))
        
        shader.location = out.location - Vector((DIM_PRINCIPLED_DEFAULT.x / ui_scale + NODE_MARGIN.x, 0))
        tex.location = shader.location + Vector((0, DIM_IMAGE_TEXTURE_DEFAULT.y / ui_scale + NODE_MARGIN.y))
        #connect principled and output nodes
        mat.node_tree.links.new(out.inputs[0], shader.outputs[0])
        
        #Set output as active
        return True
    
    def remove(self, context):
        mat = context.material
        
        if mat is None:
            return False
        
        nodes = mat.node_tree.nodes

        #Remove principled node
        shader = nodes.get(BAKERY_SHADER_NAME)
        if shader is not None:
            nodes.remove(shader)
        #Remove output node
        out = nodes.get(BAKERY_OUTPUT_NAME)
        if out is not None:
            nodes.remove(out)

        #Remove texture target node
        tex = nodes.get(BAKERY_TEXTURE_TARGET_NAME)
        if tex is not None:
            nodes.remove(tex)

        #Get original output node
        output = None

        if self.output_node_name != "":
            output = nodes.get(self.output_node_name)
            
        #Mark as active
        if output is not None:
            output.is_active_output = True
            
        self.output_node_name = ""
            
        return True
    
    #Add or remove bakery nodes from the active material.
    def execute(self, context):
        if self.add_nodes:
            success = self.add(context)
        else:
            success = self.remove(context)
        
        return {'FINISHED'} if success else {'CANCELLED'}

class BAKERY_OT_MaterialDebuggery(bpy.types.Operator):
    bl_idname = "bakery.material_debuggery"
    bl_label = "Print Stuff"
    
    query: bpy.props.StringProperty(name="query", default="CONTEXT")

    def execute(self, context):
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
                print(node.name)
                pprint(node)
                print(node.bl_idname)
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
    
classes = (BAKERY_OT_ToggleBakeryNodes, BAKERY_OT_MaterialDebuggery,)

register, unregister = bpy.utils.register_classes_factory(classes)