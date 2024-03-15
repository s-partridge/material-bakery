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
from . import constants
from .constants import SHADER_NODE_NAME, IMAGE_TEXTURE_NODE_NAME, OUTPUT_NODE_NAME
from .constants import SHADER_NODE_TYPE, IMAGE_TEXTURE_NODE_TYPE, OUTPUT_NODE_TYPE
from .constants import IMAGE_TEMPLATE

from .constants import NODE_MARGIN, PRINCIPLED_BASE_SIZE, IMAGE_TEXTURE_BASE_SIZE, OUTPUT_DEFAULT_SIZE


class BAKERY_OT_ToggleBakeryNodes(bpy.types.Operator):
    bl_idname = "bakery.toggle_nodes"
    bl_label = "Add bakery nodes"
    
    add_nodes: BoolProperty(name="add_nodes", default=True)
    output_node_name: StringProperty(name="output_node_name", default = "")

    def get_image(self, name):
        img = bpy.data.images.get(name)
        
        if img is None:
            img = bpy.data.images.new(IMAGE_TEMPLATE.name, width=IMAGE_TEMPLATE.size[0], height=IMAGE_TEMPLATE.size[1])
            
        return img

    def get_active_output(self, nodes):
        for node in nodes:
            if node.bl_idname == OUTPUT_NODE_TYPE and node.is_active_output:
                return node
            
        #If there is no active output, just try to get any output node.
        for node in nodes:
            if node.bl_idname == OUTPUT_NODE_TYPE:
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
        shader = nodes.get(SHADER_NODE_NAME)
        if shader is None:
            shader = nodes.new(SHADER_NODE_TYPE)
            shader.name = SHADER_NODE_NAME
            shader.label = SHADER_NODE_NAME
        
        #Add bakery output node or use existing.
        out = nodes.get(OUTPUT_NODE_NAME)
        if out is None:
            out = nodes.new(OUTPUT_NODE_TYPE) 
            out.name = OUTPUT_NODE_NAME
            out.label = OUTPUT_NODE_NAME
            
        #Add bakery texture target node or use existing.
        tex = nodes.get(IMAGE_TEXTURE_NODE_NAME)
        if tex is None:
            tex = nodes.new(IMAGE_TEXTURE_NODE_TYPE)
            tex.name = IMAGE_TEXTURE_NODE_NAME
            tex.label = IMAGE_TEXTURE_NODE_NAME
            
            img = self.get_image(IMAGE_TEMPLATE.name)
            tex.image = img
            
        out.is_active_output = True
            
        ui_scale = bpy.context.preferences.system.ui_scale
        #Organize nodes
        if active_output is not None:
            out.location = active_output.location + Vector((0, PRINCIPLED_BASE_SIZE.y / ui_scale + NODE_MARGIN.y))
        
        shader.location = out.location - Vector((PRINCIPLED_BASE_SIZE.x / ui_scale + NODE_MARGIN.x, 0))
        tex.location = shader.location + Vector((0, IMAGE_TEXTURE_BASE_SIZE.y / ui_scale + NODE_MARGIN.y))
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
        shader = nodes.get(SHADER_NODE_NAME)
        if shader is not None:
            nodes.remove(shader)
        #Remove output node
        out = nodes.get(OUTPUT_NODE_NAME)
        if out is not None:
            nodes.remove(out)

        #Remove texture target node
        tex = nodes.get(IMAGE_TEXTURE_NODE_NAME)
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
    
classes = (BAKERY_OT_ToggleBakeryNodes, BAKERY_OT_MaterialDebuggery,)

register, unregister = bpy.utils.register_classes_factory(classes)