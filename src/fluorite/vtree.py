from .widgets.widget import Widget


class VirtualTree:
    def __init__(self, app):

        self._app = app
        self._socketio = app._socketio

        self.tree = {}

    def _add_child(self, parent: Widget, child: Widget):

        print("adding", child.name, "to", parent.name)

        if parent is not self._app.root_widget:
            r = self._socketio.send(
                {
                    "type": "add_children",
                    "uuid": self._app.uuid,
                    "name": parent.name,
                    "children": {child.name: child._json}
                }
            )


        else:
            self.tree = {
                child.name: {
                    "type": child.type,
                    "children": {}
                }
            }

            self._socketio.send(
                {
                    "type": "init_layout",
                    "uuid": self._app.uuid,
                    "payload": {"layout": self.tree}
                }
            )
 
        #self._update_dict(self.tree, parent.name, ...)

    def _clear_children(self, widget: Widget):

        while widget.children:
            widget.children[next(iter(widget.children))].delete(False)

        widget_code = self.find_in_tree(self.tree, widget.name)
        if widget_code:
            widget_code["children"] = {}

        self._socketio.send(
            {
                "type": "update_children",
                "uuid": self._app.uuid,
                "name": widget.name,
                "children": {}
            }
        )

    def _sync(self, widget: Widget):

        self._socketio.send(
            {
                "type": "update_children",
                "uuid": self._app.uuid,
                "name": widget.name,
                "children": "soka"
            }
        )

    def _update_dict(self, d: dict, target, new_value): 
        if isinstance(d, dict):
            if target in d:
                old_value = d[target]
                d[target] = new_value
                return old_value
            for v in d.values():
                if (res := self._update_dict(v, target, new_value)) \
                    is not None:
                    return res

    def find_in_tree2(self, data: dict, target_key, depth=0):

        print(data, target_key, depth)
            
        if target_key in data:
            return data[target_key]
            
        if not depth:
            for key in data:
                return self.find_in_tree(
                    data[key], target_key, depth + 1
                )
        else:
            if 'children' in data:
                return self.find_in_tree(
                    data['children'], target_key, 0
                )
            
        return None

    def find_in_tree(self, data: dict, target_key):
        
        if target_key in data:
            return data[target_key]
            
        for key, value in data.items():
            if isinstance(value, dict):
                result = self.find_in_tree(value, target_key)
                if result is not None:
                    return result
            elif isinstance(value, list):
                for item in value:
                    result = self.find_in_tree(item, target_key)
                    if result is not None:
                        return result
                        
        return None


