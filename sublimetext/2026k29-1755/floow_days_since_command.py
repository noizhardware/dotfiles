import sublime
import sublime_plugin
import re
from datetime import datetime, date
# crea 2025w15-1004

class FloowDaysSinceCommand(sublime_plugin.TextCommand):
    def run(self, edit):
        view = self.view
        sel = view.sel()

        if not sel:
            sublime.status_message("== No cursor")
            return

        caret = sel[0].begin()

        # expand around caret to capture possible floow token
        line_region = view.line(caret)
        line_text = view.substr(line_region)
        caret_in_line = caret - line_region.begin()

        # search floow token containing caret
        pattern = re.compile(r"\d{4}[a-kw]\d{2}(?:-\d{4})?")
        match = None

        for m in pattern.finditer(line_text):
            if m.start() <= caret_in_line <= m.end():
                match = m
                break

        if not match:
            sublime.status_message("== Not a valid floow datetime")
            return

        text = match.group(0)

        # parse floow
        m = re.fullmatch(r"(\d{4})([a-kw])(\d{2})(?:-(\d{4}))?", text)
        year = int(m.group(1))
        month_letter = m.group(2)
        day = int(m.group(3))

        if month_letter == "w":
            month = 12
        else:
            month = ord(month_letter) - ord("a") + 1

        try:
            floow_date = date(year, month, day)
        except ValueError:
            sublime.status_message("== Invalid floow date")
            return

        today = datetime.now().date()
        delta_days = (today - floow_date).days

        sublime.status_message("== Days passed: " + str(delta_days))
