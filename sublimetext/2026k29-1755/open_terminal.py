# needs xdotool installed
# sudo apt install xdotool
# se dovesse erresci bisogno, abilitare il focus-stealing, terminal command;
# gsettings set org.gnome.desktop.wm.preferences focus-new-windows 'smart'
# last 2026c10-1852

import sublime
import sublime_plugin
import subprocess
import os
import sys


class OpenTerminalHereCommand(sublime_plugin.WindowCommand):

    def run(self):
        folder = self._get_folder()
        if not folder:
            sublime.error_message("Open Terminal Here: Cannot determine a folder.")
            return
        self._open(folder)

    def _get_folder(self):
        view = self.window.active_view()
        if view and view.file_name():
            return os.path.dirname(view.file_name())
        folders = self.window.folders()
        if folders:
            return folders[0]
        return None

    def _open(self, folder):
        p = sys.platform
        if p == "darwin":
            self._mac(folder)
        elif p == "win32":
            self._win(folder)
        else:
            self._linux(folder)

    def _linux(self, folder):
        f = folder.replace('"', '\\"')
        # xdotool waits for a new gnome-terminal window to appear, then
        # raises + focuses it. Must run before gnome-terminal launches.
        cmd = (
            'xdotool search --sync --onlyvisible --class "gnome-terminal" getactivewindow;'
            'gnome-terminal --working-directory="{}" &'
            'WID=$(xdotool search --sync --class "gnome-terminal" | tail -1) &&'
            'xdotool windowraise $WID &&'
            'xdotool windowfocus --sync $WID'
        ).format(f)
        subprocess.Popen(["bash", "-lc", cmd], start_new_session=True)

    def _mac(self, folder):
        f = folder.replace('"', '\\"')
        script = 'tell application "Terminal" to do script "cd \\"%s\\"" & activate' % f
        subprocess.Popen(["osascript", "-e", script], start_new_session=True)

    def _win(self, folder):
        subprocess.Popen(
            ["cmd.exe"],
            cwd=folder,
            creationflags=subprocess.CREATE_NEW_CONSOLE
        )
