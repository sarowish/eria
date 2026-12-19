# Eria

![Eria keyboard layout](eria.svg)

## Installation

### Linux

For Wayland compositors and other programs that use `libxkbcommon`, install the
symbols file from the repository root.

```sh
install -Dm644 xkb/symbols/eria "${XDG_CONFIG_HOME:-$HOME/.config}/xkb/symbols/eria"
```

Set your XKB layout to `eria` in your desktop environment, compositor
configuration or another tool that accepts an XKB layout name. For programs
that honor XKB environment variables, you can also set `XKB_DEFAULT_LAYOUT=eria`.

Installing the symbols file makes Eria available by name. Graphical layout
pickers may require [additional registration](https://xkbcommon.org/doc/current/custom-configuration.html#discoverable-layouts)
in `rules/evdev.xml`. Native X11 sessions ignore user XKB directories and require
`xkbcomp` or a system-wide installation.

See [libxkbcommon's custom configuration guide](https://xkbcommon.org/doc/current/custom-configuration.html)
for system-wide installation and testing with `xkbcli`.

### NixOS

Add Eria as a flake input.

```nix
inputs.eria = {
  url = "github:sarowish/eria";
  flake = false;
};
```

With `inputs` in scope, add the layout to your NixOS configuration.

```nix
services.xserver.xkb = {
  layout = "eria";
  extraLayouts.eria = {
    description = "Eria";
    languages = [ "eng" ];
    symbolsFile = "${inputs.eria}/xkb/symbols/eria";
  };
};
```
