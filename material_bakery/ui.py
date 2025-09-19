# Material Bakery Copyright 2024 Samuel Partridge (samuelpartridge@gmail.com)
#
# Blender Add-on Template Contributor(s): Aaron Powell (aaron@lunadigital.tv)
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

"""
User interface panel for the Material Bakery addon.

This module defines the primary UI panel that provides access to baking controls and 
debug utilities within Blender's Node Editor workspace. The interface exposes 
baking options for different material channels and provides operators for node 
management and material analysis.

Classes:
- BAKERY_PT_BakePanel: Main UI panel in Node Editor providing baking controls
"""

import bpy
from bpy.types import Panel

class BAKERY_PT_BakePanel(Panel):
    """
    Main UI panel for Material Bakery baking controls and debugging utilities.
    
    Provides a comprehensive interface for configuring baking options, managing 
    bakery nodes, and accessing debug information. The panel appears in the 
    Node Editor's UI region under the "Advanced Bake" category.
    
    Panel Configuration:
    
    :ivar bl_label: Display name for the panel
    :vartype bl_label: str
    :ivar bl_space_type: Blender space where panel appears (NODE_EDITOR)
    :vartype bl_space_type: str
    :ivar bl_region_type: UI region for panel placement (UI)
    :vartype bl_region_type: str
    :ivar bl_category: Tab category in the sidebar (Advanced Bake)
    :vartype bl_category: str
    """
    bl_label = 'Advanced Bake'
    bl_space_type = 'NODE_EDITOR'
    bl_region_type = 'UI'
    bl_category = 'Advanced Bake'

    def draw(self, context) -> None:
        """
        Construct the panel layout with baking controls and operator buttons.
        
        Creates a property split layout containing checkboxes for baking options,
        a text input for file naming, and various operator buttons organized into
        functional groups for debugging, node management, and baking operations.
        
        :param context: Blender context providing access to scene and object data
        :type context: bpy.types.Context
        """
        layout = self.layout
        
        layout.use_property_split = True
        layout.use_property_decorate = False  # No animation
        
        scene = context.scene
        cscene = scene.cycles
        cbk = scene.render.bake
        rd = scene.render

        row = self.layout.row()
        row.prop(context.scene, 'bake_diffuse')
        row = self.layout.row()
        row.prop(context.scene, 'bake_subsurface')
        # Only present this option before 4.0
        if bpy.app.version < (4, 0, 0):
            row = self.layout.row()
            row.prop(context.scene, 'bake_subsurface_color')
        row = self.layout.row()
        row.prop(context.scene, 'bake_specular')
        row = self.layout.row()
        row.prop(context.scene, 'bake_bump')
        row = self.layout.row()
        row.prop(context.scene, 'bake_normal')
        row = self.layout.row()
        row.prop(context.scene, 'bake_prefix')
        
        # layout.operator("object.bake", icon='RENDER_STILL').type = cscene.bake_type
        base_button = layout.operator("bakery.material_debuggery", text="Get Context Info", icon='QUESTION')
        base_button.query = "CONTEXT"
        mat_button = layout.operator("bakery.material_debuggery", text="Get Material Info", icon='MATERIAL')
        mat_button.query = "ACTIVE_MAT"
        mat_button = layout.operator("bakery.material_debuggery", text="Get Active Node Info", icon='NODETREE')
        mat_button.query = "ACTIVE_NODE"
        mat_button = layout.operator("bakery.material_debuggery", text="Get Node Link Info", icon='LINKED')
        mat_button.query = "NODE_LINKS"

        node_creator = layout.operator("bakery.toggle_nodes", text="Add Bakery Nodes", icon="QUESTION")
        node_creator.add_nodes = True
        node_remover = layout.operator("bakery.toggle_nodes", text="Remove Bakery Nodes", icon="QUESTION")
        node_remover.add_nodes = False
        
        fixed_baker = layout.operator("bakery.bake_fixed", text="Bake Test", icon="TEXTURE")
        all_baker = layout.operator("bakery.bake_fixed", text="Bake All", icon="MATERIAL")
        all_baker.bake_all_materials = True

        baked_material_generator = layout.operator("bakery.material_from_bake", text="Generate Baked Material", icon="MATERIAL")
        
        # tex = context.texture
        # layout.template_image(tex, "image", tex.image_user)
        
        # Access an image texture node, apparently.
        # row.prop(img_tex_node, "image")


classes = (
    BAKERY_PT_BakePanel,
)

register, unregister = bpy.utils.register_classes_factory(classes)
