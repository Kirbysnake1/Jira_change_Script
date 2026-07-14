import requests
from requests.auth import HTTPBasicAuth
from config import *

class JiraClient:

    def __init__(self):

        self.base_url = (
            f"https://{JIRA_DOMAIN}"
            f"/rest/api/3"
        )

        self.auth = HTTPBasicAuth(
            EMAIL,
            API_TOKEN
        )

        self.headers = {
            "Accept": "application/json",
            "Content-Type": "application/json"
        }

    # ==========================================
    # OBTENER INFORMACIÓN DE INCIDENCIA
    # ==========================================

    def get_issue(
        self,
        issue_key
    ):

        url = (
            f"{self.base_url}"
            f"/issue/{issue_key}"
        )

        response = requests.get(
            url,
            headers=self.headers,
            auth=self.auth
        )

        return response.json()

    # ==========================================
    # OBTENER TRANSICIONES
    # ==========================================

    def get_transitions(
        self,
        issue_key
    ):

        url = (
            f"{self.base_url}"
            f"/issue/{issue_key}/transitions"
        )

        response = requests.get(
            url,
            headers=self.headers,
            auth=self.auth
        )

        return response.json()

    # ==========================================
    # CAMBIAR ESTADO
    # ==========================================

    def transition_issue(
        self,
        issue_key,
        transition_id
    ):

        url = (
            f"{self.base_url}"
            f"/issue/{issue_key}/transitions"
        )

        payload = {
            "transition": {
                "id": transition_id
            }
        }

        response = requests.post(
            url,
            json=payload,
            headers=self.headers,
            auth=self.auth
        )

        return {
            "status_code": response.status_code,
            "response": response.text
        }

    # ==========================================
    # AGREGAR COMENTARIO
    # ==========================================

    def add_comment(
        self,
        issue_key,
        comment
    ):

        url = (
            f"{self.base_url}"
            f"/issue/{issue_key}/comment"
        )

        payload = {
            "body": {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "paragraph",
                        "content": [
                            {
                                "text": comment,
                                "type": "text"
                            }
                        ]
                    }
                ]
            }
        }

        response = requests.post(
            url,
            json=payload,
            headers=self.headers,
            auth=self.auth
        )

        return {
            "status_code": response.status_code,
            "response": response.text
        }