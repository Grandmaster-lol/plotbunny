#!/usr/bin/python3
import subprocess
from pathlib import Path
from urllib.parse import urlsplit

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("WebKit2", "4.1")
from gi.repository import GLib, Gtk, WebKit2


APP_ID = "org.plotbunny.Plotbunny"
APP_HTML = Path("/opt/plotbunny/index.html")


class Plotbunny(Gtk.Application):
    def __init__(self):
        super().__init__(application_id=APP_ID)
        self.window = None

    def do_activate(self):
        if self.window:
            self.window.present()
            return

        data_dir = Path(GLib.get_user_data_dir()) / "plotbunny" / "webview"
        cache_dir = Path(GLib.get_user_cache_dir()) / "plotbunny" / "webview"
        data_dir.mkdir(parents=True, exist_ok=True)
        cache_dir.mkdir(parents=True, exist_ok=True)

        manager = WebKit2.WebsiteDataManager.new(
            base_data_directory=str(data_dir),
            base_cache_directory=str(cache_dir),
        )
        context = WebKit2.WebContext.new_with_website_data_manager(manager)
        webview = WebKit2.WebView.new_with_context(context)
        webview.connect("decide-policy", self._handle_navigation)
        webview.load_uri(APP_HTML.as_uri())

        self.window = Gtk.ApplicationWindow(application=self)
        self.window.set_title("Plotbunny")
        self.window.set_default_size(1120, 800)
        self.window.set_position(Gtk.WindowPosition.CENTER)
        self.window.set_icon_name("plotbunny")
        self.window.add(webview)
        self.window.show_all()

    @staticmethod
    def _handle_navigation(_webview, decision, decision_type):
        if decision_type not in (
            WebKit2.PolicyDecisionType.NAVIGATION_ACTION,
            WebKit2.PolicyDecisionType.NEW_WINDOW_ACTION,
        ):
            return False

        action = decision.get_navigation_action()
        uri = action.get_request().get_uri()
        if urlsplit(uri).scheme not in ("http", "https"):
            return False

        decision.ignore()
        subprocess.Popen(["xdg-open", uri], start_new_session=True)
        return True


if __name__ == "__main__":
    raise SystemExit(Plotbunny().run([]))
