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

class BakeChannel(bpy.types.PropertyGroup):
    #Name of the channel. Same as the socket name in the Principled BSDF shader, or "Bump" for bumpmaps.
    channel_name : StringProperty(default="")
    #Name of texture file associated with this bake channel.
    #TODO: Replace this with a reference to an active texture object once I've worked out the syntax.
    texture_target : StringProperty(default="")
    #True if socket is connected
    connected : BoolProperty(default=False)
    #True if this channel should be included in baking.
    enabled : BoolProperty(default=False)
    
class BakeChannelCollection():
    channels : bpy.props.CollectionProperty(type=BakeChannel)

    def __init__(self):
        self.add_channel("Base Color")
        self.add_channel("Subsurface")
        self.add_channel("Subsurface Radius")
        self.add_channel("Subsurface Color")
        self.add_channel("Subsurface IOR")
        self.add_channel("Subsurface Anisotropy")
        self.add_channel("Metallic")
        self.add_channel("Specular")
        self.add_channel("Specular Tint")
        self.add_channel("Roughness")
        self.add_channel("Anisotropic")
        self.add_channel("Anisotropic Rotation")
        self.add_channel("Sheen")
        self.add_channel("Sheen Tint")
        self.add_channel("Clearcoat")
        self.add_channel("Clearcoat Roughness")
        self.add_channel("IOR")
        self.add_channel("Transmission")
        self.add_channel("Transmission Roughness")
        self.add_channel("Emission")
        self.add_channel("Emission Strength")
        self.add_channel("Alpha")
        #Bump can optionally be used instead of normal, if normal socket is connected to a bump node.
        self.add_channel("Bump")
        self.add_channel("Normal")
        self.add_channel("Clearcoat Normal")
        self.add_channel("Tangent")
        self.add_channel("Weight")

    def add_channel(self, channel_name, texture_target="", connected=False, enabled=False):
        #Can I do this?
        #
        if self.channels.get(channel_name) is not None:
            return
        channel = self.channels.add()
        #Does this property exist? If it does I don't need channel_name
        channel.name = channel_name
        channel.channel_name = channel_name
        channel.texture_target = texture_target
        channel.connected = connected
        channel.enabled = enabled

class BakeryContext():
    bakes = []
    texture_targets = []
    active_object = None
    active_material = None

class BAKERY_OT_BakeMaterial(bpy.types.Operator):
    bl_idname = "bakery.bake_material"
    bl_label = "Bake multiple maps for a given material"
    
    def execute(self, context):
        print("Beginning bake")
        print("Bake complete")
        
        return {'FINISHED'}
    
class BAKERY_OT_FixedBake(bpy.types.Operator):
    bl_idname = "bakery.bake_fixed"
    bl_label = "Bake several preset maps for only the active material"
    
    channels = functions.principled_base()
    
    def init_fixed_channels(self):
        #Base Color
        self.channels["Base Color"].connected = True
        self.channels["Base Color"].enabled = True
        self.channels["Base Color"].texture = "unified_base_color.png"
        #Subsurface
        self.channels["Subsurface"].connected = True
        self.channels["Subsurface"].enabled = True
        self.channels["Subsurface"].texture = "unified_subsurface.png"
        #Subsurface Color
        self.channels["Subsurface Color"].connected = True
        self.channels["Subsurface Color"].enabled = True
        self.channels["Subsurface Color"].texture = "unified_subsurface_color.png" 
        #Specular
        self.channels["Specular"].connected = True
        self.channels["Specular"].enabled = True
        self.channels["Specular"].texture = "unified_specular.png"
        #Bump
        self.channels["Bump"].connected = True
        self.channels["Bump"].enabled = True
        self.channels["Bump"].texture = "unified_bump.png"
    
    def execute(self, context):
        self.init_fixed_channels()
        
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
                bake_bsdf = nodes.get(constants.MB_SHADER_NAME)
                tex_node = nodes.get(constants.MB_TEXTURE_TARGET_NAME)
                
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
            result = bpy.ops.object.bake(type=channel.blender_bake_type, pass_filter={"COLOR"})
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
    

classes = (BakeChannel, BAKERY_OT_FixedBake, BAKERY_OT_BakeMaterial,)

register, unregister = bpy.utils.register_classes_factory(classes)