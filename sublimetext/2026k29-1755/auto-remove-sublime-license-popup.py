#!/usr/bin/python
# -*- coding: utf-8 -*-

import sublime_plugin
import subprocess
from time import sleep
import sys

cl = lambda line: subprocess.Popen(line, shell=True, stdout=subprocess.PIPE).communicate()[0].strip()
log = lambda message: sys.stderr.write("Log: %s\n" % message)

sublimeMainWindowTitle = " - Sublime Text (UNREGISTERED)"


class LicenseWindowKiller(sublime_plugin.EventListener):

    def seek_n_close(self):
        # All Sublime windows share a single process, so grab the PID from the
        # first window whose title marks it as an (unregistered) main window.
        # Using head -n1 avoids the old crash: with several windows open, awk
        # printed the PID once per line and int() choked on "PID\nPID\nPID".
        sublimePid = cl(
            """wmctrl -lp | grep -F "%s" | awk '{print $3}' | head -n1"""
            % sublimeMainWindowTitle
        ).decode().strip()
        if not sublimePid:
            return False

        # wmctrl -lp columns:  WINDOW_ID  DESKTOP  PID  HOST  TITLE...
        # The license nag is the window owned by Sublime's PID that has an empty
        # title (the real windows all carry the "... UNREGISTERED" title). Close
        # any such window. This works no matter how many Sublime windows are open
        # and never touches a real window, because real windows have a title.
        closed = False
        for line in cl("wmctrl -lp").decode().splitlines():
            parts = line.split(None, 4)  # keep TITLE (may contain spaces) whole
            if len(parts) < 4:
                continue
            win_id, win_pid = parts[0], parts[2]
            title = parts[4].strip() if len(parts) == 5 else ""
            if win_pid == sublimePid and title == "":
                cl("wmctrl -i -c %s" % win_id)
                closed = True
        return closed

    def on_pre_save_async(self, *args):
        # Retry for up to ~5 seconds (10 x 0.5s), stopping as soon as the nag is
        # found and closed. (The original loop's counter guard was immediately
        # overwritten, so it could spin indefinitely when no nag appeared.)
        for _ in range(10):
            sleep(.5)
            if self.seek_n_close():
                break
