import unittest
import requests
from unittest.mock import patch, MagicMock
from src.open_plantbook_api import OpenPlantbookAPIClient

class TestAPIClient(unittest.TestCase):
    def setUp(self):
        self.api = OpenPlantbookAPIClient()

    @patch('requests.post')
    def test_authenticate(self, mock_post):
        # Mocking auth response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'access_token': 'fake-token-123'
        }
        mock_post.return_value = mock_response

        self.api.client_id = "test-id"
        self.api.client_secret = "test-secret"
        self.api.authenticate()
        
        self.assertEqual(self.api.token, 'fake-token-123')
        mock_post.assert_called_once()

    @patch('requests.get')
    @patch('requests.post')
    def test_search_with_auth(self, mock_post, mock_get):
        # Mocking auth
        mock_auth_res = MagicMock()
        mock_auth_res.status_code = 200
        mock_auth_res.json.return_value = {'access_token': 'token-456'}
        mock_post.return_value = mock_auth_res

        # Mocking search
        mock_search_res = MagicMock()
        mock_search_res.status_code = 200
        mock_search_res.json.return_value = {'results': []}
        mock_get.return_value = mock_search_res

        self.api.client_id = "id"
        self.api.client_secret = "secret"
        
        self.api.search("test")
        
        # Verify auth was called because token was None
        mock_post.assert_called_once()
        # Verify search was called with bearer token
        args, kwargs = mock_get.call_args
        self.assertEqual(kwargs['headers']['Authorization'], 'Bearer token-456')

    @patch('requests.get')
    def test_search(self, mock_get):
        # Mocking search response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'results': [
                {'pid': 'monstera-deliciosa', 'display_pid': 'Monstera deliciosa'},
                {'pid': 'monstera-adansonii', 'display_pid': 'Monstera adansonii'}
            ]
        }
        mock_get.return_value = mock_response

        results = self.api.search("monstera")
        self.assertEqual(len(results), 2)
        self.assertEqual(results[0]['pid'], 'monstera-deliciosa')

    @patch('requests.get')
    def test_get_details(self, mock_get):
        # Mocking details response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'pid': 'monstera-deliciosa',
            'image_url': 'http://example.com/monstera.jpg'
        }
        mock_get.return_value = mock_response

        details = self.api.get_details("monstera-deliciosa")
        self.assertEqual(details['pid'], 'monstera-deliciosa')
        self.assertEqual(details['image_url'], 'http://example.com/monstera.jpg')

    @patch('requests.get')
    def test_search_failure(self, mock_get):
        # Mocking network failure
        mock_get.side_effect = requests.exceptions.ConnectionError("Failed to resolve")
        
        with self.assertRaises(requests.exceptions.RequestException):
            self.api.search("aloe")

    @patch('requests.get')
    def test_get_details_failure(self, mock_get):
        # Mocking HTTP error
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError("Not Found")
        mock_get.return_value = mock_response
        
        with self.assertRaises(requests.exceptions.RequestException):
            self.api.get_details("non-existent")

if __name__ == '__main__':
    unittest.main()
