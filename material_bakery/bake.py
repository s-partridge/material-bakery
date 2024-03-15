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
from bpy.props import CollectionProperty
from enum import Enum

from . import constants
from . import operators
from . import functions
    
class BAKERY_OT_FixedBake(bpy.types.Operator):
    bl_idname = "bakery.bake_fixed"
    bl_label = "Bake several preset maps for only the active material"
    
    channels = functions.principled_base()
    
    def init_fixed_channels(self, context):
        prefix = context.scene.bake_prefix
        #Base Color
        self.channels["Base Color"].enabled = context.scene.bake_diffuse
        self.channels["Base Color"].texture = prefix + "unified_base_color.png"
        
        if bpy.app.version < (4, 0, 0):
            #Subsurface
            self.channels["Subsurface"].enabled = context.scene.bake_subsurface
            self.channels["Subsurface"].texture = prefix + "unified_subsurface.png"
            #Subsurface Color
            self.channels["Subsurface Color"].enabled = context.scene.bake_subsurface_color
            self.channels["Subsurface Color"].texture = prefix + "unified_subsurface_color.png" 
            
            #Specular
            self.channels["Specular"].enabled = context.scene.bake_specular
            self.channels["Specular"].texture = prefix + "unified_specular.png"
        else:
            #Subsurface
            self.channels["Subsurface Scale"].enabled = context.scene.bake_subsurface
            self.channels["Subsurface Scale"].texture = prefix + "unified_subsurface.png"
            #Subsurface Color bakes are ignored in 4.0
            
            #Specular
            self.channels["Specular IOR Level"].enabled = context.scene.bake_specular
            self.channels["Specular IOR Level"].texture = prefix + "unified_specular.png"
        #Bump
        self.channels["Bump"].enabled = context.scene.bake_bump
        self.channels["Bump"].texture = prefix + "unified_bump.png"
    
    def execute(self, context):
        self.init_fixed_channels(context)
        
        active = bpy.context.active_object
        material_slots = active.material_slots
        active_mat = active.active_material
        
        temp_mat = functions.get_temp_material()
    
        print("Configuring object for bake...")
        print("Active material: ", active_mat.name, "; Temp material: ", temp_mat.name)
        
        #Except for active_mat, replace all materials on the target object
        #with a temporary material during baking.
        original_materials = []
        outputs = []
        for slot in active.material_slots:
            original_materials.append(slot.material)
            
            outputs.append(functions.get_active_material_output(slot.material))
            functions.add_bakery_nodes(slot.material)
            
            if slot.material != active_mat:
                slot.material = temp_mat
        
        print("Beginning bake...")

        for channel in self.channels.values():
            if channel.enabled != True:
                print("Skipping disabled channel ", channel.name)
                continue
            
            print("Channeling ", channel.name)
            #Prep each material to bake the current channel.
            for slot in material_slots:
                if slot.material == temp_mat:
                    print("Skipping temp.")
                    continue
                
                print("Slotting ", slot.material.name)

                nodes = slot.material.node_tree.nodes
                #Get a principled shader from the material.
                #TODO: This will only work if the node has not been renamed.
                mat_bsdf = nodes.get("Principled BSDF")
                bake_bsdf = nodes.get(constants.SHADER_NODE_NAME)
                tex_node = nodes.get(constants.IMAGE_TEXTURE_NODE_NAME)
                
                tex_node.image = functions.get_or_generate_image(channel.texture)
                tex_node.image.colorspace_settings.name = channel.color_space

                #Remove any existing links from bakery shader.
                functions.unlink_node_inputs(slot.material.node_tree, bake_bsdf)

                #Trace the inputs from the shader, if any exist.
                #If they do, create a link between the from_socket
                #and the correct input socket on bake_bsdf
                
                nodes.active = tex_node
                
                source_socket_name = channel.source_socket
                if channel.name == 'Bump':
                    source_node = functions.get_linked_bump_node(mat_bsdf.inputs['Normal'])
                    
                    #If bump channel is selected but no valid node is connected for it,
                    #Assign a default value for the target channel directly and skip the rest of the loop.
                    if source_node is None:
                        print("Bump bake specified, but no bump node was connected to normal! Creating flat bumpmap.")
                        bake_bsdf.inputs[channel.target_socket].default_value = 0.5
                        
                        continue
                else:
                    source_node = mat_bsdf
                    
                source_socket_name
                source_socket = source_node.inputs[source_socket_name]
                
                #If the source socket is connected, make a copy of its link that points to the target socket.
                #If the source socket is not connected, copy its default value instead.
                success = functions.duplicate_link_or_value(slot.material.node_tree,
                                                            source_socket,
                                                            bake_bsdf.inputs[channel.target_socket])
                    
                print(source_node.inputs[channel.source_socket].default_value)
                print(mat_bsdf.inputs[channel.target_socket].default_value)
    
            #Initiate bake.
            #See documentation for arguments: https://docs.blender.org/api/current/bpy.ops.object.html#bpy.ops.object.bake
            print("Active node: ", nodes.active.name, "; Bake mode: ", channel.blender_bake_type)
            result = bpy.ops.object.bake(type=channel.blender_bake_type, pass_filter={"COLOR"}, use_clear=False)
            print("Bake result: ", result)
            
        print("Bake complete. Restoring object configuration...")
        #Iterate over material slots and the copied material list,
        #Restoring the original state of active.material_slots.
        for mat_pair in zip(material_slots, original_materials, outputs, strict=True):
            print("Restoring: ", mat_pair[0].material.name, ' ', mat_pair[1].name, ' ', mat_pair[2])
            if mat_pair[0].material in [temp_mat, active_mat]:
                #Reset the material slot
                mat_pair[0].material = mat_pair[1]
                #Remove temporary nodes and peset material output
                functions.remove_bakery_nodes(mat_pair[1], mat_pair[2])
                print("Removed nodes: ", mat_pair[0].material, ' ', mat_pair[1])

        return {'FINISHED'}
    

classes = (BAKERY_OT_FixedBake,)

register, unregister = bpy.utils.register_classes_factory(classes)