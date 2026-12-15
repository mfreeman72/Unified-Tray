# Unified-Tray
Replaces both the XApp Status and System Tray applets included with Cinnamon. Shows all status icons, but renders as menus as native Cinnamon panel menus, where possible. It can optionally work in the same way as normal tray icons, or left-click can always open a window, with an 'Open &lt;Application>' entry at the top for apps whose icon opens a window.

Compatibility: Cinnamon 6.0 or newer. Verified on Linux Mint 27 with Cinnamon 6.8.5.

## Installation from this repository

The applet files are in `unified-tray@mfreeman72/files/unified-tray@mfreeman72`. To install the applet by hand:

1. Copy that folder into `~/.local/share/cinnamon/applets/`:

   ```sh
   cp -r unified-tray@mfreeman72/files/unified-tray@mfreeman72 ~/.local/share/cinnamon/applets/
   ```

2. Restart Cinnamon: press Alt+F2, type `r`, and press Enter.
3. Open **System Settings → Applets**. Remove the **XApp Status** and **System Tray** applets, then add **Unified Tray**.

Disclaimer: This was vibe-coded, with some additions from another developer (many thanks to Kevin Langman). It started as a test to see how well AI could do coding something purely from descriptions of what I wanted, with each subsequent iteration coming purely from descriptions of issues or new features that I wanted to see.

My goal with this addon:
1. I wanted tray icons themed the same way other panel applets are themed. This is something that the Linux Mint developers experimented with years ago, but ran into bugs and other issues before they gave up on the idea.
2. There were two different applets being implemented in Cinnamon in order to get all of the tray icon variations represented. I wanted to unify that into a single applet.
3. The System Tray applet isn't compatible with applets that hide content on the panel (such as the Drawer applet). I wanted to fix that.

Some additional features:
1. In order to re-theme the menus of some of the icons, the applet makes calls to AT-SPI, which solved a problem with icons that don't nicely share their menu contents with the applet.
2. The applet "learns" and "remembers" some elements of the menus so that it can show them faster and better upon subsequent viewings. There is an option in the settings to clear this memory.
3. It is now possible to re-order the icons. There are settings to allow re-ordering either through "Panel Edit Mode" or without it, by holding down control while dragging the icon. This placement is remembered until the applet's memory is cleared by the user.

Troubleshooting:
- Not all programs will be themeable to the panel applet. This is a challenge because there are several different types of notification tray icon implementations that need to be accounted for. Some are not possible (mainly the deprecated Xembed tray icons).
- If a modern and up-to-date tray icon uses deprecated Xembed menus, which will show up as standard GTK menus instead of your panel theme, quit the program and restart it. If that fixes the problem and you are running the program from Startup Applications, you may need to add a delay to the program's startup. What is happening is that the program is starting before this applet is ready to receive the tray icon, and it then defaults to the older Xembed menus. Starting the program later gives this applet a chance to initialize before your program runs.

I hope you find this applet useful!
