import unittest
import json
from app import app

class TestInterviewApp(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_full_flow(self):
        # 1. Start Interview
        response = self.app.post('/start_interview', 
                                 data=json.dumps({'job_field': 'Python Developer'}),
                                 content_type='application/json')
        self.assertEqual(response.status_code, 200)
        self.assertIn('first_message', response.get_json())
        
        # 2. Send Intro
        response = self.app.post('/chat', 
                                 data=json.dumps({'message': 'I am a software engineer with 5 years experience.'}),
                                 content_type='application/json')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        
        # 3. Answer Questions Loop
        # We expect multiple questions (10), so we loop until we hit 'end'
        loop_limit = 20 # Safety break
        counter = 0
        
        while data.get('next_step') == 'question' and counter < loop_limit:
            response = self.app.post('/chat', 
                                     data=json.dumps({'message': 'This is a test answer to proceed.'}),
                                     content_type='application/json')
            self.assertEqual(response.status_code, 200)
            data = response.get_json()
            counter += 1
        
        # Should be at end now
        self.assertEqual(data['next_step'], 'end')
        self.assertIn('results', data)
        self.assertIn('score', data['results'])

if __name__ == '__main__':
    unittest.main()
