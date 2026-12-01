import sublime
import sublime_plugin
import subprocess


class OpenTerminalDebug2Command(sublime_plugin.WindowCommand):
    def run(self):
        # Find all terminals via `find` and `which` using a login shell
        # so we get the real user PATH
        script = """
echo "=== PATH ===" && echo $PATH &&
echo "=== which ===" &&
for t in gnome-terminal xfce4-terminal konsole tilix alacritty kitty wezterm xterm urxvt lxterminal mate-terminal terminator xfterm4; do
    p=$(which $t 2>/dev/null) && echo "$t => $p"
done &&
echo "=== find /usr ===" &&
find /usr -name "*terminal*" -o -name "xterm" -o -name "konsole" -o -name "kitty" -o -name "alacritty" 2>/dev/null | grep -v share | head -30
"""
        result = subprocess.run(
            ["bash", "-lc", script],
            capture_output=True, text=True
        )
        sublime.message_dialog(result.stdout or result.stderr or "No output")
