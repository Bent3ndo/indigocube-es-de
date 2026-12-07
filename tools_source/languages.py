"""Theme text in every language ES-DE supports. en_US is the default (ES-DE requires it when a theme offers
languages); en_GB uses the same English. Translations are Indigo Cube's own and are best checked by native speakers.
"""
KEYS = ['choose', 'gameplay', 'begin', 'system', 'games', 'maker', 'year', 'type', 'media', 'unknown',
        'allgames', 'favorites', 'lastplayed', 'collections']

T = {
    'en_US': ['Choose a system.', 'Game Play', 'Press A to begin!', 'System', 'Games', 'Maker', 'Year', 'Type', 'Media', 'Unknown'],
    'de_DE': ['Wähle ein System.', 'Spielen', 'Drücke A zum Starten!', 'System', 'Spiele', 'Hersteller', 'Jahr', 'Typ', 'Medium', 'Unbekannt'],
    'fr_FR': ['Choisissez un système.', 'Jouer', 'Appuyez sur A pour commencer !', 'Système', 'Jeux', 'Fabricant', 'Année', 'Type', 'Support', 'Inconnu'],
    'es_ES': ['Elige un sistema.', 'Jugar', '¡Pulsa A para empezar!', 'Sistema', 'Juegos', 'Fabricante', 'Año', 'Tipo', 'Soporte', 'Desconocido'],
    'it_IT': ['Scegli un sistema.', 'Gioca', 'Premi A per iniziare!', 'Sistema', 'Giochi', 'Produttore', 'Anno', 'Tipo', 'Supporto', 'Sconosciuto'],
    'nl_NL': ['Kies een systeem.', 'Spelen', 'Druk op A om te beginnen!', 'Systeem', 'Games', 'Fabrikant', 'Jaar', 'Type', 'Medium', 'Onbekend'],
    'pt_PT': ['Escolhe um sistema.', 'Jogar', 'Prime A para começar!', 'Sistema', 'Jogos', 'Fabricante', 'Ano', 'Tipo', 'Suporte', 'Desconhecido'],
    'pt_BR': ['Escolha um sistema.', 'Jogar', 'Aperte A para começar!', 'Sistema', 'Jogos', 'Fabricante', 'Ano', 'Tipo', 'Mídia', 'Desconhecido'],
    'ca_ES': ['Tria un sistema.', 'Jugar', 'Prem A per començar!', 'Sistema', 'Jocs', 'Fabricant', 'Any', 'Tipus', 'Suport', 'Desconegut'],
    'sv_SE': ['Välj ett system.', 'Spela', 'Tryck på A för att börja!', 'System', 'Spel', 'Tillverkare', 'År', 'Typ', 'Media', 'Okänd'],
    'pl_PL': ['Wybierz system.', 'Graj', 'Naciśnij A, aby zacząć!', 'System', 'Gry', 'Producent', 'Rok', 'Typ', 'Nośnik', 'Nieznany'],
    'cs_CZ': ['Vyber systém.', 'Hrát', 'Stiskni A pro začátek!', 'Systém', 'Hry', 'Výrobce', 'Rok', 'Typ', 'Médium', 'Neznámé'],
    'ro_RO': ['Alege un sistem.', 'Joacă', 'Apasă A pentru a începe!', 'Sistem', 'Jocuri', 'Producător', 'An', 'Tip', 'Suport', 'Necunoscut'],
    'hr_HR': ['Odaberi sustav.', 'Igraj', 'Pritisni A za početak!', 'Sustav', 'Igre', 'Proizvođač', 'Godina', 'Vrsta', 'Medij', 'Nepoznato'],
    'bs_BA': ['Odaberi sistem.', 'Igraj', 'Pritisni A za početak!', 'Sistem', 'Igre', 'Proizvođač', 'Godina', 'Vrsta', 'Medij', 'Nepoznato'],
    'sr_RS': ['Изабери систем.', 'Играј', 'Притисни A за почетак!', 'Систем', 'Игре', 'Произвођач', 'Година', 'Врста', 'Медиј', 'Непознато'],
    'ru_RU': ['Выберите систему.', 'Играть', 'Нажмите A, чтобы начать!', 'Система', 'Игры', 'Производитель', 'Год', 'Тип', 'Носитель', 'Неизвестно'],
    'vi_VN': ['Chọn một hệ máy.', 'Chơi game', 'Nhấn A để bắt đầu!', 'Hệ máy', 'Trò chơi', 'Nhà sản xuất', 'Năm', 'Loại', 'Phương tiện', 'Không rõ'],
    'ar_SA': ['اختر نظامًا.', 'اللعب', 'اضغط A للبدء!', 'النظام', 'الألعاب', 'الشركة المصنّعة', 'السنة', 'النوع', 'الوسائط', 'غير معروف'],
    'ja_JP': ['システムを選んでください', 'ゲームプレイ', 'Aボタンでスタート!', 'システム', 'ゲーム', 'メーカー', '発売年', 'タイプ', 'メディア', '不明'],
    'ko_KR': ['시스템을 선택하세요.', '게임 플레이', 'A 버튼을 눌러 시작!', '시스템', '게임', '제조사', '연도', '유형', '매체', '알 수 없음'],
    'zh_CN': ['选择一个系统。', '游戏', '按 A 开始！', '系统', '游戏', '制造商', '年份', '类型', '媒介', '未知'],
    'zh_TW': ['選擇一個系統。', '遊戲', '按 A 開始！', '系統', '遊戲', '製造商', '年份', '類型', '媒體', '未知'],
}
C = {'en_US': ['All Games', 'Favourites', 'Last Played', 'Collections'], 'de_DE': ['Alle Spiele', 'Favoriten', 'Zuletzt gespielt', 'Sammlungen'], 'fr_FR': ['Tous les jeux', 'Favoris', 'Joués récemment', 'Collections'], 'es_ES': ['Todos los juegos', 'Favoritos', 'Jugados recientemente', 'Colecciones'], 'it_IT': ['Tutti i giochi', 'Preferiti', 'Giocati di recente', 'Collezioni'], 'nl_NL': ['Alle games', 'Favorieten', 'Laatst gespeeld', 'Collecties'], 'pt_PT': ['Todos os jogos', 'Favoritos', 'Jogados recentemente', 'Coleções'], 'pt_BR': ['Todos os jogos', 'Favoritos', 'Jogados recentemente', 'Coleções'], 'ca_ES': ['Tots els jocs', 'Preferits', 'Jugats recentment', 'Col·leccions'], 'sv_SE': ['Alla spel', 'Favoriter', 'Senast spelade', 'Samlingar'], 'pl_PL': ['Wszystkie gry', 'Ulubione', 'Ostatnio grane', 'Kolekcje'], 'cs_CZ': ['Všechny hry', 'Oblíbené', 'Naposledy hrané', 'Kolekce'], 'ro_RO': ['Toate jocurile', 'Favorite', 'Jucate recent', 'Colecții'], 'hr_HR': ['Sve igre', 'Favoriti', 'Nedavno igrano', 'Kolekcije'], 'bs_BA': ['Sve igre', 'Favoriti', 'Nedavno igrano', 'Kolekcije'], 'sr_RS': ['Све игре', 'Омиљене', 'Недавно игране', 'Колекције'], 'ru_RU': ['Все игры', 'Избранное', 'Недавние', 'Коллекции'], 'vi_VN': ['Tất cả trò chơi', 'Yêu thích', 'Chơi gần đây', 'Bộ sưu tập'], 'ar_SA': ['كل الألعاب', 'المفضلة', 'لُعبت مؤخرًا', 'المجموعات'], 'ja_JP': ['すべてのゲーム', 'お気に入り', '最近プレイ', 'コレクション'], 'ko_KR': ['모든 게임', '즐겨찾기', '최근 플레이', '컬렉션'], 'zh_CN': ['全部游戏', '收藏', '最近游玩', '合集'], 'zh_TW': ['全部遊戲', '我的最愛', '最近遊玩', '合輯']}
for _k in T:
    T[_k] = T[_k] + C[_k]
ORDER = ['en_US', 'en_GB'] + [k for k in T if k != 'en_US']


def var(key):
    return '${lang' + key.capitalize() + '}'


def languages_xml():
    from xml.sax.saxutils import escape
    o = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<!-- On-screen text in every language ES-DE supports. Defaults are English (en_US, en_GB). -->', '<theme>',
         '    <variables>']
    o += [f'        <lang{k.capitalize()}>{escape(v)}</lang{k.capitalize()}>' for k, v in zip(KEYS, T['en_US'])]
    o.append('    </variables>')
    for lang in ORDER[2:]:
        o.append(f'    <language name="{lang}">\n        <variables>')
        o += [f'            <lang{k.capitalize()}>{escape(v)}</lang{k.capitalize()}>' for k, v in zip(KEYS, T[lang])]
        o.append('        </variables>\n    </language>')
    o.append('</theme>')
    return '\n'.join(o) + '\n'
