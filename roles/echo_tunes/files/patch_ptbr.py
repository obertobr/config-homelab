from pathlib import Path

PKG_DIR = Path("/app/.venv/lib/python3.15/site-packages/echo_tunes")


def patch_file(rel_path: str, replacements: list[tuple[str, str, int]]) -> None:
    target = PKG_DIR / rel_path
    text = target.read_text(encoding="utf-8")
    for old, new, expected_count in replacements:
        found = text.count(old)
        if found != expected_count:
            raise RuntimeError(
                f"{rel_path}: esperado {expected_count}x para trecho {old[:60]!r}, encontrado {found}"
            )
        text = text.replace(old, new)
    target.write_text(text, encoding="utf-8")


patch_file(
    "alexa/responses.py",
    [
        (
            'return text.replace("&", " and ").replace("<", " ").replace(">", " ").replace(\'"\', "").strip()',
            'return text.replace("&", " e ").replace("<", " ").replace(">", " ").replace(\'"\', "").strip()',
            1,
        ),
    ],
)

patch_file(
    "music/catalog.py",
    [
        (
            'return f"{title} by {artist}" if artist else title',
            'return f"{title} por {artist}" if artist else title',
            1,
        ),
        (
            "def _artists(item: dict[str, Any]) -> str:\n"
            "    names = [a.get(\"name\", \"\") for a in item.get(\"artists\") or [] if a.get(\"name\")]\n"
            "    return \", \".join(names[:2])",
            "_PLAY_COUNT_RE = re.compile(\n"
            '    r"^(?:Tocou\\s+.*?\\bvezes|[\\d.,]+\\s*(?:[kKmMbB]|mil|mi|bi)?\\s*(?:vezes|plays|views|visualiza\\w*))$",\n'
            "    re.IGNORECASE,\n"
            ")\n\n\n"
            "def _artists(item: dict[str, Any]) -> str:\n"
            "    names = [\n"
            "        a.get(\"name\", \"\").strip()\n"
            "        for a in item.get(\"artists\") or []\n"
            "        if a.get(\"name\") and not _PLAY_COUNT_RE.match(a.get(\"name\", \"\").strip())\n"
            "    ]\n"
            "    return \", \".join(names[:2])",
            1,
        ),
        (
            'return Collection("your liked songs", _tracks((data or {}).get("tracks")))',
            'return Collection("suas músicas curtidas", _tracks((data or {}).get("tracks")))',
            1,
        ),
    ],
)

patch_file(
    "alexa/skill.py",
    [
        (
            "HELP = (\n"
            '    "You can say: play, followed by a song or artist. Or: play radio for, followed by a song. "\n'
            '    "To search all of YouTube, add: on YouTube. "\n'
            '    "If you\'ve signed in, say: play my liked songs, play my supermix, "\n'
            '    "or play my playlist, followed by its name. "\n'
            '    "While music plays, say next, previous, pause, shuffle, or ask what\'s playing. "\n'
            '    "To stop and clear the queue, say: ask my tunes to clear. "\n'
            '    "After picking a song on the web player, say: ask my tunes to continue."\n'
            ")",
            "HELP = (\n"
            '    "Você pode dizer: toca, seguido da música ou artista. Ou: toca rádio de, seguido de uma música. "\n'
            '    "Para buscar no YouTube inteiro, diga: no YouTube. "\n'
            '    "Se estiver logado, diga: toca minhas músicas curtidas, toca meu supermix, "\n'
            '    "ou toca minha playlist, seguido do nome. "\n'
            '    "Enquanto toca, diga: próxima, anterior, pausa, aleatório ou o que está tocando. "\n'
            '    "Para parar e limpar a fila, diga limpar."\n'
            ")",
            1,
        ),
        (
            "SIGN_IN_REJECTED = (\n"
            '    "YouTube Music isn\'t accepting your sign-in right now, so your own music isn\'t available. "\n'
            '    "Other songs still play. Run echo tunes doctor on your server to see why."\n'
            ")",
            "SIGN_IN_REJECTED = (\n"
            '    "O YouTube Music não está aceitando o seu login agora, então suas playlists não estão disponíveis. "\n'
            '    "Outras músicas continuam tocando."\n'
            ")",
            1,
        ),
        (
            "SIGN_IN_FIRST = (\n"
            '    "To play your own music, sign in to YouTube Music first. Run echo tunes login on your server."\n'
            ")",
            "SIGN_IN_FIRST = (\n"
            '    "Para tocar suas playlists, faça login no YouTube Music no servidor primeiro."\n'
            ")",
            1,
        ),
        (
            '        if kind == "LaunchRequest":\n'
            "            return r.build(\n"
            '                "What would you like to play?",\n'
            '                reprompt="Say play, followed by a song or artist.",\n'
            "                end_session=False,\n"
            "            )",
            '        if kind == "LaunchRequest":\n'
            "            return r.build(\n"
            '                "O que você gostaria de ouvir?",\n'
            '                reprompt="Diga toca, seguido de uma música ou artista.",\n'
            "                end_session=False,\n"
            "            )",
            1,
        ),
        (
            '                    return r.build(\n'
            '                        "What should I play?", reprompt="Say a song or artist.", end_session=False\n'
            "                    )",
            '                    return r.build(\n'
            '                        "O que devo tocar?", reprompt="Diga uma música ou artista.", end_session=False\n'
            "                    )",
            1,
        ),
        (
            'return r.build(f"This is {cur.spoken}." if cur else "Nothing is playing.")',
            'return r.build(f"Está tocando {cur.spoken}." if cur else "Nada está tocando.")',
            1,
        ),
        (
            '"Nothing is playing."',
            '"Nada está tocando."',
            3,
        ),
        (
            'f"Shuffle {\'on\' if on else \'off\'}."',
            'f"Modo aleatório {\'ativado\' if on else \'desativado\'}."',
            1,
        ),
        (
            'f"Loop {\'on\' if state.loop else \'off\'}."',
            'f"Repetição {\'ativada\' if state.loop else \'desativada\'}."',
            1,
        ),
        (
            'reprompt="What would you like to play?"',
            'reprompt="O que você gostaria de ouvir?"',
            2,
        ),
        (
            '"Sorry, I didn\'t get that. Say play, followed by a song or artist."',
            '"Desculpe, não entendi. Diga toca, seguido de uma música ou artista."',
            1,
        ),
        (
            'return r.build(f"Sorry, I couldn\'t reach {service}. Please try again.")',
            'return r.build(f"Desculpe, não consegui acessar o {service}. Tente novamente.")',
            1,
        ),
        (
            '        if track is None:\n'
            '            where = " on YouTube" if youtube else ""\n'
            '            return r.build(f"Sorry, I couldn\'t find {query}{where}.")',
            '        if track is None:\n'
            '            where = " no YouTube" if youtube else ""\n'
            '            return r.build(f"Desculpe, não encontrei {query}{where}.")',
            1,
        ),
        (
            '        intro = "Starting radio based on" if radio_intro else "Playing"\n'
            '        where = " from YouTube" if youtube and not radio_intro else ""\n'
            '        return r.build(f"{intro} {track.spoken}{where}.", directives=[self._play(state, 0)])',
            '        intro = "Iniciando rádio de" if radio_intro else "Tocando"\n'
            '        where = " do YouTube" if youtube and not radio_intro else ""\n'
            '        return r.build(f"{intro} {track.spoken}{where}.", directives=[self._play(state, 0)])',
            1,
        ),
        (
            '                "Which playlist?", reprompt="Say the playlist\'s name.", end_session=False',
            '                "Qual playlist?", reprompt="Diga o nome da playlist.", end_session=False',
            1,
        ),
        (
            'return r.build("Sorry, YouTube Music is slow right now. Please try again.")',
            'return r.build("Desculpe, o YouTube Music demorou para responder. Tente novamente.")',
            1,
        ),
        (
            'return r.build("Sorry, I couldn\'t reach YouTube Music. Please try again.")',
            'return r.build("Desculpe, não consegui acessar o YouTube Music. Tente novamente.")',
            1,
        ),
        (
            '        if coll is None:\n'
            '            what = f"a playlist called {wanted}" if name == "PlayPlaylistIntent" else "that mix"\n'
            '            return r.build(f"Sorry, I couldn\'t find {what} in your library.")\n'
            '        if not coll.tracks:\n'
            '            return r.build(f"{coll.title} has no songs I can play.")',
            '        if coll is None:\n'
            '            what = f"a playlist {wanted}" if name == "PlayPlaylistIntent" else "esse mix"\n'
            '            return r.build(f"Desculpe, não encontrei {what} na sua biblioteca.")\n'
            '        if not coll.tracks:\n'
            '            return r.build(f"{coll.title} não tem músicas disponíveis.")',
            1,
        ),
        (
            'return r.build(f"Playing {coll.title}.", directives=[self._play(state, 0)])',
            'return r.build(f"Tocando {coll.title}.", directives=[self._play(state, 0)])',
            1,
        ),
        (
            'return r.build("Sorry, I couldn\'t reach YouTube Music.")',
            'return r.build("Desculpe, não consegui acessar o YouTube Music.")',
            1,
        ),
        (
            'return r.build(f"Added {cur.title} to your liked songs.")',
            'return r.build(f"Adicionada {cur.title} às suas curtidas.")',
            1,
        ),
        (
            'speech = "Stopped, and cleared the queue." if cur is not None else "The queue is empty."',
            'speech = "Parado e fila limpa." if cur is not None else "A fila está vazia."',
            1,
        ),
        (
            '                    "There\'s nothing to resume. Say play, followed by a song, "\n'
            '                    "or pick one on the web player first."',
            '                    "Não há nada para continuar. Diga toca, seguido de uma música, "\n'
            '                    "ou escolha pelo player na web."',
            1,
        ),
        (
            'msg = "That\'s the end of the queue." if forward else "This is the first song."',
            'msg = "Fim da fila." if forward else "Esta já é a primeira música."',
            1,
        ),
        (
            '                return await self._start(\n'
            '                    query,\n'
            '                    state,\n'
            '                    device,\n'
            '                    radio_intro=name == "PlayRadioIntent",\n'
            '                    youtube=on_youtube or name == "PlayYouTubeIntent",\n'
            '                )',
            '                if name == "PlayIntent" and not on_youtube:\n'
            '                    coll_intent = _ptbr_collection(query)\n'
            '                    if coll_intent is not None:\n'
            '                        return await self._start_collection(coll_intent[0], coll_intent[1], state)\n'
            '                return await self._start(\n'
            '                    query,\n'
            '                    state,\n'
            '                    device,\n'
            '                    radio_intro=name == "PlayRadioIntent",\n'
            '                    youtube=on_youtube or name == "PlayYouTubeIntent",\n'
            '                )',
            1,
        ),
        (
            'def _youtube_query(query: str) -> tuple[str, bool]:',
            '_PTBR_LIKED_RE = re.compile(\n'
            '    r"^(?:as\\s+|a\\s+|minhas?\\s+)?(?:m[uú]sicas?\\s+curtidas|curtidas|m[uú]sicas?\\s+favoritas|favoritas)$",\n'
            '    re.IGNORECASE,\n'
            ')\n'
            '_PTBR_PLAYLIST_RE = re.compile(\n'
            '    r"^(?:a\\s+|minha\\s+)?(?:play\\s*list|playlista|lista)(?:\\s+(?:chamada|de|do|da))?\\s+(.+)$",\n'
            '    re.IGNORECASE,\n'
            ')\n'
            '_PTBR_MIX_MAP = {\n'
            '    "supermix": "supermix",\n'
            '    "super mix": "supermix",\n'
            '    "meu supermix": "supermix",\n'
            '    "descobertas": "discover mix",\n'
            '    "discover mix": "discover mix",\n'
            '    "mix descobertas": "discover mix",\n'
            '    "mix de descobertas": "discover mix",\n'
            '    "lancamentos": "new release mix",\n'
            '    "lançamentos": "new release mix",\n'
            '    "novos lancamentos": "new release mix",\n'
            '    "novos lançamentos": "new release mix",\n'
            '    "new release mix": "new release mix",\n'
            '    "replay": "replay mix",\n'
            '    "replay mix": "replay mix",\n'
            '    "mix replay": "replay mix",\n'
            '    "mix 1": "mix 1",\n'
            '    "meu mix 1": "mix 1",\n'
            '    "primeiro mix": "mix 1",\n'
            '    "mix 2": "mix 2",\n'
            '    "meu mix 2": "mix 2",\n'
            '    "segundo mix": "mix 2",\n'
            '    "mix 3": "mix 3",\n'
            '    "meu mix 3": "mix 3",\n'
            '    "terceiro mix": "mix 3",\n'
            '}\n\n\n'
            'def _ptbr_collection(query: str) -> tuple[str, dict[str, Any]] | None:\n'
            '    q = query.strip()\n'
            '    if _PTBR_LIKED_RE.match(q):\n'
            '        return "PlayLikedIntent", {}\n'
            '    m = _PTBR_PLAYLIST_RE.match(q)\n'
            '    if m:\n'
            '        return "PlayPlaylistIntent", {"slots": {"playlist": {"value": m.group(1).strip()}}}\n'
            '    norm = re.sub(r"^(?:o\\s+|meu\\s+)+", "", q.lower()).strip()\n'
            '    if norm in _PTBR_MIX_MAP:\n'
            '        return "PlayMixIntent", {"slots": {"mix": {"value": _PTBR_MIX_MAP[norm]}}}\n'
            '    return None\n\n\n'
            'def _youtube_query(query: str) -> tuple[str, bool]:',
            1,
        ),
        (
            '_ON_YOUTUBE = re.compile(r"\\s*\\b(?:on|from|in|using|via|off)\\s+(?:the\\s+)?you\\s?tube\\.?$", re.I)',
            '_ON_YOUTUBE = re.compile(r"\\s*\\b(?:on|from|in|using|via|off|no|do|da|pelo|via)\\s+(?:the\\s+|o\\s+)?you\\s?tube\\.?$", re.I)',
            1,
        ),
    ],
)
