"""How Isabella says clinical words. Add a line here when a word sounds wrong, then re-record with --force.
Keys are matched as whole words (capitals ignored); values are IPA. ˈ marks the main stress, ˌ a lighter one."""
WORDS = {
 'suzetrigine':'suːzˈɛtɹɪdʒˌiːn', 'journavx':'dʒˈɜːnavˌɛks', 'venlafaxine':'vˌɛnləfˈaksiːn', 'desvenlafaxine':'dˌɛsvɛnləfˈaksiːn',
 'milnacipran':'mɪlnˈasɪpɹˌan', 'levomilnacipran':'lˌiːvəʊmɪlnˈasɪpɹˌan', 'duloxetine':'djuːlˈɒksətˌiːn', 'gabapentin':'ɡˌabəpˈɛntɪn',
 'pregabalin':'pɹɪɡˈabəlɪn', 'capsaicin':'kapsˈeɪsɪn', 'nociceptive':'nˌəʊsɪsˈɛptɪv', 'nociceptor':'nˌəʊsɪsˈɛptə', 'nociceptors':'nˌəʊsɪsˈɛptəz',
 'pronociceptive':'pɹˌəʊnəʊsɪsˈɛptɪv', 'antinociceptive':'ˌantinəʊsɪsˈɛptɪv', 'nociception':'nˌəʊsɪsˈɛpʃən',
 'fibromyalgia':'fˌaɪbɹəʊmaɪˈaldʒə', 'fibro':'fˈaɪbɹəʊ', 'osteoarthritis':'ˌɒstiəʊɑːθɹˈaɪtɪs', 'allodynia':'ˌaləʊdˈɪniə',
 'modafinil':'məʊdˈafɪnˌɪl', 'armodafinil':'ˌɑːməʊdˈafɪnˌɪl', 'atomoxetine':'ˌatəmˈɒksətˌiːn', 'bupropion':'bjuːpɹˈəʊpiɒn',
 'mirtazapine':'mɜːtˈazəpˌiːn', 'naloxone':'nəlˈɒksəʊn', 'clonidine':'klˈɒnɪdˌiːn', 'cyclobenzaprine':'sˌaɪkləʊbˈɛnzəpɹˌiːn', 'cyclobenzapine':'sˌaɪkləʊbˈɛnzəpˌiːn',
 'escitalopram':'ˌɛsɪtˈaləpɹˌam', 'tonmya':'tˈɒnmaɪə', 'benzodiazepines':'bˌɛnzəʊdaɪˈazəpˌiːnz', 'oxybate':'ˈɒksɪbˌeɪt', 'lidocaine':'lˈaɪdəkˌeɪn',
 'raphe':'ɹˈeɪfi', 'dynorphins':'daɪnˈɔːfɪnz', 'enkephalins':'ɛnkˈɛfəlɪnz', 'orbitofrontal':'ˌɔːbɪtəʊfɹˈʌntəl', 'spinobulbar':'spˌaɪnəʊbˈʌlbə',
 'spinothalamic':'spˌaɪnəʊθəlˈamɪk', 'thalamic':'θəlˈamɪk', 'coeruleus':'səɹˈuːliəs', 'periaqueductal':'pˌɛɹiˌakwɪdˈʌktəl', 'glutamate':'ɡlˈuːtəmˌeɪt',
 'norepinephrine':'nˌɔːɹɛpɪnˈɛfɹɪn', 'dopamine':'dˈəʊpəmˌiːn', 'serotonergic':'sˌɛɹətənˈɜːdʒɪk', 'striatum':'stɹaɪˈeɪtəm', 'somatosensory':'sˌəʊmətəʊsˈɛnsəɹi', 'somatic':'səʊmˈatɪk',
 'innocuous':'ɪnˈɒkjuːəs', 'excitotoxic':'ɛksˌaɪtəʊtˈɒksɪk', 'medulla':'mɪdˈʌlə', 'anecdotal':'ˌanɪkdˈəʊtəl', 'endogenous':'ɛndˈɒdʒənəs',
 'gaba':'ɡˈabə', 'nsaids':'ˈɛnsˌɛdz', 'mew':'mjˈuː', 'ouch':'ˈaʊtʃ',
}
LETTERS = dict(A='eɪ',B='biː',C='siː',D='diː',E='iː',F='ɛf',G='dʒiː',H='eɪtʃ',I='aɪ',J='dʒeɪ',K='keɪ',L='ɛl',M='ɛm',N='ɛn',O='əʊ',P='piː',Q='kjuː',R='ɑː',S='ɛs',T='tiː',U='juː',V='viː',W='dˈʌbəljuː',X='ɛks',Y='waɪ',Z='zɛd')
SAY_AS_WORD = {'NET'}          # initials said as a word go here
PART = {'NaV1.8': 'nˈav wˈɒn pɔɪnt ˈeɪt'}
