# Material Bakery Copyright 2024 Samuel Partridge (samuelpartridge@gmail.com)
#
# Blender Add-on Template Contributor(s): Aaron Powell (aaron@lunadigital.tv)
#
# The following code is a derivate work of the original code from the
# Blender Add-on Template, which is licensed under GPLv3. This code is therefore
# also licensed under the terms of the GNU Public License, version 3.
#
# This program is distributed in the hope that it will be useful, but
# WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTIBILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU
# General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program. If not, see <http://www.gnu.org/licenses/>.

import bpy
from bpy.types import Panel

#
# Add additional functions here
#

class ABPanel(Panel):
    bl_label = 'Advanced Bake'
    bl_context = 'render'
    bl_options = {'DEFAULT_CLOSED'}
    COMPAT_ENGINES = {'CYCLES'}
    
    bl_space_type = 'PROPERTIES'
    bl_region_type= 'WINDOW'

    def draw(self, context):
        layout = self.layout
        
        layout.use_property_split = True
        layout.use_property_decorate = False #No animation.
        
        scene = context.scene
        cscene = scene.cycles
        cbk = scene.render.bake
        rd = scene.render
        
        row = self.layout.row()
        row.prop(context.scene, 'my_property')
        
        layout.operator("object.bake", icon='RENDER_STILL').type = cscene.bake_type

        tex = context.texture
        layout.template_image(tex, "image", tex.image_user)

def register():
    bpy.utils.register_class(ABPanel)

def unregister():
    bpy.utils.unregister_class(ABPanel)
