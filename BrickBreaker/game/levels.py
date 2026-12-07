# Configuratia nivelurilor.
#
# Fiecare nivel are:
#   - name:       numele afisat jucatorului
#   - ball_speed: viteza mingii (px/s) in nivelul respectiv
#   - layout:     matrice de caractere, un rand de text = un rand de caramizi
#                 '1', '2', '3' = caramida cu atatea lovituri de rezistenta
#                 '.' = loc gol
#
# Pentru a adauga un nivel nou, adaugati inca un dictionar in lista LEVELS.
# Toate randurile unui nivel trebuie sa aiba aceeasi lungime (max. 8 coloane).

LEVELS = [
    {
        "name": "Inceputul",
        "ball_speed": 360,
        "layout": [
            "33333333",
            "22222222",
            "22222222",
            "11111111",
        ],
    },
    {
        "name": "Sah",
        "ball_speed": 385,
        "layout": [
            "2.2.2.2.",
            ".3.3.3.3",
            "2.2.2.2.",
            ".1.1.1.1",
            "2.2.2.2.",
        ],
    },
    {
        "name": "Piramida",
        "ball_speed": 410,
        "layout": [
            "...33...",
            "..3223..",
            ".322223.",
            "22222222",
            "11111111",
        ],
    },
    {
        "name": "Coloane",
        "ball_speed": 435,
        "layout": [
            "33.11.33",
            "22.33.22",
            "33.22.33",
            "11.33.11",
            "22.22.22",
        ],
    },
    {
        "name": "Fortareata",
        "ball_speed": 460,
        "layout": [
            "33333333",
            "32222223",
            "32111123",
            "32222223",
            "33333333",
        ],
    },
]