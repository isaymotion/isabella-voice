"""How Isabella says names and terms in the Personality app (own list: other apps' lists cannot change it).
Fix a word: correct or add it below, delete the affected clips, record again. Keys are whole words, capitals ignored; values are IPA (ˈ main stress).
SENSE runs first on the text: words with two pronunciations, years, initials."""
import re, sys, pathlib, importlib.util
_s = importlib.util.spec_from_file_location('stahl_words', pathlib.Path(__file__).resolve().parent / 'words_base.py')
_b = importlib.util.module_from_spec(_s); _s.loader.exec_module(_b)
WORDS, LETTERS = dict(_b.WORDS), dict(_b.LETTERS)
SAY_AS_WORD = {'REM', 'CAPS', 'NEO', 'HOPE', 'WISDOM', 'LOWER', 'HIGHER', 'SHAPE', 'AND', 'BORI', 'MAP'}   # said as words, not letter by letter
PART = {}

# Theorists and other people
WORDS.update({
 'allport':'ˈɔːlpɔːt', 'horney':'hˈɔːnaɪ', 'horneyian':'hɔːnˈaɪən', 'mischel':'mɪʃˈɛl', 'kleinian':'klˈaɪniən', 'bandura':'bandˈʊəɹə', 'mccrae':'məkɹˈeɪ', 'adlerian':'adlˈɪəɹiən',
 'erich':'ˈɛɹɪk', 'kierkegaard':'kˈɪəkəɡˌɑːd', 'binswanger':'bˈɪnsvaŋə', 'ferenczi':'fəɹˈɛntsi', 'sándor':'ʃˈɑːndɔː', 'breuer':'bɹˈɔɪə', 'bleuler':'blˈɔɪlə', 'buber':'bˈuːbə', 'camus':'kamˈuː',
 'sartre':'sˈɑːtɹə', 'charcot':'ʃˈɑːkəʊ', 'goethe':'ɡˈɜːtə', 'csikszentmihalyi':'tʃˈiːksɛntmiːhˌaɪ', 'cezanne':'seɪzˈan', 'salome':'səlˈəʊmeɪ', 'salomé':'səlˈəʊmeɪ', 'rorschach':'ɹˈɔːʃɑːk',
 'vaihinger':'fˈaɪhɪŋə', 'preiswerk':'pɹˈaɪsvɛək', 'spielrein':'ʃpˈiːlɹaɪn', 'strachey':'stɹˈeɪtʃi', 'stekel':'ʃtˈeɪkəl', 'frieda':'fɹˈiːdə', 'friedrich':'fɹˈiːdɹɪx', 'wertheimer':'vˈɛəthaɪmə',
 'köhler':'kˈɜːlə', 'kröner':'kɹˈɜːnə', 'koch':'kˈɒx', 'hochreich':'hˈɒxɹaɪx', 'haidt':'hˈaɪt', 'kohut':'kˈəʊhʊt', 'cacioppo':'kətʃˈəʊpəʊ', 'bargh':'bˈɑːdʒ', 'damasio':'dəmˈɑːsiˌəʊ', 'gailliot':'ɡˈeɪliəʊ',
 'gebauer':'ɡˈeɪbaʊə', 'gendlin':'ɡˈɛndlɪn', 'ghiselin':'ɡˈɪsəlɪn', 'gjerde':'jˈɛədə', 'gough':'ɡˈɒf', 'graepel':'ɡɹˈeɪpəl', 'grøntved':'ɡɹˈɜːntvɛd', 'guillamon':'ɡˈiːjamˌɒn', 'hirschberger':'hˈɜːʃbɜːɡə',
 'hunsberger':'hˈʌnsbɜːɡə', 'ilse':'ˈɪlsə', 'israelashvili':'ˌɪzɹeɪˌɛlaʃvˈiːli', 'ivcevic':'ˈɪvtʃəvɪtʃ', 'jarlstrom':'jˈɑːlstɹɒm', 'jaspers':'jˈaspəz', 'josef':'jˈəʊzɛf', 'jurgen':'jˈɜːɡən', 'kahane':'kəhˈɑːnə',
 'kilby':'kˈɪlbi', 'korczak':'kˈɔːtʃak', 'krause':'kɹˈaʊzə', 'kreukels':'kɹˈɜːkəlz', 'kumari':'kʊmˈɑːɹi', 'leda':'lˈiːdə', 'liau':'ljˈaʊ', 'libussa':'lɪbˈuːsə', 'macdonald':'məkdˈɒnəld', 'maccoby':'mˈakəbi',
 'maio':'mˈaɪəʊ', 'marquis':'mˈɑːkwɪs', 'marusic':'mɑːɹˈuːʃɪtʃ', 'maticek':'mˈatɪtʃɛk', 'matisse':'matˈiːs', 'melitta':'məlˈɪtə', 'menninger':'mˈɛnɪŋə', 'meyer':'mˈaɪə', 'mikulincer':'mˌɪkʊlˈɪnsə',
 'mincic':'mˈɪntʃɪtʃ', 'munro':'mʌnɹˈəʊ', 'mueller':'mˈʊlə', 'murray':'mˈʌɹi', 'narcissus':'nɑːsˈɪsəs', 'nevo':'nˈɛvəʊ', 'neyer':'nˈaɪə', 'nolte':'nˈɒltə', 'oers':'ˈuːəs', 'olweus':'ɒlvˈeɪəs', 'paulo':'pˈaʊləʊ',
 'pyszczynski':'pɪʃtʃˈɪnski', 'pozzoli':'pɒtsˈəʊli', 'quayle':'kwˈeɪl', 'raikhel':'ɹˈaɪkəl', 'raissa':'ɹaɪˈiːsə', 'ramachandran':'ɹˌɑːmətʃˈʌndɹən', 'rahimi':'ɹəhˈiːmi', 'reimer':'ɹˈaɪmə', 'reiss':'ɹˈaɪs',
 'reitler':'ɹˈaɪtlə', 'reizes':'ɹˈaɪzɪz', 'roets':'ɹˈuːts', 'rohrer':'ɹˈɔːɹə', 'rosa':'ɹˈəʊzə', 'schimel':'ʃˈɪməl', 'schoenberger':'ʃˈɜːnbɜːɡə', 'scholl':'ʃˈɒl', 'schuett':'ʃˈuːt', 'seay':'sˈeɪ', 'shi':'ʃˈiː',
 'slutske':'slˈʌtski', 'solms':'sˈɒlmz', 'staub':'stˈaʊb', 'suh':'sˈuː', 'subrahmanyam':'sˌʊbɹəmˈanjəm', 'søren':'sˈɜːɹən', 'taormina':'tˌaʊəmˈiːnə', 'tauber':'tˈaʊbə', 'thomaes':'tˈəʊmɑːs',
 'tregenza':'tɹɪdʒˈɛnzə', 'vainio':'vˈaɪniəʊ', 'valkealahti':'vˈalkeɪəlˌɑːti', 'viechtbauer':'fˈiːxtbaʊə', 'vilayanur':'vɪlˈaɪənʊə', 'vinci':'vˈɪntʃi', 'wilhelm':'vˈɪlhɛlm', 'wolpe':'wˈɒlpi', 'wonderlic':'wˈʌndəlɪk',
 'woodrow':'wˈʊdɹəʊ', 'ziolkowski':'zɪəlkˈɒfski', 'daukantaitė':'dˌaʊkantˈaɪteɪ', 'danielsen':'dˈanjəlsən', 'davidovitz':'dəvˈɪdəvɪts', 'dieterich':'dˈiːtəɹɪx', 'dingemanse':'dˈɪŋəmˌansə', 'dipietro':'dˌiːpiˈɛtɹəʊ',
 'ebbe':'ˈɛbə', 'eduard':'ˈɛdwɑːd', 'eleanor':'ˈɛlɪnə', 'grossarth':'ɡɹˈɒsɑːt', 'gudjonsson':'ɡˈʊdʒɒnsən', 'hosea':'həʊzˈeɪə', 'clothilda':'kləʊtˈɪldə', 'copernicus':'kəpˈɜːnɪkəs', 'cornelis':'kɔːnˈeɪlɪs',
 'corr':'kˈɔː', 'cosmides':'kɒzmˈiːdiz', 'beauducel':'bˈəʊdjuːsˌɛl', 'bettelheim':'bˈɛtəlhaɪm', 'bachofen':'bˈaxəʊfən', 'arne':'ˈɑːnə', 'amalie':'amˈɑːliə', 'ansbacher':'ˈanzbakə', 'blos':'blˈɒs', 'bukobza':'bʊkˈɒbzə',
 'burrhus':'bˈʌɹəs', 'ayduk':'ˈaɪdʊk', 'heijer':'hˈaɪə', 'sulloway':'sˈʌləweɪ', 'zahavi':'zəhˈɑːvi', 'lukaszewski':'lˌuːkəʃˈɛfski', 'theodor':'θˈiːədɔː', 'sade':'sˈɑːd', 'raissa':'ɹaɪˈiːsə',
 'zhanay':'ʒanˈeɪ', 'zhonn':'ʒˈɒn',
})
# Places, groups and German terms
WORDS.update({
 'burghölzli':'bˈʊəkhˌɜːltsli', 'küsnacht':'kˈuːsnaxt', 'kesswil':'kˈɛsvɪl', 'zürich':'zjˈʊəɹɪk', 'freiberg':'fɹˈaɪbɜːɡ', 'freiburg':'fɹˈaɪbɜːɡ', 'berggasse':'bˈɛəkɡˌasə', 'rudolfsheim':'ɹˈuːdɒlfshaɪm', 'saloniki':'sˌalənˈiːki',
 'brandeis':'bɹˈandaɪs', 'rutgers':'ɹˈʌtɡəz', 'muralto':'mʊɹˈaltəʊ', 'chiconcuac':'tʃɪkˈɒŋkwak', 'cooperage':'kˈuːpəɹɪdʒ', 'tsimane':'tʃɪmˈɑːneɪ', 'yurok':'jˈʊəɹɒk', 'azucar':'azˈuːkɑː', 'talmudic':'talmˈʊdɪk',
 'dasein':'dˈɑːzaɪn', 'umwelt':'ˈʊmvɛlt', 'mitwelt':'mˈɪtvɛlt', 'eigenwelt':'ˈaɪɡənvɛlt', 'gemeinschaftsgefühl':'ɡəmˈaɪnʃaftsɡəfˌuːl', 'geisteswissenschaft':'ɡˈaɪstəsvˌɪsənʃaft', 'naturwissenschaft':'natˈʊəvˌɪsənʃaft',
 'fehlleistung':'fˈeɪlˌaɪstʊŋ', 'trieb':'tɹˈiːb', 'ich':'ˈɪx', 'über':'ˈuːbə', 'thanatos':'θˈanətɒs', 'eros':'ˈɪəɹɒs', 'agape':'ˈaɡəpeɪ', 'caritas':'kˈaɹɪtas', 'satyagraha':'sˌʌtjəɡɹˈʌhə',
})
# Terms
WORDS.update({
 'id':'ˈɪd', 'neuroses':'njʊəɹˈəʊsiːz', 'psychoses':'saɪkˈəʊsiːz', 'parapraxes':'pˌaɹəpɹˈaksiːz', 'hypochondriasis':'hˌaɪpəʊkɒndɹˈaɪəsɪs', 'phylogenetic':'fˌaɪləʊdʒənˈɛtɪk', 'phylogenetically':'fˌaɪləʊdʒənˈɛtɪkli',
 'phylogeny':'faɪlˈɒdʒəni', 'psychopathy':'saɪkˈɒpəθi', 'psychoticism':'saɪkˈɒtɪsˌɪzəm', 'proprium':'pɹˈəʊpɹiəm', 'propriate':'pɹˈəʊpɹiət', 'nonpropriate':'nˌɒnpɹˈəʊpɹiət', 'psychosocial':'sˌaɪkəʊsˈəʊʃəl',
 'biopsychosocial':'bˌaɪəʊsˌaɪkəʊsˈəʊʃəl', 'prosocial':'pɹˌəʊsˈəʊʃəl', 'prosociality':'pɹˌəʊsəʊʃiˈalɪti', 'promasculine':'pɹˌəʊmˈaskjʊlɪn', 'purposive':'pˈɜːpəsɪv', 'conative':'kˈɒnətɪv', 'anality':'eɪnˈalɪti',
 'psychobiographer':'sˌaɪkəʊbaɪˈɒɡɹəfə', 'psychobiography':'sˌaɪkəʊbaɪˈɒɡɹəfi', 'psychobiographical':'sˌaɪkəʊbaɪəɡɹˈafɪkəl', 'perseverates':'pəsˈɛvəɹeɪts', 'perseveration':'pəsˌɛvəɹˈeɪʃən', 'perseverative':'pəsˈɛvəɹətɪv',
 'laterborn':'lˈeɪtəbɔːn', 'laterborns':'lˈeɪtəbɔːnz', 'innie':'ˈɪni', 'outie':'ˈaʊti', 'idiosyncrasies':'ˌɪdiəʊsˈɪŋkɹəsiz', 'courageously':'kəɹˈeɪdʒəsli', 'preliterate':'pɹiːlˈɪtəɹət', 'preverbal':'pɹiːvˈɜːbəl', 'prehuman':'pɹiːhjˈuːmən',
 'preteens':'pɹˈiːtiːnz', 'preobjects':'pɹˈiːˌɒbdʒɛkts', 'preselected':'pɹˌiːsɪlˈɛktɪd', 'preordained':'pɹˌiːɔːdˈeɪnd', 'reawakens':'ɹˌiːəwˈeɪkənz', 'reshaped':'ɹiːʃˈeɪpt', 'retold':'ɹiːtˈəʊld', 'remarry':'ɹiːmˈaɹi', 'reframe':'ɹiːfɹˈeɪm',
 'reframing':'ɹiːfɹˈeɪmɪŋ', 'reformulated':'ɹiːfˈɔːmjʊleɪtɪd', 'reprioritize':'ɹˌiːpɹaɪˈɒɹɪtaɪz', 'reproducible':'ɹˌiːpɹədjˈuːsɪbəl', 'resacralize':'ɹiːsˈakɹəlaɪz', 'resacralization':'ɹiːsˌakɹəlaɪzˈeɪʃən', 'desacralized':'diːsˈakɹəlaɪzd',
 'desacralization':'diːsˌakɹəlaɪzˈeɪʃən', 'retest':'ɹˈiːtɛst', 'rephrased':'ɹiːfɹˈeɪzd', 'reselected':'ɹˌiːsɪlˈɛktɪd', 'referent':'ɹˈɛfəɹənt', 'satisfiers':'sˈatɪsfˌaɪəz', 'transference':'tɹˈansfəɹəns',
 'countertransference':'kˌaʊntətɹˈansfəɹəns', 'occipital':'ɒksˈɪpɪtəl', 'amygdalae':'əmˈɪɡdəliː', 'subscales':'sˈʌbskeɪlz', 'unimodal':'jˌuːnɪmˈəʊdəl', 'bimodal':'bˌaɪmˈəʊdəl', 'adoptees':'ədɒptˈiːz', 'basal':'bˈeɪzəl',
 'existential':'ˌɛɡzɪstˈɛnʃəl', 'existentialism':'ˌɛɡzɪstˈɛnʃəlˌɪzəm', 'existentialist':'ˌɛɡzɪstˈɛnʃəlɪst', 'ingroup':'ˈɪnɡɹuːp', 'outgroup':'ˈaʊtɡɹuːp', 'outgroups':'ˈaʊtɡɹuːps', 'outgrowth':'ˈaʊtɡɹəʊθ',
 'senility':'sənˈɪlɪti', 'seances':'sˈeɪɒnsɪz', 'warmongers':'wˈɔːmˌʌŋɡəz', 'masquerades':'mˌaskəɹˈeɪdz', 'homogenized':'həmˈɒdʒənaɪzd', 'apperception':'ˌapəsˈɛpʃən', 'mandala':'mˈandələ', 'mandalas':'mˈandələz',
 'es':'ˈɛs', 'ayy':'ˈeɪ', 'redd':'ɹˈɛd', 'livv':'lˈɪv', 'lyve':'lˈaɪv', 'livvs':'lˈɪvz', 'cloze':'klˈəʊz', 'yooz':'jˈuːz', 'yoose':'jˈuːs', 'affekt':'ˈafɛkt',
})
# Year words: 1933 is "nineteen thirty-three", the 1950s "the nineteen fifties", 1905 "nineteen oh five"
_T = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
_D = '- - twenty thirty forty fifty sixty seventy eighty ninety'.split()
def _two(n): return _T[n] if n < 20 else _D[n // 10] + ('-' + _T[n % 10] if n % 10 else '')
def _year(m):
    y, tail = int(m.group(1)), m.group(2); a, b = divmod(y, 100)
    if tail == 's': return (_two(a) + ' ' + (_two(b)[:-1] + 'ies' if b >= 20 else 'hundreds' if b == 0 else _two(b) + 's')) if y % 1000 else 'two thousands'
    w = 'two thousand' + (' and ' + _T[b] if b else '') if 2000 <= y < 2010 else _two(a) + (' hundred' if b == 0 else ' oh ' + _T[b] if b < 10 else ' ' + _two(b))
    return w + (' ' + tail if tail else '')
def _dec(m): return ' point ' + ' '.join(_T[int(c)] for c in m.group(1))
_NOUN = r"(?:the|of|full|exclusive|heavy|scientific|creative|substance|Internet|media|later|drug|popular|extreme|a|in|its|their|his|her|with|parent’s)"
SENSE = [
 (r'\blater use it\b', 'later yooz it'),
 (r'\bJean-(?=Martin|Paul)', 'Zhonn '), (r'\bPierre Janet\b', 'Pierre Zhanay'), (r'\bJanet(?= in Paris|;)', 'Zhanay'),
 (r'\bU\.S\.', 'US'), (r'\b([A-Z])\. ?(?=[A-Z]\. )', r'\1 '), (r'(?<=[A-Z] )([A-Z])\. (?=[A-Z][a-z])', r'\1 '), (r'(?<=[a-z] )([A-Z])\. (?=[A-Z][a-z]+)(?![A-Z][a-z]+ [a-z]+s\b)', r'\1 '),
 (r'\bJr\.', 'Junior'), (r'\bSr\.', 'Senior'), (r'\bDr\. ', 'Doctor '), (r'\bMr\. ', 'Mister '), (r'\bSt\. (?=[A-Z])', 'Saint '), (r'\b[Nn]o\. (?=\d)', 'number '), (r'\bet al\.', 'and colleagues'), (r'\byrs\b', 'years'),
 (r'\bWWI\b', 'World War One'), (r'\bWorld War II\b', 'World War Two'), (r'\bWorld War I\b', 'World War One'), (r'\bType IV\b', 'Type 4'), (r'\bType III\b', 'Type 3'), (r'\bType II\b', 'Type 2'), (r'\bType I\b', 'Type 1'),
 (r'GRA_ _', 'G, R, A, blank, blank'), (r'\(E′, E prime\)', '(E prime)'), (r'\$(\d+) million', r'\1 million dollars'), (r'\$(\d+)', r'\1 dollars'), (r'(\d)°', r'\1 degrees'),
 (r'\b(1[5-9]\d\d|20[0-2]\d)(s|[a-d])?(?!\d|,\d|\.\d)', _year), (r'\bA(?= and C\b)|(?<=[ENOC], )A\b|\bA(?=, [ENOC]\b)|(?<=\b[ENOC] and )A\b|^A(?=:)', 'Ayy'), (r'(?<!\d)\.(\d+)', _dec), (r'−(?=[\d ])', ' minus '), (r'(?<=[MW])−', ' minus'), (r'(?<=[MW])\+', ' plus'),
 (r'\b(\d+|3) × (3|8) grid', r'\1 by \2 grid'), (r'\s*÷\s*', ' divided by '), (r'\s*≠\s*', ' is not '), (r'\s*⇄\s*', ' and '), (r'\s*←\s*', ' comes from the '), (r'the outer world', 'the outer world'), (r'\s&\s', ' and '), (r'\s*·\s*', '; '),
 (r'\b(been|avoidant|anxious|later|year|partner|Paris|Adler|He|he|and|parents often|As May|as May|psychologists|dealer) read(?= (?:as|it|Freud|about|less|more|that|the child|both|some|avidly|biographies|her|each)\b)', r'\1 redd'), (r'\bhaving read\b', 'having redd'), (r'\bparents often redd\b', 'parents often read'), (r'\bcan be read\b', 'can be redd'), (r'^read as\b', 'redd as'),
 (r'\b(a|or|watch|watched a|modeling:) live(?= (?:pigeon|demonstration|model|or|models)\b)', r'\1 lyve'), (r'\blive(?!d)\b', 'livv'), (r'\b(who|and|everyone) lives\b', r'\1 livvs'),
 (r'\b(and|[Rr]eactive:|authors|split|then) close(?= (?:the|by|imitation))', r'\1 cloze'), (r'\bcloses\b', 'clozes'),
 (r'(?<=\b)(' + _NOUN + r'(?: and)?) use\b', r'\1 yoose'), (r'\b[Uu]se(?= (?:of|and exploitation|people make|matters)\b)', 'yoose'), (r'\b[Uu]se\b', 'yooz'),
 (r'\b(of|with the|reversed|negative|positive|cognition,) affect\b', r'\1 affekt'), (r'\bAffect (?=influences|is)', 'Affekt '),
]
