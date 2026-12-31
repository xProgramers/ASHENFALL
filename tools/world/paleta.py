"""Paleta-mestre do mundo. Toda cor do cenário sai daqui; cada bioma troca algumas rampas.

Cada rampa vai do escuro (frio, puxado para o azul) ao claro (quente), para a luz
do fim de tarde vir do alto à esquerda. Nunca há preto puro.
"""

import os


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

# Bioma do mapa que está sendo gerado: as mesmas peças, com outras cores e com as suas próprias.
BIOMA = {5: "pantano", 6: "pantano", 7: "pantano", 8: "pantano"}.get(int(os.environ.get("MAPA", "1")), "vale")
TROCAS = {
    "pantano": {
        "relva": _r("1d262b", "263335", "31413c", "3f5042", "506047", "65704b", "7f8555", "a09d69", "c0b98b"),
        "carvalho": _r("18242a", "213334", "2d443d", "3c5743", "506b48", "6b8050", "8f9a60", "b6b77f"),
        "pinheiro": _r("141d26", "19272f", "213538", "2c4540", "3b5546", "506750", "6d7d5e", "96997a"),
        "betula": _r("2a2a2e", "3d3a34", "56503e", "71694a", "8c8258", "a89c6a", "c4b985", "ddd4a8"),
        "outono": _r("2a2028", "3f2d30", "573c38", "6f4c40", "885f4a", "a27a5a", "bd9a75", "d6bc98"),
        "samambaia": _r("18282c", "203a38", "2d4f43", "40664c", "5b7e54", "82985f", "aeb27c"),
        "musgo": _r("28352c", "364730", "495a34", "5f6f3b", "7a8647", "98a05a", "bbbd7e"),
        "terra": _r("261f26", "362b2e", "493a38", "5c4a42", "6e5a4d", "82705c", "98876f", "b3a48a"),
        "pedra": _r("22282f", "333b42", "48525a", "606b70", "7c8686", "9aa29c", "b9bfb2", "d8dbc9"),
        "madeira": _r("28202a", "3a2f35", "504243", "675651", "7e6b60", "988472", "b39f88", "cfbfa4"),
        "agua": _r("14202a", "1a2e34", "23403f", "2f5349", "436855", "638367", "91a684", "c4cfa8"),
        "telha": _r("2a2430", "3b323c", "504549", "675a57", "7f7067", "988a7a", "b5a893"),
        "reboco": _r("35343a", "4c4b4a", "67655c", "848170", "a19c85", "bcb79c", "d5d1b8"),
        "pano": _r("251f38", "372c50", "4d3e68", "685680", "887699", "ada0b8"),
        "flor_rosa": _r("5d3a5c", "8d5a86", "bd8fb4"),
        "flor_amarela": _r("6f6a3a", "a39c52", "cfc97e"),
    },
}
RAMPAS.update(TROCAS.get(BIOMA, {}))
RAMPAS["teia"] = _r("4c5058", "787d84", "a3a8ab", "c9cdcb", "eceee6")
RAMPAS["veneno"] = _r("22331f", "37591f", "5a8a26", "8cbc3a", "c3e667", "efffb8")
