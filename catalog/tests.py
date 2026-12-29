from unittest.mock import patch
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from kombu.exceptions import OperationalError
from .models import Drink, Category, Event
from .tasks import process_event

class CatalogJourney(APITestCase):
    def setUp(self):
        self.u = get_user_model().objects.create_user(username="test-one", password="fixture-only-123")
        self.v = get_user_model().objects.create_user(username="test-two", password="fixture-only-456")
        token = self.client.post("/api/token/", {"username":"test-one","password":"fixture-only-123"}, format="json")
        self.assertEqual(token.status_code, 200)
        self.refresh = token.data["refresh"]
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + token.data["access"])

    def post(self, route, data):
        return self.client.post(route, data, format="json")

    def test_catalog_crud_and_pagination(self):
        c = self.post("/api/categories/", {"name":"Tea"})
        self.assertEqual(c.status_code, 201)
        d = self.post("/api/drinks/", {"category": c.data["id"], "name":"Assam"})
        self.assertEqual(d.status_code, 201)
        r = self.client.get("/drinks")
        self.assertEqual(r.data["count"], 1)
        url = "/api/drinks/%s/" % d.data["id"]
        self.assertEqual(self.client.patch(url, {"name":"Chai"}, format="json").data["name"], "Chai")
        self.assertEqual(self.client.delete("/api/categories/%s/" % c.data["id"]).status_code, 409)
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(self.client.delete("/api/categories/%s/" % c.data["id"]).status_code, 204)

    def test_owner_isolation_and_unique_categories(self):
        c = Category.objects.create(owner=self.v, name="Other")
        d = Drink.objects.create(owner=self.v, name="Other", category=c)
        self.assertEqual(self.client.get(f"/api/drinks/{d.pk}/").status_code, 404)
        self.assertEqual(self.client.get("/api/drinks/").data["count"], 0)
        self.assertEqual(self.post("/api/drinks/", {"category":c.pk,"name":"No"}).status_code, 400)
        self.assertEqual(self.post("/api/categories/", {"name":"Other"}).status_code, 201)
        self.assertEqual(self.post("/api/categories/", {"name":"Other"}).status_code, 400)

    def test_jwt_required_and_refresh_works(self):
        self.client.credentials()
        for url in ("/api/drinks/","/api/events/","/api/categories/"):
            self.assertEqual(self.client.get(url).status_code, 401)
        self.assertEqual(self.post("/api/token/refresh/", {"refresh":self.refresh}).status_code, 200)
        self.assertEqual(self.post("/whurl", {"fixture":"only"}).status_code, 401)

    def test_event_receipt_eager_and_replay(self):
        r = self.post("/whurl/", {"type":"test"})
        self.assertEqual(r.status_code, 202)
        self.assertEqual(r.data["state"],"processed")
        self.assertEqual(process_event(r.data["id"]),0)
        self.assertEqual(self.client.get("/api/events/").data["count"],1)
        self.assertEqual(self.post("/api/events/", {"payload":[]}).status_code,400)
        self.client.force_authenticate(self.v)
        self.assertEqual(self.client.get(f'/api/events/{r.data["id"]}/').status_code,404)

    @patch("catalog.views.process_event.delay", side_effect=OperationalError("unavailable"))
    def test_queue_failure_keeps_pending_event(self, _):
        r = self.post("/api/events/", {"payload":{"type":"test"}})
        self.assertEqual(r.status_code,503)
        self.assertEqual(Event.objects.get(pk=r.data["id"]).state,"pending")
