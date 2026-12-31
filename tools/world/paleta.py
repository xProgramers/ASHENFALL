"""Paleta-mestre de Greenfall. Toda cor do cenário sai daqui.

Cada rampa vai do escuro (frio, puxado para o azul) ao claro (quente), para a luz
do fim de tarde vir do alto à esquerda. Nunca há preto puro.
"""


def _r(*hexes):
    return [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in hexes]


RAMPAS = {
    # vegetação
    "relva": _r("1b3634", "234539", "2f563d", "3d6740", "4a7543", "598346", "6e954b", "8dab56", "b6c670"),
    "carvalho": _r("152c30", "1b3c38", "25503c", "356640", "4c7d42", "6d9747", "98b354", "c6cf74"),
    "pinheiro": _r("13262f", "183439", "214743", "2d5b4c", "407055", "5c8a61", "85a873", "b5c78f"),
    "betula": _r("26352e", "3a4d31", "566634", "78813a", "9d9d43", "c2b952", "e0d472", "f3eba4"),
    "outono": _r("33202e", "542a32", "7d3a33", "a75337", "cb7640", "e4a052", "f3cb7a", "fae7ae"),
    "samambaia": _r("173131", "20473a", "2f603f", "487a43", "6a964a", "95b257", "c3cd75"),
    "musgo": _r("33402f", "45562f", "5b6d34", "74853b", "929f47", "b0b85a", "cfd17c"),
    # matéria
    "terra": _r("3b2b30", "533c38", "6d5042", "82634d", "947458", "a78766", "bc9f7a", "d2ba94"),
    "pedra": _r("292c3c", "3c4150", "535963", "6d7374", "8a8e86", "a8a999", "c6c4ae", "e2dec5"),
    "madeira": _r("2f2029", "472f32", "63423a", "805743", "9c7050", "b98d63", "d4ae7d", "e9d0a0"),
    "bruma": _r("2e2e33", "48443f", "6b6355", "8f8670", "b3aa8c", "d2caa9", "ece6ca"),
    "agua": _r("1b3a4e", "224f60", "2c6671", "3b7f82", "569a93", "82b8a6", "b9d9bf", "ecf5df"),
    "telha": _r("35202d", "522c34", "74393a", "964c40", "b4674b", "cc8860", "e0ad80"),
    "ardosia": _r("22283a", "303b4d", "42515f", "5a6b71", "788883", "9ba796", "c0c6ad"),
    "reboco": _r("4d4248", "6f6059", "93836f", "b6a587", "d2c3a0", "e8ddbb", "f6efd4"),
    "pano": _r("3a1c2c", "5e2534", "87333a", "ad4b42", "cb7153", "e2a074"),
    "couro": _r("33242a", "4f3733", "6f4f3f", "90694d", "ae8860", "caa97d", "e2cba0"),
    "fogo": _r("8a2f2e", "c74e2c", "ee8433", "f9b84d", "fde08a", "fff6cf"),
    "runa": _r("1d4a55", "2a7a7c", "45aea0", "85dcc0", "d4f8e2"),
    "rocha": _r("14131f", "211f31", "302e43", "423f55", "565267", "6d687a", "8a8490", "aaa4a8"),
    "cristal": _r("1c2a5a", "27508f", "3583b8", "58b6d6", "8fe0ea", "c8f6f4", "f4ffff"),
    "fungo": _r("1f3a4a", "27605f", "2f8d74", "55bd84", "94e29c", "d2f7bf", "f6ffe6"),
    # flores
    "flor_branca": _r("8d8f86", "c9c7b4", "f4efdc"),
    "flor_amarela": _r("a9772f", "e0b040", "f8dd6e"),
    "flor_lilas": _r("5a4580", "8a6cb0", "b99ad2"),
    "flor_azul": _r("3f5790", "6585c4", "9db9e4"),
    "flor_rosa": _r("8c3a55", "cc6379", "eea0a2"),
}
