# Material Bakery Copyright 2024 Samuel Partridge

"""
Core baking operator that orchestrates the entire material baking process.

This module contains the main baking operator that coordinates the workflow of
preparing materials, configuring baking setups, executing baking operations,
and restoring the original material state. It implements both single-material
and multi-material baking workflows through a single flexible operator.

Classes:
- BAKERY_OT_FixedBake: Primary baking operator implementing the complete workflow

Entry Point:
- BAKERY_OT_FixedBake.execute(): Main workflow orchestration function
"""

import bpy
from bpy.props import BoolProperty, StringProperty, PointerProperty, CollectionProperty
from enum import Enum

from . import constants
from . import operators
from . import functions
    
class BAKERY_OT_FixedBake(bpy.types.Operator):
    """
    Primary baking operator implementing the complete material baking workflow.
    
    Orchestrates the entire baking process through four distinct phases:
    1. Initial setup and configuration
    2. Material preparation and bakery node addition
    3. Channel-by-channel baking with node configuration
    4. Restoration of original material state
    
    The operator supports both single-material and multi-material workflows
    through the bake_all_materials property, ensuring non-destructive operation
    by preserving and restoring the original scene setup.
    
    Operator Properties:
    
    :ivar bake_all_materials: Controls scope of baking operation
    :vartype bake_all_materials: BoolProperty
    """
    bl_idname = "bakery.bake_fixed"
    bl_label = "Bake several preset maps for only the active material"
    
    bake_all_materials: BoolProperty(
        name="Bake All Materials", 
        description="Include all materials in bake instead of just active", 
        default=False
    )
    
    def execute(self, context: bpy.types.Context) -> set[str]:
        """
        Execute the complete baking workflow for enabled channels.
        
        Implements a four-phase workflow:
        1. Setup: Read UI settings, identify materials, create temporary material
        2. Preparation: Add bakery nodes to materials, replace non-active materials
        3. Baking: For each enabled channel, configure nodes and execute baking
        4. Restoration: Remove bakery nodes and restore original material assignments
        
        The function handles complex node network traversal, manages temporary
        materials, and ensures proper cleanup regardless of success or failure.
        Special handling is provided for bump channels which require different
        node discovery logic.
        
        :param context: Blender context providing access to scene and object data
        :type context: bpy.types.Context
        :returns: Operator result status
        :rtype: set[str]
        """
        self.channels = functions.get_bake_state(context)
        
        active = bpy.context.active_object
        material_slots = active.material_slots
        active_mat = active.active_material
        
        temp_mat = functions.get_temp_material()
    
        print("Configuring object for bake...")
        print("Active material: ", active_mat.name, "; Temp material: ", temp_mat.name)
        
        # Except for active_mat, replace all materials on the target object
        # with a temporary material during baking.
        original_materials = []
        original_outputs = []
        for slot in active.material_slots:
            original_materials.append(slot.material)
            
            # Get output node from the material, if it exists.
            if slot.material.use_nodes:
                output = functions.get_active_output(slot.material.node_tree)
            else:
                output = None
            original_outputs.append(output)
            functions.add_bakery_nodes(slot.material)
            
            if slot.material != active_mat and not self.bake_all_materials:
                slot.material = temp_mat
        
        print("Beginning bake...")

        for channel in self.channels.values():
            if channel.enabled != True:
                print("Skipping disabled channel ", channel.name)
                continue
            
            print("Channeling ", channel.name)
            # Prep each material to bake the current channel.
            for slot_index, slot in enumerate(material_slots):
                if slot.material == temp_mat:
                    print("Skipping temp.")
                    continue
                
                print("Slotting ", slot.material.name)

                nodes = slot.material.node_tree.nodes

                # Fectch the active output node from the material.
                output_node = original_outputs[slot_index]
                if output_node is None:
                    print(f"No active output found in material {slot.material.name}, skipping...")
                    continue

                # Traverse backwards from the output node to find the first Principled BSDF shader node.
                mat_bsdf, _ = functions.find_node_in_tree(slot.material.node_tree, output_node, ["ShaderNodeBsdfPrincipled"])
                if mat_bsdf is None:
                    print(f"No Principled BSDF found in material {slot.material.name}, skipping...")
                    continue

                # Validate that we didn't find our own bakery node
                if mat_bsdf.name == constants.SHADER_NODE_NAME:
                    print(f"Found bakery node instead of source shader in material {slot.material.name}, skipping...")
                    continue

                bake_bsdf = nodes.get(constants.SHADER_NODE_NAME)
                tex_node = nodes.get(constants.IMAGE_TEXTURE_NODE_NAME)
                
                tex_node.image = functions.get_or_generate_image(channel.texture)
                tex_node.image.colorspace_settings.name = channel.color_space

                # Remove any existing links from bakery shader.
                functions.unlink_node_inputs(slot.material.node_tree, bake_bsdf)

                # Trace the inputs from the shader, if any exist.
                # If they do, create a link between the from_socket
                # and the correct input socket on bake_bsdf
                
                nodes.active = tex_node
                
                source_socket_name = channel.source_socket
                if channel.name == 'Bump':
                    source_node, _ = functions.find_node_in_tree(slot.material.node_tree, mat_bsdf, ["ShaderNodeBump"], "Normal")

                    # If bump channel is selected but no valid node is connected for it,
                    # Assign a default value for the target channel directly and skip the rest of the loop.
                    if source_node is None:
                        print("Bump bake specified, but no bump node was connected to normal! Creating flat bumpmap.")
                        bake_bsdf.inputs[channel.target_socket].default_value = 0.5
                        
                        continue
                else:
                    source_node = mat_bsdf
                    
                source_socket = source_node.inputs[source_socket_name]
                
                # If the source socket is connected, make a copy of its link that points to the target socket.
                # If the source socket is not connected, copy its default value instead.
                success = functions.duplicate_link_or_value(slot.material.node_tree,
                                                            source_socket,
                                                            bake_bsdf.inputs[channel.target_socket])
                    
                print(source_node.inputs[channel.source_socket].default_value)
                print(mat_bsdf.inputs[channel.target_socket].default_value)
    
            # Initiate bake.
            # See documentation for arguments: https://docs.blender.org/api/current/bpy.ops.object.html#bpy.ops.object.bake
            print("Active node: ", nodes.active.name, "; Bake mode: ", channel.blender_bake_type)
            result = bpy.ops.object.bake(type=channel.blender_bake_type, pass_filter={"COLOR"}, use_clear=False)
            print("Bake result: ", result)
            
        print("Bake complete. Restoring object configuration...")
        # Iterate over material slots and the copied material list,
        # Restoring the original state of active.material_slots.
        for mat_pair in zip(material_slots, original_materials, original_outputs, strict=True):
            print("Restoring: ", mat_pair[0].material.name, ' ', mat_pair[1].name, ' ', mat_pair[2])

            if self.bake_all_materials:
                # Remove temporary nodes and reset material output
                functions.remove_bakery_nodes(mat_pair[1], mat_pair[2])
                print("Removed nodes: ", mat_pair[0].material, ' ', mat_pair[1])
            elif mat_pair[0].material in [temp_mat, active_mat]:
                # Reset the material slot
                mat_pair[0].material = mat_pair[1]
                # Remove temporary nodes and reset material output
                functions.remove_bakery_nodes(mat_pair[1], mat_pair[2])
                print("Removed nodes: ", mat_pair[0].material, ' ', mat_pair[1])

        return {'FINISHED'}
    

classes = (BAKERY_OT_FixedBake,)

register, unregister = bpy.utils.register_classes_factory(classes)