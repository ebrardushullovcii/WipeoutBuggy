"""Layout of the paint, 4096 x 4096 units, origin top left. R maps a name to (x, y, w, h). The saved maps are half as large."""

# Swatches. name: (bottom colour, top colour, roughness, metallic). The same recipes as the weapons and the road items.
SW = {
    'cream': ('e6cfa2', 'fff4d8', .45, 0), 'white': ('dcdccf', 'fdf9ea', .42, 0), 'navy': ('0b1b30', '1c3a58', .38, 0), 'ink': ('070d18', '131e30', .45, 0),
    'coral': ('d93426', 'ff7355', .40, 0), 'coraldk': ('a3231d', 'd8452f', .48, 0), 'teal': ('04706c', '17b8a6', .38, 0), 'yellow': ('f59a06', 'ffd63c', .34, 0),
    'chrome': ('6d7f8d', 'e6f1f4', .20, .90), 'steel': ('46545f', '9fb0ba', .34, .80), 'rubber': ('10141c', '2b3440', .72, 0), 'rust': ('7a3a16', 'b9672c', .80, .1),
    'aim': ('ffa800', 'ffc81e', .30, 0), 'aimwhite': ('fff0c0', 'fffdf0', .30, 0), 'aimno': ('e0141c', 'ff4a3a', .30, 0), 'aimink': ('0b1b30', '14304c', .50, 0),
}
R = {name: ((i % 16) * 128, (i // 16) * 192, 128, 192) for i, name in enumerate(SW)}
R.update({
    'top': (0, 576, 720, 2560),        # seen from behind the car: up is away from you
    'under': (720, 576, 2560, 720),    # what you see from the side while the board is folded
    'mark': (720, 1296, 1024, 1024), 'markno': (1744, 1296, 1024, 1024),
})
