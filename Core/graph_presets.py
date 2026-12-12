
_PRESETS = {
    "Small Graph (10 vertices)": {
        "vertices": 10,
        "edges": [
            (0, 1), (1, 2), (2, 3), (3, 4), (4, 5),
            (5, 6), (6, 7), (7, 8), (8, 9), (9, 0),
            (0, 2), (1, 4), (3, 6), (5, 8), (7, 9),
        ],
        "description": "Small connected graph with 10 vertices.",
    },

    "Medium Graph (40 vertices)": {
        "vertices": 40,
        "edges": [
            (i, (i + 1) % 40) for i in range(40)
        ] + [
            (i, (i + 2) % 40) for i in range(40)
        ] + [
            (i, (i + 5) % 40) for i in range(40)
        ],
        "description": "Medium connected graph with 40 vertices.",
    },

    "Large Graph (60 vertices)": {
        "vertices": 60,
        "edges": [
            (i, (i + 1) % 60) for i in range(60)
        ] + [
            (i, (i + 2) % 60) for i in range(60)
        ] + [
            (i, (i + 4) % 60) for i in range(60)
        ] + [
            (i, (i + 7) % 60) for i in range(60)
        ],
        "description": "Large connected graph with 60 vertices.",
    },
}


def get_preset_names():
    return list(_PRESETS.keys())


def get_graph_preset(name):
    if name not in _PRESETS:
        raise KeyError(f"Unknown graph preset: {name}")

    preset = _PRESETS[name]

    return {
        "vertices": preset["vertices"],
        "edges": list(preset["edges"]),
        "description": preset["description"],
    }


def get_all_graph_presets():
    return {
        name: get_graph_preset(name)
        for name in _PRESETS
    }
