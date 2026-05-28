import requests

class OpenPlantbookAPIClient:
    BASE_URL = "https://open.plantbook.io/api/v1"

    def __init__(self, client_id=None, client_secret=None):
        self.client_id = client_id
        self.client_secret = client_secret
        self.token = None

    def authenticate(self):
        """
        Authenticate with OpenPlantbook using client_id and client_secret.
        Obtains an OAuth2 access token.
        """
        if not self.client_id or not self.client_secret:
            return

        url = f"{self.BASE_URL}/token/"
        data = {
            "grant_type": "client_credentials",
            "client_id": self.client_id,
            "client_secret": self.client_secret
        }
        
        response = requests.post(url, data=data, timeout=10)
        response.raise_for_status()
        
        token_data = response.json()
        self.token = token_data.get("access_token")

    def search(self, query):
        """
        Search for plants by name or species.
        Returns a list of results.
        Raises requests.RequestException on network errors.
        """
        if not self.token:
            self.authenticate()

        url = f"{self.BASE_URL}/plant/search"
        params = {'alias': query}
        # Note: Many OpenPlantbook implementations require a token.
        # If it fails, we might need to handle authentication.
        headers = {}
        if self.token:
            headers['Authorization'] = f'Bearer {self.token}'
        
        response = requests.get(url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        # The response usually has a 'results' list or is a list itself.
        # Based on common implementations, it's often {'results': [...], 'count': ...}
        if isinstance(data, dict) and 'results' in data:
            return data['results']
        return data

    def get_details(self, pid):
        """
        Get details for a specific plant ID (pid).
        Raises requests.RequestException on network errors.
        """
        if not self.token:
            self.authenticate()

        url = f"{self.BASE_URL}/plant/detail/{pid}/"
        headers = {}
        if self.token:
            headers['Authorization'] = f'Bearer {self.token}'
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        return response.json()
