import json
import unittest
from io import BytesIO
from unittest.mock import patch
import reel
import writer

class ReelTests(unittest.TestCase):
    def test_timeline(self):
        p=reel.draft('Python automation')
        reel.validate(p)
        self.assertIn('Python automation',reel.captions(p))
        self.assertEqual(reel.captions(p).count('-->'),6)
        self.assertIn('00:00:30,000',reel.captions(p))
        p['scenes'][2]['start']=11
        self.assertRaises(ValueError,reel.validate,p)

    def test_bounds(self):
        self.assertRaises(ValueError,reel.draft,'   ')
        p=reel.draft('Speech recognition')
        p['scenes'][0]['line']='x'*91
        self.assertRaises(ValueError,reel.validate,p)

    def test_preview(self):
        scene=reel.draft('Voice models')['scenes'][0]
        style=json.loads(reel.STYLE.read_text())
        self.assertEqual(reel.frame(scene,0,.4,style,360).size,(360,640))

    def test_local_model_parser(self):
        reply=json.dumps({'response':json.dumps(reel.draft('Python'))}).encode()
        with patch('urllib.request.urlopen',return_value=BytesIO(reply)):
            rows=writer.generate('Python','test')
        reel.validate({'scenes':rows})
        self.assertEqual(rows[-1]['end'],30)
