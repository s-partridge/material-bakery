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
        "description": "Automate baking multiple maps for materials",
        "author": "Samuel Partridge",
        "version": (0, 1),
        "blender": (3, 64, 0),
        "location": "Properties > Render > Advanced Bake",
        "warning": "", # used for warning icon and text in add-ons panel
        "wiki_url": "http://my.void.url",
        "tracker_url": "http://bugtracker.void.url",
        "support": "COMMUNITY",
        "category": "Render"
        }

if "bpy" in locals():
    import importlib
    if "ui" in locals():
        importlib.reload(ui)
    if "properties" in locals():
        importlib.reload(properties)

import bpy

#
# Add additional functions here
#

def register():
    from . import properties
    from . import ui
    properties.register()
    ui.register()

def unregister():
    from . import properties
    from . import ui
    properties.unregister()
    ui.unregister()

if __name__ == '__main__':
    register()
