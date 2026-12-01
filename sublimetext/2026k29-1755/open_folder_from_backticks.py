import sublime
import sublime_plugin
import os
import subprocess
import sys

# last 2025w15-1005

class OpenFolderFromBackticksCommand(sublime_plugin.TextCommand):
    def run(self, edit):
        view = self.view
        sels = view.sel()
        if not sels:
            sublime.status_message("== No cursor found")
            return

        pt = sels[0].begin()

        # Extract the backtick-delimited text around cursor
        path = self.get_backtick_content(view, pt)
        if not path:
            sublime.status_message("== No backtick-enclosed path")
            return

        # Normalize
        path = os.path.expanduser(path)

        # Check folder exists
        if not os.path.isdir(path):
            sublime.status_message("== Not a valid folder: " + path)
            return

        # Open folder
        self.open_folder(path)

    def get_backtick_content(self, view, pt):
        line = view.line(pt)
        text = view.substr(line)

        # Convert relative cursor pos to line-local
        offset = pt - line.begin()

        # Find backticks around cursor
        left = text.rfind("`", 0, offset)
        right = text.find("`", offset)

        if left == -1 or right == -1 or right <= left:
            return None

        return text[left + 1:right].strip()

    def open_folder(self, path):
        if sys.platform.startswith("win"):
            os.startfile(path)
        elif sys.platform.startswith("darwin"):
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])
