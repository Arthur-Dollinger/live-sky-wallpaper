import GLib from 'gi://GLib';
import Meta from 'gi://Meta';
import Shell from 'gi://Shell';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';

const KEY = '<Super>F11';

export default class LiveSky extends Extension {
    enable() {
        this._skyOnly = false;
        // Ubuntu's icons window lowers itself on many events, so fix the order every time it changes.
        this._restacked = global.display.connect('restacked', () => this._arrange());
        // After a scaling change GNOME can keep the old window size, so fit the sky again once things settle.
        this._screens = Main.layoutManager.connect('monitors-changed', () => {
            if (this._settle)
                GLib.source_remove(this._settle);
            this._settle = GLib.timeout_add(GLib.PRIORITY_DEFAULT, 2500, () => {
                this._settle = 0;
                this._fit();
                return GLib.SOURCE_REMOVE;
            });
        });
        this._action = global.display.grab_accelerator(KEY, Meta.KeyBindingFlags.NONE);
        Main.wm.allowKeybinding(Meta.external_binding_name_for_action(this._action), Shell.ActionMode.NORMAL);
        this._pressed = global.display.connect('accelerator-activated', (_display, action) => {
            if (action !== this._action)
                return;
            this._skyOnly = !this._skyOnly;
            this._arrange();
        });
        this._arrange();
    }

    disable() {
        if (this._settle)
            GLib.source_remove(this._settle);
        this._settle = 0;
        Main.layoutManager.disconnect(this._screens);
        global.display.disconnect(this._restacked);
        global.display.disconnect(this._pressed);
        global.display.ungrab_accelerator(this._action);
    }

    _fit() {
        const sky = this._desktopWindows().filter(w => w.title === 'Live Sky')
            .sort((a, b) => a.get_frame_rect().x - b.get_frame_rect().x || a.get_frame_rect().y - b.get_frame_rect().y);
        const screens = [...Main.layoutManager.monitors].sort((a, b) => a.x - b.x || a.y - b.y);
        if (sky.length !== screens.length)
            return;
        sky.forEach((w, i) => {
            const {x, y, width, height} = screens[i], now = w.get_frame_rect();
            if (now.x !== x || now.y !== y || now.width !== width || now.height !== height)
                w.move_resize_frame(false, x, y, width, height);
        });
    }

    _desktopWindows() {
        return global.display.sort_windows_by_stacking(global.display.list_all_windows())
            .filter(w => w.get_window_type() === Meta.WindowType.DESKTOP);
    }

    _arrange() {
        const desktop = this._desktopWindows();
        const sky = desktop.filter(w => w.title === 'Live Sky');
        const place = this._skyOnly ? desktop.slice(-sky.length) : desktop.slice(0, sky.length);
        if (sky.every(w => place.includes(w)))
            return;
        sky.forEach(w => this._skyOnly ? w.raise() : w.lower());
    }
}
