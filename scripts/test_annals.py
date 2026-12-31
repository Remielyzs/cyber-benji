import unittest
from annals import collection, COUNTER, book_html, succession_label
from build_benji_card import TYPES, LORE, flip_html, front_html


class TestAnnals(unittest.TestCase):
    def test_one_original_story_each(self):
        _, _, tales = collection()
        self.assertEqual(list(tales), list(LORE))
        self.assertEqual(len({text for _, text in tales.values()}), 22)
        self.assertEqual(len({caption for caption, _ in tales.values()}), 22)
        book = book_html(LORE)
        for t in TYPES:
            name = t['title']
            self.assertNotEqual(COUNTER[name], name)
            self.assertEqual(COUNTER[COUNTER[name]], name)
            self.assertEqual(book.count('id="'+t['key']+'"'), 1)
            self.assertIn(tales[name][0], book)

    def test_public_type_profiles(self):
        from build_benji_card import PROFILES, ROOT
        prompt=(ROOT/'prompts/web-chat.md').read_text(encoding='utf8')
        self.assertEqual(len({p[0] for p in PROFILES.values()}),22)
        for t in TYPES:
            name=t['title']
            alias,honor,body,share,tags=PROFILES[name]
            self.assertEqual(len(tags.split()),3)
            self.assertIn('|'.join([name,*PROFILES[name]]),prompt)
            self.assertIn(alias,front_html(t))
            flip=flip_html(t)
            for part in [alias,honor,body,share,*tags.split()]: self.assertIn(part,flip)
            self.assertEqual(flip,flip_html(dict(t,desc='PRIVATE',honor='PRIVATE',alias='PRIVATE')))

    def test_elected_reigns_do_not_reorder_cards(self):
        _, opening, reigns = collection(True)
        self.assertIn('过半',opening)
        self.assertEqual(set(reigns),set(LORE))
        self.assertEqual(list(reigns)[:2],['蛙太祖','蛙太宗'])
        self.assertEqual(list(LORE)[0],'蛙太宗')
        book=book_html(LORE,reigns=True)
        for i,name in enumerate(reigns):
            label=succession_label(name)
            self.assertIn(f'第 {i+1} 任',label)
            if i: self.assertIn('受印于'+list(reigns)[i-1],label)
            if i+1<len(reigns): self.assertIn('让印于'+list(reigns)[i+1],label)
            self.assertIn(reigns[name][0],book)
            self.assertNotRegex(reigns[name][1],r'父皇|太子|皇子|世袭|父子|皇兄|皇弟')

    def test_public_fiction_is_independent_of_private_data(self):
        _, _, tales = collection(True)
        for t in TYPES:
            v = {'key': t['key']}
            poisoned = dict(v, desc='SECRET', axis_notes='SECRET', story='SECRET', history='SECRET', title='SECRET')
            self.assertEqual(flip_html(v), flip_html(poisoned))
            self.assertEqual(front_html(v), front_html(poisoned))
            self.assertIn(tales[t['title']][0], flip_html(v))
            self.assertIn('<details class="tale" id="tale">',flip_html(v))
            self.assertNotIn('id="tale"', front_html(v))
            self.assertNotIn(tales[t['title']][0], front_html(v))


if __name__ == '__main__':
    unittest.main()
