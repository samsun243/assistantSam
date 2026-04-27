"""
Google Workspace Plugin.
Extracted from Jarvis.
Provides integration with Google Docs, Gmail, and Calendar.
"""

import os
import pickle
import webbrowser
from .base_plugin import BasePlugin

try:
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    GOOGLE_AVAILABLE = True
except ImportError:
    GOOGLE_AVAILABLE = False

SCOPES = [
    "https://www.googleapis.com/auth/documents",
    "https://www.googleapis.com/auth/drive",
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/calendar",
]

class GoogleWorkspacePlugin(BasePlugin):
    """Plugin to interact with Google Workspace APIs."""
    
    def __init__(self, config, tts_callback=None):
        super().__init__(config, tts_callback=tts_callback)
        self.creds = None
        self.dernier_doc_id = None
        self.dernier_doc_titre = None
        if GOOGLE_AVAILABLE:
            self._load_creds()

    def _load_creds(self):
        token_path = "config/token.pickle"
        cred_path = "config/credentials.json"
        
        if os.path.exists(token_path):
            with open(token_path, "rb") as f:
                self.creds = pickle.load(f)
                
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                self.creds.refresh(Request())
            else:
                if not os.path.exists(cred_path):
                    print("[GOOGLE PLUGIN] Pas de credentials.json dans config/ - Google désactivé.")
                    return
                flow = InstalledAppFlow.from_client_secrets_file(cred_path, SCOPES)
                self.creds = flow.run_local_server(port=0)
                
            with open(token_path, "wb") as f:
                pickle.dump(self.creds, f)

    def get_commands(self):
        return {
            "lis mes mails": "READ_EMAILS",
            "lis mes emails": "READ_EMAILS",
            "crée un document": "CREATE_DOC",
            "ajoute au document": "WRITE_DOC",
            "quel est mon planning": "READ_CALENDAR"
        }

    def execute(self, phrase: str, action: str, arg: str = '') -> bool:
        if not GOOGLE_AVAILABLE:
            self.speak("Les librairies Google ne sont pas installées. pip install google-api-python-client google-auth-oauthlib")
            return False
            
        if not self.creds:
            self.speak("Je ne suis pas encore connecté à votre compte Google. Veuillez ajouter credentials.json dans le dossier config.")
            return False

        if action == "READ_EMAILS":
            self.speak("Je vérifie vos derniers e-mails, un instant...")
            try:
                service = build("gmail", "v1", credentials=self.creds)
                results = service.users().messages().list(userId="me", maxResults=3, labelIds=["INBOX"]).execute()
                messages = results.get("messages", [])
                if not messages:
                    self.speak("Vous n'avez pas de nouveaux messages dans votre boîte de réception.")
                    return True
                    
                for msg in messages:
                    txt = service.users().messages().get(userId="me", id=msg["id"]).execute()
                    payload = txt.get("payload", {})
                    headers = payload.get("headers", [])
                    sujet, expediteur = "Sans Sujet", "Inconnu"
                    for d in headers:
                        if d["name"] == "Subject": sujet = d["value"]
                        if d["name"] == "From": expediteur = d["value"].split("<")[0].strip()
                    
                    self.speak(f"Email de {expediteur} concernant {sujet}.")
                return True
            except Exception as e:
                self.speak("Désolé, je n'ai pas pu lire vos mails.")
                print(e)
                return False

        elif action == "CREATE_DOC":
            titre = arg if arg else "Nouveau Document Sam"
            try:
                service = build("docs", "v1", credentials=self.creds)
                doc = service.documents().create(body={"title": titre}).execute()
                self.dernier_doc_id = doc["documentId"]
                self.dernier_doc_titre = titre
                webbrowser.open(f"https://docs.google.com/document/d/{self.dernier_doc_id}/edit")
                self.speak(f"Document {titre} créé et ouvert.")
                return True
            except Exception as e:
                self.speak("Désolé, la création a échoué.")
                print(e)
                return False

        elif action == "WRITE_DOC":
            if not self.dernier_doc_id:
                self.speak("Vous n'avez pas de document ouvert récemment.")
                return False
            try:
                service = build("docs", "v1", credentials=self.creds)
                doc = service.documents().get(documentId=self.dernier_doc_id).execute()
                end_index = doc["body"]["content"][-1]["endIndex"] - 1
                requests_body = [{"insertText": {"location": {"index": end_index}, "text": "\n" + arg}}]
                service.documents().batchUpdate(documentId=self.dernier_doc_id, body={"requests": requests_body}).execute()
                self.speak(f"Texte ajouté au document {self.dernier_doc_titre}.")
                return True
            except Exception as e:
                self.speak("Erreur lors de la modification du document.")
                print(e)
                return False
                
        elif action == "READ_CALENDAR":
            import datetime
            try:
                service = build("calendar", "v3", credentials=self.creds)
                now = datetime.datetime.utcnow().isoformat() + "Z"
                events_result = service.events().list(calendarId="primary", timeMin=now,
                                                      maxResults=3, singleEvents=True,
                                                      orderBy="startTime").execute()
                events = events_result.get("items", [])
                if not events:
                    self.speak("Vous n'avez aucun événement à venir.")
                    return True
                
                self.speak("Voici vos prochains événements :")
                for event in events:
                    start = event["start"].get("dateTime", event["start"].get("date"))
                    self.speak(f"Le {start[:10]}, {event['summary']}")
                return True
            except Exception as e:
                self.speak("Erreur lors de la lecture du calendrier.")
                print(e)
                return False

        return False
