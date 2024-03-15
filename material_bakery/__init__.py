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

bl_info = {
        "name": "Material Bakery",
        "description": "Automated baking of multiple maps on an object",
        "author": "Samuel Partridge",
        "version": (0, 1, 1),
        "blender": (3, 6, 4),
        "location": "Node Editor > Sidebar > Advanced Bake",
        "warning": "", # used for warning icon and text in add-ons panel
        "wiki_url": "http://my.void.url",
        "tracker_url": "http://bugtracker.void.url",
        "support": "COMMUNITY",
        "category": "Material"
        }

_needs_reload = "ui" in locals()

import bpy
from . import ui
from . import bake
from . import constants
from . import functions
from . import operators
from . import properties

if _needs_reload:
    import importlib
    
    importlib.reload(ui)
    importlib.reload(bake)
    importlib.reload(constants)
    importlib.reload(functions)
    importlib.reload(operators)
    importlib.reload(properties)

#
# Add additional functions here
#

def register():
    ui.register()
    bake.register()
    operators.register()
    properties.register()

def unregister():
    ui.unregister()
    bake.unregister()
    operators.unregister()
    properties.unregister()

if __name__ == '__main__':
    register()
